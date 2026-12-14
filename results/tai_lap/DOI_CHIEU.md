# Đối chiếu kết quả chạy lại

Tệp này do `python scripts/reproduce_results.py` sinh ra. Script chạy lại toàn bộ phần chấm điểm trên CPU từ đặc trưng chú ý đã trích trên Kaggle (`data/processed/`), ghi bản ghi mới vào `results/tai_lap/runs.jsonl`, rồi so với bản ghi đã lưu trong `results/runs.jsonl` mà quyển báo cáo trích dẫn. Nhật ký đầy đủ của từng bước ở `results/tai_lap/logs/`.

Hai số được coi là trùng khi lệch nhau không quá 10⁻⁹. Các trường đo máy (thời gian, VRAM) không đem so vì chúng gắn với phần cứng.

**Kết quả: 41/43 bản ghi khớp**. 2 bản ghi không chạy lại được trên CPU, lý do ghi ở cột cuối.

## Bản ghi trong `results/runs.jsonl`

| Bản ghi | Chỉ số chính | Lưu sẵn | Chạy lại | Kết quả | Ghi chú |
|---|---|---|---|---|---|
| `e01_surface_baseline` | `macro_f1` | 0,6562 | 0,6562 | khớp | 37/37 chỉ số và 4/4 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e10_gemini_judge` | `macro_f1` | 0,6637 | 0,6637 | khớp | chấm lại từ bộ nhớ đệm, không gọi API; macro-F1 ba lớp và nhị phân 0,6637, 0,8208 so ở 4 chữ số in trong logs/e10_gemini_v1.txt |
| `e09_phobert` | `macro_f1` | 0,7487 | — | không chạy lại trên CPU | tinh chỉnh trên GPU, 3 seed; đầu ra lưu ở notebooks/t18_baseline_bo_ma_hoa_t4.ipynb |
| `e09_xlmr` | `macro_f1` | 0,7762 | — | không chạy lại trên CPU | tinh chỉnh trên GPU, 3 seed; đầu ra lưu ở notebooks/t18_baseline_bo_ma_hoa_t4.ipynb |
| `e02_lookback_lens` | `macro_f1` | 0,7451 | 0,7451 | khớp | 37/37 chỉ số và 55/55 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e02_lookback_topk` | `macro_f1` | 0,7451 | 0,7451 | khớp | 37/37 chỉ số và 68/68 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e03_hinh_dang_khong_luong` | `macro_f1` | 0,6054 | 0,6054 | khớp | 37/37 chỉ số và 72/72 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e03_chunk_aware` | `macro_f1` | 0,7567 | 0,7567 | khớp | 37/37 chỉ số và 81/81 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e04_chunk_aware_window64_vihallu` | `dev_binary_macro_f1` | 0,8902 | 0,8902 | khớp | 5/5 chỉ số và 25/25 số trong `extra` trùng |
| `e04_chunk_aware_window128_vihallu` | `dev_binary_macro_f1` | 0,8864 | 0,8864 | khớp | 5/5 chỉ số và 25/25 số trong `extra` trùng |
| `e04_chunk_aware_window256_vihallu` | `dev_binary_macro_f1` | 0,8670 | 0,8670 | khớp | 5/5 chỉ số và 25/25 số trong `extra` trùng |
| `e03_chunk_aware_sentence_vihallu` | `dev_binary_macro_f1` | 0,8943 | 0,8943 | khớp | 5/5 chỉ số và 25/25 số trong `extra` trùng |
| `e05_control_window48_tiling_vihallu` | `dev_binary_macro_f1` | 0,8930 | 0,8930 | khớp | 5/5 chỉ số và 25/25 số trong `extra` trùng |
| `e06_localization_isedsc01` | `hit@1` | 0,8779 | 0,8779 | khớp | 14/14 chỉ số và 47/47 số trong `extra` trùng |
| `e07_chunk_aware_isedsc01` | `macro_f1` | 0,7919 | 0,7919 | khớp | 37/37 chỉ số và 81/81 số trong `extra` trùng; 3646/3646 dự đoán trùng |
| `e07_chunk_aware_isedsc01_train5600` | `macro_f1` | 0,7388 | 0,7388 | khớp | 37/37 chỉ số và 81/81 số trong `extra` trùng; 3646/3646 dự đoán trùng |
| `e07_baseline_lookback_isedsc01` | `macro_f1` | 0,7851 | 0,7851 | khớp | 37/37 chỉ số và 68/68 số trong `extra` trùng; 3646/3646 dự đoán trùng |
| `e07_baseline_lookback_isedsc01_train5600` | `macro_f1` | 0,7337 | 0,7337 | khớp | 37/37 chỉ số và 68/68 số trong `extra` trùng; 3646/3646 dự đoán trùng |
| `e08_extrinsic_viwikifc` | `chunk_drift_effect` | 0,4009 | 0,4009 | khớp | 55/55 chỉ số và 49/49 số trong `extra` trùng |
| `e13_sailor2_vihallu` | `macro_f1` | 0,7120 | 0,7120 | khớp | 37/37 chỉ số và 84/84 số trong `extra` trùng; 697/697 dự đoán trùng |
| `e13_baseline_lookback_sailor2` | `macro_f1` | 0,7377 | 0,7377 | khớp | 37/37 chỉ số và 71/71 số trong `extra` trùng; 697/697 dự đoán trùng |
| `e14_baseline_lookback_qwen3b` | `macro_f1` | 0,7345 | 0,7345 | khớp | 37/37 chỉ số và 77/77 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e14_qwen3b_vihallu` | `macro_f1` | 0,7217 | 0,7217 | khớp | 37/37 chỉ số và 90/90 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e14_baseline_lookback_qwen15b` | `macro_f1` | 0,7232 | 0,7232 | khớp | 37/37 chỉ số và 69/69 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e14_qwen15b_vihallu` | `macro_f1` | 0,7345 | 0,7345 | khớp | 37/37 chỉ số và 82/82 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e15_baseline_lookback_viwikifc` | `macro_f1` | 0,7066 | 0,7066 | khớp | 37/37 chỉ số và 68/68 số trong `extra` trùng; 2091/2091 dự đoán trùng |
| `e15_chunk_viwikifc` | `macro_f1` | 0,7054 | 0,7054 | khớp | 37/37 chỉ số và 81/81 số trong `extra` trùng; 2091/2091 dự đoán trùng |
| `e16_vihallu_to_isedsc01_chunk` | `macro_f1` | 0,3584 | 0,3584 | khớp | 37/37 chỉ số và 45/45 số trong `extra` trùng; 3646/3646 dự đoán trùng |
| `e16_vihallu_to_isedsc01_lookback` | `macro_f1` | 0,4301 | 0,4301 | khớp | 37/37 chỉ số và 45/45 số trong `extra` trùng; 3646/3646 dự đoán trùng |
| `e16_isedsc01_to_vihallu_chunk` | `macro_f1` | 0,5521 | 0,5521 | khớp | 37/37 chỉ số và 45/45 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e16_isedsc01_to_vihallu_lookback` | `macro_f1` | 0,5540 | 0,5540 | khớp | 37/37 chỉ số và 45/45 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e12_ablation_vihallu_gopchung` | `macro_f1` | 0,7746 | 0,7746 | khớp | 3/3 chỉ số và 52/52 số trong `extra` trùng; mã cấu hình khác chỉ vì trường thêm vào lược đồ sau lượt gốc, giữ giá trị mặc định: `extractor.response_sentences` |
| `e12_ablation_isedsc01_gopchung` | `macro_f1` | 0,7024 | 0,7024 | khớp | 3/3 chỉ số và 52/52 số trong `extra` trùng; mã cấu hình khác chỉ vì trường thêm vào lược đồ sau lượt gốc, giữ giá trị mặc định: `extractor.response_sentences` |
| `e12_ablation_isedsc01` | `macro_f1` | 0,7918 | 0,7918 | khớp | 3/3 chỉ số và 52/52 số trong `extra` trùng; mã cấu hình khác chỉ vì trường thêm vào lược đồ sau lượt gốc, giữ giá trị mặc định: `extractor.response_sentences` |
| `e12_ablation_vihallu` | `macro_f1` | 0,7746 | 0,7746 | khớp | 3/3 chỉ số và 52/52 số trong `extra` trùng; mã cấu hình khác chỉ vì trường thêm vào lược đồ sau lượt gốc, giữ giá trị mặc định: `extractor.response_sentences` |
| `e19_attribution_viwikifc` | `ablation_hit@1` | 0,7333 | 0,7333 | khớp | 13/13 chỉ số và 43/43 số trong `extra` trùng |
| `e17_baseline_lookback_vifactcheck` | `macro_f1` | 0,7032 | 0,7032 | khớp | 37/37 chỉ số và 68/68 số trong `extra` trùng; 1447/1447 dự đoán trùng |
| `e18_sentence_mean_vihallu` | `macro_f1` | 0,7490 | 0,7490 | khớp | 37/37 chỉ số và 73/73 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e18_sentence_max_vihallu` | `macro_f1` | 0,7337 | 0,7337 | khớp | 37/37 chỉ số và 73/73 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e18_sentence_min_vihallu` | `macro_f1` | 0,7199 | 0,7199 | khớp | 37/37 chỉ số và 73/73 số trong `extra` trùng; 700/700 dự đoán trùng |
| `e17_chunk_vifactcheck` | `macro_f1` | 0,7258 | 0,7258 | khớp | 37/37 chỉ số và 81/81 số trong `extra` trùng; 1447/1447 dự đoán trùng |
| `e10_gemini_judge_full` | `macro_f1` | 0,7525 | 0,7525 | khớp | chấm lại từ bộ nhớ đệm, không gọi API; macro-F1 ba lớp và nhị phân 0,7525, 0,8560 so ở 4 chữ số in trong logs/e10_gemini_full.txt |
| `e10_gemini_judge_v1_rerun` | `macro_f1` | 0,7084 | 0,7084 | khớp | chấm lại từ bộ nhớ đệm, không gọi API; macro-F1 ba lớp và nhị phân 0,7084, 0,8442 so ở 4 chữ số in trong logs/e10_gemini_v1_chay_lai_thang11.txt |

## Các tệp tổng hợp

| Tệp | Nội dung | Kết quả | Ghi chú |
|---|---|---|---|
| `paired_tests.json` | Kiểm định ghép cặp (Bảng ghép cặp, Hình 7.1) | khớp | 232/232 số trùng |
| `calibration.json` | Hiệu chỉnh xác suất, ECE (Bảng 7.2) | khớp | 706/706 số trùng |
| `e11_self_check.json` | Kịch bản tự kiểm tra Qwen2.5-3B (E11) | khớp | 37/37 số trùng |
| `error_analysis.json` | Phân tích sai sót (Hình 6.8) | khớp | 97/97 số trùng |
| `figures/head_hit1.json` | Bản đồ hit@1 theo đầu chú ý (Hình 6.2) | khớp | 1515/1515 số trùng |
| `figures/e08_changes.json` | Thay đổi khi bỏ bằng chứng (Hình 6.4) | khớp | 382/382 số trùng |
| `figures/reliability.json` | Biểu đồ độ tin cậy (Hình 7.2) | khớp | 146/146 số trùng |
| `tradeoff.csv` | Bảng chi phí và độ chính xác (Bảng 6.9) | khớp | trùng từng ký tự |

## Dữ liệu gốc so với mã băm SHA-256 ở Phụ lục C

| Tệp | Kết quả |
|---|---|
| `vihallu_train.csv` | khớp |
| `isedsc01_train.json` | khớp |
| `viwikifc_train.csv` | khớp |
| `viwikifc_dev.csv` | khớp |
| `viwikifc_test.csv` | khớp |
| `vifactcheck_train.parquet` | khớp |
| `vifactcheck_dev.parquet` | khớp |
| `vifactcheck_test.parquet` | khớp |

## Thời gian chạy lại

Mã thoát 2 của `run_chunk_aware.py` nghĩa là bản ghi đã ghi xong và cấu hình đó không vượt mốc lookback gộp: đó là kết luận của thí nghiệm, không phải lỗi.

| Bước | Mã thoát | Giây |
|---|---|---|
| `e01_be_mat` | 0 | 24 |
| `e02_lookback_lens` | 0 | 61 |
| `e02_lookback_topk` | 2 | 26 |
| `e03_chunk_aware` | 0 | 111 |
| `e03_hinh_dang_khong_luong` | 2 | 331 |
| `e03_chunk_aware_sentence_vihallu_dev` | 0 | 66 |
| `e04_chunk_aware_window64_vihallu_dev` | 0 | 45 |
| `e04_chunk_aware_window128_vihallu_dev` | 0 | 55 |
| `e04_chunk_aware_window256_vihallu_dev` | 0 | 88 |
| `e05_control_window48_tiling_vihallu_dev` | 0 | 42 |
| `e06_dinh_vi` | 0 | 4 |
| `e07_lookback` | 2 | 83 |
| `e07_chunk` | 0 | 7.450 |
| `e07_lookback_5600` | 2 | 62 |
| `e07_chunk_5600` | 2 | 95 |
| `e08_can_thiep` | 0 | 5 |
| `e10_gemini_v1` | 0 | 12 |
| `e10_gemini_full` | 0 | 12 |
| `e10_gemini_v1_chay_lai_thang11` | 0 | 12 |
| `e12_vihallu` | 0 | 244 |
| `e12_vihallu_gopchung` | 0 | 78 |
| `e12_isedsc01` | 0 | 2.419 |
| `e12_isedsc01_gopchung` | 0 | 523 |
| `e13_baseline_lookback_sailor2` | 2 | 24 |
| `e13_sailor2_vihallu` | 2 | 79 |
| `e14_baseline_lookback_qwen3b` | 2 | 19 |
| `e14_qwen3b_vihallu` | 2 | 70 |
| `e14_baseline_lookback_qwen15b` | 2 | 17 |
| `e14_qwen15b_vihallu` | 0 | 61 |
| `e15_baseline_lookback_viwikifc` | 2 | 52 |
| `e15_chunk_viwikifc` | 2 | 492 |
| `e17_baseline_lookback_vifactcheck` | 2 | 26 |
| `e17_chunk_vifactcheck` | 0 | 60 |
| `e16_vihallu_to_isedsc01_chunk` | 0 | 100 |
| `e16_vihallu_to_isedsc01_lookback` | 0 | 48 |
| `e16_isedsc01_to_vihallu_chunk` | 0 | 906 |
| `e16_isedsc01_to_vihallu_lookback` | 0 | 95 |
| `e18_gop_theo_cau` | 0 | 284 |
| `e19_cat_bo` | 0 | 6 |
| `e11_tu_kiem_tra` | 0 | 1 |
| `kiem_dinh_ghep_cap` | 0 | 13 |
| `hieu_chinh` | 0 | 1.180 |
| `bang_chi_phi` | 0 | 0 |
| `phan_tich_loi` | 0 | 76 |
| `so_lieu_hinh` | 0 | 25 |

## Phần không chạy lại trên CPU

- **Trích đặc trưng chú ý** (đọc từng mẫu qua Qwen2.5, Sailor2): cần GPU, đã chạy trên Kaggle T4. Đầu ra là các tệp `data/processed/*.jsonl` mà script này đọc; notebook Kaggle lưu nguyên đầu ra trong `notebooks/`.
- **Tinh chỉnh PhoBERT, XLM-R (E09)**: cần GPU; số liệu ba seed ở `notebooks/t18_baseline_bo_ma_hoa_t4.ipynb`.
- **Gemini giám khảo (E10)**: chấm lại từ bộ nhớ đệm `results/judge_cache*.jsonl`, không gọi API (cờ `--dry-run`).
- **Thời gian, bộ nhớ GPU**: đo trên T4, lưu ở `results/feasibility.jsonl` và notebook t08, t31.
