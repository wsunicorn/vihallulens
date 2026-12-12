"""The whole method as one call: text in, verdict and per-chunk attention out.

Everything below this module already existed by T35 — the reading model with its forward hooks
(``extract``), the pooled features (``features``), the fitted classifier (``detect``) — but only
the experiment scripts knew how to chain them, and each of them did it slightly differently.
``HallucinationDetector`` is that chain written once, in the order training used, so that a
request is scored the way a training row was scored.

The output follows ``docs/SPEC.md`` §2.6::

    {label, proba, chunk_attention, risk_score, elapsed_ms}

Two of those need a word.

``chunk_attention`` is the share of the response's attention that lands on each context chunk,
given two ways. ``share`` is averaged over every layer and head the extractor hooked; no head is
chosen, but E06 never scored this average against gold evidence. ``share_head`` is read off one
head, the one E06 found best at hit@1 (layer 14, head 6 of Qwen2.5-7B: 87,8 % among 22,6 chunks
on ISE-DSC01 dev, against 33,2 % for the mean head). The observation page colours by
``share_head`` when it is present, so the number it quotes is the number that was measured.
Neither is what the classifier consumes; the classifier reads the pooled feature vector, which
is a different summary of the same matrices.

``risk_score`` is ``1 - P(no)``: the probability that the response is hallucinated in either
way. Bảng 1 and Bảng 7 both found the detector separates "faithful or not" far better than it
separates the two kinds of unfaithfulness, and E16 found only the binary judgement transfers
across corpora. So the single number a RAG system should act on is the binary one, and the
three-class ``proba`` is there for anyone who wants the finer split with its wider error bars.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from vihallulens.config import ChunkingConfig
from vihallulens.data.chunking import chunk_context, chunking_arguments
from vihallulens.detect.bundle import DetectorBundle
from vihallulens.features.localization import mean_shares
from vihallulens.features.records import to_record

DEFAULT_BUNDLE = Path("models/e03_chunk_aware.pkl")

# The head whose top chunk matched the gold evidence sentence most often in E06, per reading
# model: run ``e06_localization_isedsc01`` in results/runs.jsonl, ``extra.best_heads["hit@1"]``,
# layer as numbered in the model (not as a position in the hooked grid), head 0-based. It was
# picked on the same ISE-DSC01 dev samples it was scored on, so 87,8 % is an upper bound; E19
# found a head picked on ISE-DSC01 still beat context ablation on ViWikiFC. A model with no
# measured head gets ``share_head = None`` and the page falls back to the average.
LOCALIZATION_HEADS: dict[str, tuple[int, int]] = {
    "Qwen/Qwen2.5-7B-Instruct": (14, 6),
}


@dataclass
class ChunkAttention:
    """One context chunk and how much of the response's attention it received."""

    index: int
    text: str
    char_start: int
    char_end: int
    share: float
    share_head: float | None = None


@dataclass
class ScoreResult:
    """What :meth:`HallucinationDetector.score` returns. ``to_dict`` matches the API schema."""

    label: str
    proba: dict[str, float]
    risk_score: float
    chunk_attention: list[ChunkAttention]
    elapsed_ms: float
    n_chunks: int
    truncated: bool
    nonfinite_layers: list[int] = field(default_factory=list)
    # (layer, head) that ``share_head`` was read from; None when no head was measured.
    attention_head: tuple[int, int] | None = None

    def to_dict(self) -> dict:
        head = self.attention_head
        return {
            "label": self.label,
            "proba": dict(self.proba),
            "risk_score": self.risk_score,
            "chunk_attention": [
                {"index": c.index, "text": c.text, "char_start": c.char_start,
                 "char_end": c.char_end, "share": c.share, "share_head": c.share_head}
                for c in self.chunk_attention
            ],
            "attention_head": None if head is None else {"layer": head[0], "head": head[1]},
            "elapsed_ms": self.elapsed_ms,
            "n_chunks": self.n_chunks,
            "truncated": self.truncated,
            "nonfinite_layers": list(self.nonfinite_layers),
        }


def attention_per_chunk(features, head: tuple[int, int] | None = None) -> np.ndarray:
    """Share of response attention on each surviving chunk.

    Sums to one over chunks, with the per-token normalisation E06's localisation metric uses.
    With ``head=None`` it is averaged over every hooked layer and head. With ``head=(layer,
    h)`` it is that one head's distribution, the quantity E06 ranked to score hit@1; ``layer``
    is the model's own layer number, looked up in ``features.layer_indices`` because the hooked
    grid has gaps (layer 27 is dropped).
    """
    shares = mean_shares(features.lookback_per_chunk)  # (layers, heads, chunks)
    if head is None:
        return shares.reshape(-1, shares.shape[-1]).mean(axis=0)
    layer, h = head
    layers = list(features.layer_indices)
    if layer not in layers or not 0 <= h < shares.shape[1]:
        raise ValueError(f"đầu (lớp {layer}, đầu {h}) không có trong lưới đã móc: lớp {layers}, "
                         f"{shares.shape[1]} đầu mỗi lớp")
    return shares[layers.index(layer), h]


