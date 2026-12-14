"""The comparison in scripts/reproduce_results.py: what counts as the same number."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import reproduce_results as rr  # noqa: E402


def test_numbers_walks_nested_values_and_skips_booleans():
    value = {"a": 1, "b": [0.5, {"c": 2}], "flag": True, "name": "x"}
    assert dict(rr.numbers(value)) == {"a": 1.0, "b[0]": 0.5, "b[1].c": 2.0}


def test_identical_metrics_match():
    stored = {"macro_f1": 0.7567130878616751, "per_class": {"no": 0.8}}
    assert rr.compare_values(stored, dict(stored)) == (2, 2, [])


def test_a_difference_above_tolerance_is_reported():
    n, equal, diffs = rr.compare_values({"macro_f1": 0.7567}, {"macro_f1": 0.7568})
    assert (n, equal) == (1, 0)
    assert diffs and diffs[0].startswith("macro_f1")


def test_a_missing_number_is_a_difference():
    n, equal, _ = rr.compare_values({"macro_f1": 0.75, "ece": 0.04}, {"macro_f1": 0.75})
    assert (n, equal) == (2, 1)


def test_machine_measurements_are_not_compared():
    stored = {"macro_f1": 0.75, "ms_per_sample": 271.0, "peak_vram_mb": 8428.0}
    rerun = {"macro_f1": 0.75, "ms_per_sample": 3.1, "peak_vram_mb": 0.0}
    assert rr.compare_values(stored, rerun) == (1, 1, [])


def test_nan_equals_nan():
    assert rr.same(float("nan"), float("nan"))
    assert not rr.same(float("nan"), 0.0)


def test_hinh_dang_config_only_drops_the_lookback_group(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "OUT", tmp_path)
    text = rr.hinh_dang_config().read_text(encoding="utf-8")
    assert "groups: [chunk_aware, stability]" in text
    assert "run_name: e03_ablation_hinh_dang_khong_luong" in text
    assert "basic, chunk_aware" not in text


def test_a_field_added_later_with_its_default_is_explained_not_flagged():
    stored = {"extractor": {"model_name": "Qwen"}}
    rerun = {"extractor": {"model_name": "Qwen", "response_sentences": False}}
    assert rr.config_note(stored, rerun).startswith("mã cấu hình khác chỉ vì")


def test_a_changed_setting_is_flagged():
    stored = {"extractor": {"model_name": "Qwen", "max_context_tokens": 4096}}
    rerun = {"extractor": {"model_name": "Qwen", "max_context_tokens": 2048}}
    assert rr.config_note(stored, rerun).startswith("CẤU HÌNH KHÁC")


def test_judge_scores_are_read_from_the_printed_table(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "OUT", tmp_path)
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "e10_gemini_v1.txt").write_text(
        "  E01 bề mặt       0.6860     0.8144     0.8889\n"
        "  Gemini           0.6637     0.8208     0.9735\n", encoding="utf-8")
    assert rr.judge_from_log("e10_gemini_judge") == (0.6637, 0.8208)
