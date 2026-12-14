"""Re-run every CPU step behind the numbers in the thesis and compare them with the stored ones.

The expensive part of this project ran once on a Kaggle T4: reading each sample through
Qwen2.5 and saving per-head attention features to ``data/processed/``. Everything after that
(fitting the detectors, choosing head aggregation on dev, scoring test, bootstrap intervals,
paired tests, calibration, the figure data) runs on a CPU in minutes. This script replays that
whole second half from the saved features and checks it lands on the records the thesis cites.

    python scripts/reproduce_results.py               # every step, then the comparison
    python scripts/reproduce_results.py --only E03 E07
    python scripts/reproduce_results.py --tiep-tuc    # finish a replay that was stopped
    python scripts/reproduce_results.py --compare-only

Nothing under ``results/`` is overwritten. The replay writes to ``results/tai_lap/``:

* ``runs.jsonl``        the re-run records, same format as ``results/runs.jsonl``
* ``logs/<step>.txt``   the full console output of every step
* ``*.json``, ``*.csv`` re-computed summaries (paired tests, calibration, cost table, ...)
* ``DOI_CHIEU.md``      the comparison, one line per record: stored value, re-run value, match

Steps that cannot run on a CPU (feature extraction, encoder fine-tuning, timing on the T4) are
listed in the comparison with the notebook that holds their saved output, rather than skipped
silently.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORED = ROOT / "results"
OUT = STORED / "tai_lap"
TIMES = OUT / "thoi_gian.json"
PY = sys.executable

# Same tolerance as a printed value would hide: the thesis prints four decimals at most.
# Anything above this is reported, even if it would round to the same printed number.
TOLERANCE = 1e-9


@dataclass
class Step:
    code: str                      # experiment code used by --only, e.g. "E03"
    name: str                      # log file name
    args: list[str]                # script and arguments, relative to the repo root
    produces: list[str] = field(default_factory=list)   # run_names expected in runs.jsonl
    output: str | None = None      # summary steps: the file they write under results/tai_lap/

    def done(self, records: dict[str, dict]) -> bool:
        """Whether an earlier, possibly interrupted, replay already finished this step."""
        if self.produces:
            return all(name in records for name in self.produces)
        return self.output is not None and (OUT / self.output).exists()


def cfg(name: str) -> str:
    return f"configs/{name}.yaml"


def hinh_dang_config() -> Path:
    """E03 shape-only arm: the E03 config with the aggregate-lookback group removed.

    It was run once at T22 from an edited copy that was never saved as its own file. Rebuilding
    it here keeps the config hash identical to the stored record, which is the check that the
    rebuild is the same experiment.
    """
    source = (ROOT / cfg("e03_chunk_sentence_vihallu")).read_text(encoding="utf-8")
    text = source.replace(
        "run_name: e03_chunk_aware_sentence_vihallu",
        "run_name: e03_ablation_hinh_dang_khong_luong",
    ).replace("groups: [basic, chunk_aware, stability]", "groups: [chunk_aware, stability]")
    path = OUT / "cau_hinh" / "e03_hinh_dang_khong_luong_vihallu.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Dựng lại bởi scripts/reproduce_results.py từ e03_chunk_sentence_vihallu.yaml:\n"
        "# bỏ nhóm basic (lookback gộp), chỉ giữ hình dạng phân bố chú ý.\n" + text,
        encoding="utf-8",
    )
    return path


def build_steps(runs: Path) -> list[Step]:
    """Order matters: a detector step reads its lookback baseline back from ``runs``."""
    rel_runs = str(runs.relative_to(ROOT))
    out = str(OUT.relative_to(ROOT))
    ca = "scripts/run_chunk_aware.py"
    rp = ["--results-path", rel_runs]
    steps = [
        Step("E01", "e01_be_mat", ["scripts/run_baseline_surface.py", "--dataset", "vihallu", *rp],
             ["e01_surface_baseline"]),
        Step("E02", "e02_lookback_lens",
             ["scripts/run_lookback_baseline.py", "--config", cfg("e02_lookback_vihallu"), *rp],
             ["e02_lookback_lens"]),
        Step("E02", "e02_lookback_topk",
             [ca, "--config", cfg("e02_lookback_vihallu"), "--run-name", "e02_lookback_topk", *rp],
             ["e02_lookback_topk"]),
        Step("E03", "e03_chunk_aware",
             [ca, "--config", cfg("e03_chunk_sentence_vihallu"), "--run-name", "e03_chunk_aware",
              *rp], ["e03_chunk_aware"]),
        Step("E03", "e03_hinh_dang_khong_luong",
             [ca, "--config", "{hinh_dang}", "--run-name", "e03_hinh_dang_khong_luong", *rp],
             ["e03_hinh_dang_khong_luong"]),
    ]
    for name, config in [
        ("e03_chunk_aware_sentence_vihallu", "e03_chunk_sentence_vihallu"),
        ("e04_chunk_aware_window64_vihallu", "e04_chunk_window64_vihallu"),
        ("e04_chunk_aware_window128_vihallu", "e04_chunk_window128_vihallu"),
        ("e04_chunk_aware_window256_vihallu", "e04_chunk_window256_vihallu"),
        ("e05_control_window48_tiling_vihallu", "e05_control_window48_vihallu"),
    ]:
        code = "E05" if name.startswith("e05") else ("E04" if name.startswith("e04") else "E03")
        steps.append(Step(code, f"{name}_dev", [ca, "--config", cfg(config), "--dev-only", *rp],
                          [name]))
    steps += [
        Step("E06", "e06_dinh_vi",
             ["scripts/run_localization.py", "--config", cfg("e06_localization_isedsc01"), *rp],
             ["e06_localization_isedsc01"]),
        Step("E07", "e07_lookback", [ca, "--config", cfg("e07_baseline_lookback_isedsc01"), *rp],
             ["e07_baseline_lookback_isedsc01"]),
        Step("E07", "e07_chunk", [ca, "--config", cfg("e07_chunk_aware_isedsc01"), *rp],
             ["e07_chunk_aware_isedsc01"]),
        Step("E07", "e07_lookback_5600",
             [ca, "--config", cfg("e07_baseline_lookback_isedsc01"), "--train-sample", "5600",
              *rp],
             ["e07_baseline_lookback_isedsc01_train5600"]),
        Step("E07", "e07_chunk_5600",
             [ca, "--config", cfg("e07_chunk_aware_isedsc01"), "--train-sample", "5600",
              *rp],
             ["e07_chunk_aware_isedsc01_train5600"]),
        Step("E08", "e08_can_thiep",
             ["scripts/run_extrinsic.py", "--config", cfg("e08_extrinsic_viwikifc"), *rp],
             ["e08_extrinsic_viwikifc"]),
        # Scored from the cache, run_judge_baseline.py deliberately writes no record (it could not
        # measure the real API cost); it prints the scores instead, read back by judge_from_log().
        Step("E10", "e10_gemini_v1", ["scripts/run_judge_baseline.py", "--dry-run"]),
        Step("E10", "e10_gemini_full",
             ["scripts/run_judge_baseline.py", "--dry-run", "--rubric", "full"]),
        Step("E10", "e10_gemini_v1_chay_lai_thang11",
             ["scripts/run_judge_baseline.py", "--dry-run",
              "--cache-path", "results/judge_cache_v1_rerun.jsonl"]),
    ]
    for dataset in ("vihallu", "isedsc01"):
        base = ["scripts/run_ablation.py", "--config", cfg(f"e12_ablation_{dataset}"),
                "--extra-level", "chunk_aware", *rp]
        steps.append(Step("E12", f"e12_{dataset}", base, [f"e12_ablation_{dataset}"]))
        steps.append(Step("E12", f"e12_{dataset}_gopchung",
                          [*base, "--fixed-aggregation", "topk_heads k=32"],
                          [f"e12_ablation_{dataset}_gopchung"]))
    for code, configs in [
        ("E13", ["e13_baseline_lookback_sailor2", "e13_sailor2_vihallu"]),
        ("E14", ["e14_baseline_lookback_qwen3b", "e14_qwen3b_vihallu",
                 "e14_baseline_lookback_qwen15b", "e14_qwen15b_vihallu"]),
        ("E15", ["e15_baseline_lookback_viwikifc", "e15_chunk_viwikifc"]),
        ("E17", ["e17_baseline_lookback_vifactcheck", "e17_chunk_vifactcheck"]),
    ]:
        for config in configs:
            text = (ROOT / cfg(config)).read_text(encoding="utf-8")
            run_name = next(line.split(":", 1)[1].strip() for line in text.splitlines()
                            if line.startswith("run_name:"))
            steps.append(Step(code, config, [ca, "--config", cfg(config), *rp], [run_name]))
    for source, target, reference, name in [
        ("e03_chunk_sentence_vihallu", "e07_chunk_aware_isedsc01", "e03_chunk_aware",
         "e16_vihallu_to_isedsc01_chunk"),
        ("e02_lookback_vihallu", "e07_baseline_lookback_isedsc01", "e02_lookback_lens",
         "e16_vihallu_to_isedsc01_lookback"),
        ("e07_chunk_aware_isedsc01", "e03_chunk_sentence_vihallu", "e07_chunk_aware_isedsc01",
         "e16_isedsc01_to_vihallu_chunk"),
        ("e07_baseline_lookback_isedsc01", "e02_lookback_vihallu",
         "e07_baseline_lookback_isedsc01", "e16_isedsc01_to_vihallu_lookback"),
    ]:
        steps.append(Step("E16", name,
                          ["scripts/run_cross_dataset.py", "--source", cfg(source),
                           "--target", cfg(target), "--reference-run", reference,
                           "--run-name", name, *rp], [name]))
    steps += [
        Step("E18", "e18_gop_theo_cau", ["scripts/run_sentence_pooling.py", *rp],
             ["e18_sentence_mean_vihallu", "e18_sentence_max_vihallu",
              "e18_sentence_min_vihallu"]),
        Step("E19", "e19_cat_bo",
             ["scripts/run_attribution.py", "report", "--out", "results/e19_attribution.jsonl",
              *rp], ["e19_attribution_viwikifc"]),
        # Summaries. They read predictions from the stored runs.jsonl, because two of the methods
        # they cover (PhoBERT, XLM-R) were fine-tuned on a GPU and cannot be re-run here; the
        # predictions of every CPU method are checked against the re-run above.
        Step("E11", "e11_tu_kiem_tra",
             ["scripts/measure_self_check.py", "report", "--path", "results/e11_self_check.jsonl",
              "--json", f"{out}/e11_self_check.json"], output="e11_self_check.json"),
        Step("H2", "kiem_dinh_ghep_cap",
             ["scripts/run_paired_tests.py", "--out", f"{out}/paired_tests.json"],
             output="paired_tests.json"),
        Step("ECE", "hieu_chinh",
             ["scripts/run_calibration.py", "--out", f"{out}/calibration.json"],
             output="calibration.json"),
        Step("E11", "bang_chi_phi", ["scripts/build_tradeoff.py", "--out", f"{out}/tradeoff.csv"],
             output="tradeoff.csv"),
        Step("LOI", "phan_tich_loi",
             ["scripts/error_analysis.py", "--config", cfg("e03_chunk_sentence_vihallu"),
              "--reference-run", "e03_chunk_aware", "--out", f"{out}/error_analysis.csv"],
             output="error_analysis.json"),
        Step("HINH", "so_lieu_hinh",
             ["scripts/build_figure_data.py", "--out-dir", f"{out}/figures"],
             output="figures/reliability.json"),
    ]
    return steps


# -- running ------------------------------------------------------------------------------------


def run_step(step: Step, runs: Path, env: dict[str, str]) -> tuple[int, float]:
    args = [a.replace("{hinh_dang}", str(hinh_dang_config().relative_to(ROOT))) for a in step.args]
    log = OUT / "logs" / f"{step.name}.txt"
    log.parent.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    with log.open("w", encoding="utf-8") as handle:
        handle.write(f"$ python {' '.join(args)}\n\n")
        handle.flush()
        code = subprocess.call([PY, *args], cwd=ROOT, stdout=handle, stderr=subprocess.STDOUT,
                               env=env)
    seconds = time.perf_counter() - started
    return code, seconds


# -- comparing ----------------------------------------------------------------------------------


def last_records(path: Path) -> dict[str, dict]:
    records: dict[str, dict] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                records[record["run_name"]] = record
    return records


def numbers(value, prefix: str = ""):
    """Yield (path, number) for every number nested in a JSON value."""
    if isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        yield prefix, float(value)
    elif isinstance(value, dict):
        for key, inner in value.items():
            yield from numbers(inner, f"{prefix}.{key}" if prefix else str(key))
    elif isinstance(value, list):
        for index, inner in enumerate(value):
            yield from numbers(inner, f"{prefix}[{index}]")


# Keys that measure the machine, not the method. They are expected to differ between a Kaggle
# T4 and a laptop and between two runs on the same machine.
VOLATILE = ("ms_per_sample", "seconds", "elapsed", "peak_vram", "timestamp", "gpu", "wall")


def is_volatile(path: str) -> bool:
    return any(word in path for word in VOLATILE)


def same(a: float, b: float) -> bool:
    if math.isnan(a) and math.isnan(b):
        return True
    return abs(a - b) <= TOLERANCE


def compare_values(stored, rerun) -> tuple[int, int, list[str]]:
    """Return (numbers compared, numbers equal, first differences)."""
    left = dict(numbers(stored))
    right = dict(numbers(rerun))
    keys = [k for k in left if not is_volatile(k)]
    equal, diffs = 0, []
    for key in keys:
        if key in right and same(left[key], right[key]):
            equal += 1
        else:
            diffs.append(f"{key}: {left[key]:.6g} → {right.get(key, float('nan')):.6g}")
    return len(keys), equal, diffs


def fmt(value) -> str:
    return "—" if value is None else f"{value:.4f}".replace(".", ",")


def headline(metrics: dict) -> tuple[str, float | None]:
    for key in ("macro_f1", "hit@1", "ablation_hit@1", "chunk_drift_effect"):
        if key in metrics:
            return key, metrics[key]
    key = next(iter(metrics), "")
    return key, metrics.get(key)


# run_name -> log of the cache-only re-score that stands in for it
JUDGE_LOGS = {
    "e10_gemini_judge": "e10_gemini_v1",
    "e10_gemini_judge_full": "e10_gemini_full",
    "e10_gemini_judge_v1_rerun": "e10_gemini_v1_chay_lai_thang11",
}


def judge_from_log(name: str) -> tuple[float, float] | None:
    """Three-class and binary macro-F1 as printed (four decimals) by a cache-only re-score."""
    log = OUT / "logs" / f"{JUDGE_LOGS[name]}.txt"
    if not log.exists():
        return None
    for line in log.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 4 and parts[0] == "Gemini":
            return float(parts[1]), float(parts[2])
    return None


def flatten(value: dict, prefix: str = "") -> dict:
    flat = {}
    for key, inner in value.items():
        if isinstance(inner, dict):
            flat.update(flatten(inner, f"{prefix}{key}."))
        else:
            flat[f"{prefix}{key}"] = inner
    return flat


def config_note(stored: dict, rerun: dict) -> str:
    """Explain a config-hash difference, or flag it if it is not a later-added default."""
    a, b = flatten(stored), flatten(rerun)
    changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    added_later = [k for k in changed if k not in a and not b[k]]
    if changed and changed == added_later:
        return ("mã cấu hình khác chỉ vì trường thêm vào lược đồ sau lượt gốc, giữ giá trị "
                "mặc định: " + ", ".join(f"`{k}`" for k in added_later))
    return "CẤU HÌNH KHÁC: " + ", ".join(changed)


def compare_runs(runs: Path) -> list[dict]:
    stored = last_records(STORED / "runs.jsonl")
    rerun = last_records(runs)
    rows = []
    for name, record in stored.items():
        row = {"ban_ghi": name}
        key, value = headline(record["metrics"])
        row["chi_so"] = key
        row["luu_san"] = value
        other = rerun.get(name)
        if other is None and name in JUDGE_LOGS:
            printed = judge_from_log(name)
            if printed is None:
                row.update(chay_lai=None, ket_qua="chưa chạy lại", ghi_chu="")
            else:
                expected = (round(record["metrics"]["macro_f1"], 4),
                            round(record["metrics"]["binary_macro_f1"], 4))
                row["chay_lai"] = printed[0]
                row["ket_qua"] = "khớp" if printed == expected else "LỆCH"
                row["ghi_chu"] = (
                    f"chấm lại từ bộ nhớ đệm, không gọi API; macro-F1 ba lớp và nhị phân "
                    f"{fmt(printed[0])}, {fmt(printed[1])} so ở 4 chữ số in trong "
                    f"logs/{JUDGE_LOGS[name]}.txt")
            rows.append(row)
            continue
        if other is None:
            row["chay_lai"] = None
            row["ket_qua"] = "không chạy lại trên CPU"
            row["ghi_chu"] = GPU_ONLY.get(name, "chưa có trong lượt chạy lại")
            rows.append(row)
            continue
        row["chay_lai"] = other["metrics"].get(key)
        n, equal, diffs = compare_values(record["metrics"], other["metrics"])
        n_x, equal_x, diffs_x = compare_values(
            {k: v for k, v in record["extra"].items() if k != "y_pred"},
            {k: v for k, v in other["extra"].items() if k != "y_pred"})
        notes = [f"{equal}/{n} chỉ số và {equal_x}/{n_x} số trong `extra` trùng"]
        diffs += diffs_x
        pred_a = record["extra"].get("y_pred")
        pred_b = other["extra"].get("y_pred")
        if pred_a is not None:
            same_pred = sum(x == y for x, y in zip(pred_a, pred_b or [], strict=False))
            notes.append(f"{same_pred}/{len(pred_a)} dự đoán trùng")
            pred_ok = pred_b is not None and same_pred == len(pred_a) == len(pred_b)
        else:
            pred_ok = True
        config_ok = True
        if record.get("config_hash") != other.get("config_hash"):
            note = config_note(record["config"], other["config"])
            config_ok = not note.startswith("CẤU HÌNH KHÁC")
            notes.append(note)
        ok = equal == n and equal_x == n_x and pred_ok and config_ok
        row["ket_qua"] = "khớp" if ok else "LỆCH"
        row["ghi_chu"] = "; ".join(notes + diffs[:3])
        rows.append(row)
    return rows


E09_NOTE = "tinh chỉnh trên GPU, 3 seed; đầu ra lưu ở notebooks/t18_baseline_bo_ma_hoa_t4.ipynb"
GPU_ONLY = {"e09_phobert": E09_NOTE, "e09_xlmr": E09_NOTE}

SUMMARIES = [
    ("paired_tests.json", "Kiểm định ghép cặp (Bảng ghép cặp, Hình 7.1)"),
    ("calibration.json", "Hiệu chỉnh xác suất, ECE (Bảng 7.2)"),
    ("e11_self_check.json", "Kịch bản tự kiểm tra Qwen2.5-3B (E11)"),
    ("error_analysis.json", "Phân tích sai sót (Hình 6.8)"),
    ("figures/head_hit1.json", "Bản đồ hit@1 theo đầu chú ý (Hình 6.2)"),
    ("figures/e08_changes.json", "Thay đổi khi bỏ bằng chứng (Hình 6.4)"),
    ("figures/reliability.json", "Biểu đồ độ tin cậy (Hình 7.2)"),
]


def compare_summaries() -> list[dict]:
    rows = []
    for name, what in SUMMARIES:
        a, b = STORED / name, OUT / name
        row = {"tep": name, "noi_dung": what}
        if not b.exists():
            row.update(ket_qua="chưa chạy lại", ghi_chu="")
        else:
            n, equal, diffs = compare_values(json.loads(a.read_text(encoding="utf-8")),
                                             json.loads(b.read_text(encoding="utf-8")))
            row.update(ket_qua="khớp" if equal == n else "LỆCH",
                       ghi_chu="; ".join([f"{equal}/{n} số trùng", *diffs[:3]]))
        rows.append(row)
    a, b = STORED / "tradeoff.csv", OUT / "tradeoff.csv"
    row = {"tep": "tradeoff.csv", "noi_dung": "Bảng chi phí và độ chính xác (Bảng 6.9)"}
    if b.exists():
        same_text = a.read_text(encoding="utf-8") == b.read_text(encoding="utf-8")
        row.update(ket_qua="khớp" if same_text else "LỆCH",
                   ghi_chu="trùng từng ký tự" if same_text else "nội dung khác, xem diff")
    else:
        row.update(ket_qua="chưa chạy lại", ghi_chu="")
    rows.append(row)
    return rows


def raw_hashes() -> list[dict]:
    """SHA-256 of the raw files, against the values printed in Phụ lục C."""
    published = {
        "vihallu_train.csv": "52a9d8605688f77d5e2d4504c81765e8183f83e1d0ceab8957aeab67381c9bce",
        "isedsc01_train.json": "76605fc30a4192a1e1d5d961ec32572de727230f3dc5b5d633a499b009b82dd3",
        "viwikifc_train.csv": "477adcca59920d40f5cb6580a7cbdd6828e22839f0bb52abed7212c0edf4af5d",
        "viwikifc_dev.csv": "d0d45cfde4844c6b6f89dc61700416d0f3f1f9b6edba871c23f9f2cb88cf83fc",
        "viwikifc_test.csv": "ff6016f9c04ac6aee6333583876bcf5f88ba455141767f548213f1868726c84c",
        "vifactcheck_train.parquet":
            "ff054bc61afb59e3c9aa1dd402f0eb44700a30866c75ee6c66e117517bd510e8",
        "vifactcheck_dev.parquet":
            "16b6d8b244ec07be1a6d80fcb389486c2f26e5c10cdc66f6cab72bd159920454",
        "vifactcheck_test.parquet":
            "d797eb5a3797f12c052d4c8dbdda0b9cf7174f3dfce91050f95354b044816214",
    }
    rows = []
    for name, expected in published.items():
        path = ROOT / "data" / "raw" / name
        if not path.exists():
            rows.append({"tep": name, "ket_qua": "không có trên máy"})
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append({"tep": name, "ket_qua": "khớp" if digest == expected else "LỆCH"})
    return rows


def write_report(runs: Path, timings: dict[str, tuple[int, float]]) -> int:
    run_rows = compare_runs(runs)
    summary_rows = compare_summaries()
    hash_rows = raw_hashes()

    with (OUT / "doi_chieu.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["ban_ghi", "chi_so", "luu_san", "chay_lai",
                                                    "ket_qua", "ghi_chu"])
        writer.writeheader()
        writer.writerows(run_rows)

    matched = sum(r["ket_qua"] == "khớp" for r in run_rows)
    mismatched = [r for r in run_rows if r["ket_qua"] == "LỆCH"]
    lines = [
        "# Đối chiếu kết quả chạy lại",
        "",
        "Tệp này do `python scripts/reproduce_results.py` sinh ra. Script chạy lại toàn bộ phần "
        "chấm điểm trên CPU từ đặc trưng chú ý đã trích trên Kaggle (`data/processed/`), ghi bản "
        "ghi mới vào `results/tai_lap/runs.jsonl`, rồi so với bản ghi đã lưu trong "
        "`results/runs.jsonl` mà quyển báo cáo trích dẫn. Nhật ký đầy đủ của từng bước ở "
        "`results/tai_lap/logs/`.",
        "",
        "Hai số được coi là trùng khi lệch nhau không quá 10⁻⁹. Các trường đo máy "
        "(thời gian, VRAM) không đem so vì chúng gắn với phần cứng.",
        "",
        f"**Kết quả: {matched}/{len(run_rows)} bản ghi khớp**"
        + (f", {len(mismatched)} bản ghi lệch." if mismatched else ".")
        + f" {sum(r['ket_qua'].startswith('không') for r in run_rows)} bản ghi không chạy lại "
        "được trên CPU, lý do ghi ở cột cuối.",
        "",
        "## Bản ghi trong `results/runs.jsonl`",
        "",
        "| Bản ghi | Chỉ số chính | Lưu sẵn | Chạy lại | Kết quả | Ghi chú |",
        "|---|---|---|---|---|---|",
    ]
    for r in run_rows:
        lines.append(f"| `{r['ban_ghi']}` | `{r['chi_so']}` | {fmt(r['luu_san'])} | "
                     f"{fmt(r['chay_lai'])} | {r['ket_qua']} | {r['ghi_chu']} |")
    lines += ["", "## Các tệp tổng hợp", "", "| Tệp | Nội dung | Kết quả | Ghi chú |",
              "|---|---|---|---|"]
    for r in summary_rows:
        lines.append(f"| `{r['tep']}` | {r['noi_dung']} | {r['ket_qua']} | {r['ghi_chu']} |")
    lines += ["", "## Dữ liệu gốc so với mã băm SHA-256 ở Phụ lục C", "", "| Tệp | Kết quả |",
              "|---|---|"]
    for r in hash_rows:
        lines.append(f"| `{r['tep']}` | {r['ket_qua']} |")
    if timings:
        lines += ["", "## Thời gian chạy lại", "",
                  "Mã thoát 2 của `run_chunk_aware.py` nghĩa là bản ghi đã ghi xong và cấu hình "
                  "đó không vượt mốc lookback gộp: đó là kết luận của thí nghiệm, không phải lỗi.",
                  "", "| Bước | Mã thoát | Giây |", "|---|---|---|"]
        for name, (code, seconds) in timings.items():
            lines.append(f"| `{name}` | {code} | {seconds:,.0f} |".replace(",", "."))
    lines += [
        "",
        "## Phần không chạy lại trên CPU",
        "",
        "- **Trích đặc trưng chú ý** (đọc từng mẫu qua Qwen2.5, Sailor2): cần GPU, đã chạy trên "
        "Kaggle T4. Đầu ra là các tệp `data/processed/*.jsonl` mà script này đọc; notebook Kaggle "
        "lưu nguyên đầu ra trong `notebooks/`.",
        "- **Tinh chỉnh PhoBERT, XLM-R (E09)**: cần GPU; số liệu ba seed ở "
        "`notebooks/t18_baseline_bo_ma_hoa_t4.ipynb`.",
        "- **Gemini giám khảo (E10)**: chấm lại từ bộ nhớ đệm `results/judge_cache*.jsonl`, "
        "không gọi API (cờ `--dry-run`).",
        "- **Thời gian, bộ nhớ GPU**: đo trên T4, lưu ở `results/feasibility.jsonl` và notebook "
        "t08, t31.",
        "",
    ]
    (OUT / "DOI_CHIEU.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:12]))
    return 1 if mismatched else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Chạy lại phần chấm điểm trên CPU và đối chiếu.")
    parser.add_argument("--only", nargs="+", metavar="MÃ",
                        help="chỉ chạy các bước có mã này, ví dụ E03 E07 H2")
    parser.add_argument("--tiep-tuc", action="store_true",
                        help="chạy tiếp lượt bị dừng giữa chừng: bỏ qua các bước đã có kết quả "
                             "trong results/tai_lap/")
    parser.add_argument("--compare-only", action="store_true",
                        help="không chạy gì, chỉ đối chiếu những gì đã có trong results/tai_lap/")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    OUT.mkdir(parents=True, exist_ok=True)
    runs = OUT / "runs.jsonl"
    timings: dict[str, tuple[int, float]] = {}
    if not args.compare_only:
        steps = build_steps(runs)
        if args.only:
            wanted = {code.upper() for code in args.only}
            steps = [s for s in steps if s.code in wanted]
        if args.tiep_tuc:
            records = last_records(runs)
            skipped = [s for s in steps if s.done(records)]
            steps = [s for s in steps if not s.done(records)]
            print(f"Đã có kết quả của {len(skipped)} bước, chạy tiếp {len(steps)} bước.")
        elif not args.only:
            runs.unlink(missing_ok=True)
            TIMES.unlink(missing_ok=True)
        env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
        for index, step in enumerate(steps, start=1):
            print(f"[{index:>2}/{len(steps)}] {step.name} ...", end=" ", flush=True)
            before = len(runs.read_text(encoding="utf-8").splitlines()) if runs.exists() else 0
            code, seconds = run_step(step, runs, env)
            after = len(runs.read_text(encoding="utf-8").splitlines()) if runs.exists() else 0
            timings[step.name] = (code, seconds)
            saved = json.loads(TIMES.read_text(encoding="utf-8")) if TIMES.exists() else {}
            saved[step.name] = [code, round(seconds, 1)]
            TIMES.write_text(json.dumps(saved, indent=1) + "\n", encoding="utf-8")
            wrote = after - before >= len(step.produces)
            if code == 0 and wrote:
                verdict = "xong"
            elif code == 2 and step.produces and wrote:
                verdict = "xong, kết luận: chưa vượt mốc"
            else:
                verdict = f"LỖI {code}, xem results/tai_lap/logs/{step.name}.txt"
            print(f"{verdict} ({seconds:.0f} s)", flush=True)
    if TIMES.exists():
        timings = {k: tuple(v) for k, v in json.loads(TIMES.read_text(encoding="utf-8")).items()}
    return write_report(runs, timings)


if __name__ == "__main__":
    raise SystemExit(main())