class HallucinationDetector:
    """Score a ``(context, question, response)`` triple with a fitted detector.

    Build one with :meth:`from_pretrained` — it loads the bundle, then the reading model the
    bundle was trained with, so the two cannot drift apart. Constructing it directly from a
    bundle and an extractor is for tests and for callers that already hold an extractor.

    Example::

        detector = HallucinationDetector.from_pretrained("models/e03_chunk_aware.pkl")
        result = detector.score(context, question, response)
        result.label          # 'no' | 'intrinsic' | 'extrinsic'
        result.risk_score     # 1 - P(no)
        result.chunk_attention[0].share
    """

    def __init__(self, bundle: DetectorBundle, extractor, chunking: ChunkingConfig | None = None,
                 attention_head: tuple[int, int] | None = None):
        self.bundle = bundle
        self.extractor = extractor
        self.chunking = chunking or ChunkingConfig(**bundle.config.get("chunking", {}))
        tokenizer = getattr(extractor, "tokenizer", None)
        self._chunk_kwargs = chunking_arguments(self.chunking, tokenizer)
        self._requests = 0
        # Default: the head E06 measured for this bundle's reading model, if it was hooked.
        if attention_head is None:
            model = bundle.config.get("extractor", {}).get("model_name")
            attention_head = LOCALIZATION_HEADS.get(model)
        hooked = list(getattr(extractor, "layer_indices", []) or [])
        if attention_head is not None and hooked and attention_head[0] not in hooked:
            attention_head = None
        self.attention_head = attention_head

    # -- construction ------------------------------------------------------------------------

    @classmethod
    def from_pretrained(cls, bundle_path: Path | str = DEFAULT_BUNDLE, device: str = "cuda",
                        **extractor_overrides) -> HallucinationDetector:
        """Load a bundle and the reading model it was fitted against.

        The extractor is built from the bundle's own ``config["extractor"]`` — model name,
        quantisation, excluded layers, dtype — so a bundle fitted on Qwen2.5-7B with layer 27
        dropped is served on exactly that. Overrides are for ``device`` and the like, not for
        swapping the model: E13 and E14 measured what happens when the model changes.
        """
        # Fail before downloading anything. Asked for CUDA on a host without it, the extractor
        # would first pull the 15 GB of Qwen2.5-7B weights and only then hit the bitsandbytes
        # error — measured at T38 in the Docker image, where /health sat at "loading" through
        # the whole download. NF4 has no CPU path, so there is nothing to fall back to.
        if str(device).startswith("cuda"):
            import torch

            if not torch.cuda.is_available():
                raise RuntimeError(
                    "yêu cầu device='cuda' nhưng máy này không có CUDA. Mô hình đọc lượng tử "
                    "hóa NF4 qua bitsandbytes không chạy được trên CPU — cần GPU, hoặc chạy "
                    "trên Kaggle/Colab."
                )

        from vihallulens.extract.attention import AttentionExtractor

        bundle = DetectorBundle.load(bundle_path)
        spec = dict(bundle.config.get("extractor", {}))
        spec.update(extractor_overrides)
        spec["device"] = device
        extractor = AttentionExtractor(**spec)
        got = list(extractor.layer_indices)
        if got != list(bundle.layer_indices):
            raise ValueError(
                f"mô hình đọc nạp lên cho lưới lớp {got}, bộ phát hiện khớp trên "
                f"{bundle.layer_indices} — cấu hình extractor trong bundle không khớp mô hình"
            )
        return cls(bundle, extractor)

    # -- scoring -----------------------------------------------------------------------------

    def score(self, context: str, question: str, response: str) -> ScoreResult:
        """One request, end to end.

        The response's first token is not scored (CONVENTIONS.md §8.5).
        """
        started = time.perf_counter()
        chunks = chunk_context(context, **self._chunk_kwargs)
        features = self.extractor.extract(context, question or "", response, chunks)
        self._requests += 1
        record = to_record(f"request_{self._requests}", None, features, features.elapsed_ms)
        label, proba = self.bundle.predict_record(record)
        shares = attention_per_chunk(features)
        head_shares = (attention_per_chunk(features, self.attention_head)
                       if self.attention_head is not None else [None] * len(shares))
        attention = [
            ChunkAttention(index=chunk.index, text=chunk.text, char_start=chunk.char_start,
                           char_end=chunk.char_end, share=float(share),
                           share_head=None if share_head is None else float(share_head))
            for chunk, share, share_head in zip(features.chunks, shares, head_shares, strict=True)
        ]
        return ScoreResult(
            label=label,
            proba=proba,
            risk_score=float(1.0 - proba.get("no", 0.0)),
            chunk_attention=attention,
            elapsed_ms=(time.perf_counter() - started) * 1000,
            n_chunks=int(features.n_chunks),
            truncated=bool(features.truncated),
            nonfinite_layers=list(features.nonfinite_layers),
            attention_head=self.attention_head,
        )

    def score_batch(self, items) -> list[ScoreResult]:
        """Sequential; the reading model processes one prompt at a time on a 16 GB card."""
        return [self.score(item["context"], item.get("question", ""), item["response"])
                for item in items]

    def describe(self) -> str:
        model = self.bundle.config.get("extractor", {}).get("model_name", "?")
        return f"{self.bundle.describe()} · mô hình đọc {model}"
