"""Record and verify the attention features extracted on Kaggle.

The features in ``data/processed/`` are the one output of this project that cost GPU time
(about 30 T4 hours in total) and that a CPU cannot recreate. The originals stay in the Output
of each Kaggle notebook; at 7 GB of JSONL they are too large for Git, so the repository keeps a
manifest instead: the SHA-256 of every shard and the notebook that wrote it. Any copy, from
Kaggle or from another machine, can then be checked against the files the thesis was computed
from.

    python scripts/features_manifest.py manifest   # write results/dac_trung_kaggle/
    python scripts/features_manifest.py verify     # every shard here matches the manifest

Each shard row holds only a sample id, the label and per-layer, per-head numbers — no text from
the datasets.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vihallulens.config import extraction_hash, load_config  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
MANIFEST_DIR = ROOT / "results" / "dac_trung_kaggle"
MANIFEST_JSON = MANIFEST_DIR / "manifest.json"
CHUNK = 1 << 20


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


def count_lines(path: Path) -> int:
    with path.open("rb") as handle:
        return sum(block.count(b"\n") for block in iter(lambda: handle.read(CHUNK), b""))


def extractions() -> dict[str, dict]:
    """Group the experiment configs by the GPU extraction they read."""
    groups: dict[str, dict] = {}
    for path in sorted((ROOT / "configs").glob("*.yaml")):
        if path.name == "example.yaml":
            continue
        config = load_config(path)
        key = f"{config.dataset.name}_{extraction_hash(config)}"
        group = groups.setdefault(key, {
            "dataset": config.dataset.name,
            "extraction_hash": extraction_hash(config),
            "model": config.extractor.model_name,
            "chunking": config.chunking.strategy,
            "configs": [],
        })
        group["configs"].append(path.name)
    for group in groups.values():
        notebooks = []
        for notebook in sorted((ROOT / "notebooks").glob("*.ipynb")):
            if group["extraction_hash"] in notebook.read_text(encoding="utf-8", errors="ignore"):
                notebooks.append(notebook.name)
        group["notebooks"] = notebooks
        group["shards"] = sorted(Path(p).name for p in glob.glob(
            str(PROCESSED / f"{group['dataset']}_*_{group['extraction_hash']}.jsonl")))
    return groups


def cmd_manifest() -> int:
    groups = extractions()
    for group in groups.values():
        files = []
        for name in group["shards"]:
            path = PROCESSED / name
            print(f"  băm {name} ...", flush=True)
            files.append({"file": name, "rows": count_lines(path), "bytes": path.stat().st_size,
                          "sha256": sha256(path)})
        group["shards"] = files
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_JSON.write_text(json.dumps(groups, ensure_ascii=False, indent=1) + "\n",
                             encoding="utf-8")

    total = sum(f["bytes"] for g in groups.values() for f in g["shards"])
    gb = f"{total / 1e9:.2f}".replace(".", ",")
    lines = [
        "# Đặc trưng chú ý trích trên Kaggle",
        "",
        "Đây là đầu ra của bước tốn GPU duy nhất trong khóa luận: mỗi mẫu được đọc qua mô hình "
        "đọc (Qwen2.5 hoặc Sailor2) trên Tesla T4 của Kaggle, và tỷ lệ chú ý của từng lớp, từng "
        "đầu được lưu thành một dòng JSON trong `data/processed/`. Mọi con số ở Chương 6 và "
        "Chương 7 được tính từ các tệp này trên CPU.",
        "",
        "Bản gốc vẫn nằm trong phần Output của từng notebook trên Kaggle. Các tệp nặng tổng cộng "
        f"{gb} GB nên không đưa vào Git; bảng dưới đây ghi mã băm SHA-256 của từng "
        "tệp, để bản tải từ Kaggle hay bản sao trên máy khác đều kiểm được là đúng đầu ra đã dùng "
        "(`python scripts/features_manifest.py verify`). Mỗi dòng chỉ chứa mã mẫu, nhãn và các "
        "con số theo lớp, theo đầu chú ý; không chứa văn bản của bộ dữ liệu.",
        "",
        "Cột *Notebook* là notebook Kaggle có in mã trích này trong đầu ra đã lưu ở `notebooks/`.",
        "",
        "| Bộ dữ liệu | Mã trích | Mô hình đọc | Chia đoạn | Cấu hình dùng | Notebook |",
        "|---|---|---|---|---|---|",
    ]
    for group in groups.values():
        lines.append(
            f"| {group['dataset']} | `{group['extraction_hash']}` | {group['model']} | "
            f"{group['chunking']} | {', '.join(f'`{c}`' for c in group['configs'])} | "
            f"{', '.join(f'`{n}`' for n in group['notebooks']) or '—'} |")
    lines += ["", "## Từng tệp", "", "| Tệp | Số mẫu | Dung lượng | SHA-256 |", "|---|---|---|---|"]
    for group in groups.values():
        for f in group["shards"]:
            lines.append(f"| `{f['file']}` | {f['rows']:,} | {f['bytes'] / 1e6:,.0f} MB | "
                         f"`{f['sha256']}` |".replace(",", "."))
    lines.append("")
    (MANIFEST_DIR / "MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Đã ghi {MANIFEST_DIR.relative_to(ROOT)}: {len(groups)} lượt trích, "
          f"{sum(len(g['shards']) for g in groups.values())} tệp, {total / 1e9:.2f} GB")
    return 0


def load_manifest() -> dict[str, dict]:
    return json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))


def cmd_verify() -> int:
    bad = 0
    for group in load_manifest().values():
        for f in group["shards"]:
            path = PROCESSED / f["file"]
            if not path.exists():
                print(f"  THIẾU  {f['file']}")
                bad += 1
            elif sha256(path) != f["sha256"]:
                print(f"  LỆCH   {f['file']}")
                bad += 1
            else:
                print(f"  khớp   {f['file']}")
    print("Mọi tệp đặc trưng khớp mã băm." if not bad else f"{bad} tệp thiếu hoặc lệch.")
    return 1 if bad else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Danh mục và kiểm tra đặc trưng Kaggle.")
    parser.add_argument("command", choices=("manifest", "verify"))
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    return {"manifest": cmd_manifest, "verify": cmd_verify}[args.command]()


if __name__ == "__main__":
    raise SystemExit(main())
