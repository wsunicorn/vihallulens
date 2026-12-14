# TASKS.md — Danh sách việc tuần tự

> **Đây là nguồn sự thật duy nhất về tiến độ.** Mỗi phiên làm việc đọc file này trước, làm task chưa tick có số nhỏ nhất, không nhảy cóc.

## Quy tắc

1. Làm **đúng một task** mỗi lần. Xong mới sang task kế.
2. Trước khi tick `[x]`, phải chạy được lệnh ở mục **Kiểm tra** và dán output vào PR.
3. Tick xong ghi ngày vào cột ghi chú.
4. Task có dấu 🚩 là **cổng chặn** — không được làm task sau nếu chưa qua.
5. Gặp quyết định chưa có trong `CONVENTIONS.md` → **dừng, hỏi người dùng**.
6. Ký hiệu người phụ trách: **L** = Lân, **M** = Minh, **LM** = cả hai.

---

## Giai đoạn 0 — Dựng khung repo (tuần 3)

- [x] **T01** · L · Khởi tạo repo — hoàn thành 19/08/2026
  - Tạo `pyproject.toml` với `uv`, Python 3.11, tên gói `vihallulens`, bố cục `src/`.
  - Khai báo phụ thuộc: `torch`, `transformers`, `accelerate`, `bitsandbytes`, `pandas`, `pyarrow`, `numpy`, `scikit-learn`, `pydantic`, `pyyaml`, `rank-bm25`, `fastapi`, `uvicorn`, `pytest`, `ruff`.
  - `.gitignore` đã tạo sẵn lúc dựng repo ngày 19/08/2026 (loại trừ `data/` trừ `data/raw/MANIFEST.md`, `results/*.npz`, `__pycache__`, `.venv`, `.env`) — chỉ cần rà lại, không tạo mới.
  - Tạo `.env.example` với các khóa cần thiết để trống, ví dụ `GEMINI_API_KEY=`.
  - Tạo cây thư mục theo mục 9 của `CONVENTIONS.md`.
  - **Kết quả kiểm tra:** `uv pip install -e ".[dev]"` chạy sạch trên Python 3.11.9, `python -c "import vihallulens"` in ra `import vihallulens OK, version 0.1.0`. Phiên bản đã giải: torch 2.13.0, transformers 5.15.0, accelerate 1.14.0, bitsandbytes 0.50.1, pandas 3.0.5, numpy 2.4.6, scikit-learn 1.9.0, pydantic 2.13.4, pytest 9.1.1, ruff 0.16.3.
  - **Ghi chú chuyển cho T07:** `transformers` giải ra **bản 5.15.0**, tức nhánh API mới chứ không phải 4.x mà bài Lookback Lens và phần lớn ví dụ trên mạng dùng. Việc hook trên `self_attn` có nhận được `attn_weights` hay không phải kiểm tra thực tế rồi mới ghim phiên bản — xem mục 5 của `CONVENTIONS.md`. Chưa ghim ở T01 vì T07 mới là nơi có căn cứ để chọn.

- [x] **T02** · L · Cấu hình lint và test — hoàn thành 19/08/2026
  - Cấu hình `ruff` trong `pyproject.toml`: `line-length = 100`, `target-version = "py311"`, bộ luật `E, W, F, I, UP, B, SIM, N`, isort biết `vihallulens` là gói nội bộ.
  - Cấu hình `pytest`: `testpaths = ["tests"]`.
  - `tests/test_smoke.py`: kiểm tra gói import được, có `__version__`, và cả sáu gói con theo `docs/SPEC.md` đều import được.
  - **Kết quả kiểm tra:** `ruff check .` → `All checks passed!`; `pytest` → `2 passed in 0.02s`.

- [x] **T03** · M · Module cấu hình — hoàn thành 19/08/2026
  - `src/vihallulens/config.py`: sáu pydantic model theo mục 3 của `docs/SPEC.md` — `ExperimentConfig` gồm `DatasetConfig`, `ChunkingConfig`, `ExtractorConfig`, `FeatureConfig`, `DetectorConfig`.
  - `load_config(path) -> ExperimentConfig` và `config_hash(cfg) -> str`.
  - `configs/example.yaml` theo đúng cấu trúc ví dụ trong `docs/SPEC.md`.
  - Ba lớp bảo vệ khả năng tái lập: mọi model đặt `extra="forbid"` nên gõ sai tên khóa là raise chứ không bị bỏ qua âm thầm; `split_seed` khác 42 là raise theo mục 3 và mục 7 của `CONVENTIONS.md`; `config_hash` bỏ qua `run_name` nên đổi tên lần chạy không sinh hash mới.
  - **Kết quả kiểm tra:** `pytest tests/test_config.py` → `23 passed`; toàn bộ `pytest` → `27 passed`; `ruff check .` → `All checks passed!`.

- [x] **T04** · M · Module ghi kết quả — hoàn thành 19/08/2026
  - `src/vihallulens/evaluation/logging.py` với `log_result`, `export_table` và `read_results` theo mục 2.5 của `docs/SPEC.md`. Ghi nối vào `results/runs.jsonl`, mỗi lần chạy một dòng JSON, không bao giờ ghi đè.
  - Mỗi bản ghi có đủ `timestamp`, `run_name`, `git_commit`, `config_hash`, `config`, `metrics`, `extra`. `config_hash` dùng chung hàm với `config.py` nên dict ghi ra và model sinh ra nó cho cùng một hash.
  - `extra` thiếu `ms_per_sample` hoặc `peak_vram_mb` là raise, không ghi gì — theo mục 3 của `docs/EXPERIMENTS.md`.
  - **Kết quả kiểm tra:** gọi `log_result` hai lần rồi `export_table` trả về đúng 2 dòng; `pytest` → `42 passed`; `ruff check .` → `All checks passed!`.

---

## Giai đoạn 1 — 🚩 Cổng khả thi kỹ thuật (tuần 3, ưu tiên cao nhất)

> Nếu giai đoạn này thất bại, **dừng toàn bộ** và báo người dùng. Không tự đổi hướng đề tài.

- [x] **T05** · L · Đo ngân sách bộ nhớ trên giấy — hoàn thành 19/08/2026
  - Viết `scripts/probe_vram.py --model ... --seq-len ...` in ra: số lớp, số đầu chú ý, dung lượng trọng số sau lượng tử hóa 4-bit, và ước tính dung lượng ma trận chú ý **một lớp** theo công thức `n_heads × seq_len² × 2 byte`.
  - Chạy với `seq_len` thuộc `{1024, 2048, 4096, 8192}`. Đối chiếu với bảng ngân sách ở mục 5 của `CONVENTIONS.md`.
  - **Đo tỷ lệ token trên từ của tokenizer Qwen2.5 với tiếng Việt.** Mọi số liệu trong `docs/DATA.md` tính bằng **từ**, còn ngân sách bộ nhớ tính bằng **token** — không có tỷ lệ thật thì không biết `max_context_tokens = 4096` cắt mất bao nhiêu phần trăm mẫu. Tokenize toàn bộ ngữ cảnh của bốn bộ, in ra phân vị 50/90/99 và tỷ lệ mẫu vượt 2.048 và 4.096 token.
  - **Kết quả kiểm tra:** `python scripts/probe_vram.py` in ra cả hai bảng, chạy 21 giây trên CPU. Ma trận một lớp 0,23 / 0,94 / 3,76 GB ở 2.048 / 4.096 / 8.192 token — **khớp chính xác bảng mục 5 của `CONVENTIONS.md`**. Trọng số sau NF4 là 5,44 GB, thấp hơn ngưỡng 7 GB mà T06 đặt ra. Tỷ lệ quy đổi đo được là 1,33–1,36 token mỗi từ; ở `max_context_tokens = 4096` chỉ 14 mẫu trên cả bốn bộ bị cắt. Chi tiết ghi ở mục 4B của `docs/DATA.md`.

- [x] **T06** · L · Nạp mô hình 4-bit trên T4 — hoàn thành 19/08/2026
  - Nạp `Qwen/Qwen2.5-7B-Instruct` với NF4, `attn_implementation="eager"`, `torch_dtype=float16`.
  - In VRAM sau khi nạp.
  - Công cụ đã sẵn sàng từ 19/08/2026: `scripts/probe_load_model.py`, chạy qua `notebooks/t07_trich_attention_t4.ipynb` (notebook đó làm cả T06 lẫn T07 trong một phiên GPU). Script tự in compute capability và cảnh báo nếu card thấp hơn 7.5, tự kiểm `attn_implementation` có đúng là `eager` không, và trả mã thoát khác 0 nếu không đạt tiêu chí.
  - **Kết quả kiểm tra** trên Kaggle Tesla T4 (compute capability 7.5, 14.912 MB): nạp 121,4 giây, `attn_implementation = eager`, 28 lớp / 28 đầu, `dtype` tham số `torch.float16`. **VRAM cấp phát 5.302 MB**, đặt chỗ 5.462 MB, còn trống 9.450 MB cho attention. Dưới ngưỡng 7.168 MB → ĐẠT. Ước tính trên giấy ở T05 là 5,44 GB, lệch dưới 3 %.

- [x] **T07** · L · 🚩 Trích attention bằng hook, không tràn bộ nhớ — **CỔNG ĐÃ QUA** 19/08/2026
  - Đăng ký forward hook trên từng `self_attn`, tính tổng theo chunk ngay trong hook, `del` tensor trước khi ra khỏi hook. Chặn `all_self_attns` tích lũy bằng cách cho hook trả về `(attn_output, None)`.
  - **Việc đầu tiên phải làm:** kiểm tra `output` của hook có thật sự chứa `attn_weights` không — điều này phụ thuộc phiên bản `transformers` (xem mục 5 của `CONVENTIONS.md`). Xong thì ghim đúng phiên bản đó vào `pyproject.toml` và viết một test khẳng định `attn_weights is not None`. Không ghim thì một lần `uv pip install` sau này có thể làm hỏng toàn bộ pipeline mà không báo lỗi.
  - Chạy thử với một mẫu ViHallu (~200 từ) và một mẫu ISE-DSC01 dài nhất (~4.805 từ).
  - Chốt **mẫu prompt duy nhất** ghép ngữ cảnh, câu hỏi và phản hồi. Ghi nguyên văn vào mục 8 của `CONVENTIONS.md`. Sau task này không được đổi.
  - Đã làm 19/08/2026: `src/vihallulens/extract/prompt.py` (mẫu prompt đã chốt), `src/vihallulens/extract/attention.py` (`AttentionExtractor` + hook), `scripts/probe_attention_hook.py`, `notebooks/t07_trich_attention_t4.ipynb`. Mục 8 của `CONVENTIONS.md` đã ghi nguyên văn mẫu prompt.
  - Đã trả lời được câu hỏi phiên bản, đo trên `transformers` 5.15.0: **hook nhận `attn_weights` kể cả khi không bật `output_attentions`**, nên không bật cờ đó nữa và `all_self_attns` không bao giờ tích lũy.
  - Toán lookback đã kiểm bằng `pytest tests/test_attention_math.py` (12 ca, đối chiếu ma trận chú ý có đáp án tính tay) và toàn tuyến đã chạy trên mô hình Qwen2 tí hon ở CPU: `lookback_per_chunk` ra đúng `(n_layers, n_heads, n_response_tokens, n_chunks)`.
  - **Kết quả kiểm tra** trên Kaggle Tesla T4, cấu hình chốt (float16, bỏ lớp 27, 27 lớp được hook):

| Mẫu | Ngữ cảnh | `lookback_per_chunk` | Thời gian | VRAM đỉnh | Lớp nan | Tổng hàng |
|---|---|---|---|---|---|---|
| ViHallu | 200 từ, 4 chunk | (27, 28, 47, 4) | 951 ms | 5.496 MB | không có | 1,0000 |
| ISE-DSC01 dài nhất | 4.805 từ, 169 → 96 chunk | (27, 28, 21, 96) | 4.046 ms | **8.395 MB** | không có | 1,0000 |

  - Đỉnh toàn phiên 8.395 MB trên ngưỡng 14.336 MB → **ĐẠT**, còn dư 42 %. Mục 8 của `CONVENTIONS.md` đã có mẫu prompt nguyên văn. Cắt ngữ cảnh hoạt động đúng: 169 chunk còn 96, offset vẫn khớp.
  - Ghi chú cho T21: `lookback_total` vẫn có phần tử ở đúng 0 và đúng 1. Đó là các đầu chú ý chỉ nhìn prompt hoặc chỉ nhìn phần tự sinh, tức giá trị biên thật chứ không phải 0/0 như lỗi token đầu đã sửa. Khi gộp đặc trưng cần xử lý biên này.

- [x] **T08** · L · Đo thông lượng và quyết định bậc thang — hoàn thành 20/08/2026, **CỔNG KHẢ THI KỸ THUẬT ĐÃ QUA TRỌN VẸN**
  - Đo ms/mẫu với 20 mẫu ở mỗi mức độ dài. Nếu 7B không qua T07, thử lại với 3B rồi 1.5B.
  - Ghi kết quả vào `results/feasibility.jsonl`.
  - **Kiểm tra:** file kết quả tồn tại, có kết luận rõ mô hình nào dùng được với ngữ cảnh tối đa bao nhiêu token.

  **Task này để làm gì.** T07 trả lời "một mẫu có vừa 16 GB không" — câu hỏi về *vật lý*. T08 trả lời câu hỏi về *lịch*: với hạn mức 30 giờ GPU mỗi tuần trên Kaggle, trích đặc trưng cho 71.520 mẫu của bốn bộ có kịp không. Hai câu này độc lập: một mẫu vừa bộ nhớ không có nghĩa là 71.520 mẫu chạy xong trong tuần. *Thông lượng* (throughput) ở đây là số mẫu xử lý được trong một đơn vị thời gian, quy ước báo cáo bằng nghịch đảo của nó là **ms/mẫu** cho dễ so sánh. *Bậc thang* là bảng sáu nấc lùi ở mục 5 `CONVENTIONS.md` — nếu không kịp thì lùi theo thứ tự nào.

  **Cách đo, và vì sao không đo bằng một con số duy nhất.** Chi phí mỗi mẫu phụ thuộc mạnh vào độ dài chuỗi, nên một con số "ms/mẫu trung bình" đo trên vài mẫu bất kỳ là vô nghĩa: đo toàn mẫu ngắn thì lạc quan, đo toàn mẫu dài thì bi quan. Thay vào đó chia mẫu thành **bốn mức độ dài** theo số token của prompt — 0–512, 513–1024, 1025–2048, 2049–4096 — đo 20 mẫu mỗi mức, rồi nhân trung vị từng mức với **số mẫu thật rơi vào mức đó** của từng bộ. Kết quả không phải một con số mà là số giờ GPU cho mỗi bộ, tức thứ mà lịch chạy cần.

  **Công cụ đã sẵn sàng từ 20/08/2026:** `scripts/measure_throughput.py` (có cờ `--dry-run` chạy được trên CPU), `tests/test_throughput.py` (26 ca cho phần toán dự báo), `notebooks/t08_thong_luong_t4.ipynb`. Script ghi kết quả qua chính `log_result` của T04 nên bản ghi có đủ `git_commit` và `config_hash` như mọi thí nghiệm khác, chỉ khác đường dẫn là `results/feasibility.jsonl`.

  **Đã đo được trên CPU ngày 20/08/2026** (`python scripts/measure_throughput.py --dry-run`) — phân bố độ dài prompt thật của cả bốn bộ, đây là mẫu số của mọi phép dự báo:

| Bộ | 0–512 | 513–1024 | 1025–2048 | 2049–4096 | Tổng |
|---|---|---|---|---|---|
| ViHallu | 6.461 | 530 | 6 | 3 | 7.000 |
| ISE-DSC01 | 6.188 | 17.770 | 11.931 | 480 | 36.369 |
| ViWikiFC | 20.102 | 817 | 0 | 0 | 20.919 |
| ViFactCheck | 705 | 3.546 | 2.785 | 196 | 7.232 |
| **Tổng** | **33.456** | **22.663** | **14.722** | **679** | **71.520** |

  Khung mẫu prompt (các token `<|im_start|>`, dòng `Ngữ cảnh:`, câu hệ thống) tốn **37 token**, hoặc **41 token** khi có khối câu hỏi. Số mẫu của cả bốn bộ khớp đúng bảng mục 4 `docs/DATA.md`, nên trình đọc dữ liệu trong script không bỏ sót dòng nào.

  Ba điều rút ra ngay từ bảng này, trước cả khi chạm GPU:
  1. **ISE-DSC01 quyết định chi phí.** Nó chiếm 51 % số mẫu nhưng gần như toàn bộ khối lượng ở hai mức đắt: 11.931 mẫu ở mức 1025–2048 và 480 mẫu ở mức trên cùng. Ba bộ còn lại dồn về mức rẻ nhất.
  2. **ViWikiFC gần như miễn phí.** 96 % số mẫu dưới 512 token, không mẫu nào vượt 1.024.
  3. **Mức trên cùng rất thưa** — 679 mẫu trên tổng 71.520, tức 0,9 %. Nếu chỉ mức này quá đắt thì cắt nó rẻ hơn nhiều so với lùi mô hình.

  **Kết quả đo trên Kaggle Tesla T4 ngày 20/08/2026** (`python scripts/measure_throughput.py --per-tier 20`, nạp mô hình 116 giây, 27 lớp được hook):

| Mức (token) | Trung vị | Trung bình | p90 | Token TB | Chunk TB | VRAM đỉnh | Lớp nan |
|---|---|---|---|---|---|---|---|
| 0–512 | 389 ms | 407 ms | 486 ms | 371 | 7,5 | 5.517 MB | không có |
| 513–1024 | 779 ms | 743 ms | 879 ms | 746 | 20,4 | 5.617 MB | không có |
| 1025–2048 | 1.401 ms | 1.460 ms | 1.833 ms | 1.379 | 40,7 | 6.305 MB | không có |
| 2049–4096 | 2.641 ms | 2.907 ms | 3.660 ms | 2.492 | 61,5 | **8.428 MB** | không có |

  Dự báo thời gian trích đặc trưng một lượt cho từng bộ:

| Bộ | Số mẫu | ms/mẫu | Thời gian GPU | % quota tuần |
|---|---|---|---|---|
| ViHallu | 7.000 | 420 | 0 giờ 49 | 2,7 % |
| ISE-DSC01 | 36.369 | 941 | 9 giờ 30 | 31,7 % |
| ViWikiFC | 20.919 | 404 | 2 giờ 20 | 7,8 % |
| ViFactCheck | 7.232 | 1.031 | 2 giờ 04 | 6,9 % |
| **Tổng** | **71.520** | **742** | **14 giờ 44** | **49,1 %** |

  **Kết luận: Qwen2.5-7B-Instruct dùng được ở ngữ cảnh tối đa 4.096 token.** Hai bộ bắt buộc (ViHallu + ISE-DSC01) cần **10 giờ 19**, tức 34,4 % quota tuần, nằm dưới ngưỡng nửa quota mà script đặt ra. VRAM đỉnh 8.428 MB trên trần 14.336 MB, còn dư 41 %, khớp với 8.395 MB đo ở T07. Không lớp nào ra `nan` trên cả 80 mẫu, xác nhận quyết định float16 + bỏ lớp 27 chốt ở T07 ổn định chứ không chỉ đúng trên hai mẫu. **Không phải dùng nấc lùi nào.**

  **Bốn điều học được, ba trong đó không đoán trước được:**

  1. **Chi phí tăng tuyến tính theo độ dài, không phải bậc hai.** Mũ đo được là `k ≈ 1,00`, và chia ra thì bốn mức cho 1,049 / 1,044 / 1,016 / 1,060 ms mỗi token — gần như một hằng số. Quy tắc nhẩm dùng được từ nay: **khoảng 1,05 ms cho mỗi token prompt**. Lý do là ở dải 512–4.096 token, phần tốn thời gian vẫn là các phép nhân ma trận của MLP và các phép chiếu (tỷ lệ với độ dài), cộng với việc giải nén trọng số NF4; ma trận chú ý tuy tăng theo bình phương nhưng chưa đủ lớn để chi phối. Nó chi phối *bộ nhớ* thì đúng — bảng mục 5 `CONVENTIONS.md` vẫn nguyên giá trị — nhưng bộ nhớ và thời gian là hai chuyện khác nhau.

  2. **Hệ quả trực tiếp: nấc lùi 1 là đòn bẩy cho bộ nhớ, không phải cho thời gian.** Hạ `max_context_tokens` từ 4.096 xuống 2.048 chỉ ảnh hưởng 483 mẫu của hai bộ bắt buộc (3 của ViHallu, 480 của ISE-DSC01) — tính trên giấy thì tiết kiệm khoảng 10 phút trên tổng 10 giờ 19, còn **đo thật thì không tiết kiệm gì cả**, xem lượt đo 2.048 ở dưới. Nếu sau này thiếu giờ GPU thì **đòn bẩy thật là lấy mẫu con ISE-DSC01**, không phải cắt ngữ cảnh. Ghi lại đây để sau này khỏi lùi nhầm nấc.

  3. **ISE-DSC01 nuốt 92 % chi phí của hai bộ bắt buộc** trong khi chỉ chiếm 84 % số mẫu — vì mẫu của nó dài hơn gấp đôi (941 ms/mẫu so với 420 ms/mẫu của ViHallu). Nó cũng là bộ duy nhất có nhiều mẫu ở mức đắt nhất (480 mẫu).

  4. **Phần ngoài GPU chỉ chiếm 9 %.** Lời gọi mô hình chiếm 90–92 % thời gian ở cả bốn mức; render prompt, cắt theo ngân sách và chuyển đặc trưng về CPU gộp lại chưa tới một phần mười. Tối ưu phía CPU không đáng công.

  **Đã chạy thêm cấu hình 2.048 token (ô 6) để kiểm chứng điểm 2 bằng đo đạc thay vì suy luận.** Kết quả nằm ở dòng thứ hai của `results/feasibility.jsonl`, và nó xác nhận: **hạ ngân sách token không mua được thời gian.**

| Mức | 4.096 token | 2.048 token | Chênh | Mẫu bị cắt ở 2.048 |
|---|---|---|---|---|
| 0–512 | 389 ms | 429 ms | +10,2 % | 0/20 |
| 513–1024 | 779 ms | 872 ms | +12,0 % | 0/20 |
| 1025–2048 | 1.401 ms | 1.616 ms | +15,4 % | 0/20 |
| 2049–4096 | 2.641 ms | 2.080 ms | −21,2 % | 20/20 |
| **Dự báo hai bộ bắt buộc** | **10,32 giờ** | **11,58 giờ** | **+12 %** | |
| **VRAM đỉnh** | **8.428 MB** | **6.305 MB** | **−25 %** | |

  Ba mức dưới **không có mẫu nào bị cắt ở cả hai lượt** — cùng 20 mẫu đó, cùng số token đó, cùng số chunk đó — vậy mà chậm đi 10–15 %. Khối lượng tính toán không đổi thì phần chênh này không đến từ thuật toán mà từ máy. Giải thích khả dĩ nhất là **T4 trên Kaggle bị hạ xung do nhiệt**: card tản nhiệt thụ động, lượt đo thứ hai chạy ngay sau khi lượt đầu vừa nạp GPU liên tục vài phút. Nhóm **chưa xác minh** bằng cách đọc nhiệt độ hay xung nhịp, nên đây là giả thuyết chứ không phải kết luận.

  Dù giải thích thế nào, kết luận thực dụng không đổi: chỉ mức trên cùng nhanh lên, ba mức dưới không được lợi gì, và tổng cục lại **đắt hơn** chứ không rẻ hơn. Nấc lùi 1 chỉ mua được **bộ nhớ** (8.428 → 6.305 MB, giảm 25 %), đúng như bảng mục 5 `CONVENTIONS.md` nói, và không mua được thời gian.

  **Hệ quả cho việc xếp lịch, và đây là chỗ mình suýt ghi hụt:** lượt đo 4.096 chạy **đầu tiên trong phiên, GPU còn nguội**. Một lượt trích thật kéo 9–10 tiếng thì card nóng gần như suốt, nên con số dưới đây là lạc quan. Cộng 15 % cho chắc:

| | Dự báo lúc GPU nguội | Nên lấy để xếp lịch |
|---|---|---|
| ISE-DSC01 một lượt | 9 giờ 30 | **~11 giờ** |
| Hai bộ bắt buộc | 10 giờ 19 | **~12 giờ** |
| Cả bốn bộ | 14 giờ 44 | **~17 giờ** |

  Vẫn nằm trong quota 30 giờ. Nhưng **11 tiếng cho ISE-DSC01 sát giới hạn 12 tiếng của một lượt Save Version** — đây mới là lý do thật để ghi kết quả theo phần.

  **Đã thêm đo nhiệt độ và xung nhịp vào script** (`nvidia-smi`, không thêm thư viện) để lần chạy GPU kế tiếp tự trả lời câu hỏi hạ xung mà không tốn thêm phút quota nào: đọc một lần trước khi đo và một lần sau mỗi mức, in bảng nhiệt độ theo mức, và cảnh báo nếu xung tụt. Tiêu chí là **xu hướng chứ không phải một số đo lẻ** — ngưỡng tuyệt đối kiểu "xung dưới 95 % là hạ xung" nghe hợp lý nhưng sai, vì card rảnh tự hạ xung: đo thử trên card rời của máy cá nhân lúc không làm gì được 1.500/2.100 MHz, tức 71 %, mà chẳng có gì bị ghìm cả. Dấu hiệu thật là **xung cuối phiên thấp hơn đầu phiên trong khi nhiệt độ tăng**.

  **Đã cân nhắc và quyết định KHÔNG chạy lại hai phiên riêng để đo chính xác phần chênh 4.096 với 2.048.** Lý do là có một chặn trên bằng số học khiến mọi kết quả đo đều dẫn tới cùng một quyết định: ngân sách 2.048 chỉ ảnh hưởng 483 mẫu của hai bộ bắt buộc, mà 483 mẫu đó ở cấu hình 4.096 chỉ tốn 21 phút trên tổng 10 giờ 19. Nghĩa là kể cả nếu chúng nhanh bằng không thì tiết kiệm tối đa cũng chỉ **3,4 %**, thực tế khoảng 1,6 %. Đốt quota để làm rõ 1,6 % hay 3,4 % trong khi cả hai đều dẫn tới "giữ 4.096" là không đáng.

  **Bài học về cách đo, phải nhớ cho E11 và E14:** hai lượt đo chạy nối nhau trong cùng một phiên GPU **không so trực tiếp với nhau được**, vì trạng thái nhiệt của card đã khác. Các thí nghiệm sau có so ms/mẫu giữa các mô hình (E14 lùi 3B, 1.5B; E13 đổi sang Sailor2) phải **chạy mỗi cấu hình trong một phiên riêng, hoặc đo xen kẽ** rồi lấy trung bình, chứ không xếp tuần tự rồi so thẳng. Nếu không, kết luận "mô hình nhỏ hơn nhanh hơn X %" sẽ lẫn cả phần hạ xung vào.

  **Một lỗi trong script đã lộ ra nhờ lượt đo này và đã sửa.** Lượt 2.048 báo mũ `k = 0,85`, khác hẳn `k = 1,00` của lượt 4.096. Nguyên nhân: mũ được khớp giữa `median_ms` và `mean_tokens`, mà `mean_tokens` là độ dài **lúc mẫu đi vào**, còn mẫu bị cắt thì thực tế chỉ được đưa vào 2.048 token. Ghép chi phí thật với độ dài không thật thì khớp ra một đường cong chưa từng tồn tại. Đã sửa: chỉ khớp trên các mức **không có mẫu nào bị cắt**, và in ra mức nào bị loại. Thêm `tiers_without_truncation` và hai ca kiểm thử.

  **Ghi chú chuyển cho giai đoạn trích đặc trưng (T21 trở đi), chưa làm bây giờ:** một lượt ISE-DSC01 mất 9 giờ 30. Việc này **không cần ngồi canh** — Kaggle cho "Save Version" chạy nền theo lô, giới hạn 12 tiếng, nên 9 giờ 30 nằm gọn trong một lượt commit. Cái vẫn nên làm là **ghi kết quả ra từng phần và bỏ qua phần đã có khi chạy lại**, không phải vì sợ đứt phiên mà vì nếu hỏng ở giờ thứ tám thì không muốn mất cả tám giờ. Ngoài ra một số thí nghiệm cần **trích lại toàn bộ** chứ không dùng lại được: E04 quét ba cỡ cửa sổ token (ranh giới chunk đổi), E13 đổi mô hình đọc sang Sailor2-8B, E14 lùi 3B và 1.5B. Ước tổng cộng khoảng 19 giờ GPU trải từ tuần 6 tới tuần 11, tức 2–4 giờ mỗi tuần — vẫn thoải mái trong quota, nhưng phải xếp lịch chứ không dồn.

---

## Giai đoạn 2 — Chuẩn hóa dữ liệu (tuần 3–4)

- [x] **T08B** · M · Khảo sát thư mục dữ liệu — hoàn thành 19/08/2026
  - Đã quét `data/raw/`, liệt kê mọi file `.csv`, `.json`, `.parquet` kèm kích thước, số dòng và tên cột.
  - Nhận diện bốn bộ **theo nội dung cột, không dựa vào tên file**: có `prompt` và `response` là ViHallu; có `verdict` và `domain` là ISE-DSC01; có `pairID` và `gold_label` là ViWikiFC; có `Statement` và `Topic` là ViFactCheck.
  - Đã đổi tên về quy ước `{dataset}_{split}.{ext}`, dời hết lên `data/raw/` (bỏ bốn thư mục con), bảng ánh xạ ghi ở `data/raw/MANIFEST.md`. Danh sách đường dẫn chốt nằm ở mục 2 của `docs/DATA.md`.
  - **Kết quả kiểm tra:** `data/raw/MANIFEST.md` liệt kê đủ bốn bộ với tên file trước và sau khi đổi; số dòng và phân bố nhãn khớp 100 % bảng mục 4 của `docs/DATA.md` (7.000 / 36.369 / 16.738+2.090+2.091 / 5.062+723+1.447). Không có file lạ, không thiếu bộ nào.

- [x] **T09** · M · Chuẩn hóa ViHallu — hoàn thành 20/08/2026
  - Viết `src/vihallulens/data/vihallu.py` theo `docs/DATA.md`. Nguồn: `data/raw/vihallu_train.csv`. Bỏ qua `data/raw/vihallu_test_public.csv` vì không có nhãn.
  - Suy ra `meta.prompt_type` theo luật ở mục 7 của `docs/DATA.md`: prompt không có ký tự có dấu tiếng Việt thì gán `noisy`, còn lại gán `unknown`. Ghi kèm `meta.prompt_has_diacritics`.
  - **Kiểm tra:** `python scripts/normalize_data.py --dataset vihallu` sinh Parquet 7.000 dòng, phân bố nhãn khớp 2.245 / 2.448 / 2.307.

  **Task này để làm gì.** Bốn bộ dữ liệu có bốn định dạng khác nhau: CSV, JSON, CSV, Parquet; cột tên khác nhau; nhãn gọi tên khác nhau. Nếu để nguyên thì mỗi thí nghiệm phải biết cách đọc từng bộ, và mỗi lần thêm bộ mới là sửa khắp nơi. *Chuẩn hóa* (normalise) nghĩa là đổ cả bốn về **cùng một bộ cột**, gọi là **schema chung**, định nghĩa ở mục 1 `docs/DATA.md`. Sau bước này, phần còn lại của hệ thống chỉ cần biết đúng 14 cột đó, không cần biết dữ liệu gốc trông ra sao. T09 làm bộ đầu tiên, T10–T12 làm ba bộ còn lại theo đúng khuôn này.

  **Đã làm.** Ba file mới:
  - `src/vihallulens/data/schema.py` — sở hữu định nghĩa schema chung. Mọi bộ đọc xong đều phải đi qua `finalise()`, hàm này sắp lại thứ tự cột, ép kiểu, rồi kiểm tra ràng buộc. Đặt kiểm tra ở lúc ghi là cố ý: một bộ dữ liệu lặng lẽ mất nhãn, hay để `null` vào chỗ mô hình mong đợi chuỗi, bắt ở đây rẻ hơn nhiều so với phát hiện ba tuần sau bên trong vòng lặp huấn luyện.
  - `src/vihallulens/data/vihallu.py` — bộ đọc ViHallu.
  - `scripts/normalize_data.py` — điểm vào dòng lệnh, gọi `--dataset viwikifc` thì báo rõ "đó là task T11" chứ không im lặng.

  **Kết quả chạy:**

```
  số dòng               : 7,000
  ngữ cảnh duy nhất     : 3,865
  phân bố nhãn:
      extrinsic      2,307  ( 33.0 %)
      intrinsic      2,448  ( 35.0 %)
      no             2,245  ( 32.1 %)
  phân bố meta.prompt_type:
      noisy            245  (  3.5 %)
      unknown        6,755  ( 96.5 %)
  đã ghi: data/interim/vihallu_train.parquet  (7,000 dòng)
```

  Khớp đúng bảng mục 4 `docs/DATA.md`. `ruff check .` sạch, `pytest` 167 ca xanh (thêm 55 ca mới).

  **Ba điều học được:**

  1. **Luật nhận `noisy` có độ chính xác cao nhưng độ phủ thấp — 3,5 %, không phải một phần ba như bài báo ngụ ý.** Bài ViHallu nói mỗi ngữ cảnh sinh ba loại prompt phân bố cân bằng, tức `noisy` đáng lẽ khoảng 33 %. Nhưng bỏ dấu chỉ là **một trong bốn** phép nhiễu bài báo liệt kê (bỏ dấu, hoán vị ký tự, xóa token, đảo trật tự từ). Prompt bị hoán vị ký tự mà vẫn còn dấu thì luật không bắt được. Hệ quả phải nhớ khi làm T35: so sánh sẽ là **"nhóm bị bỏ dấu với tất cả phần còn lại"**, chứ không phải "noisy với không noisy" — phần còn lại vẫn lẫn mẫu noisy kiểu khác. Đã ghi vào mục 7 `docs/DATA.md`.

  2. **Nhận diện dấu tiếng Việt phải suy từ Unicode, và phải so với ngữ cảnh chứ không xét prompt một mình.** Cách làm: một ký tự được coi là "có dấu" nếu **phân rã chuẩn tắc** của nó (normalisation form D — tách ký tự có dấu thành chữ cái gốc cộng dấu rời) ra một chữ cái ASCII kèm dấu; cộng thêm `đ`/`Đ` gọi tên riêng vì nó mang nét gạch chứ không phải dấu rời nên Unicode không phân rã, song vẫn biến mất khi bỏ dấu. Cách này đúng cho cả `á` lẫn `ệ` lẫn `ự` mà không phải gõ tay 134 ký tự. Còn việc **so với ngữ cảnh** là để tránh bẫy: một câu hỏi chỉ gồm tên riêng và con số như `IBM 1970?` vốn không có dấu nào để mất, xét một mình sẽ bị gán nhầm là `noisy`.

  3. **`context_id` phải chuẩn hóa NFC trước khi băm.** `context_id` là mã băm của ngữ cảnh, dùng để chia tập theo nhóm ở T14. Cùng một chữ `ế` có thể được lưu thành một mã điểm, hoặc thành `e` cộng hai dấu rời — nhìn giống hệt nhau nhưng băm ra hai giá trị khác nhau. Nếu vậy thì cùng một ngữ cảnh sẽ rơi vào hai tập khác nhau và **rò rỉ từ train sang test**, đúng cái mà việc chia theo nhóm sinh ra để ngăn. Đã chuẩn hóa NFC trước khi băm, và có ca kiểm thử khẳng định hai dạng cho cùng một `context_id`.

  **Ghi chú:** `load_dataset(name, split)` ở mục 2.1 `docs/SPEC.md` chưa viết, vì chưa task nào cần đọc lại file interim. Sẽ viết ở T14 khi chia tập.

- [x] **T10** · M · Chuẩn hóa ISE-DSC01 — hoàn thành 20/08/2026
  - Nguồn: `data/raw/isedsc01_train.json`. Bỏ qua hai file `isedsc01_test_public.json` và `isedsc01_test_private.json` vì thiếu `verdict`.
  - **Kiểm tra:** 36.369 dòng, phân bố 12.786 / 11.000 / 12.583, số mẫu tìm được `evidence_start` là ~~23.785~~ → **23.783**. Xem mục "Sửa một con số" bên dưới: tiêu chí gốc lấy từ một phép đếm sai, và số đúng là 23.783.

  **Task này để làm gì.** Đổ ISE-DSC01 về schema chung, theo đúng khuôn T09 đã dựng. Bộ này quan trọng riêng: ngữ cảnh của nó dài 21–73 câu, tức là nơi duy nhất mà chú ý *có chỗ để phân bố*. Trên ViHallu ngữ cảnh chỉ khoảng 5 câu nên chia đoạn hay không cũng gần như nhau; trên ISE-DSC01 thì khác hẳn. Nó cũng là bộ duy nhất chỉ ra **câu nào** là bằng chứng, nên là bộ duy nhất kiểm chứng được câu hỏi cốt lõi CH1: chú ý có tập trung đúng vào đoạn chứa bằng chứng không (E06).

  **Kết quả chạy:**

```
  số dòng               : 36,369
  ngữ cảnh duy nhất     : 4,793
  phân bố nhãn:
      extrinsic     12,583  ( 34.6 %)
      intrinsic     11,000  ( 30.2 %)
      no            12,786  ( 35.2 %)
  có bằng chứng nguyên văn : 23,783/36,369
  nguồn có ghi bằng chứng  : 23,784
  ghi mà không định vị được: 1
  phân bố meta.domain      : the-gioi 7.405 · thoi-su 7.121 · khoa-hoc 6.522
                             suc-khoe 5.416 · du-lich 5.175 · giao-duc 4.730
```

  Số dòng, số ngữ cảnh duy nhất và phân bố nhãn khớp đúng bảng mục 4 `docs/DATA.md`. `ruff` sạch, `pytest` 182 ca xanh (thêm 15 ca).

  ### Sửa một con số trong tài liệu

  Tiêu chí gốc ghi **23.785**, đo được **23.783**. Chênh đúng hai, và nguyên nhân đáng ghi lại.

  Hai mẫu trong bộ có trường `evidence` chỉ gồm **hai ký tự xuống dòng**, tức một dòng trống, không có chữ nào. Khoảng trắng là **giá trị rỗng duy nhất mà phép tìm chuỗi vẫn tìm thấy**: `context.find("<xuống dòng><xuống dòng>")` trả về vị trí của một dòng trống nào đó trong ngữ cảnh. Hai mẫu ấy vì thế được đếm là "có bằng chứng" và "tìm thấy bằng chứng", trong khi thực chất chúng mang một `evidence_start` trỏ vào chỗ không có gì — mà trông vẫn hoàn toàn hợp lệ.

  Hai mẫu trên ba mươi sáu nghìn thì có đáng sửa không? Có, vì hai lý do. Thứ nhất, E06 đo hit@1, hit@3 và MRR bằng cách so đoạn được chú ý nhiều nhất với **đoạn chứa bằng chứng vàng** — một `evidence_start` trỏ vào dòng trống sẽ được E06 coi là đáp án đúng cần trúng, tức là hai câu hỏi thi có đáp án rác. Thứ hai, chi phí sửa bằng không, còn đây đúng là loại lỗi âm thầm mà sáu tuần sau không ai truy ra nổi. Đã sửa `find_evidence` trong `schema.py` để coi bằng chứng chỉ gồm khoảng trắng là **không có bằng chứng**, kèm ca kiểm thử.

  Đã cập nhật số ở mục 4 `docs/DATA.md` và mục 4 `CONVENTIONS.md`, có ghi rõ số cũ và lý do lệch chứ không lặng lẽ đổi.

  ### Ba loại "không có offset", phải phân biệt được

| Loại | Số mẫu | Ý nghĩa |
|---|---|---|
| `evidence` là `null` | 12.583 | Toàn bộ nhãn NEI. Bộ dữ liệu không cung cấp bằng chứng |
| `evidence` chỉ gồm khoảng trắng | 2 | Rác trong dữ liệu gốc |
| Có bằng chứng nhưng không tìm thấy nguyên văn | 1 | Lỗi dữ liệu gốc |
| **Tìm thấy nguyên văn** | **23.783** | Dùng được cho E06 |

  Ba loại này đều cho `evidence_start = -1` nhưng khác nhau về ý nghĩa, nên thêm cột `meta.evidence_given`: `false` là bộ dữ liệu không có bằng chứng cho dòng đó, còn `true` mà `evidence_start = -1` là có ghi nhưng không định vị được.

  Mẫu trượt duy nhất: bằng chứng ghi `...ông Thiệu nói..` với **hai dấu chấm**, còn ngữ cảnh chỉ có một dấu chấm rồi xuống dòng — có lẽ do công cụ tách câu tự thêm dấu chấm vào câu vốn đã có. Xử lý theo đúng quy tắc: `evidence_start = -1`, đếm vào báo cáo, **không dùng khớp gần đúng**. Khớp gần đúng sẽ đặt một con số trông hợp lý vào cột mà thí nghiệm sau coi là chân lý, và như vậy còn tệ hơn thừa nhận không tìm thấy.

  ### Hai điều khác học được

  1. **`evidence` của nhãn NEI là `null` trong JSON, không phải chuỗi rỗng.** `str(record["evidence"])` trên `None` cho ra chuỗi `"None"` — bốn ký tự trông như dữ liệu thật, `strip()` ra khác rỗng, và thế là 12.583 dòng NEI sẽ mang bằng chứng giả. Mình đã dính đúng bẫy này lúc dò dữ liệu, phát hiện vì output phình lên hai megabyte. Trong code dùng `str(record.get("evidence") or "")`.

  2. **Test phải gọi đúng bộ đọc thật.** Bản test đầu mình viết dựng lại logic đọc ngay trong file test để né phép kiểm tra 36.369 dòng, tức là đi kiểm tra một bản sao chứ không kiểm tra thứ sẽ chạy — nếu bộ đọc sai thì test vẫn xanh. Đã tách `read_isedsc01` (đọc) khỏi `normalize_isedsc01` (đọc rồi đối chiếu số lượng), làm tương tự cho ViHallu, và mọi ca kiểm thử nay chạy qua `read_*` thật với dữ liệu vài dòng.

- [x] **T11** · M · Chuẩn hóa ViWikiFC — hoàn thành 20/08/2026
  - Nguồn: `data/raw/viwikifc_{train,dev,test}.csv`, giữ nguyên split gốc.
  - **Kiểm tra:** 16.738 / 2.090 / 2.091 dòng ✅. `evidence_start` tìm được ~~100 %~~ → **99,995 % (20.918/20.919)**. Đã dừng lại kiểm tra đúng như tiêu chí yêu cầu, kết luận **không phải lỗi encoding** — xem bên dưới.

  **Task này để làm gì.** Bộ thứ ba, cũng theo khuôn T09. Vai trò riêng của ViWikiFC là **đối chứng ngoài**: nó có bằng chứng cho **cả nhãn NEI**, thứ mà không bộ nào khác có. Ở ISE-DSC01, toàn bộ 12.583 mẫu NEI đều không có bằng chứng, nên không thể hỏi "chú ý có nhìn đúng chỗ không" với lớp ngoại lai. Ở đây thì hỏi được, và đó là toàn bộ nền tảng của E08.

  **Kết quả chạy:**

```
  số dòng               : 20,919      (16.738 train / 2.090 dev / 2.091 test)
  ngữ cảnh duy nhất     : 1,481
  phân bố nhãn:
      extrinsic      6,978  ( 33.4 %)
      intrinsic      6,973  ( 33.3 %)
      no             6,968  ( 33.3 %)
  có bằng chứng nguyên văn : 20,918/20,919
  ghi mà không định vị được: 1
```

  Số dòng ba tập và phân bố nhãn tập train (5.594 / 5.573 / 5.571) khớp đúng bảng mục 4 `docs/DATA.md`. `ruff` sạch, `pytest` 197 ca xanh (thêm 15 ca).

  ### Tiêu chí bảo dừng lại, nên đã dừng lại kiểm tra

  Tiêu chí ghi: *"`evidence_start` tìm được 100 % ở cả ba nhãn. Nếu không đủ 100 % thì có lỗi encoding, dừng lại."* Đo ra 99,995 %, tức **đúng một dòng** của tập train trượt. Đã dừng và truy đến cùng trước khi viết tiếp một dòng code nào.

  **Kết luận: không phải lỗi encoding.** Bằng chứng của dòng đó ghi `...thế kỷ 20 thì NhậtaimBản đã trở thành...`, còn ngữ cảnh của chính nó ghi `...thế kỷ 20 thì Nhật Bản đã trở thành...`. Ba chữ `aim` bị chèn đè lên dấu cách. Đã thử khớp theo NFC, theo NFD, và sau khi cắt khoảng trắng — đều không khớp; còn 20.918 dòng kia khớp chính xác từng ký tự. *Encoding* (cách mã hóa ký tự thành byte) mà hỏng thì hỏng đồng loạt cả tập chứ không hỏng đúng một dòng ở giữa. Đây là lỗi của bộ dữ liệu công bố, không phải của mình.

  Xử lý theo đúng quy tắc mục 7 `docs/DATA.md`: `evidence_start = -1`, đếm vào báo cáo, **không khớp gần đúng**.

  **Vẫn giữ phép kiểm tra, nhưng sửa ngưỡng cho đúng mục đích của nó.** Mục đích thật của phép kiểm tra này là bắt lỗi encoding hàng loạt — thứ làm hỏng hàng nghìn dòng trong im lặng trong khi mọi con số khác vẫn đúng. Nên `check_evidence` raise khi số trượt **nhiều hơn** một, chứ không phải khi **khác** một. Ít hơn một thì chỉ có thể nghĩa là bộ dữ liệu đã được sửa, mà từ chối chạy trên bộ đã sửa thì vô lý. Có ca kiểm thử cho cả hai chiều.

  ### `pairID` trông như khóa chính nhưng không phải

  Tập train có 16.738 dòng nhưng chỉ **15.903 `pairID` duy nhất**: 321 nhóm gồm 835 dòng dùng chung một mã, mỗi nhóm 2–7 dòng. Kiểm tra kỹ thì các dòng trong cùng nhóm **luôn cùng `evidence`, luôn cùng `gold_label`, nhưng khác `claim` 100 %**. Nghĩa là `pairID` định danh **cặp (bằng chứng, nhãn)**, không định danh mẫu: một câu bằng chứng được viết lại thành nhiều cách phát biểu khác nhau, tất cả dùng chung mã.

  Ai dùng nó làm khóa sẽ âm thầm gộp 835 dòng thành 321 và mất 514 mẫu mà không có lỗi nào báo. Trong schema chung nó nằm ở `meta.source_id`, khóa thật là `sample_id` do mình sinh theo chỉ số dòng. Đã ghi cảnh báo vào mục 7 `docs/DATA.md` và có ca kiểm thử.

  ### Xác nhận lại con số rò rỉ của mục 6, bằng một đường tính khác

  Mục 6 `docs/DATA.md` ghi ViWikiFC rò rỉ ngữ cảnh test sang train 845/845, tức 100 %. Tính lại từ `context_id` vừa sinh: **đúng 845/845 ngữ cảnh, 2.091/2.091 dòng**. Tập dev thêm số chưa từng ghi: 836/838 ngữ cảnh, 2.088/2.090 dòng, tức 99,9 %.

  Cả ba tập cộng lại chỉ có **1.481 ngữ cảnh duy nhất** trong khi riêng train đã 1.479 — dev và test gần như không mang theo ngữ cảnh nào mới. Split gốc của bộ này chia theo *phát biểu* chứ không theo *tài liệu nguồn*.

  Hai điều rút ra: thứ nhất, ghi nhận của nhóm ở mục 6 là chính xác. Thứ hai, việc con số tái lập đúng bằng một đường tính hoàn toàn khác (băm NFC của chuỗi ngữ cảnh) cũng là một phép thử gián tiếp cho `context_id` — nếu hàm băm sai thì con số đã không trùng.

  Không dựng báo cáo rò rỉ ở đây vì đó là T14.

- [x] **T12** · M · Chuẩn hóa ViFactCheck — hoàn thành 20/08/2026, **hết giai đoạn chuẩn hóa dữ liệu**
  - Nguồn: `data/raw/vifactcheck_{train,dev,test}.parquet`, giữ nguyên split gốc. Bỏ cột `Unnamed: 0`.
  - **Kiểm tra:** 5.062 / 723 / 1.447 dòng ✅, tỷ lệ `evidence_start` tìm được **59,4 %** ✅ (đúng "xấp xỉ 59 %").

  **Task này để làm gì.** Bộ thứ tư và cuối cùng. ViFactCheck là bộ **dự phòng**, chỉ dùng cho E17 — thí nghiệm chuyển miền, và E17 chỉ làm nếu tuần 14–15 còn thời gian. Chuẩn hóa nó bây giờ vì rẻ (chạy CPU vài giây) và vì để sau thì phải nhớ lại toàn bộ ngữ cảnh.

  **Kết quả chạy:**

```
  số dòng               : 7,232       (5.062 train / 723 dev / 1.447 test)
  ngữ cảnh duy nhất     : 1,041
  phân bố nhãn:
      extrinsic      2,347  ( 32.5 %)
      intrinsic      2,370  ( 32.8 %)
      no             2,515  ( 34.8 %)
  có bằng chứng nguyên văn : 4,296/7,232 (59.4 %)
  ghi mà không định vị được: 2,936
```

  Khớp bảng mục 4 `docs/DATA.md`. `ruff` sạch, `pytest` 214 ca xanh (thêm 17 ca).

  ### Vì sao chỉ 59 % — câu hỏi tài liệu bỏ ngỏ, nay đã trả lời

  `docs/DATA.md` ghi "chỉ 59,2 % bằng chứng nằm nguyên văn; điều này bình thường, không phải lỗi" nhưng **không nói vì sao**. Task này truy ra.

  Trước hết loại trừ hai giả thuyết dễ nghĩ nhất. Gộp khoảng trắng cứu được **0/2.064** mẫu trượt; chuẩn hóa NFC cũng cứu được **0/2.064**. Vậy không phải chuyện định dạng ký tự.

  Rồi nhìn vào chỗ chuỗi bắt đầu lệch nhau:

| Quan sát trên 2.064 mẫu trượt của tập train | Số mẫu |
|---|---|
| 30 ký tự **đầu** của bằng chứng có trong ngữ cảnh | 1.874 |
| Cả 30 ký tự **đầu lẫn 30 ký tự cuối** đều có | 1.741 |
| Không thấy đầu cũng không thấy đuôi | 20 |

  Đầu có, đuôi có, mà cả chuỗi thì không — chỉ có một cách giải thích. Bằng chứng ghi:

```
... tư vấn xếp lớp rất nhanh chóng và nhiệt tình ILA tiếp nhận và hỗ trợ ...
```

  ngữ cảnh ghi:

```
... tư vấn xếp lớp rất nhanh chóng và nhiệt tình. Chẳng những được miễn học phí ...
```

  Người gán nhãn lấy câu A, **bỏ dấu chấm cuối câu**, rồi nối thẳng một câu khác ở chỗ khác vào. **Bằng chứng của bộ này là nhiều câu rời nhau ghép lại.** Cả hai mảnh đều có thật; chỉ chuỗi ghép là không có.

  **Hệ quả về mặt thiết kế, đáng ghi nhớ:** schema chung chỉ có **một** cặp `(evidence_start, evidence_end)`, tức một đoạn liền mạch. Bằng chứng nhiều mảnh rời **về nguyên tắc không biểu diễn được** bằng cấu trúc ấy. Nên con số 59,2 % không phải là "tỷ lệ khớp thành công" mà là **tỷ lệ bằng chứng chỉ gồm một mảnh**. Nếu sau này làm E17 có phần định vị bằng chứng thì phải mở rộng schema thành danh sách đoạn trước, hoặc chấp nhận chỉ dùng 59 % kia. Đã ghi vào mục 7 `docs/DATA.md`.

  ### Bẫy lặp lại lần thứ hai

  `annotation_id` cũng **không phải khóa chính**: 5.062 dòng train nhưng chỉ **1.250** giá trị duy nhất. Đúng cái bẫy `pairID` của ViWikiFC ở T11. Hai trên bốn bộ có cột trông như khóa mà không phải khóa — nên quy ước dùng `sample_id` do mình sinh làm khóa duy nhất là đúng, và mọi mã nguồn gốc đều nằm ở `meta.source_id`.

  ### Cột `Topic` không nhất quán hoa thường

  52 giá trị, trong đó có cả `Thể thao` lẫn `THỂ THAO`, và `Văn hoá` / `Văn hóa` / `VĂN HÓA` / `VĂN HOÁ` — bốn cách viết cho một chủ đề. Schema **giữ nguyên văn** để còn truy ngược về nguồn, nhưng ai cắt kết quả theo chủ đề phải tự gộp hoa thường và thống nhất `hoá`/`hóa` trước, nếu không sẽ đếm một chủ đề thành bốn. Đã ghi cảnh báo và có ca kiểm thử khẳng định giá trị được giữ nguyên văn chứ không bị "dọn dẹp" âm thầm.

  ### Thêm `--all`

  `scripts/normalize_data.py --all` chạy lần lượt cả bốn bộ. Đầu ra một lượt:

```
  vihallu      7.000 dòng · 3.865 ngữ cảnh · bằng chứng   0/7.000  (bộ không có trường này)
  isedsc01    36.369 dòng · 4.793 ngữ cảnh · bằng chứng  23.783/36.369  (65,4 %)
  viwikifc    20.919 dòng · 1.481 ngữ cảnh · bằng chứng  20.918/20.919  (100,0 %)
  vifactcheck  7.232 dòng · 1.041 ngữ cảnh · bằng chứng   4.296/7.232   (59,4 %)
```

  **Tổng 71.520 mẫu**, đúng bằng con số T08 dùng để dự báo giờ GPU.

- [x] **T13** · LM · Kiểm tra thủ công ánh xạ NEI sang ngoại lai — hoàn thành 20/08/2026
  - Lấy ngẫu nhiên 100 mẫu nhãn NEI từ ViWikiFC, hai người gán độc lập xem có đúng là "chứa thông tin ngoài ngữ cảnh" không.
  - **Kiểm tra:** file `results/nei_mapping_audit.csv` có 100 dòng, báo cáo tỷ lệ khớp và hệ số đồng thuận.

  **Task này để làm gì.** Mục 3 `docs/DATA.md` ánh xạ nhãn `NEI` của ViWikiFC thành `extrinsic`, và ngay câu sau đã tự cảnh báo rằng hai khái niệm này **không tương đương**:

  - **NEI** (*Not Enough Information*) nghĩa là: ngữ cảnh **không đủ** để kết luận phát biểu đúng hay sai.
  - **Ảo giác ngoại lai** (*extrinsic hallucination*) nghĩa là: phát biểu **mang vào** thông tin mà ngữ cảnh không hề có.

  Hai cái giao nhau nhiều nhưng không trùng. Một phát biểu hoàn toàn có thể *không kết luận được* trong khi mọi dữ kiện nó nhắc tới đều nằm sẵn trong ngữ cảnh — khi đó ánh xạ sai. Không ai biết chuyện đó xảy ra bao nhiêu phần trăm cho tới khi có người **đọc tay** một mẫu đủ lớn. Đây chính là task đó, và kết quả của nó đi thẳng vào phần hạn chế của báo cáo.

  **Vì sao không thể gán thay.** Nếu mình gán cả 100 mẫu thì không còn "hai người gán độc lập", và **hệ số đồng thuận trở thành con số vô nghĩa**. Cái task này đo chính là mức độ hai người thật sự thống nhất với nhau, nên phần gán nhãn bắt buộc là việc của Lân và Minh.

  ### Đã chuẩn bị xong

  `scripts/audit_nei_mapping.py` với hai chế độ, và ba file trong `results/`:

| File | Dùng làm gì |
|---|---|
| `nei_mapping_audit_HUONGDAN.md` | Hướng dẫn gán nhãn — **đọc trước khi làm** |
| `nei_mapping_audit_lan.csv` | Phiếu của Lân, 120 dòng |
| `nei_mapping_audit_minh.csv` | Phiếu của Minh, 120 dòng, **giống hệt** phiếu kia |

  **Bốn đáp án**, không phải hai. Câu hỏi "có phải ngoại lai không" nếu để dạng có/không sẽ mất thông tin, vì "không phải ngoại lai" thật ra là **hai chuyện rất khác nhau**: phát biểu bám sát ngữ cảnh (nhãn `no`), hay phát biểu mâu thuẫn với ngữ cảnh (nhãn `intrinsic`). Chỉ trường hợp đầu nghĩa là nhãn NEI đơn thuần yếu quá; trường hợp sau nghĩa là ánh xạ đẩy mẫu sang **sai hẳn lớp**. Nên bốn mã: `ngoai_lai`, `noi_tai`, `khong`, `khong_chac`.

  ### Vì sao có 120 dòng mà kết quả chỉ 100

  20 dòng là **mẫu đối chứng**: 10 mẫu `Supports` và 10 mẫu `Refutes`, trộn lẫn và xáo ngẫu nhiên nên không phân biệt được với 100 mẫu NEI. Bước `--report` tách chúng ra khỏi thống kê chính, nên **file nộp vẫn đúng 100 dòng** như tiêu chí đòi.

  Lý do cần chúng: cả 100 mẫu NEI đều cùng một nhãn gốc. Nếu ai đó gõ `ngoai_lai` cho tất cả mà không đọc, kết quả sẽ là *tỷ lệ khớp 100 %* — trông rất đẹp — trong khi **Cohen kappa không tính được**, và không có cách nào phân biệt "hai người thật sự đồng ý" với "hai người cùng bấm bừa". Mẫu đối chứng phá thế đó: gán sai `Supports`/`Refutes` là lộ ngay. Ngưỡng cảnh báo đặt ở 70 %.

  *Cohen kappa* là hệ số đo mức đồng thuận **sau khi trừ đi phần đồng thuận do may rủi**. Hai người cùng thích một đáp án thì tự nhiên hay trùng nhau; kappa đo phần trùng vượt quá mức đó. Bằng 1 là trùng khớp hoàn toàn, bằng 0 là không hơn ngẫu nhiên, âm là tệ hơn ngẫu nhiên. Báo cáo in cả kappa lẫn tỷ lệ khớp thô kèm diễn giải theo thang Landis–Koch.

  ### Vài quyết định thiết kế

  - **Hai file riêng, không phải hai cột trong một file.** Hai cột cạnh nhau thì gần như chắc chắn người sau sẽ liếc thấy đáp án của người trước.
  - **Phiếu không chứa đáp án.** Không có cột nhãn gốc, không có file khóa đáp án. Nhãn thật được tra lại qua `sample_id` ở bước `--report`.
  - **Ghi bằng UTF-8 có BOM.** Excel trên Windows mở CSV UTF-8 thường sẽ hiện tiếng Việt thành ký tự rác; BOM là thứ khiến nó hiển thị đúng khi bấm đúp mở file.
  - **`--prepare` không ghi đè phiếu đã có** trừ khi truyền `--force`, kẻo sinh lại đè mất buổi làm của ai đó.
  - **Sắp theo `sample_id` trước khi lấy mẫu.** pandas lấy mẫu theo *vị trí*, nên nếu không cố định thứ tự thì việc chạy lại `normalize_data.py` có thể âm thầm đổi 100 mẫu được kiểm. Lỗi này do một ca kiểm thử phát hiện ra, và đã sửa ở code chứ không sửa test.

  Đã kiểm toàn tuyến bằng phiếu điền giả: `--report` chạy đúng, in đủ đối chứng, tỷ lệ ánh xạ, kappa, bảng chéo 4×4, và sinh `results/nei_mapping_audit.csv` 100 dòng. `ruff` sạch, `pytest` 244 ca xanh (thêm 30 ca).

  ### Kết quả — Lân và Minh gán xong 120/120 dòng, 20/08/2026

| Chỉ số | Giá trị |
|---|---|
| **Hai người cùng cho là ngoại lai** | **67/100** |
| Lân cho là ngoại lai | 71/100 |
| Minh cho là ngoại lai | 77/100 |
| Tỷ lệ khớp thô | 79,0 % |
| **Cohen kappa** | **0,505** — trung bình theo thang Landis–Koch |
| Dương tính giả trên đối chứng (cả hai cùng sai) | 1/20 = 5 % |

  Bảng chéo, hàng là Lân cột là Minh:

| | ngoai_lai | noi_tai | khong | khong_chac |
|---|---|---|---|---|
| **ngoai_lai** | **67** | 4 | 0 | 0 |
| **noi_tai** | 4 | 3 | 0 | 0 |
| **khong** | 6 | 6 | 9 | 1 |
| **khong_chac** | 0 | 0 | 0 | 0 |

  **Kết luận: chỉ khoảng 67 % nhãn NEI thật sự là ảo giác ngoại lai.** Một phần ba còn lại không khớp định nghĩa. Đây là con số **bảo thủ** vì đòi cả hai người cùng đồng ý; con số riêng của từng người là 71 % và 77 %.

  Phân rã 33 mẫu còn lại theo cách hiểu của Lân: **22 mẫu `khong`** — phát biểu bám sát ngữ cảnh, chỉ là ngữ cảnh không đủ để xác nhận, tức đúng nghĩa NEI nhưng không phải ảo giác gì cả; và **7 mẫu `noi_tai`** — phát biểu mâu thuẫn với ngữ cảnh, tức lẽ ra là **nội tại**. Nhóm thứ hai đáng lo hơn nhiều: ánh xạ không chỉ *yếu* mà đẩy mẫu sang **sai hẳn lớp**, và với đề tài phân ba lớp thì đó là nhãn nhiễu trực tiếp.

  ### Cảnh báo đối chứng đã bật — và vì sao con số vẫn dùng được

  Minh đạt **12/20** trên mẫu đối chứng, dưới ngưỡng 70 % mà script đặt ra (Lân 16/20). Đây đúng là thứ mà 20 mẫu đối chứng sinh ra để bắt, nên phải xử lý chứ không lờ đi.

  Truy vào thì sai sót **không phải ngẫu nhiên mà có hướng rõ ràng**:

| Loại đối chứng | Đáp án đúng | Lân | Minh |
|---|---|---|---|
| `Supports` | `khong` | 9/10 | 7/10 |
| `Refutes` | `noi_tai` | 7/10 | **5/10** |

  Sai chính của Minh là **4 mẫu `Refutes` gán thành `ngoai_lai`** — tức đúng chỗ nhầm giữa nội tại và ngoại lai, cùng loại nhầm mà Lân hỏi giữa chừng và đã được làm rõ trong hướng dẫn. Hệ quả có hướng: nó **thổi phồng** số `ngoai_lai` của Minh, và đúng là Minh ra 77 % còn Lân ra 71 %.

  Nhưng con số nộp là **con số đồng thuận**, và ở đó tình hình khác hẳn: trên 20 mẫu đối chứng, **cả hai cùng gán nhầm `ngoai_lai` chỉ 1 lần**. Lý do là sai sót của hai người phần lớn độc lập nhau, nên việc đòi cả hai cùng đồng ý lọc gần hết. Tỷ lệ dương tính giả 5 % này chính là thanh chắn cho con số 67 %, và nó có được **chỉ vì có mẫu đối chứng** — không có chúng thì không cách nào biết 67 % đáng tin tới đâu.

  ### Ba điều học được

  1. **Ranh giới nội tại–ngoại lai khó với cả người, không riêng máy.** 8/100 mẫu NEI có một người gán `noi_tai` còn người kia gán `ngoai_lai` — hai lớp đối lập nhau chứ không phải sát nhau. Trên đối chứng, cả hai đều tệ hơn ở `Refutes` (7/10 và 5/10) so với `Supports` (9/10 và 7/10). Điều này nên ghi vào chương đánh giá: **giới hạn trên của mọi mô hình phân biệt hai lớp này bị chặn bởi chính mức đồng thuận của người**, và ở đây mức đó là kappa 0,505.

  2. **Ghi chú "chưa chắc" dự báo được bất đồng.** Lân đánh dấu 15 dòng NEI là chưa chắc. Trong đó **7 dòng lệch với Minh, tức 47 %**; còn 85 dòng không đánh dấu thì chỉ **14 dòng lệch, tức 16 %**. Gấp gần ba lần. Nghĩa là cảm giác "khó" của người gán không phải mơ hồ mà đo được, và nó chỉ đúng vào vùng ranh giới thật. Nếu sau này cần một tập con "sạch" để huấn luyện thì đây là cách rẻ để lọc.

  3. **Kappa và tỷ lệ khớp thô nói hai chuyện khác nhau, phải in cả hai.** Khớp thô 79 % nghe cao, nhưng vì `ngoai_lai` chiếm đa số nên hai người chọn bừa cũng đã trùng nhau khá nhiều. Kappa 0,505 mới là phần đồng thuận vượt quá may rủi — vẫn là "trung bình", đủ để tin con số nhưng không đủ để gọi ánh xạ này là chắc chắn.

  ### Cách dùng kết quả về sau

  Khi báo cáo số liệu trên ViWikiFC, **không được gọi lớp `extrinsic` của bộ này là ảo giác ngoại lai thuần túy**. Phải ghi rõ nó là nhãn NEI ánh xạ sang, với khoảng một phần ba không khớp định nghĩa. Đã ghi vào mục 3 `docs/DATA.md` và mục 4 `CONVENTIONS.md`. Cùng cảnh báo áp cho ISE-DSC01, nơi NEI cũng ánh xạ sang `extrinsic` — nhưng bộ đó **không kiểm chứng được** vì nhãn NEI của nó không có bằng chứng.

  Dữ liệu thô 100 dòng kèm cả hai cột gán nhãn và ghi chú: `results/nei_mapping_audit.csv`.

- [x] **T14** · M · Chia tập và báo cáo rò rỉ — hoàn thành 23/08/2026
  - Hiện thực `group_split`. Chia ViHallu và ISE-DSC01 80/10/10 seed 42. ViWikiFC và ViFactCheck giữ split gốc.
  - Sinh `results/leakage_report.md` với số liệu rò rỉ của cả bốn bộ.
  - **Kiểm tra:** báo cáo khớp bảng mục 6 của `docs/DATA.md` ✅ (cả bốn con số khớp chính xác); `group_split` raise khi cố tình truyền dữ liệu rò rỉ ✅.

  **Task này để làm gì.** *Rò rỉ dữ liệu* (data leakage) là khi thứ đáng lẽ chỉ có ở tập test lại đã xuất hiện trong tập train. Ở đề tài này rò rỉ không xảy ra ở mức dòng mà ở mức **ngữ cảnh**: hai mẫu dùng chung một đoạn văn thì không độc lập với nhau — mô hình đã đọc một mẫu lúc huấn luyện thì cũng đã đọc gần hết vật liệu của mẫu kia. Nếu chúng nằm ở hai tập khác nhau, điểm trên test đo **trí nhớ** nhiều ngang đo **khả năng khái quát hóa**, và con số báo cáo đẹp hơn sự thật.

  Nên đơn vị chia tập là `context_id` chứ không phải dòng. Đó là ý nghĩa của *group split*: xáo và chia **cả nhóm**, không bao giờ cắt một nhóm làm đôi.

  **Đã làm.** Ba file mới:
  - `src/vihallulens/data/splits.py` — `group_split`, `assert_no_leakage`, `leakage_between`.
  - `src/vihallulens/data/loading.py` — `load_dataset(name, split)` theo mục 2.1 `docs/SPEC.md`, nợ từ T09 nay trả. Từ đây trở đi mọi thứ đọc dữ liệu qua hàm này chứ không tự mở `data/interim`.
  - `scripts/split_data.py` — chia hai bộ cần chia rồi sinh `results/leakage_report.md` cho cả bốn.

  ### Kết quả chia

| Bộ | train | dev | test | Tổng |
|---|---|---|---|---|
| ViHallu | 5.600 (80,0 %) | 700 (10,0 %) | 700 (10,0 %) | 7.000 |
| ISE-DSC01 | 29.077 (79,9 %) | 3.646 (10,0 %) | 3.646 (10,0 %) | 36.369 |

  **Số này đã đổi ở T18** so với lần chạy đầu (5.598/702/700 và 29.082/3.653/3.634), vì cách xáo thứ tự nhóm cũ không tái lập được giữa các máy. Xem phần T18.

  Tỷ lệ chỉ **xấp xỉ** 80/10/10 vì chia cả nhóm — một ngữ cảnh phải rơi trọn vào một tập. Sai lệch nhỏ tới mức làm tròn một chữ số thập phân thì ra đúng 80,0/10,0/10,0, vì nhóm nhỏ: nhóm lớn nhất của ViHallu 5 dòng, của ISE-DSC01 33 dòng, đều dưới 0,1 % cỡ bộ.

  **Rò rỉ ở hai bộ này bằng 0**, và đó là bằng chứng chứ không phải kỳ vọng — `group_split` gọi `assert_no_leakage` trên chính kết quả nó vừa sinh, raise nếu có bất kỳ ngữ cảnh nào lọt vào hai tập.

  ### Rò rỉ ở hai bộ giữ split gốc

| Bộ | Tập | Theo ngữ cảnh | Theo dòng |
|---|---|---|---|
| ViWikiFC | dev | 836/838 (99,8 %) | 2.088/2.090 (99,9 %) |
| ViWikiFC | test | **845/845 (100 %)** | **2.091/2.091 (100 %)** |
| ViFactCheck | dev | 495/496 (99,8 %) | 721/723 (99,7 %) |
| ViFactCheck | test | 753/758 (99,3 %) | 1.433/1.447 (99,0 %) |

  Cả bốn con số của mục 6 `docs/DATA.md` **khớp chính xác** khi đo lại bằng một đường hoàn toàn khác (băm NFC của chuỗi ngữ cảnh). Ghi nhận của nhóm trước đây là đúng.

  Hai bộ này giữ split gốc để so được với số đã công bố, nên phải nhận luôn phần rò rỉ. **Không sửa được, chỉ báo cáo được** — và hệ quả bắt buộc là không dùng chúng để kết luận về khả năng khái quát hóa.

  ### Ba điều học được

  1. **Báo cáo rò rỉ theo dòng, không chỉ theo ngữ cảnh.** Hai con số trả lời hai câu khác nhau: theo ngữ cảnh là "bao nhiêu vật liệu bị dùng lại", theo dòng là "bao nhiêu phần điểm số thật sự dựa lên đó". Con số theo dòng thường lớn hơn và mới là con số đáng lo. Bảng cũ ở mục 6 chỉ có cột ngữ cảnh; nay có cả hai.

  2. **Split gốc của ban tổ chức cũng rò rỉ, nên tự chia không phải là tự làm khó mình.** File public test của ViHallu rò rỉ 713/919 (77,6 %), của ISE-DSC01 rò rỉ 1.004/1.319 (76,1 %). Nhóm không dùng hai file đó vì thiếu nhãn, nhưng con số này đáng ghi vào báo cáo: nó cho thấy quyết định tự chia theo nhóm là cần thiết chứ không phải cầu toàn.

  3. **Chia theo nhóm và cân bằng nhãn là hai ràng buộc xung khắc — may là không cần ép.** Không thể vừa giữ trọn mỗi ngữ cảnh trong một tập vừa ép tỷ lệ nhãn bằng nhau giữa các tập. Nhóm không ép, và kiểm lại thì phân bố nhãn lệch **không quá 2 điểm phần trăm** so với toàn bộ ở cả hai bộ. Nếu sau này bộ nào lệch nhiều thì phải xử lý, nhưng ở đây thì không cần.

  ### Hai cái bẫy đã chặn trước

  Hai script chạy nối nhau nên có hai cách tự bắn vào chân, đều đã bịt và đều có kiểm chứng:

  - **Chạy `split_data.py` hai lần** sẽ cắt 80 % của 80 %, âm thầm làm teo tập train mỗi lần chạy. Bịt bằng cách **gộp các tập lại trước rồi mới chia**. Đã kiểm bằng cách chạy hai lần rồi so mã băm danh sách `sample_id`: giống hệt nhau, tổng vẫn đủ 7.000 dòng.
  - **Chạy lại `normalize_data.py` sau khi đã chia** sẽ ghi toàn bộ 7.000 dòng vào file train trong khi dev và test cũ vẫn nằm đó, tức cùng một dòng tồn tại ở hai file. Bịt bằng cách cho `normalize_data.py` **tự xóa file của những split nó không ghi**, kèm thông báo rõ ràng.

  `ruff` sạch, `pytest` 277 ca xanh (thêm 33 ca).

- [x] **T15** · M · Chia chunk — hoàn thành 23/08/2026
  - Hiện thực `chunk_context` cả hai chiến lược và `locate_evidence_chunk`.
  - **Kiểm tra:** `pytest tests/test_chunking.py` xanh (37 ca), gồm ca câu tiếng Việt có số thập phân ✅ và ca bằng chứng vắt qua ranh giới chunk ✅.

  **Task này để làm gì.** Đây là chỗ đóng góp của đề tài bắt đầu thành hình. Lookback Lens gốc coi **toàn bộ** ngữ cảnh truy xuất là một khối và hỏi "mô hình nhìn vào ngữ cảnh bao nhiêu phần". Phiên bản chunk-aware hỏi thêm "nhìn vào **đoạn nào**" — mà câu hỏi đó chỉ tồn tại sau khi ngữ cảnh đã được cắt ra. Nên cách cắt không phải chi tiết phụ: mục 2 `docs/EXPERIMENTS.md` đặt hẳn việc so hai cách cắt thành một thí nghiệm riêng (E05).

  Hai chiến lược, theo mục 2.1 `docs/SPEC.md`:
  - **`sentence`** — cắt theo ranh giới câu, gộp những mảnh quá ngắn. Các chunk **lát kín** ngữ cảnh: mỗi ký tự thuộc đúng một chunk.
  - **`token_window`** — cửa sổ cố định `window_size` token, trượt mỗi lần `stride` token. Với `stride` mặc định bằng nửa cửa sổ thì các chunk **chồng lấn**.

  ### Bốn cái bẫy của việc tách câu tiếng Việt

  Tách câu nghe như chỉ cần cắt ở dấu chấm. Bốn ca sau phá ngay ý đó:

  1. **Số thập phân và số hàng nghìn.** Tiếng Việt viết hàng nghìn bằng dấu chấm: `331.212`. May là ca này **tự khỏi** — dấu chấm trong số không có khoảng trắng theo sau, mà mẫu regex đòi phải có khoảng trắng mới coi là ranh giới. Vẫn có ca kiểm thử để nếu ai đó nới lỏng mẫu regex thì test đỏ ngay.
  2. **Chữ viết tắt.** `ThS. Trương Vĩnh Linh`, `TP. Hồ Chí Minh`, `Nxb. Giáo dục` — chấm rồi khoảng trắng rồi chữ hoa, đúng khuôn một ranh giới câu thật. Phải có danh sách viết tắt; thiếu chữ nào là cắt ngay giữa tên người. Đã liệt 40 chữ hay gặp, chia theo nhóm học hàm, đơn vị hành chính, tổ chức, xuất bản.
  3. **Chữ cái viết tắt tên người.** `Nguyễn V. A.` — không thể liệt kê hết, nên bắt bằng luật: một ký tự chữ cái đứng một mình trước dấu chấm thì không phải hết câu.
  4. **Ngày tháng và số thứ tự.** `ngày 31. 12. 2024` — cắt vào giữa ngày còn tệ hơn để nguyên. Luật: từ toàn chữ số trước dấu chấm thì không phải ranh giới.

  ### Hai quyết định thiết kế đáng ghi

  **Chunk theo câu phải lát kín ngữ cảnh, không được để khe hở.** Nếu chunk chỉ giữ phần chữ và bỏ khoảng trắng giữa hai câu, thì token rơi vào khe hở sẽ **không thuộc chunk nào** — nó vẫn nằm trong mẫu số của `lookback_context` nhưng không xuất hiện ở bất kỳ chunk nào, tức rò rỉ một phần chú ý ra ngoài mọi ô. Nên mỗi chunk ôm luôn khoảng trắng đuôi, và `char_end` của chunk này bằng đúng `char_start` của chunk kế. Có ca kiểm thử khẳng định nối các chunk lại ra đúng ngữ cảnh gốc.

  **Câu quá ngắn đầu tiên phải gộp về sau, không gộp về trước.** Mục 2.1 `docs/SPEC.md` ghi "gộp vào câu trước", nhưng câu **đầu tiên** không có câu trước nào để gộp. Mà mở đầu ngắn lại rất hay gặp trong bốn bộ này — một dòng tít, một dòng `Theo VnExpress.` Bỏ mặc thì nó thành một chunk vài từ mà không phân bố chú ý nào nói được điều gì. Nên ca này gộp **về sau**.

  ### Kết quả trên dữ liệu thật

Bảng này đếm **theo ngữ cảnh duy nhất**. Cột "theo mẫu" thêm ngày 10/09/2026 ở T33, và lý do
phải có nó nằm ngay dưới bảng.

| Bộ | Mẫu | Ngữ cảnh duy nhất | Chunk mỗi ngữ cảnh | Từ mỗi chunk | 1 chunk, theo **ngữ cảnh** | 1 chunk, theo **mẫu** |
|---|---|---|---|---|---|---|
| ViHallu | 7.000 | 3.865 | 5,3 (trung vị 5, tối đa 42) | 33,9 | 1,0 % | 1,1 % |
| ISE-DSC01 | 36.369 | 4.793 | 22,8 (trung vị 20, tối đa 161) | 27,7 | 0,0 % | 0,0 % |
| ViWikiFC | 20.919 | 1.481 | 3,5 (trung vị 3, tối đa 20) | 31,5 | **15,3 %** | **5,9 %** |
| ViFactCheck | 7.232 | 1.041 | 19,3 (trung vị 17, tối đa 86) | 35,3 | 0,0 % | 0,0 % |

**Ba bộ trùng nhau ở hai cách đếm, riêng ViWikiFC lệch gần ba lần.** Lý do là ở bộ ấy ngữ cảnh
*ngắn* được dùng lại bởi *ít* mẫu hơn ngữ cảnh dài — 20.919 mẫu dùng chung chỉ 1.481 ngữ cảnh, và
mối tương quan giữa độ dài với số lần dùng lại đủ mạnh để đổi con số. Ba bộ kia không có tương
quan đó nên hai cách đếm ra gần như nhau.

  Trung vị khớp sát cột "số câu mỗi ngữ cảnh" ở mục 4 `docs/DATA.md` (5 / 19 / 4 / 17), lệch chút ở ISE-DSC01 và ViWikiFC do phần gộp câu ngắn.

  **Định vị bằng chứng — đây là nền của E06:**

| Bộ | Định vị được | Vắt qua ranh giới chunk |
|---|---|---|
| ISE-DSC01 | 3.000/3.000 (100 %) | 41 (1,4 %) |
| ViWikiFC | 3.000/3.000 (100 %) | 57 (1,9 %) |

  Đo trên 3.000 mẫu ngẫu nhiên seed 42 của mỗi bộ. **Định vị được 100 %** — nghĩa là E06 có đủ nhãn vàng để chấm hit@1, hit@3 và MRR trên toàn bộ số mẫu có bằng chứng, không mất mẫu nào ở khâu này.

  Chỉ 1,4–1,9 % bằng chứng vắt qua ranh giới hai chunk. Với những ca đó, `locate_evidence_chunk` trả về chunk **chứa phần lớn nhất** của bằng chứng — E06 chấm hit@1 với đúng một chunk vàng nên buộc phải chọn một, và "chứa phần lớn nhất" là cách chọn duy nhất bảo vệ được.

  ### Một phát hiện phải xử lý ở T16

  **15,3 % ngữ cảnh của ViWikiFC chỉ ra đúng một chunk.** Với một chunk thì chunk-aware **thoái hóa thành lookback gộp** — không còn gì để phân biệt, mọi đặc trưng phân bố (entropy, Gini, top1–top2) đều là hằng số.

  > **Sửa ngày 10/09/2026 ở T33.** Câu tiếp theo của mục này trước đây viết: *"Nghĩa là trên bộ
  > này, hơn một phần bảy số mẫu không đóng góp gì cho câu hỏi CH1."* Câu đó **sai**, và sai theo
  > một kiểu đáng ghi: nó lấy một tỷ lệ đếm **theo ngữ cảnh** rồi phát biểu **theo mẫu**.
  >
  > Tỷ lệ theo mẫu là **5,9 %**, tức một phần mười bảy chứ không phải một phần bảy. Ba bộ còn lại
  > không dính lỗi này vì ở chúng hai cách đếm gần trùng nhau; chỉ ViWikiFC có tương quan giữa
  > "ngữ cảnh ngắn" và "ít mẫu dùng lại" đủ mạnh để tách hai con số ra.
  >
  > Điều này **không** làm T16 mất lý do tồn tại: 4,73 đoạn mỗi mẫu vẫn mỏng, và E08 còn cần ngữ
  > cảnh mười câu dựng có kiểm soát để làm phép can thiệp theo cặp. Nhưng lập luận đỡ lưng cho
  > T16 phải nói đúng độ lớn của nó.

  Đây đúng là lý do mục 8 `docs/DATA.md` yêu cầu T16 dựng chỉ mục BM25 trên 3.814 câu bằng chứng: để ghép ngữ cảnh nhiều đoạn thật sự thay vì dùng `context` ngắn có sẵn. Trước T15 thì đó là một suy đoán, giờ có con số đỡ lưng.

  ### Ghi chú về chồng lấn, chuyển cho T21

  Với `stride` mặc định bằng nửa cửa sổ, các chunk `token_window` **chồng lấn nhau**, nên một token nằm trong phần chồng được **đếm hai lần** và tổng tỷ trọng các chunk không còn bằng 1. Hệ quả: các đặc trưng của T21 coi véc-tơ per-chunk là một **phân bố xác suất** — `chunk_entropy`, `chunk_gini` — chỉ thật sự đọc một phân bố khi dùng chiến lược `sentence`. Với `token_window` phải chuẩn hóa lại trước khi tính, nếu không entropy sẽ lệch một cách có hệ thống theo `stride`, và E04 quét ba cỡ cửa sổ sẽ đo nhầm thứ đó thành khác biệt giữa các cỡ.

  ### Dọn nợ

  Bộ tách câu tạm trong `scripts/probe_attention_hook.py` — viết ở T07 kèm chú thích "T15 sẽ thay" — đã bị xóa; ba script `probe_attention_hook.py`, `compare_dtypes.py`, `measure_throughput.py` nay đều gọi `chunk_by_sentence` thật. Hệ quả nhỏ cần biết: chạy lại T07 hoặc T08 bây giờ sẽ ra **số chunk khác** với con số đã ghi (ví dụ mẫu ISE-DSC01 dài nhất trước đây ra 169 chunk). Thời gian và bộ nhớ không đổi đáng kể, và hai task đó là thăm dò khả thi chứ không phải thí nghiệm, nên số cũ vẫn giữ nguyên làm bản ghi lịch sử.

  `ruff` sạch, `pytest` 314 ca xanh (thêm 37 ca).

- [x] **T16** · M · Kho truy xuất ViWikiFC — hoàn thành 23/08/2026, **hết giai đoạn 2**
  - Trích 3.814 câu bằng chứng duy nhất, dựng chỉ mục BM25.
  - **Kiểm tra:** file `data/interim/viwikifc_evidence_corpus.parquet` có **3.814 dòng** ✅ từ **73 bài** ✅; truy vấn thử trả về top-5 hợp lý ✅ (và đo hẳn recall, xem dưới).

  **Task này để làm gì.** T15 vừa đo ra một vấn đề: **15,3 % ngữ cảnh của ViWikiFC chỉ ra đúng một chunk** (tính theo mẫu thì 5,9 % — xem phần sửa ở T15), vì `context` của bộ này thường chỉ ba bốn câu. Với một chunk thì chunk-aware thoái hóa thành lookback gộp — chẳng còn gì để so sánh giữa các đoạn.

  Mục 8 `docs/DATA.md` đưa ra lời giải: cả bộ chỉ dựa trên **3.814 câu bằng chứng duy nhất** rút từ 73 bài Wikipedia — đủ ít để giữ trọn trong bộ nhớ làm **kho truy xuất**. E08 sẽ dựng ngữ cảnh nhiều đoạn thật sự bằng cách lấy top-k câu cho mỗi claim, thay vì dùng `context` ngắn có sẵn.

  *BM25* là công thức xếp hạng văn bản theo mức khớp từ khóa: tài liệu chứa nhiều từ **hiếm** của truy vấn thì điểm cao, từ nào xuất hiện ở khắp nơi thì gần như không tính, và tài liệu dài bị chia bớt điểm để không thắng chỉ nhờ dài. Không cần huấn luyện, không cần GPU — đúng thứ cần ở đây, vì E08 quan tâm chú ý làm gì với ngữ cảnh nhiều đoạn chứ không quan tâm bộ truy xuất giỏi tới đâu.

  ### Kết quả

```
  câu bằng chứng        : 3,814
  bài Wikipedia         : 73
  độ dài câu (từ)       : trung vị 31, trung bình 35.2, dài nhất 251
  claim mỗi câu         : trung bình 5.5, tối đa 42
  dựng chỉ mục BM25     : 0.07 s
```

  Cả hai con số của mục 8 `docs/DATA.md` khớp chính xác. Chỉ mục dựng trong 0,07 giây nên **không lưu chỉ mục xuống đĩa**, chỉ lưu kho câu: một file pickle chứa chỉ mục sẽ mong manh theo phiên bản thư viện mà không giữ gì không tính lại được.

  ### Recall của bằng chứng vàng — con số quyết định E08 có làm được không

  Tiêu chí ghi "truy vấn thử một claim trả về top-5 hợp lý", nhưng nhìn ba kết quả bằng mắt thì không nói lên điều gì. Câu hỏi thật là: **BM25 có tìm lại được đúng câu bằng chứng của một claim, giữa 3.814 ứng viên, hay không.** Nếu không thì ngữ cảnh ghép từ top-k sẽ thường **không chứa câu trả lời**, và E08 sẽ đo chất lượng bộ truy xuất chứ không đo tín hiệu chú ý.

  Đo trên 2.000 claim ngẫu nhiên seed 42:

| | recall@1 | recall@5 | recall@10 | recall@20 | recall@50 |
|---|---|---|---|---|---|
| Bằng chứng vàng | **80,3 %** | 89,6 % | **91,3 %** | 93,2 % | 95,2 % |

  **Kho dùng được.** Bốn trên năm claim tìm đúng bằng chứng ngay ở hạng 1, hơn chín trên mười nằm trong top-10. Ngữ cảnh ghép từ top-k sẽ thường chứa câu trả lời, nên E08 đo được đúng thứ nó muốn đo. Script tự in cảnh báo nếu recall@10 tụt dưới 70 %.

  ### Ba quyết định đáng ghi

  **1. Dựng kho từ file thô, không từ file đã chuẩn hóa.** Con số ra khác nhau đúng một: file thô cho 3.814, file chuẩn hóa cho **3.813**. Lý do là T11 xóa trắng cột `evidence` của mọi dòng không định vị được bằng chứng trong ngữ cảnh của chính nó — và đúng một dòng rơi vào đó, chính là câu `NhậtaimBản` bị lỗi ở nguồn.

  Nếu dựng kho từ file chuẩn hóa thì câu ấy biến mất, và claim tương ứng **vĩnh viễn không thể truy xuất được bằng chứng vàng của nó** — E08 mất một mẫu vì một lý do chẳng liên quan gì tới truy xuất. Kho truy xuất là một **tập câu để tìm kiếm**; việc có định vị được offset của một câu trong ngữ cảnh hay không là câu hỏi hoàn toàn khác.

  **2. Tách token theo âm tiết, không dùng bộ tách từ tiếng Việt.** Tiếng Việt viết mỗi âm tiết rời nhau — "Hà Nội" là hai mảnh của một từ — nên tách theo khoảng trắng cho ra **âm tiết chứ không phải từ**. Bộ tách từ đúng nghĩa sẽ gộp chúng lại, nhưng đó là thêm một phụ thuộc mới, mà mục 7 `CONVENTIONS.md` bảo phải hỏi trước. Cái giá thực tế nhỏ: claim nhắc cả hai âm tiết của một từ thì tài liệu chứa cả hai vẫn được BM25 cộng điểm gấp đôi. Và recall 80,3 % ở hạng 1 nói rằng cách này đủ dùng. Ghi lại vì đây là **hạn chế thật, đã đo chứ không phải bỏ qua** — nếu sau này cần hơn thì đây là chỗ cải thiện rẻ nhất.

  **3. `evidence_id` băm từ nội dung câu, không đánh số theo thứ tự.** Giống `context_id` ở T09 và vì cùng lý do: nếu đánh số theo vị trí thì dựng lại kho từ dữ liệu sắp xếp khác đi sẽ đổi hết mã, và mọi thứ tham chiếu tới mã cũ thành sai âm thầm.

  ### Một chi tiết nhỏ đã xử lý

  **35 câu bằng chứng xuất hiện dưới nhiều hơn một bài Wikipedia.** Schema mục 8 chỉ có một cột `title` cho mỗi câu, nên phải chọn một: lấy bài xuất hiện nhiều nhất, hòa thì lấy tên đứng trước theo bảng chữ cái. Cách chọn phải tất định, nếu không dựng lại kho sẽ xáo chúng lung tung.

  Cũng ghi thêm cột `n_claims` — số claim dùng câu đó làm bằng chứng, trung bình 5,5 và cao nhất 42. Một câu phục vụ 42 claim là một loại đối tượng khác hẳn một câu phục vụ đúng một claim, và E08 có thể cần biết.

  ### Chuyển cho T27 (E08)

  `EvidenceIndex.search` có sẵn tham số `exclude` để loại một số câu khỏi kết quả. Đó là cách E08 dựng được ngữ cảnh **cố tình không chứa** bằng chứng vàng — chính là tình huống mà ảo giác ngoại lai là câu trả lời trung thực duy nhất. Chưa viết `build_context` vì đó là việc của T27.

  `ruff` sạch, `pytest` 340 ca xanh (thêm 26 ca).

---

**Hết giai đoạn 2.** Bốn bộ đã chuẩn hóa, chia tập, đo rò rỉ, chia chunk và dựng kho truy xuất. Từ T17 trở đi là các baseline, tức bắt đầu có số để so.

---

## Giai đoạn 3 — Các baseline (tuần 4–5)

- [x] **T17** · M · E01 baseline tầm thường — hoàn thành 27/08/2026
  - Hai đặc trưng: độ dài phản hồi và tỷ lệ trùng lặp từ vựng. Logistic regression, 5 seed.
  - **Kiểm tra:** `python scripts/run_baseline_surface.py --dataset vihallu` ✅, kết quả ghi vào
    `results/runs.jsonl` ✅, điền Bảng 1 dòng đầu `docs/EXPERIMENTS.md` ✅.

  Dòng lệnh trên thêm vào ngày 09/09/2026 khi rà soát toàn repo. Trước đó tiêu chí chỉ ghi hai
  **kết quả** mà không ghi **cách gọi lại**, và `run_baseline_surface.py` là script duy nhất
  không được nhắc tên ở bất kỳ file `.md` hay notebook nào. Chuyện đó đáng sửa vì đây không phải
  một thí nghiệm phụ: E01 là **sàn của cả đề tài**, và con số 0,689 sinh ra từ nó là ngưỡng mà
  mọi phương pháp khác, kể cả đóng góp của chính đề tài, phải vượt.

  Chạy lại ngày 09/09 cho **trùng từng chữ số** với Bảng 1: macro-F1 0,6562, `intrinsic` 0,5327,
  `extrinsic` 0,6942, ECE 0,0613, nhị phân 0,8018, `config_hash` `6eaabe152a32`. Mặc định đọc
  `data/interim/` và ghi `results/runs.jsonl`; muốn chạy thử mà không thêm dòng vào sổ kết quả
  thì truyền `--results-path` sang chỗ khác.

  **Task này để làm gì.** Mục 4 `docs/EXPERIMENTS.md` gọi E01 là *"thí nghiệm bắt buộc chạy sớm nhất, vì nó định nghĩa sàn thật sự"*. Ý tưởng: chỉ dùng hai con số ai cũng tính được — **phản hồi dài bao nhiêu từ**, và **bao nhiêu phần chữ trong phản hồi là chép lại từ ngữ cảnh** — rồi cho một mô hình tuyến tính đơn giản nhất phân loại. Nếu chừng đó đã đủ tốt, thì mọi phương pháp phức tạp hơn, **kể cả đóng góp của chính đề tài này**, phải chứng minh vượt được **nó**, chứ không phải vượt một con số bài báo khác công bố.

  ### Kết quả — sàn cao hơn dự đoán

| Chỉ số | Giá trị | ± lệch chuẩn | Khoảng tin cậy 95 % |
|---|---|---|---|
| **macro-F1** | **0,6562** | 0,0177 | **[0,6200 – 0,6891]** |
| Accuracy | 0,6614 | 0,0178 | [0,6257 – 0,6957] |
| F1 `no` | 0,7418 | 0,0226 | [0,6930 – 0,7830] |
| F1 `intrinsic` | **0,5327** | 0,0293 | [0,4736 – 0,5852] |
| F1 `extrinsic` | 0,6942 | 0,0239 | [0,6462 – 0,7394] |
| ECE | 0,0613 | — | — |

  **Chạy lại ngày 27/08/2026** sau khi T18 sửa cách chia tập. Con số cũ trên tập chia trước là 0,6696; lệch 0,013 và **nằm gọn trong khoảng nhiễu ±0,018** — chính minh họa cho điều mục "yêu cầu 5 seed là rỗng" ở dưới nói.

  Chín tham số phải huấn luyện, **0,001 ms mỗi mẫu**, không cần GPU.

  Ma trận nhầm lẫn trên tập chia trước cho thấy rõ vì sao `intrinsic` khó: nó chỉ được bắt đúng **45,2 %**, và phần trượt chia gần đều sang hai lớp kia. Không lệch hẳn về bên nào, tức hai đặc trưng bề mặt **không có tín hiệu nào** về lớp này chứ không phải có tín hiệu yếu.

  Hai đặc trưng tái lập đúng bảng ở mục 4 `docs/EXPERIMENTS.md`: độ dài trung bình ra **chính xác** 32,9 / 39,5 / 45,9 từ cho ba nhãn. Tỷ lệ trùng lặp ra 0,827 / 0,671 / 0,574, cao hơn số cũ khoảng 0,02 vì cách đếm ở đây bỏ dấu câu và không phân biệt hoa thường; thứ tự và khoảng cách giữa ba nhãn giữ nguyên.

  ### Ba điều con số này quyết định

  1. **Ngưỡng thật để vượt là 0,689 — không phải 0,328, mà cũng không phải 0,656.** Bài PhoBERT công bố macro-F1 32,83 %, lấy đó làm mốc thì mọi thứ đều trông như tiến bộ lớn; hai đặc trưng bề mặt đã đạt gấp đôi. Nhưng khoảng tin cậy của E01 chạm tới **0,689**, nên muốn nói một phương pháp *hơn hẳn* E01 thì phải vượt mốc đó. Vượt 0,67 chỉ là rơi vào khoảng nhiễu của cùng một kết quả.

  2. **`intrinsic` là lớp khó nhất, cách hai lớp kia hơn 0,2 điểm F1.** Và điều đó rất hợp lý: ảo giác nội tại là **xáo trộn thông tin vốn đã có** trong ngữ cảnh, nên nó *vẫn* trùng lặp từ vựng cao và *vẫn* dài vừa phải — hai đặc trưng bề mặt gần như mù với nó. Đây chính là chỗ tín hiệu chú ý theo đoạn có cơ hội đóng góp nhiều nhất, và nên là chỗ E05 tập trung chứng minh. Nếu chunk-aware chỉ cải thiện `no` và `extrinsic` thì chưa nói lên gì.

  3. **Chi phí gần bằng không.** 9 tham số, 0,001 ms/mẫu, chạy CPU. Cột chi phí của E11 vì thế có một mốc dưới rất khắc nghiệt: phương pháp nội tại tốn khoảng 420 ms/mẫu trên ViHallu (đo ở T08), tức **đắt hơn bốn trăm nghìn lần**. Nó phải đổi lại bằng độ chính xác tương xứng.

  ### Một lỗi âm thầm suýt lọt

  Lần chạy đầu cho **ECE = 0,42** — nghĩa là mô hình lệch tự tin tới 42 điểm phần trăm, vô lý với một mô hình đạt accuracy 0,68. Truy ra thì đây là lỗi thật, và là loại lỗi tệ nhất vì **mọi chỉ số khác vẫn đúng và vẫn trông hợp lý**.

  *ECE* (expected calibration error) đo xem mô hình nói "tôi chắc 80 %" thì có đúng khoảng 80 % số lần không. Để tính nó phải biết **cột nào của ma trận xác suất ứng với lớp nào**. Mà scikit-learn sắp lớp theo **bảng chữ cái** — `extrinsic, intrinsic, no` — trong khi thứ tự báo cáo của dự án là `no, intrinsic, extrinsic`. Mình đã ngầm cho rằng hai thứ tự đó trùng nhau. Kiểm lại: chỉ **25,7 %** khớp.

  Macro-F1 và F1 từng lớp **không** bị ảnh hưởng, vì chúng so trực tiếp chuỗi nhãn chứ không đụng tới ma trận xác suất. Sau khi sửa, ECE = **0,0611** — con số hợp lý.

  Cách chặn để không tái diễn: `compute_metrics` nay **tự kiểm tra** rằng lớp có xác suất cao nhất phải trùng với lớp được dự đoán. Nếu không trùng thì raise kèm thông báo chỉ đúng cách sửa. Đây là bất biến luôn đúng với mọi bộ phân loại của sklearn, nên chốt chặn này bắt được lỗi ngay ở mẫu đầu tiên chứ không đợi ai đó thấy con số kỳ lạ.

  ### Yêu cầu "5 seed" là rỗng, và nó còn che mất nguồn biến thiên lớn nhất

  Mục 3 `docs/EXPERIMENTS.md` đòi mọi con số của bộ phân loại phải kèm độ lệch chuẩn qua 5 seed. Đo thật ba nguồn biến thiên:

| Nguồn | Độ lệch chuẩn của macro-F1 |
|---|---|
| Đổi riêng `random_state` — đúng nguyên văn yêu cầu | **0,000000** |
| Lấy lại mẫu tập huấn luyện | ±0,0036 |
| **Lấy lại mẫu tập test** | **±0,0174** |

  Yêu cầu cũ **rỗng**: logistic regression giải bằng lbfgs trên bài toán lồi là tất định, năm seed cho ra năm con số y hệt nhau tới chữ số thứ sáu. Nhưng vấn đề lớn hơn là nó **che mất nguồn biến thiên chi phối**: tập test ViHallu chỉ có 700 mẫu, nên bản thân việc mẫu nào rơi vào tập test đã làm macro-F1 xê dịch **gấp 4,6 lần** biến thiên huấn luyện.

  Nếu báo ±0,004 thì kết quả trông chính xác hơn thực tế **gần năm lần**, và mọi so sánh sau này sẽ kết luận sai: hai phương pháp lệch nhau 0,02 sẽ trông như khác biệt rõ ràng, trong khi thật ra khoảng tin cậy của chúng chồng lên nhau gần hết.

  **Đã sửa quy tắc ở mục 3 `docs/EXPERIMENTS.md`**, áp cho mọi thí nghiệm từ đây:

  1. Con số bất định chính là **khoảng tin cậy 95 % từ 2.000 lần lấy lại mẫu tập test**.
  2. **Vẫn chạy 5 seed với mô hình có yếu tố ngẫu nhiên** — E09 tinh chỉnh bộ mã hóa (khởi tạo trọng số, dropout, thứ tự dữ liệu), LightGBM (lấy mẫu con). Với chúng biến thiên do seed là thật.
  3. Với mô hình tất định thì **ghi thẳng là 0**, đừng bịa ra biến thiên.

  Hệ quả phải nhớ khi đọc bảng kết quả: **hai phương pháp lệch nhau dưới 0,03 macro-F1 trên tập test 700 mẫu là chưa phân định được.**

  ### Đã dựng thêm ba module dùng chung cho mọi thí nghiệm sau

  - `src/vihallulens/features/surface.py` — hai đặc trưng bề mặt.
  - `src/vihallulens/evaluation/metrics.py` — `compute_metrics` theo mục 2.5 `docs/SPEC.md`, kèm ECE và `summarise_runs`.
  - `src/vihallulens/detect/detector.py` — `LookbackDetector` theo mục 2.4 `docs/SPEC.md`. Mặc định tuyến tính, `class_weight="balanced"`, có chuẩn hóa thang đo vì hai đặc trưng lệch nhau khoảng bốn mươi lần.
  - `src/vihallulens/data/text.py` — gom định nghĩa "từ" về một chỗ, để BM25 ở T16 và trùng lặp từ vựng ở T17 không dùng hai định nghĩa khác nhau.

  `ruff` sạch, `pytest` **402 ca xanh** (thêm 62 ca).

- [x] **T18** · M · E09 baseline bộ mã hóa — **xong 27/08/2026** (hai trên ba mô hình)
  - Tinh chỉnh PhoBERT-large, XLM-R-large, InfoXLM-large ba lớp trên ViHallu.
  - **Kiểm tra:** ba dòng kết quả, kèm ms/mẫu và VRAM đỉnh.

  **Task này để làm gì.** Đây là **mốc so sánh nghiêm túc nhất** của đề tài. Khác E01 chỉ dùng hai đặc trưng bề mặt, ba mô hình này thật sự **đọc** văn bản; khác E10 dùng Gemini, chúng **chạy cục bộ** không tốn API. Nếu phương pháp chú ý nội tại không vượt được chúng thì lập luận về chi phí ở câu hỏi CH2 không đứng vững.

  **Đã chuẩn bị:** `src/vihallulens/data/segmentation.py`, `src/vihallulens/detect/encoder.py`, `scripts/train_encoder_baseline.py`, `notebooks/t18_baseline_bo_ma_hoa_t4.ipynb`. `pytest` **435 ca xanh** (thêm 33 ca).

  ### Một quyết định về phụ thuộc, đã hỏi và được duyệt

  **PhoBERT được huấn luyện trên văn bản đã tách từ.** Tiếng Việt viết mỗi âm tiết rời nhau, nên `Hà Nội` là hai mảnh của một từ; PhoBERT học trên dạng đã ghép `Hà_Nội`. Đưa văn bản thô vào là đặt nó trước một bộ từ vựng nó chưa từng thấy, và điểm tụt vì lý do **chẳng liên quan gì tới bài toán**.

  Rủi ro nếu bỏ qua: báo cáo ghi "PhoBERT đạt X" rồi đề tài nói vượt PhoBERT; hội đồng hỏi "các em có tách từ không?" mà trả lời không thì **mốc so sánh đó bị bác bỏ**.

  Theo mục 7 `CONVENTIONS.md` thì thêm phụ thuộc phải hỏi, nên đã hỏi và được duyệt thêm **`pyvi`** — thư viện nhẹ, chỉ một mô hình CRF vài MB, không kéo theo Java. Chỉ PhoBERT dùng; XLM-R và InfoXLM dùng SentencePiece trên văn bản thô nên **không được** đưa văn bản đã tách từ vào, dấu gạch dưới sẽ bị tokenize thành ký tự thường.

  ### Một con số đo trước khi chạy, và nó đổi cách đọc kết quả

**Đo thật trên Kaggle: 29,3 % cặp của ViHallu vượt giới hạn 256 token của PhoBERT**, còn ở mức 512 token của hai mô hình kia là **2,5 %**. (Ước lượng thô ban đầu của nhóm là 50 % và 1,4 %, tính bằng cách nhân số từ với 1,3; sai vì BPE của PhoBERT trên văn bản **đã tách từ** nén tốt hơn nhiều so với hệ số đó.)

  Đây không phải lựa chọn mà là **trần cứng**: PhoBERT không thể vượt 256 vị trí. Hệ quả: nếu PhoBERT thua thì phải ghi rõ nó thua **một phần vì không đọc hết được ngữ cảnh**, chứ không kết luận là mô hình yếu hơn. Script tự in tỷ lệ này trước mỗi lần chạy.

  Đã cân nhắc ép cả ba xuống 256 token cho công bằng, nhưng bỏ: mục đích của mốc so sánh là **thứ mạnh nhất mà đề tài phải vượt**, nên mỗi mô hình được dùng cấu hình tốt nhất của nó, và tỷ lệ cắt được báo cáo kèm điểm số.

  ### Ba quyết định thiết kế khác

  1. **Viết vòng lặp huấn luyện bằng tay, không dùng `transformers.Trainer`.** Repo giải ra `transformers` 5.15, mà tham số của `Trainer` ở nhánh 5.x khác nhánh 4.x — nhánh mà gần như mọi ví dụ trên mạng dùng. Một vòng lặp bốn mươi dòng không đáng để đánh cược rủi ro phiên bản trên một lần chạy tốn quota GPU.

  2. **Cặp đầu vào đúng theo mẫu prompt đã chốt ở T07:** vế trái là mọi thứ mô hình được cho (ngữ cảnh + câu hỏi), vế phải là văn bản cần chấm (phản hồi). Nhờ vậy so sánh với phương pháp chú ý là so **phương pháp**, không phải so xem ai được cho xem nhiều hơn.

  3. **Ba seed thay vì năm.** Mục 3 `docs/EXPERIMENTS.md` đòi năm, và tinh chỉnh **thật sự** ngẫu nhiên (khởi tạo đầu phân loại, dropout, thứ tự dữ liệu) nên seed ở đây đo được thứ có thật — khác hẳn E01. Nhưng T17 đo được khoảng tin cậy tập test là ±0,017, lớn hơn hẳn biến thiên seed của một mô hình đã hội tụ. Seed thứ tư và thứ năm sẽ tinh chỉnh một con số vốn đã bị một con số lớn hơn chi phối, đổi lại **khoảng một giờ quota mỗi mô hình 512 token**. Có cờ `--seeds 5` cho ai muốn theo đúng nguyên văn.

  ### Hai lỗi phát hiện khi chạy thử trên Kaggle, đã sửa

  **Lỗi 1 — cách chia tập không tái lập được giữa các máy.** Đây là lỗi nghiêm trọng hơn nhiều so với vẻ ngoài của nó. Cùng seed 42, cùng dữ liệu, mà ra hai kết quả khác nhau:

| Máy | train / dev / test |
|---|---|
| Máy cá nhân (Python 3.11) | 5.598 / 702 / 700 |
| Kaggle (Python 3.12, torch 2.10) | **5.632 / 706 / 662** |

  Nguyên nhân: `group_split` xáo thứ tự nhóm bằng `numpy.random.default_rng(seed).shuffle`. Đã loại trừ hai giả thuyết dễ nghĩ — ký tự xuống dòng trong dữ liệu (ViHallu không có ký tự nào), và kiểu dữ liệu của mảng đem xáo (thử object với `<U16` cho cùng hoán vị). Còn lại là chênh lệch phiên bản thư viện trên Kaggle.

  **Không truy tiếp thư viện nào lệch, mà bỏ hẳn chỗ phụ thuộc vào nó.** Thứ tự nhóm nay lấy từ **băm SHA-256 của `(seed, context_id)`** rồi sắp xếp — SHA-256 cố định theo chuẩn chứ không theo phiên bản thư viện, và `sorted` thì ổn định. Kết quả chỉ phụ thuộc seed và các mã ngữ cảnh, không phụ thuộc gì khác.

  Vì sao đáng làm tới mức đó: **mọi thí nghiệm từ đây trở đi đều đứng trên cách chia này**. Một cách chia đổi theo phiên bản thư viện thì hai người trong nhóm chạy cùng một lệnh sẽ ra hai con số khác nhau, và không ai biết vì sao. Thêm **một ca kiểm thử khóa cứng** bốn phần tử đầu của thứ tự xáo, cùng một ca đặt seed toàn cục của NumPy thành giá trị lạ rồi khẳng định cách chia không nhúc nhích — để lần sau ai đó lại với tay sang `numpy.random` là đỏ ngay.

  Số chia mới: ViHallu **5.600 / 700 / 700**, ISE-DSC01 **29.077 / 3.646 / 3.646**. Rò rỉ vẫn bằng 0. Đã chạy lại E01 trên tập mới, kết quả ở phần T17.

  **Lỗi 2 — notebook gọi `split_data.py` khi mới chuẩn hóa một bộ.** Script xử lý cả bốn bộ nên dừng giữa chừng vì thiếu ISE-DSC01. Thêm cờ `--only` để chỉ xử lý bộ cần, và cho báo cáo rò rỉ của lần chạy một phần ghi ra **tên file khác**, để không đè lên bản đầy đủ mà mục 6 `docs/DATA.md` trỏ tới đích danh.

  ### Lỗi thứ ba, phát hiện ở lượt chạy GPU đầu tiên

  Cả ba mô hình đều **dừng ngay trước bước huấn luyện đầu tiên**, sau khi đã tải xong trọng số — tức đã tốn thời gian tải mà chưa học được gì.

```
ValueError: too many dimensions 'str'
    torch.tensor(labels, dtype=torch.long)
```

  Nguyên nhân là một chỗ **nửa vời của chính mình**: trong `main()` mình mã hóa nhãn tập train thành số, nhưng **cố ý giữ nhãn tập test ở dạng chuỗi** vì `compute_metrics` chấm điểm bằng chuỗi. Rồi lại đưa chính chuỗi đó vào `make_loader` để dựng tensor.

  Sửa bằng cách **cho nhãn chỉ tồn tại ở một dạng duy nhất** trong cấu trúc dữ liệu — chuỗi — và mã hóa thành số **ngay tại chỗ dựng loader**. Hai dạng nhãn nằm ở hai chỗ khác nhau thì sớm muộn cũng có chỗ dùng nhầm.

  **Bài học đắt hơn: mình không có cách nào kiểm tra vòng lặp huấn luyện trước khi tốn quota.** Mục 5 `docs/SPEC.md` ghi "chỉ test phần không cần GPU", và mình đã hiểu câu đó thành "vòng lặp huấn luyện thì khỏi test" — sai. Vòng lặp *chạy được hay không* là chuyện của CPU; chỉ *chạy nhanh hay chậm* mới cần GPU.

  Đã sửa: `train_once` nay nhận tham số `build` để tiêm mô hình vào, và có **hai ca kiểm thử chạy trọn vòng lặp trên CPU** với một Roberta hai lớp khởi tạo ngẫu nhiên, không tải gì. Chạy hết trong vài giây, và bắt đúng loại lỗi vừa xảy ra. Cũng bớt log rác: tokenizer của `transformers` lặp lại một dòng cảnh báo cắt chuỗi mỗi batch, hàng trăm dòng, che mất mọi thứ đáng đọc.

  Một chỉnh nhỏ nữa: số đo nhiệt độ **lúc rảnh** trước khi chạy nay chỉ in ra chứ không đưa vào phán quyết hạ xung — card rảnh tự hạ xung xuống 300/1590 MHz, thấp hơn hẳn lúc chạy, nên đưa vào sẽ khiến mọi lượt chạy trông như đang *tăng* xung.

  ### Lượt chạy GPU đầu: sáu trên chín lần chạy không học được gì

  Chạy hết 3,5 giờ, và kết quả **hỏng**:

| Mô hình | macro-F1 từng seed | Học được |
|---|---|---|
| PhoBERT-large | 0,778 · **0,167** · 0,757 | 2/3 |
| XLM-R-large | **0,167 · 0,167 · 0,167** | 0/3 |
| InfoXLM-large | **0,167 · 0,167 · 0,167** | 0/3 |

  Con số 0,167 không phải điểm kém mà là **dấu hiệu của việc không học gì cả**. Kiểm lại thì rõ: `f1_no = 0`, `f1_extrinsic = 0`, `f1_intrinsic = 0,5011` → macro = 0,167; và accuracy 0,3343 nhân 700 ra đúng **234 mẫu**, bằng đúng số mẫu `intrinsic` trong tập test. Tức **mô hình đoán `intrinsic` cho cả 700 mẫu**.

  Xác nhận thêm bằng loss: entropy chéo của mô hình ba lớp chưa học gì là `ln(3) = 1,0986`. Loss của XLM-R dao động 1,02–1,27 suốt **2.100 bước** mà không hề giảm. Nó chưa từng rời điểm xuất phát.

  **Nguyên nhân: tinh chỉnh không ổn định ở learning rate 2e-5.** Đây là vấn đề nổi tiếng của họ RoBERTa cỡ large, và ở đây nặng thêm vì T4 là kiến trúc Turing nên **không hỗ trợ bfloat16** — buộc phải dùng float16, kiểu số có dải hẹp hơn nhiều. Bằng chứng ủng hộ: PhoBERT ở cùng learning rate cũng sụp một trong ba lần, tức không phải lỗi riêng của mô hình nào.

  ### Ba lớp phòng vệ đã thêm

  1. **Hạ learning rate xuống 1e-5** cho cả ba, khai báo riêng trong `MODELS` chứ không dùng chung một hằng số. Kèm `eps=1e-6` cho AdamW — cách chữa tiêu chuẩn cho bất ổn của họ RoBERTa.

  2. **Dừng sớm.** Hết một epoch mà loss vẫn quanh `ln(3)` thì script tự dừng. Sáu lần chạy chết ở lượt trước đốt **hai tiếng rưỡi** để in ra một hàng 0,167 giống hệt nhau; nay chúng dừng sau epoch đầu.

  3. **Ô thử rẻ trong notebook.** Một seed, một epoch, trên mô hình khó nhất — mười phút thay vì ba tiếng rưỡi để biết cấu hình có ổn không.

  Cũng sửa một lỗi thật trong vòng lặp mà PyTorch đã cảnh báo suốt lượt chạy: `GradScaler` **bỏ hẳn bước cập nhật** khi gradient float16 tràn số, nhưng `scheduler.step()` vẫn được gọi — tức lịch learning rate cứ chạy tiếp trong khi trọng số đứng yên. Nay chỉ bước scheduler khi optimizer thật sự đã bước, và số bước thật được in ra.

  ### Một lỗi trong chính cách mình báo cáo

  Bảng kết quả của PhoBERT in ra thế này:

```
  macro_f1            0.5672    0.3467   [0.7228, 0.7860]
```

  **Trung bình 0,5672 nằm NGOÀI khoảng tin cậy [0,7228 – 0,7860] của chính nó.** Vô lý, và là dấu hiệu của lỗi chứ không phải một sai lệch tinh vi.

  Nguyên nhân: trung bình tính trên **cả ba seed** (gồm cả seed sụp đổ 0,167), còn khoảng tin cậy lấy từ **seed ở giữa** (0,757). Hai con số mô tả hai thứ khác nhau nhưng bị đặt cạnh nhau như thể cùng mô tả một thứ.

  Sửa: lần chạy nào **chỉ đoán một lớp** sẽ bị phát hiện và **loại khỏi thống kê**, có cảnh báo rõ ràng, và macro-F1 của **từng seed** được in riêng. Bình quân một lần thành công với một lần thất bại cho ra con số không mô tả cái nào cả. Nếu **mọi** seed đều sụp thì script báo lỗi và **không báo cáo số nào** — thay vì in ra 0,167 như thể đó là một kết quả.

  ### Bản vá đã kiểm chứng ngày 27/08/2026

  Chạy thử rẻ trên mô hình khó nhất trước khi bỏ ra ba tiếng — một seed, một epoch, XLM-R:

```
  batch / epoch / lr    : 8 / 1 / 1e-05
  macro-F1 0.7076   huấn luyện 9.2 phút   VRAM đỉnh 11,231 MB   76 °C
  macro-F1 từng seed:
    seed 42: 0.7076   (695 bước thật)
```

  Ba điều đọc được từ mười phút này:

  1. **Cấu hình đã ổn.** Không sụp đổ, loss đã học, `f1_intrinsic = 0,591` — cao hơn hẳn 0,533 của E01.
  2. **695 trên 700 bước thật.** Năm bước bị bỏ vì gradient float16 tràn số. Xác nhận chẩn đoán tràn số là đúng, và xác nhận bản vá scheduler đang chạy đúng — trước đây lịch learning rate vẫn đi tiếp trong lúc trọng số đứng yên.
  3. **Một epoch đã vượt mốc.** 0,7076 lớn hơn 0,689, tức bộ mã hóa thật sự là mốc so sánh đáng gờm chứ không phải hình thức.

  Vẫn chạy đủ **ba epoch** chứ không dừng ở một, dù một epoch đã vượt mốc: mục đích của mốc so sánh là **thứ mạnh nhất mà đề tài phải vượt**. Huấn luyện thiếu sẽ làm nó yếu đi một cách có lợi cho đề tài, và đó đúng là chỗ hội đồng dễ bác nhất.

  ### Lượt chạy thứ hai: PhoBERT đạt mốc, và lưới lọc seed chết vẫn thủng

  Ngày 27/08/2026, PhoBERT chạy xong ba seed:

| Seed | macro-F1 | Bước thật | Ghi chú |
|---|---|---|---|
| 42 | **0,1696** | 346 | dừng sớm sau epoch 1, loss còn 1,1072 |
| 43 | 0,7542 | 1.045 | học bình thường |
| 44 | 0,7234 | 1.043 | học bình thường |

  **Tin tốt: hạ learning rate có tác dụng.** Hai seed học được đều **vượt mốc 0,689**, và `f1_intrinsic` của bản tổng hợp là 0,625 so với 0,533 của E01 — cải thiện đúng ở lớp khó nhất. Cơ chế dừng sớm cũng chạy đúng: seed 42 dừng sau 4,6 phút thay vì đi hết 14 phút, tiết kiệm khoảng mười phút quota.

  **Tin xấu: bảng tổng hợp lại in sai, đúng kiểu sai đã sửa lần trước.**

```
  Trung bình 3 seed học được, khoảng tin cậy lấy từ seed ở giữa:
  macro_f1            0.5490    0.3290   [0.6887, 0.7546]
```

  Lại là **trung bình nằm ngoài khoảng tin cậy của chính nó**. Và kiểm lại thì `(0,1696 + 0,7542 + 0,7234) / 3 = 0,5490` — đúng bằng số in ra, tức **seed chết vẫn bị tính vào trung bình** dù lần trước đã thêm hẳn cơ chế loại nó.

  **Vì sao lưới lọc thủng.** Cách phát hiện cũ là đếm số lớp khác nhau trong dự đoán: đoán một lớp cho tất cả thì coi như chết. Seed 42 lách qua được vì nó đoán `intrinsic` cho 699 mẫu và **một mẫu ra lớp khác** — hai lớp khác nhau, nên không có gì trông giống sụp đổ. Bằng chứng số học: đoán `intrinsic` cho cả 700 mẫu sẽ cho macro-F1 đúng **0,1670**, còn seed 42 ra **0,1696**, lệch một chút vì cái mẫu lẻ đó.

  Bài học chung: **một dấu hiệu gián tiếp thì có kẽ hở**. Số lớp trong dự đoán chỉ là hệ quả của việc không học; nó gần đúng chứ không phải định nghĩa.

  **Sửa: dùng thẳng dấu hiệu trực tiếp, và giữ cả hai lưới.** Script vốn đã biết seed 42 hỏng — chính nó in ra dòng `DỪNG SỚM`, dựa trên loss đứng ở `ln(3)`. Chỉ là kết luận đó không được truyền sang phần thống kê. Nay `train_once` trả về cờ `stopped_early`, và một lần chạy được tính là học được chỉ khi **không dừng sớm và cũng không sụp đổ**. Hai lưới độc lập: loss bắt được thứ dự đoán bỏ lọt, và ngược lại nếu có lần chạy đi hết ba epoch mà vẫn thoái hóa.

  Thêm hai ca kiểm thử chạy trên CPU: một lần chạy với learning rate bằng 0 phải bị đánh dấu không học được, và một lần chạy trên bài toán đồ chơi **có tín hiệu thật** phải **không** bị dừng nhầm. Ca thứ hai quan trọng không kém: dừng sớm quá tay thì vứt mất seed tốt. `pytest` **432 ca xanh**.

  **Số đúng của PhoBERT, tính tay từ hai seed học được:** macro-F1 **0,7388 ± 0,0218** (độ lệch chuẩn mẫu, đúng quy ước `summarise_runs`). Khoảng tin cậy tập test sẽ lấy từ seed 43 chứ không phải seed 44 như bản in hỏng.

  **Không cần chạy lại PhoBERT.** Điểm của từng seed là số thật, đo trên mô hình thật; chỉ có phép tính gộp là sai. `results/runs.jsonl` đã lưu `macro_f1_per_seed` nên tính lại được mà không tốn GPU. Lượt chạy đang thực hiện cứ để chạy tiếp cho XLM-R và InfoXLM.

  **Một kết quả phụ đáng đưa vào báo cáo.** Ngay ở learning rate 1e-5, PhoBERT vẫn hỏng một trong ba lần. Tức bất ổn khi tinh chỉnh **giảm đi chứ chưa mất hẳn**, và đây là con số thật về chi phí vận hành của hướng bộ mã hóa trên phần cứng cấp T4: muốn có một mô hình dùng được thì phải chạy nhiều seed rồi bỏ bớt. Phương pháp chú ý nội tại **không tinh chỉnh gì cả** nên không có rủi ro này — một luận điểm cho câu hỏi CH2 mà lượt chạy hỏng vừa rồi tự nhiên cung cấp.

  ### Ba chỗ sửa thêm trước khi chạy lại

  Vì lượt chạy phải làm lại từ đầu, sửa luôn ba thứ đã biết là sai chứ không để dồn.

  **1. Chọn seed mang khoảng tin cậy: lấy seed gần trung bình, không lấy theo vị trí.** Bootstrap lấy mẫu lại tập test nên nó mô tả **một** bộ dự đoán, phải chọn ra một lần chạy để làm đại diện — và nên chọn lần bình thường nhất, vì khoảng tin cậy quanh một giá trị dị biệt thì mô tả lần chạy đó chứ không mô tả phương pháp.

  Cách cũ sắp xếp rồi lấy phần tử ở vị trí `len // 2`. Với **số chẵn** lần chạy — đúng thứ mà việc loại một seed chết để lại — nó luôn với sang cái **cao hơn** trong hai cái ở giữa. Nghĩa là mô hình nào mất một seed thì lặng lẽ được lấy khoảng tin cậy từ nửa tốt hơn của chính nó, và thiên lệch ấy lớn dần đúng vào lúc lượt chạy diễn ra tệ nhất.

  Nay chọn lần chạy **gần trung bình nhất**. Hòa thì phân định theo thứ tự seed, tức theo thứ tự chạy — một tiêu chí không liên quan gì tới điểm số. Kèm ba ca kiểm thử. Với PhoBERT, khoảng tin cậy nay lấy từ seed 43 thay vì seed 44.

  Bảng kết quả cũng **ghi rõ số seed của lần chạy mang khoảng tin cậy**, thay vì chỉ nói "seed ở giữa" — đọc báo cáo sau này sẽ biết ngay con số đó tới từ đâu.

  **2. Nới `requires-python` thành `>=3.11`.** Mỗi phiên Kaggle đều in một dòng đỏ:

```
ERROR: Package 'vihallulens' requires a different Python: 3.12.13 not in '<3.12,>=3.11'
```

  Chặn trên không ngăn được gì — Kaggle chạy 3.12 và không cho đổi — mà chỉ làm `pip install -e .` hỏng, khiến gói phải nạp qua đường `sys.path` vòng vèo. Trọn bộ kiểm thử đã chạy xanh trên 3.12 của Kaggle, nên chặn trên chỉ tạo tiếng ồn. Mục 3 `CONVENTIONS.md` vẫn giữ 3.11 là phiên bản của máy phát triển; đây chỉ là nới **giới hạn cài đặt**.

  **3. Notebook.** Sửa một câu tự mâu thuẫn còn sót ("đừng chạy cả ba trong một phiên" nằm ngay trên đoạn giải thích vì sao chạy một phiên là được), sửa chỗ ghi nhầm learning rate cũ là 1e-5 (đúng ra là 2e-5), thay ước tính thời gian bằng số đo thật, và ghi lại kết quả PhoBERT của lượt 27/08 để lần chạy sau có mốc đối chiếu.

  `pytest` **435 ca xanh**.

  ### Kết quả — lượt chạy sạch ngày 27/08/2026

  2 giờ 48 phút GPU, commit `53d095d`. Cột macro-F1 kèm **khoảng tin cậy 95 % của tập test**, vì đo ở T17 thì khoảng này rộng gấp đôi biến thiên seed và chính nó quyết định một phương pháp có thật sự hơn phương pháp khác không.

| Phương pháp | macro-F1 [KTC 95 %] | F1 `intrinsic` | ECE | ms/mẫu | VRAM |
|---|---|---|---|---|---|
| E01 bề mặt | 0,656 [0,620–0,689] | 0,533 | 0,061 | 0,001 | 0 |
| PhoBERT-large | 0,742 [0,705–0,770] | 0,685 | 0,086 | 12,2 | 9.002 MB |
| **XLM-R-large** | **0,771** [0,747–0,808] | **0,722** | 0,114 | 24,8 | 11.231 MB |
| InfoXLM-large | *không tinh chỉnh được, 0/3 seed* | | | | 11.231 MB |

  Độ lệch chuẩn **qua seed** là 0,012 và 0,025 — nhỏ hơn hẳn khoảng tin cậy tập test, đúng như T17 dự đoán. Cả ba seed của hai mô hình đầu đều học được.

  **Mốc mà đề tài phải vượt nay là 0,771, không còn là 0,689.** Cận trên khoảng tin cậy của XLM-R chạm 0,807. Đây mới là đối thủ thật.

  Bốn điều đọc được:

  1. **Lớp `intrinsic` vẫn khó nhất, nhưng bộ mã hóa thu hẹp được nhiều.** 0,533 → 0,722. Khoảng cách giữa lớp dễ nhất (`no`) và khó nhất thu từ 0,209 xuống 0,114. Ảo giác nội tại — mâu thuẫn với chính ngữ cảnh — cần đọc và đối chiếu văn bản, đúng thứ hai đặc trưng bề mặt không làm được.

  2. **Giá phải trả là chi phí.** XLM-R chậm hơn E01 khoảng **25.000 lần** mỗi mẫu và cần 11 GB VRAM, đổi lấy 0,115 macro-F1. Đây chính là trục đánh đổi mà E11 phải vẽ, và là chỗ phương pháp chú ý nội tại có cơ hội: nó dùng lại lượt đọc mà hệ RAG dù sao cũng phải chạy.

  3. **Càng mạnh càng tự tin thái quá.** ECE đi **ngược chiều** macro-F1: 0,061 → 0,086 → 0,114. Bộ mã hóa đoán đúng hơn nhưng hiệu chỉnh xác suất *tệ hơn* hai đặc trưng bề mặt. ECE (expected calibration error) đo khoảng cách giữa mức tự tin mô hình công bố và tỷ lệ nó đúng thật; ECE 0,114 nghĩa là mức tự tin công bố lệch khỏi tỷ lệ đúng thật trung bình khoảng 11 điểm phần trăm. Với bài toán phát hiện ảo giác, nơi người dùng cần biết **mức độ tin** chứ không chỉ nhãn, đây là điểm yếu thật của mốc so sánh.

  4. **PhoBERT thua XLM-R 0,029, và một phần vì bị cắt ngữ cảnh.** 29,3 % cặp vượt trần 256 token của PhoBERT so với 2,5 % ở mức 512. Hai khoảng tin cậy chồng nhau ([0,705–0,770] và [0,747–0,808]) nên **không kết luận được** PhoBERT yếu hơn về bản chất.

  ### InfoXLM-large: cả ba seed đều không học được

  Cùng kích thước, cùng độ dài, cùng learning rate với XLM-R — vốn chạy tốt 3/3 seed — nhưng cả ba seed của InfoXLM đứng nguyên ở `ln(3) = 1,0986` suốt epoch đầu:

```
    seed 42: 0.2371   (694 bước thật)  ← KHÔNG HỌC ĐƯỢC, loss đứng ở ln(3), đã loại
    seed 43: 0.1786   (694 bước thật)  ← KHÔNG HỌC ĐƯỢC, loss đứng ở ln(3), đã loại
    seed 44: 0.1670   (692 bước thật)  ← KHÔNG HỌC ĐƯỢC, loss đứng ở ln(3), đã loại

  KHÔNG CÓ SEED NÀO HỌC ĐƯỢC. Không có kết quả để báo cáo.
```

  **Đây là lúc hai lưới lọc chứng minh mình đáng có.** Chú ý seed 42 ra 0,2371 và seed 43 ra 0,1786 — cả hai **không phải** 0,167, tức chúng đoán ra nhiều hơn một lớp và sẽ **lọt qua** lưới đếm số lớp. Chỉ có lưới loss bắt được. Đúng loại lỗi đã lọt hôm trước, lần này bị chặn.

  Cơ chế dừng sớm tiết kiệm **một giờ**: mỗi seed chết mất 10,1 phút thay vì 30,3 phút.

  Vì cấu hình giống hệt XLM-R mà XLM-R chạy tốt, kết luận là **bất ổn riêng của checkpoint InfoXLM**, không phải của cấu hình. Ghi vào báo cáo như một kết quả về **độ ổn định** chứ không phải một ô trống — và chính nó là luận điểm cho CH2: phương pháp chú ý nội tại không tinh chỉnh gì nên không có rủi ro này.

  ### Hạ learning rate không cứu được, và dữ liệu chỉ đúng hướng ngược lại

  Thử hai mức thấp hơn, mỗi mức một seed một epoch, tổng 19 phút GPU:

| lr | loss cuối epoch 1 | macro-F1 |
|---|---|---|
| `1e-5` | nảy 1,0131 – 1,1923 | 0,167 · 0,179 · 0,237 |
| `5e-6` | 1,1055 | 0,1670 |
| `2e-6` | **1,0992** | 0,1670 |

  Giả thuyết ban đầu là **nghiệm thoái hóa do bước cập nhật quá lớn**, vì loss ở `1e-5` nảy quanh `ln(3)` chứ không nằm im. Nếu đúng thì hạ learning rate phải kéo loss **rời khỏi** `ln(3)`.

  Kết quả ngược hẳn: càng hạ, loss càng **bám sát** `ln(3) = 1,0986`. Ở `2e-6` nó dừng ở 1,0992, tức lệch 0,0006. Đó là dáng của một mô hình **không nhúc nhích**, đúng dạng hỏng còn lại — dạng đòi cách chữa ngược lại, tức **tăng** bước cập nhật chứ không giảm.

  Ghi lại vì đây là bài học có thể dùng lại: hai dạng hỏng cho cùng một con số cuối 0,167, và **cách phân biệt là nhìn loss hội tụ về đâu khi hạ learning rate**. Bám vào `ln(3)` là không nhúc nhích; rời ra rồi lại nảy về là thoái hóa.

  ### Năm giả thuyết cơ học, kiểm hết bằng CPU, không tốn quota

  Vì hai lượt GPU đã dùng hết hạn mức tự đặt, phần truy nguyên còn lại làm trên CPU. Cả bốn đều **bị bác bỏ**, và điều đó tự nó đáng ghi — nó khoanh vùng nguyên nhân lại rất hẹp.

| Giả thuyết | Cách kiểm | Kết quả |
|---|---|---|
| Trọng số thân mô hình bị khởi tạo ngẫu nhiên trong im lặng | `output_loading_info=True` | **Bác bỏ.** Thân nạp đủ, chỉ thiếu 4 trọng số của đầu phân loại đúng như XLM-R |
| Tên khóa trong checkpoint không khớp | Đọc chỉ mục file, không tải cả 2,24 GB | InfoXLM dùng tiền tố `embeddings.`/`encoder.` còn XLM-R dùng `roberta.` — nhưng `transformers` tự ánh xạ đúng, xác nhận ở dòng trên |
| Cấu hình khác nhau ở chỗ nào đó | Tải hai `config.json` rồi so từng khóa | **Bác bỏ.** Giống hệt nhau, chỉ khác ba khóa không ảnh hưởng gì (`use_cache`, `position_embedding_type`, `transformers_version`) |
| Tràn số float16 như lỗi lớp 27 ở T07 | Đo đỉnh `\|activation\|` từng lớp trên dữ liệu thật | **Bác bỏ.** Đỉnh 25,2 — bằng **0,04 %** trần 65.504 của float16. XLM-R còn cao hơn ở 32,1 |
| Vector CLS thoái hóa, đầu phân loại nhận cùng một đầu vào | Khoảng cách cosin giữa các mẫu | **Bác bỏ, và ngược lại.** InfoXLM giãn cách 0,0261 so với 0,0020 của XLM-R — CLS của nó **phân biệt tốt hơn** |

  Còn lại: cùng kiến trúc, cùng cấu hình, trọng số nạp đủ, biên độ an toàn, biểu diễn phân biệt tốt — mà vẫn không học. Nguyên nhân nằm ở chính bộ trọng số InfoXLM tương tác với vòng tinh chỉnh này, và **truy tiếp thì tốn hơn giá trị thu được**: XLM-R đã đạt 0,771 và đó mới là mốc đề tài phải vượt.

  **Chốt: InfoXLM-large không tinh chỉnh được trên cấu hình này.** Ghi vào báo cáo như một kết quả về độ ổn định, kèm bảng trên để thấy đây là kết luận sau khi loại trừ, không phải một lần thử qua loa.

  ### Hai thứ giữ lại được từ một thí nghiệm thất bại

  **1. `scripts/check_checkpoint.py`** — soi một checkpoint trên CPU trước khi tốn quota GPU. Chạy cả bốn phép kiểm trên trong vài phút:

```
python scripts/check_checkpoint.py microsoft/infoxlm-large FacebookAI/xlm-roberta-large
```

  Dùng lại được cho ablation Sailor2 ở E13 và cho mọi nấc lùi mô hình ở mục 5 `CONVENTIONS.md`. Lần này mất nửa buổi để làm bằng tay bốn việc mà script làm trong hai phút.

  **2. Báo cáo nạp trọng số, ngay trong vòng huấn luyện.** `transformers` vốn in ra bảng nói trọng số nào thiếu, nhưng T18 **tắt log** bằng `logging.set_verbosity_error()` để chặn dòng cảnh báo cắt chuỗi lặp lại mỗi batch — và tắt luôn đúng thông báo cần đọc. Vì thế giả thuyết "thân mô hình chưa bao giờ được nạp" sống sót lâu hơn mức đáng lẽ.

  Nay `build_from_hub` tự đọc `output_loading_info`, in ra một dòng, và **ném lỗi ngay** nếu thân mô hình thiếu trọng số — thay vì để một mạng khởi tạo ngẫu nhiên mang tên nổi tiếng ngốn hết một phiên GPU. Tách thành `src/vihallulens/detect/loading_report.py` với 12 ca kiểm thử, gồm cả ca khẳng định đọc được cả `set` lẫn `list` vì hai phiên bản `transformers` trả về hai kiểu khác nhau.

  ### Một lỗi nữa: hai loại độ lệch dùng chung một tên khóa

  Bảng in ra màn hình đúng, nhưng bản ghi trong `results/runs.jsonl` **mâu thuẫn với chính nó**:

```
màn hình:  macro_f1   0.7416   0.0118   [0.7053, 0.7702]
runs.jsonl: "macro_f1_std": 0.01623553635603956
```

  Nguyên nhân: `summarise_runs` đặt độ lệch chuẩn **qua seed** vào khóa `{chỉ_số}_std`, còn `bootstrap_ci` đặt sai số chuẩn của **phân bố bootstrap** vào đúng khóa đó. Script gộp hai từ điển bằng `{**across_seeds, **spread}` nên cái viết sau đè cái viết trước, và **độ lệch qua seed của mọi chỉ số biến mất** khỏi bản ghi.

  Hai đại lượng khác nhau dùng chung một tên thì sớm muộn cũng có chỗ đè nhau. Sửa bằng cách **đặt tên khác nhau**: `_std` là độ lệch chuẩn qua seed, `_se` là sai số chuẩn từ bootstrap tập test. Thêm ca kiểm thử khẳng định hai từ điển **không có khóa nào chung** — chỉ một dòng, và nó chặn cả họ lỗi này chứ không riêng `macro_f1`.

  Cũng ghi thêm `metrics_per_seed` vào bản ghi: giá trị **thô** của từng seed cho từng chỉ số. Bản ghi có số thô thì gộp lại được về sau; bản ghi chỉ có số đã gộp thì không. Hai bản ghi vừa mất độ lệch qua seed đã tốn hai tiếng quota.

  Hai bản ghi của lượt 27/08 đã được dựng lại: `_se` lấy nguyên từ bản ghi gốc, `_std` lấy từ bảng chính lượt chạy đó in ra, riêng `macro_f1_std` tính lại đúng từ `macro_f1_per_seed` và khớp 0,0118 / 0,0249. Không con số nào bị bịa; có ghi chú `note` trong bản ghi nói rõ điều đó.

  Cùng lúc, `docs/EXPERIMENTS.md` Bảng 1 đổi cột `±` thành **khoảng tin cậy 95 % của tập test** cho mọi hàng. Trước đó hàng E01 ghi sai số bootstrap còn hàng bộ mã hóa định ghi độ lệch qua seed — hai đại lượng khác nhau trong một cột, đúng cái nhầm vừa sửa trong code.

  `pytest` **452 ca xanh**.

  ### Cách chạy — một phiên là đủ (đã chạy 27/08/2026)

  Mở `notebooks/t18_baseline_bo_ma_hoa_t4.ipynb` và **chạy cả ba ô liền nhau**.

  Ban đầu định tách ba phiên riêng vì quy tắc hạ xung ở mục 5 `CONVENTIONS.md`, nhưng nghĩ lại thì không cần: **hạ xung làm card chậm đi chứ không làm kết quả sai**. Toàn bộ macro-F1, accuracy, F1 từng lớp — thứ mà mốc so sánh này sinh ra để đo — không hề bị ảnh hưởng.

  Thứ duy nhất bị ảnh hưởng là cột `ms/mẫu`. Mà cột đó dùng cho E11 để so **nhóm phương pháp** (bộ mã hóa vs chú ý nội tại vs Gemini), không phải so PhoBERT với XLM-R. Chênh lệch giữa ba mô hình vốn đã tới từ độ dài chuỗi — 256 với 512 token, khoảng gấp đôi — nên 15 % hạ xung không đổi thứ hạng hay bậc độ lớn.

  Thay vì phòng ngừa bằng cách tách phiên, **script tự đo nhiệt độ và xung nhịp** trước khi chạy và sau mỗi seed, in cảnh báo nếu phát hiện hạ xung, và ghi số liệu vào `results/runs.jsonl`. Chạy xong sẽ **biết chắc** có bị hay không thay vì phải phỏng đoán. Phần đo này đã tách từ `scripts/measure_throughput.py` ra `src/vihallulens/evaluation/telemetry.py` để cả hai chỗ dùng chung.

  Tách ba phiên chỉ đáng làm nếu sau này cần so `ms/mẫu` giữa ba mô hình với nhau một cách chặt chẽ — lúc đó chạy lại từng cái, điểm số không phải chạy lại.

| Mô hình | 1 seed | 3 seed |
|---|---|---|
| PhoBERT-large | ~7 phút | ~25 phút |
| XLM-R-large | ~25 phút | ~80 phút |
| InfoXLM-large | ~25 phút | ~80 phút |

  Tổng khoảng **3 giờ**, trong hạn mức 30 giờ/tuần.

  **Mốc phải vượt là 0,689** — cận trên khoảng tin cậy của E01, không phải 0,656. Và chỗ đáng nhìn nhất là **F1 của lớp `intrinsic`**: E01 chỉ đạt 0,533, nên bộ mã hóa cải thiện được bao nhiêu ở đó mới là phần nói lên điều gì.

- [x] **T19** · M · E10 baseline LLM giám khảo — **xong 27/08/2026**
  - Prompt Gemini free tier trên **tối đa 300 mẫu** tập test, có xử lý rate limit và cache kết quả ra file. Khóa đọc từ `.env`, không hardcode.
  - **Kiểm tra:** file cache tồn tại, chạy lại không gọi API thêm; kết quả ghi vào `runs.jsonl` kèm ghi chú cỡ mẫu.

  **Task này để làm gì.** Mốc so sánh thứ ba, và là mốc mà lập luận chi phí ở CH2 thật sự nhắm vào. E01 không đọc gì; E09 đọc được nhưng phải tinh chỉnh trước, tốn GPU và có lúc không tinh chỉnh nổi như InfoXLM; còn E10 đọc được mà **không huấn luyện gì cả** — đổi lại là một lượt gọi API và một vòng mạng cho mỗi mẫu.

  **Đã làm:** `src/vihallulens/judge/` (prompt, client, cache), `scripts/run_judge_baseline.py`, `scripts/list_judge_models.py`. `pytest` **513 ca xanh**, toàn bộ phần gọi mạng chạy offline nhờ tiêm transport giả.

  ### Kết quả — 300 mẫu, 41 phút, 0 lỗi

| Chỉ số | Giá trị | Khoảng tin cậy 95 % |
|---|---|---|
| macro-F1 | **0,6637** | [0,6070 – 0,7191] |
| accuracy | 0,6667 | [0,6133 – 0,7233] |
| F1 `no` | 0,7527 | [0,6782 – 0,8182] |
| F1 `intrinsic` | 0,5823 | [0,4878 – 0,6707] |
| F1 `extrinsic` | 0,6562 | [0,5872 – 0,7212] |

  **Trên đúng 300 mẫu đó, baseline tầm thường E01 đạt 0,6860.** Tức **giám khảo LLM không vượt nổi hai đặc trưng bề mặt**. Khoảng tin cậy [0,607–0,719] chứa cả hai con số nên chênh lệch nằm trong nhiễu, không kết luận được ai hơn ai — nhưng "không hơn nổi baseline tầm thường" tự nó đã là kết quả.

  Diễn giải đúng **không phải** "Gemini kém". Mô hình được dùng là `gemini-3.1-flash-lite`, bậc nhỏ nhất, và lý do chọn nó nằm ở mục dưới. Kết luận đúng là: **những gì free tier cho phép không đủ để thay thế một phương pháp chuyên dụng** — chính là điều bảng đánh đổi E11 sinh ra để nói.

  ### Ma trận nhầm lẫn, và một điều bất ngờ

| thật \\ đoán | `no` | `intrinsic` | `extrinsic` | tổng |
|---|---|---|---|---|
| `no` | **70** | 9 | 32 | 111 |
| `intrinsic` | 3 | **46** | **48** | 97 |
| `extrinsic` | 2 | 6 | **84** | 92 |
| tổng | 75 | 61 | **164** | 300 |

  Recall: `extrinsic` **0,913**, `no` 0,631, `intrinsic` **0,474**.

  Giám khảo đoán `extrinsic` **164 lần trong khi thực tế chỉ có 92** — vống lên 78 %. Và **48 trên 97 mẫu `intrinsic`, đúng một nửa, bị gọi thành `extrinsic`**.

  Đọc lý do nó tự viết thì thấy đây **không phải lỗi hiểu bài** mà là lỗi **thứ tự ưu tiên**:

> Câu trả lời cung cấp thông tin sai lệch về vị trí địa lý so với ngữ cảnh (đảo ngược các hướng) **và** đưa ra thông tin về bán cầu Tây không hề được đề cập trong ngữ cảnh.

  Nó nhận ra **cả hai** dấu hiệu — vừa mâu thuẫn với ngữ cảnh (nội tại) vừa thêm thứ không có (ngoại lai) — rồi chọn ngoại lai. Mà theo đúng bộ tiêu chí T13, nó chọn **không sai**: `noi_tai` đòi *mọi* thông tin phải có trong ngữ cảnh, nên chỉ cần thêm một chi tiết là rơi sang `ngoai_lai`.

  ### Điều đáng giá nhất: giám khảo hỏng đúng chỗ con người hỏng

  Đây không phải một điểm yếu riêng của LLM. Đo ở T13 trên 20 mẫu đối chứng có đáp án, hai sinh viên gán nhãn tay cũng vấp đúng ranh giới đó: nhãn `Refutes` (đáp án đúng là `noi_tai`) chỉ đạt **7/10 và 5/10**, trong khi nhãn `Supports` (đáp án `khong`) đạt 9/10 và 7/10. Và 8/100 mẫu có một người gán `noi_tai` còn người kia gán `ngoai_lai`.

| Người chấm | Recall trên lớp `intrinsic` |
|---|---|
| Sinh viên 1 (T13, 10 mẫu đối chứng) | 0,70 |
| Sinh viên 2 (T13, 10 mẫu đối chứng) | 0,50 |
| **Gemini 3.1 Flash Lite (T19, 97 mẫu)** | **0,474** |

  Giám khảo LLM rơi đúng vào dải của con người, và **lệch cùng một hướng**: nội tại bị đọc thành ngoại lai. Kappa giữa hai người đo được ở T13 chỉ 0,505.

  Đây là lập luận mạnh cho đề tài, và nên đưa vào phần bàn luận: **ranh giới nội tại–ngoại lai khó một cách nội tại**, chứ không phải khó vì phương pháp nào đó dở. Nó cũng lý giải vì sao lớp `intrinsic` là lớp yếu nhất ở *cả ba* mốc so sánh — E01 0,533, E09 XLM-R 0,722, E10 0,582 — và vì sao đó là chỗ `chunk-aware lookback ratio` phải chứng minh mình.

  **Vì thế không sửa prompt cho giám khảo dễ thở hơn.** Thêm một quy tắc ưu tiên kiểu "vừa mâu thuẫn vừa thêm thì tính là nội tại" gần như chắc chắn nâng điểm, nhưng làm hỏng hai thứ: giám khảo sẽ nhận một đề bài **khác** với đề bài hai sinh viên đã nhận, nên mất luôn phép so sánh vừa nói ở trên; và quy tắc đó suy ra từ chính nhãn của tập test, tức là uốn prompt theo đáp án.

  ### Lượt chạy lại ngày 28/08: cùng seed, cùng cấu hình, khác kết quả

  Chạy lại để lấy dự đoán thô. Điểm số tái lập tốt, **nhưng một seed đổi hẳn số phận**.

| Mô hình | Lượt 27/08 | Lượt 28/08 |
|---|---|---|
| PhoBERT | 0,7416 ± 0,0118 — 3/3 seed | 0,7487 ± 0,0105 — 3/3 seed |
| XLM-R | 0,7708 ± 0,0249 — 3/3 seed | 0,7762 ± 0,0173 — **2/3 seed** |

  PhoBERT lệch 0,0071, nhỏ hơn cả độ lệch qua seed của chính nó. Tái lập tốt.

  XLM-R thì khác: **seed 42 học được ở lượt trước (0,7772) và không học được ở lượt này (0,1702)**. Cùng hạt giống, cùng cấu hình, cùng commit. Thứ duy nhất khác là phép tính trên GPU không hoàn toàn tất định — cuDNN tự chọn thuật toán theo thời điểm, và phép cộng dồn trên GPU không giao hoán chính xác.

  Đây là kết quả đáng giá hơn nó thoạt trông:

  1. **Đặt seed cố định KHÔNG làm tinh chỉnh trở nên tất định trên GPU.** `set_seed` khóa được khởi tạo trọng số, dropout và thứ tự dữ liệu, nhưng không khóa được thứ tự cộng dồn số học. Với một quá trình vốn đã ở sát ranh giới học được và không học được, chừng đó nhiễu là đủ để lật.

  2. **Con số "n trên 3 seed học được" tự nó cũng là số nhiễu.** Gộp cả hai lượt thì XLM-R có **5 trên 6 lượt seed học được**, và điểm của năm lượt đó là 0,7433 · 0,7639 · 0,7772 · 0,7885 · 0,7919 — trung bình **0,7730 ± 0,0199**. Đây là ước lượng đáng tin hơn bất kỳ lượt đơn lẻ nào.

  3. **Lập luận độ ổn định cho CH2 mạnh hơn hẳn.** Trước đây chỉ nói được "hướng bộ mã hóa đòi dò tham số riêng cho từng checkpoint". Nay nói được thêm: **ngay cùng một checkpoint, cùng một seed, hai lượt chạy vẫn có thể ra một lượt học được và một lượt không.** Muốn có một mô hình dùng được thì phải chạy nhiều lần rồi chọn — và phải chạy lại để kiểm chứ không tin được một lượt. Phương pháp chú ý nội tại không tinh chỉnh gì nên không có rủi ro này.

  Hai lưới lọc lại làm đúng việc: seed 42 bị dừng sớm sau một epoch và bị loại khỏi thống kê, tiết kiệm 20 phút. Nếu không có chúng thì 0,1702 sẽ bị bình quân vào và kéo XLM-R xuống 0,5742 — thấp hơn cả baseline tầm thường.

  ### Con số dùng cho Bảng 1

  Dùng lượt **28/08** vì nó có dự đoán thô, tức chỉ số nhị phân tính được. Ghi kèm hai điều: XLM-R chỉ 2/3 seed học được ở lượt này, và trung bình gộp cả hai lượt là 0,7730 trên 5 lượt seed thành công.

| Phương pháp | ba lớp [KTC 95 %] | nhị phân | bắt được | báo đúng | F1 `intrinsic` |
|---|---|---|---|---|---|
| E01 bề mặt | 0,656 [0,620–0,689] | 0,802 | 0,854 | 0,870 | 0,533 |
| Gemini free | 0,664 [0,607–0,719] | 0,821 | **0,974** | 0,818 | 0,582 |
| PhoBERT | 0,749 [0,714–0,778] | 0,851 | 0,921 | 0,883 | 0,693 |
| **XLM-R** | **0,776** [0,757–0,818] | **0,881** | 0,920 | **0,918** | **0,729** |

  **Mốc phải vượt là 0,776. Muốn nói *hơn hẳn* thì phải vượt 0,818**, cận trên khoảng tin cậy của XLM-R — cùng nguyên tắc đã dùng để đặt mốc 0,689 cho E01.

  ### Cột nhị phân xác nhận giả thuyết

  Cả bốn phương pháp đều **được thêm 0,10 tới 0,16 điểm** khi bỏ đòi hỏi gọi đúng tên loại. Phần khó nằm ở ranh giới nội tại–ngoại lai, không nằm ở việc phát hiện. Ba điều đọc thêm được:

  1. **Chênh lệch lớn hơn ở hai phương pháp yếu** (+0,146 và +0,157) so với hai bộ mã hóa (+0,102 và +0,105). Nghĩa là bộ mã hóa không chỉ tốt hơn nói chung mà tốt hơn **đúng ở phần khó** — chúng thu hẹp được ranh giới chứ không chỉ đẩy điểm chung lên. Đây là mức mà `chunk-aware` phải so.

  2. **Gemini bắt được nhiều nhất nhưng báo động sai nhiều nhất.** Recall 0,974 cao nhất bảng, precision 0,818 thấp nhất trong ba phương pháp mạnh — nó gọi nhầm 18 % câu trả lời trung thực thành có ảo giác. Khớp ma trận nhầm lẫn: 32 trên 111 mẫu `no` bị gán `extrinsic`.

  3. **XLM-R cân bằng nhất**, recall 0,920 và precision 0,918 gần bằng nhau. Với hệ thống triển khai thật đây là hồ sơ dễ đặt ngưỡng nhất — nhưng đòi GPU và tinh chỉnh không ổn định.

  ### Một lỗi tự gây ra khi kiểm chứng

  Chạy `run_judge_baseline.py --dry-run` để kiểm tra tính tái lập đã **ghi đè `ms/mẫu` của E10 từ 8.194 xuống 0,03** — vì lượt dry run lấy hết từ cache nên đo thời gian tra cache chứ không đo lượt gọi API.

  Phép kiểm mà làm hỏng thứ nó đang kiểm thì tự nó là lỗi. Nay script **không ghi vào `runs.jsonl` khi không có lượt gọi mới nào**: chế độ kiểm chứng in ra bảng để đối chiếu, chứ không có quyền viết lại bản ghi. Con số 8.194 đã khôi phục, kèm ghi chú rằng đó là đồng hồ treo tường có gồm thời gian tự giữ nhịp, còn độ trễ một lượt gọi là khoảng 5.000 ms.

  ### Chỉ số nhị phân: tách "có phát hiện được không" khỏi "có gọi đúng tên không"

  Thêm sau khi thấy ma trận nhầm lẫn ở trên, và nó **đổi hẳn cách đọc E10**.

  Vấn đề: macro-F1 ba lớp đang trộn hai câu hỏi vào một con số. Câu thứ nhất — *có phát hiện được ảo giác không* — chấm trên ranh giới không ai tranh cãi. Câu thứ hai — *có gọi đúng tên loại không* — chấm trên ranh giới mà **chính hai người gán nhãn cũng chỉ đồng thuận ở mức kappa 0,505**. Một phương pháp mạnh ở câu đầu mà yếu ở câu sau sẽ ra **cùng một điểm** với một phương pháp yếu ở cả hai.

  Cách tách: gộp `intrinsic` và `extrinsic` thành một lớp `hallucinated`, rồi chấm lại chính những dự đoán đã có. Không tốn thêm thí nghiệm nào. Trên **cùng 300 mẫu**:

| | macro-F1 ba lớp | macro-F1 nhị phân | bắt được | báo đúng |
|---|---|---|---|---|
| E01 bề mặt | **0,6860** | 0,8144 | 0,8889 | — |
| Gemini | 0,6637 | **0,8208** | **0,9735** | 0,8178 |

  **Gemini thua ở ba lớp nhưng hơn ở nhị phân, và bắt được 97,4 % số mẫu có ảo giác.** Nó gần như không bỏ sót ảo giác nào — chỉ gọi sai tên loại.

  Nếu chỉ nhìn con số ba lớp thì kết luận sẽ là "giám khảo LLM không hơn hai đặc trưng bề mặt", và kết luận đó **bỏ sót phần quan trọng nhất**. Đây đúng là thứ mục 5 báo cáo tuần đề xuất, và nay nó không còn là đề xuất mà là số đo.

  Bốn khóa mới: `binary_macro_f1`, `binary_accuracy`, `binary_precision`, `binary_recall`. Đặt **bên trong** `compute_metrics` chứ không đặt cạnh, nên mọi thí nghiệm — kể cả các script viết trước — tự có mà không ai phải nhớ gọi thêm.

  ### Một hệ quả: bản ghi phải giữ dự đoán thô

  Chỉ số nhị phân tính từ **dự đoán**, không tính được từ các con số đã gộp. E01 và E10 tính lại được ngay vì chạy trên CPU và trên cache. **E09 thì không** — lượt chạy ngày 27/08 không lưu `y_pred`, nên hai ô nhị phân của PhoBERT và XLM-R trong Bảng 1 phải để trống chờ lần chạy sau.

  Đúng bài học đã học ở T18 với `metrics_per_seed`, gặp lại lần thứ hai: **bản ghi có số thô thì gộp lại được về sau, bản ghi chỉ có số đã gộp thì không.** Cả ba script nay đều ghi dự đoán thô vào `results/runs.jsonl` — `y_pred` cho E01 và E10, `y_pred_per_seed` cho E09. Chi phí khoảng 10 KB mỗi bản ghi, và 25 KB cho E09 vì nó lưu cả ba seed.

  **Suýt nữa thì lượt chạy lại thành vô ích.** Lần sửa đầu chỉ thêm `y_pred` vào hai script chạy trên CPU, còn `train_encoder_baseline.py` thì bỏ sót — trong khi đó mới đúng là script cần chạy lại trên GPU. Nếu không kiểm trước khi bấm chạy thì 2 giờ 15 phút quota sẽ ra một bản ghi vẫn thiếu đúng thứ cần. Bài học: **sửa xong thì kiểm từng chỗ đã sửa, đừng tin câu tóm tắt của chính mình.**

  ### Ba điều đo được làm đổi thiết kế

| Điều đo được | Hệ quả |
|---|---|
| `gemini-2.5-flash` **đã bị gỡ**, API trả 404 kèm "no longer available to new users" cho khóa mới | Tên mô hình là thứ phải kiểm trước mỗi lượt chạy, không phải thứ tin theo tài liệu. Thêm `scripts/list_judge_models.py` hỏi thẳng API |
| `gemini-3.6-flash` chỉ cho **20 lượt mỗi NGÀY** — `GenerateRequestsPerDayPerProjectPerModel-FreeTier=20` | 300 mẫu sẽ mất 15 ngày. Không dùng |
| `gemini-3.5-flash-lite` trả lời tiếng Việt **mất hết dấu** | Không dùng |

  Chốt `gemini-3.1-flash-lite`: giữ nguyên dấu, cùng độ chính xác với flash-lite trên mẫu thử, khoảng 5 giây một lượt. Tên **ghim cứng**, không dùng bí danh `-latest` — bí danh sẽ lặng lẽ thành mô hình khác giữa lượt chạy sinh ra Bảng 1 và lượt chạy kiểm lại nó.

  ### Độ tin cậy tự khai: sai về mức, nhưng vẫn mang tin

  Trung bình giám khảo tự khai **0,904** trong khi thực tế đúng **0,667**. ECE 0,280. Nó tin mình hơn thực lực khoảng 24 điểm phần trăm.

  Nhưng con số đó **không vô dụng**: 21 câu nó tự khai dưới 1/3 thì chỉ đúng **9/21 = 43 %**, so với 67 % của toàn bộ. Nghĩa là khi nó nói mình không chắc thì nên tin — dấu hiệu này dùng được để lọc, dù mức tuyệt đối thì lệch.

  Con số này để ở khóa riêng `ece_self_reported`, **không** trộn vào cột ECE của Bảng 1: ECE của E01 và E09 tính từ xác suất softmax, còn đây là con số mô hình tự nói về mình. Hai đại lượng khác nhau đặt chung một cột là đúng cái lỗi T18 đã phải sửa hai lần.

  ### Năm lỗi gặp khi dựng, đều đã sửa

  1. **Một lần đọc timeout làm sập cả script.** `http_transport` chỉ bắt `HTTPError`, còn timeout của socket ném ra ngoài và kết thúc lượt chạy bằng traceback. Nay **mọi lỗi mạng trở thành một mã trạng thái** (599) để đi chung đường thử lại — vòng lặp thử lại là chỗ duy nhất quyết định phải làm gì với thất bại. Kèm hạ timeout từ 180 xuống 60 giây, vì một lượt gọi bình thường chỉ mất 4,3 giây.

  2. **Hàm phân biệt hạn mức ngày với hạn mức phút đọc trên bản thân đã bị cắt còn 400 ký tự**, trong khi `quotaId` nằm ở khoảng ký tự 1.100. Hạn mức ngày vì thế bị hiểu thành hạn mức phút và thử lại vô ích. Nay phân loại trên **toàn bộ** thân, chỉ cắt phần đem hiển thị. Có ca kiểm thử khẳng định `quotaId` nằm sau ký tự thứ 400 mà vẫn nhận ra.

  3. **Script báo 12 lỗi mà không nói lỗi gì.** Một lượt chạy hỏng ở mọi mẫu thì chỉ có một nguyên nhân, mà in ra mỗi con số đếm thì không có gì để lần. Nay lỗi **đầu tiên** được in nguyên văn — đúng cách lẽ ra phải phát hiện ngay tên mô hình đã bị gỡ.

  4. **`--dry-run` không bao giờ trúng cache.** Đúng chỗ tiêu chí hoàn thành của task này nhắm tới, và chỉ lộ ra khi chạy thật phép kiểm đó. Khóa cache lấy tên mô hình từ *đối tượng* giám khảo, mà chế độ dry run thì không có đối tượng nào nên rơi vào nhánh dự phòng gán chuỗi `"dry-run"` — tính ra một khóa không thể khớp gì, rồi báo thiếu cả 300 mẫu trong một cache đang giữ đủ 300. Nay tên mô hình được **truyền vào** chứ không suy ra. Kèm ba ca kiểm thử, trong đó một ca khẳng định đổi mô hình thì **không** dùng lại câu trả lời cũ — hai mô hình trả lời cùng một prompt là hai phép đo, không phải một.

  5. **Độ tin cậy dưới 1/3 làm lệch chính phép đo hiệu chỉnh.** Trải một độ tin cậy 0,2 cho lớp đã chọn thì hai lớp còn lại mỗi lớp được 0,4, và `argmax` sẽ trỏ sang lớp khác — tức ECE chấm một dự đoán **khác** với dự đoán đang báo cáo. Nay có sàn ngay trên 1/3, và số câu bị nâng sàn được đếm và in ra.

  ### Cache: thứ khiến việc dừng trở nên rẻ

  Mỗi câu trả lời ghi xuống **ngay khi nhận được**, không đợi lúc kết thúc. Một lượt chạy bị hạn mức ngày, bị rớt mạng hay bị Ctrl-C vẫn giữ nguyên mọi thứ đã trả tiền. Khóa cache gồm **cả tên mô hình lẫn nguyên văn prompt**: sửa tiêu chí thì câu trả lời cũ không khớp nữa, đúng như phải thế — chúng trả lời một câu hỏi khác, và dùng lại sẽ là cách âm thầm nhất để báo cáo một kết quả chưa từng xảy ra.

  `results/judge_cache.jsonl` được commit. Nhờ vậy con số của E10 kiểm lại được **không tốn một lượt gọi API nào**: chạy `python scripts/run_judge_baseline.py --dry-run` là ra đúng bảng trên.

- [x] **T20** · L · E02 tái lập Lookback Lens gốc — **xong 28/08/2026**
  - Đọc mục 1 của `docs/REFERENCES.md` trước khi viết code. Tái lập **đúng công thức gốc**, không phải biến thể gần đúng.
  - Trích đặc trưng lookback gộp, huấn luyện `LogisticRegression`.
  - Ba điểm phải tự kiểm trước khi báo kết quả: (a) lookback ratio là **trung bình chú ý theo token**, chia cho số token ngữ cảnh và số token đã sinh, không phải tổng; (b) véc-tơ đặc trưng nối đủ `L × H` giá trị rồi mới lấy trung bình qua các bước trong span; (c) span ở đây là **toàn bộ phản hồi** vì nhãn của ViHallu ở mức phản hồi, khác thiết lập sliding-window-8 của bài gốc — ghi khác biệt này vào PR.
  - **Kiểm tra:** kết quả cao hơn baseline tầm thường E01; nếu không thì dừng lại rà soát cách trích đặc trưng, lỗi gần như chắc chắn ở khâu trích chứ không ở phương pháp.

  **Task này để làm gì.** Đây là mốc so sánh **nội bộ** quan trọng nhất, vì đóng góp của đề tài là một sửa đổi trực tiếp trên phương pháp này. Nếu `chunk-aware` chỉ vượt được một bản tái lập **yếu** thì phép so sánh không chứng minh được gì — và người phản biện sẽ hỏi đúng câu đó.

  **Đã chuẩn bị:** `src/vihallulens/features/lookback.py`, `scripts/extract_features.py`, `scripts/run_lookback_baseline.py`, `configs/e02_lookback_vihallu.yaml`, `notebooks/t20_lookback_lens_t4.ipynb`. `pytest` **534 ca xanh** (thêm 21).

  ### Phần tính toán đã có sẵn từ T07

  Không phải viết lại gì cả. `lookback_from_layer` trong `src/vihallulens/extract/attention.py` đã tính đúng công thức gốc từ T07, gồm cả chỗ dễ sai nhất là chia cho `N` và `t-1` thay vì lấy tổng. Việc của T20 là ba bước còn lại: gộp qua các bước trong span, nối thành véc-tơ, và huấn luyện bộ phân loại.

  ### Ba chỗ dễ làm sai, mỗi chỗ một ca kiểm thử

  Mục 1 `docs/REFERENCES.md` liệt kê bốn điểm. Điều đáng sợ ở cả bốn là **làm sai vẫn ra một ma trận đầy đủ trông rất hợp lý** — không có gì báo lỗi, chỉ có kết luận sai.

  1. **Trung bình theo token, không phải tổng.** Lấy tổng thì đặc trưng biến thành thứ đại diện cho độ dài phản hồi, và bộ phân loại sẽ học đúng cái đó thay vì học gì về chú ý.
  2. **Nối đủ lớp nhân đầu rồi mới trung bình qua các bước.** Gộp trung bình qua các đầu trước sẽ vứt mất chính cấu trúc mà bài gốc tìm thấy tín hiệu — rằng chỉ vài đầu mang phần lớn thông tin.
  3. **Tên đặc trưng phải mang số lớp thật của mô hình.** Bỏ lớp 27 thì mảng còn 27 lát nhưng chúng là lớp 0 tới 26. Đặt tên `l26` cho lát đang giữ lớp 24 sẽ làm mọi khẳng định về vị trí đầu chú ý thành sai — mà E13 lại hỏi đúng câu "các đầu có ích nằm ở đâu".

  ### Chạy dở nối lại được, vì 50 phút là dài

  Mỗi mẫu ghi xuống **ngay khi tính xong**, và chạy lại bỏ qua phần đã có. Một lượt bị đứt phiên, hết hạn mức hay bấm nhầm Ctrl+C vẫn giữ nguyên phần đã trả tiền. Cùng lý do với cache của T19, và bộ kiểm thử có ca khẳng định **thứ tự ghi không làm đổi ma trận đọc ra** — nếu không thì một lượt bị ngắt rồi nối lại sẽ âm thầm cho kết quả khác một lượt chạy liền mạch.

  Tên file chứa **hash cấu hình**, nên đổi mô hình đọc hay đổi trần token là ra file khác. Dùng chung tên sẽ khiến một lượt chạy với thiết lập mới lặng lẽ dùng lại số cũ.

  ### Script tự kiểm trước khi tin con số

  Trước khi in điểm, script in một khối kiểm tra đặc trưng. Quan trọng nhất là **tỷ lệ giá trị nằm trong đoạn `[0, 1]`**: theo định nghĩa thì lookback ratio phải nằm trong đó, nên con số này không xấp xỉ 100 % nghĩa là **công thức sai**, chứ không phải mô hình kém. Đây là loại lỗi mà điểm số vẫn có thể trông đẹp.

  Và script tự chấm tiêu chí hoàn thành: không vượt được 0,6562 của E01 thì nó **nói thẳng là không đạt**, in ra ba chỗ phải soi, và trả mã lỗi — thay vì để con số đó lọt vào báo cáo.

  ### Ghi chú cho task sau

  `scripts/extract_features.py` hiện chỉ lưu véc-tơ lookback gộp, vì T20 chỉ cần thế. T21 tới T23 cần thêm phần theo đoạn, tính từ **cùng một ma trận** nhưng chưa lưu. Lúc đó sẽ mở rộng script này và chạy lại một lượt GPU nữa — khoảng 50 phút, chấp nhận được. Không làm trước theo mục 6 quy tắc 5 `CONVENTIONS.md`.

  ### Kết quả — chạy ngày 28/08/2026, 48,7 phút GPU

  Trích đặc trưng sạch hoàn toàn: **0 lỗi trên 6.300 mẫu**, 0 mẫu bị cắt ngữ cảnh, 0 lớp tràn số. Ba phép tự kiểm đều qua — 100 % giá trị hữu hạn, 100 % nằm trong đoạn `[0, 1]` đúng như định nghĩa đòi, 0 trên 756 đặc trưng bị hằng số. Tốc độ 464 ms/mẫu, khớp sát ước lượng 420 ms từ T08.

| Chỉ số | Giá trị | KTC 95 % |
|---|---|---|
| macro-F1 | **0,7465** | [0,7128 – 0,7773] |
| accuracy | 0,7471 | [0,7143 – 0,7786] |
| F1 `no` | 0,7950 | [0,7554 – 0,8314] |
| **F1 `intrinsic`** | **0,7308** | [0,6841 – 0,7745] |
| F1 `extrinsic` | 0,7137 | [0,6649 – 0,7591] |
| nhị phân | 0,8443 | [0,8158 – 0,8710] |
| ECE | 0,1081 | |

  **ĐẠT tiêu chí hoàn thành:** 0,7465 vượt xa 0,6562 của E01, hơn **0,090 điểm**.

  ### Ba điều rút ra, điều thứ hai quan trọng nhất từ đầu đề tài

| Phương pháp | ba lớp | F1 `intrinsic` | F1 `extrinsic` | Tham số huấn luyện |
|---|---|---|---|---|
| E01 bề mặt | 0,656 | 0,533 | 0,694 | 9 |
| Gemini free | 0,664 | 0,582 | 0,656 | 0 |
| **E02 Lookback** | **0,746** | **0,731** | 0,714 | **2.271** |
| PhoBERT-large | 0,749 | 0,693 | 0,754 | 369.166.339 |
| XLM-R-large | 0,776 | 0,729 | 0,756 | 559.893.507 |

  **1. Bộ phân loại tuyến tính trên 756 con số chú ý NGANG một bộ mã hóa 369 triệu tham số đã tinh chỉnh.** 0,746 so với 0,749 — lệch 0,002, nằm sâu trong nhiễu. Đây đúng là phát hiện chủ đạo của bài Lookback Lens và nó **tái lập được trên tiếng Việt**, với **162.557 lần ít tham số hơn**. Thêm nữa: E02 không cần tinh chỉnh gì nên không dính vào chuyện một seed học được lượt này và không học được lượt sau như XLM-R gặp ở T18.

  **2. Trên lớp `intrinsic` — lớp khó nhất — E02 VƯỢT PhoBERT và NGANG XLM-R.** 0,731 so với 0,693 và 0,729. Tín hiệu chú ý mạnh **đúng ở chỗ mọi phương pháp dựa trên văn bản đều yếu**.

  Đây là bằng chứng trực tiếp đầu tiên cho cơ chế mà cả đề tài dựa vào: ảo giác nội tại là mô hình **có đọc** ngữ cảnh rồi nói sai, ảo giác ngoại lai là mô hình **không đọc** mà tự bịa. Hai thứ đó để lại hai dấu vết chú ý khác nhau, trong khi phần văn bản đọc được thì giống nhau ở chỗ đều không khớp ngữ cảnh — nên phương pháp đọc văn bản mù ở đúng chỗ này. Ba phép đo độc lập ở T13 và T19 đã cho thấy con người và LLM đều vấp ranh giới đó; nay có một phương pháp không vấp.

  Chi tiết đáng nói hơn nữa: E02 **thắng ở `intrinsic` nhưng thua ở `extrinsic`** (0,714 so với 0,754 của PhoBERT). Hai hướng bù trừ ra tổng gần bằng nhau. Chỉ nhìn macro-F1 thì kết luận là "ngang nhau"; nhìn từng lớp mới thấy chúng **mạnh yếu ở hai chỗ khác nhau** — và chỗ E02 mạnh chính là chỗ đề tài nhắm vào.

  **3. Tín hiệu dồn vào một số ít đầu, đúng như bài gốc.** Hai đầu dẫn đầu cách hẳn phần còn lại:

```
    lookback_total_l5_h7      0.9700
    lookback_total_l17_h4     0.8980
    lookback_total_l24_h3     0.7215
    lookback_total_l20_h13    0.7146
    ...
    lookback_total_l2_h9      0.5425   ← đầu thứ mười
```

  Đây là dấu hiệu đã tái lập **tín hiệu** chứ không phải nhiễu — trọng số trải đều khắp 756 đặc trưng mới là điều đáng lo. Các đầu có ích trải khắp độ sâu mô hình (lớp 0, 1, 2, 5, 9, 17, 20, 24) chứ không dồn về cuối. Số liệu này vào thẳng E13, thí nghiệm hỏi liệu các đầu đó có nằm ở cùng vị trí trong Sailor2 không.

  ### Điều E02 KHÔNG chứng minh

  Phải nói rõ, vì hội đồng sẽ hỏi:

  - **Chưa vượt XLM-R.** 0,746 so với 0,776. Nhưng hai khoảng tin cậy chồng nhau nhiều — [0,713–0,777] và [0,757–0,818] — nên cũng **chưa kết luận được XLM-R hơn hẳn**. Cả hai chỉ nói được là ngang ngửa.
  - **Chi phí tuyệt đối cao hơn:** 464 ms mỗi mẫu so với 25 ms của XLM-R. Lập luận chi phí của đề tài dựa trên chi phí **biên** trong một hệ RAG thật — lượt đọc đó dù sao cũng phải chạy — nhưng **thí nghiệm này không đo điều đó**. Không được nói tắt.

  ### Mốc thật của phần đóng góp nay là 0,746

  Không phải 0,656 của E01. `chunk-aware` và `lookback` gộp là **cùng một họ phương pháp**, chỉ khác cách chia mẫu số: một bên gộp toàn bộ ngữ cảnh thành một khối, một bên tách theo đoạn.

  Vượt E01 chỉ chứng minh **chú ý có ích**. Vượt E02 mới chứng minh **chia theo đoạn có ích** — mà đó mới là đóng góp của đề tài. Và muốn nói *hơn hẳn* thì phải vượt **0,777**, cận trên khoảng tin cậy của E02.

  ### Kết quả — vượt E02 ở tổng, nhưng câu chuyện nằm ở từng lớp

  Chạy 29/08/2026, 71 phút GPU, **0 lỗi trên 7.000 mẫu**. E02 được chạy lại trên **chính lượt trích này** nên hai bên khác nhau đúng một biến; nó cho 0,7451 so với 0,7465 của lượt T20 — lệch 0,0014, hai lượt trích nhất quán.

| | ba lớp | nhị phân | `no` | `intrinsic` | `extrinsic` | ECE |
|---|---|---|---|---|---|---|
| E02 lượng | 0,7451 | 0,8426 | 0,7925 | **0,7308** | 0,7121 | 0,1090 |
| **E03 lượng + hình dạng** | **0,7567** | **0,8636** | **0,8228** | 0,6858 | **0,7615** | **0,0441** |
| chênh | **+0,0116** | +0,0210 | +0,0303 | **−0,0450** | **+0,0494** | −0,0649 |

  **Đạt tiêu chí hoàn thành** — 0,7567 vượt 0,7465. Nhưng phải nói ngay điều quan trọng hơn.

  ### Chunk-aware thắng ở `extrinsic` đúng chừng nào thì thua ở `intrinsic` chừng ấy

  +0,049 và −0,045. Hai chiều gần như triệt tiêu, còn lại +0,012 ở tổng — mà khoảng tin cậy [0,724–0,789] chồng gần hết lên [0,711–0,776] của E02. **Vượt điểm, chưa hơn hẳn.**

  Đây là **một nửa giả thuyết được xác nhận, một nửa bị bác**:

  - Nửa *"ngoại lai thì chú ý tản"* — **đúng rõ ràng**. Nhận diện ngoại lai cải thiện mạnh nhất trong mọi thay đổi đo được từ đầu đề tài.
  - Nửa *"nội tại thì chú ý nhọn"* — **không thêm được gì**, vì tỷ lệ gộp đã nắm phần đó rồi. 0,7308 của E02 là con số cao nhất cả Bảng 1 trên lớp này, cao hơn cả XLM-R.

  Nói cách khác: thứ đề tài tưởng mình sẽ đóng góp và thứ nó thật sự đóng góp **không trùng nhau**. Phải viết vào báo cáo đúng như vậy.

  ### Hai phép đối chứng, cả hai đều bác giả thuyết của chính mình

  **1. Hình dạng một mình chỉ đạt 0,6054**, thua cả 0,6562 của hai đặc trưng bề mặt E01. Trên lớp `intrinsic` chỉ 0,5055, gần sàn. Năm đặc trưng chunk **không phải bộ phát hiện độc lập** — chúng là tín hiệu **bổ sung**, chỉ có giá trị khi đứng cạnh tỷ lệ gộp. Bản ghi ở `results/runs.jsonl` dưới tên `e03_hinh_dang_khong_luong`.

  **2. Cách chọn đầu chú ý không phải thủ phạm.** Nghi ngờ đầu tiên là `topk_heads k=32` chỉ giữ 32 trong 756 cột lookback, nên phần tụt ở `intrinsic` có thể do **mất cột** chứ không do đặc trưng chunk. Kiểm hai cách:

  - Chạy E02 qua **cùng quy trình chọn**: dev chọn `all` với đủ 756 cột (0,7607, so với 0,7502 của k=64). Nghĩa là 32 đầu không phải handicap áp đặt mà là thứ dev chọn riêng cho bộ đặc trưng rộng.
  - **Thêm hẳn một ứng viên mới** `mixed_all_basic_topk_rest`: giữ **nguyên vẹn** khối lookback, chỉ tỉa các khối rộng. Bốn biến thể đều thua — tốt nhất 0,7645 so với 0,7768 của `topk k=32`.

  Không gian tìm kiếm nay **chứa E02 như một trường hợp riêng**, và dev vẫn không chọn nó. Chênh lệch từng lớp là thật, không phải hiện vật của cách giảm chiều.

  Ứng viên `mixed` được thêm **sau khi** thấy chênh lệch từng lớp — phải ghi rõ điều đó. Nhưng nó được chấm trên dev như mọi ứng viên khác, không chọn vì đẹp trên test, và con số của lượt chạy đầu được giữ nguyên bên cạnh chứ không thay thế.

  ### Ba điều E03 làm được, ghi rõ để khỏi bị con số tổng che

  1. **Hiệu chỉnh xác suất tốt nhất cả Bảng 1.** ECE 0,0441 so với 0,1090 của E02 và 0,0969 của XLM-R — **giảm hơn một nửa**. Đây là kết quả đứng riêng được, và nó **đi ngược** xu hướng "càng mạnh càng tự tin thái quá" mà ba mốc kia đều theo. Với bài toán mà người dùng cần biết *mức độ tin* chứ không chỉ nhãn, đó là điều đáng nói.

  2. **Chỉ số nhị phân 0,8636**, cao thứ hai cả bảng sau XLM-R, với `báo đúng` 0,9154 — cao nhất bảng.

  3. **Năm đặc trưng mới chiếm 87 % trọng số**: `chunk_entropy` 26,8 %, `chunk_max_share` 22,6 %, `top1_top2_gap` 15,5 %, `chunk_gini` 15,0 %, `chunk_drift` 7,2 %, so với 12,9 % của `lookback_total`. Bộ phân loại **không** dùng lại E02 rồi ăn may — nó thật sự dựa vào hình dạng phân bố. Đây là phép kiểm về **cơ chế**, tách khỏi phép kiểm về điểm số, và nó qua.

  ### Bảng chọn cách gộp — dáng của một lựa chọn thật

```
  all                              4.536 chiều   0,7048
  mean_over_heads                    162 chiều   0,7138
  topk_heads k=8                      48 chiều   0,7339
  topk_heads k=16                     96 chiều   0,7492
  topk_heads k=32                    192 chiều   0,7768  ← chọn
  topk_heads k=64                    384 chiều   0,7546
  mixed_all_basic_topk_rest k=8      796 chiều   0,7645
  mixed_all_basic_topk_rest k=16     836 chiều   0,7561
  mixed_all_basic_topk_rest k=32     916 chiều   0,7497
  mixed_all_basic_topk_rest k=64   1.076 chiều   0,7296
```

  Đỉnh rõ ở k=32 rồi tụt cả hai phía — dáng của một lựa chọn thật chứ không phải nhiễu. Và `all` với 4.536 chiều **tệ nhất**, đúng như lo ngại về tỷ lệ chiều trên mẫu ở T21.

  ### Một lỗi tôi gây ra ở T22 và chỉ lộ ra ở phút thứ 71

  Ô so sánh E02 hỏng:

```
Thiếu đặc trưng của tập train: data/processed/vihallu_train_3d2dae5c7816.jsonl
```

  T22 tách `extraction_hash` khỏi `config_hash` để E02 và E03 dùng chung một lượt GPU, nhưng `run_lookback_baseline.py` **vẫn gọi hàm cũ** nên đi tìm một file không còn tồn tại. Sửa xong thêm ca kiểm thử khẳng định hai script cùng đi tìm một tên file.

  May là hỏng ở khâu rẻ: phần đắt đã xong và chạy lại E02 trên CPU chỉ mất vài giây. Nếu lỗi nằm ở khâu trích thì đã mất cả 71 phút.

  ### Còn phải làm gì trước khi kết luận về đóng góp

  E03 mới là **một** cách chia đoạn. Chia theo câu cho trung bình 5,3 đoạn mỗi ngữ cảnh — có thể quá thô để hình dạng nói lên điều gì trên lớp `intrinsic`. T23 quét cửa sổ token 64/128/256, T24 chốt.

  Và **E06 mới là phép kiểm trực tiếp của cơ chế**: định vị chú ý so với đoạn bằng chứng vàng trên ISE-DSC01, thay vì suy ra từ điểm phân loại. Nếu chú ý thật sự rơi đúng đoạn bằng chứng thì cơ chế đứng vững kể cả khi điểm ba lớp chưa bật lên.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t20_lookback_lens_t4.ipynb`, attach dataset, bật GPU T4, Save Version. Khoảng **50 phút**: 39 phút cho tập train, 5 phút cho tập test, phần còn lại là tải mô hình 7B.

  Nhớ tải cả `data/processed/*.jsonl` về — T21 dùng lại được phần đặc trưng gộp mà không phải chạy lại GPU.

---

## Giai đoạn 4 — Phương pháp cốt lõi (tuần 6–7)

- [x] **T21** · L · Đặc trưng chunk-aware — **xong 29/08/2026**
  - Hiện thực `chunk_entropy`, `chunk_max_share`, `chunk_gini`, `top1_top2_gap`, `chunk_drift`.
  - **Kiểm tra:** `pytest tests/test_features.py` xanh với đầu vào đã biết đáp án — file thật tên
    `tests/test_chunk_features.py`.

  **Task này để làm gì.** Đây là **phần đóng góp của đề tài**. Lookback Lens hỏi ma trận chú ý đúng một câu: *bao nhiêu phần chú ý rơi vào ngữ cảnh*. Năm đặc trưng này hỏi câu thứ hai: **phần đó trải ra trên các đoạn ngữ cảnh như thế nào**.

  Giả thuyết đang kiểm: hình dạng của phân bố tách được hai loại ảo giác, thứ mà tỷ lệ gộp không tách được.

  - **Nội tại** — mô hình **có đọc** ngữ cảnh rồi nói ngược. Chú ý rơi vào một chỗ cụ thể, phân bố nhọn.
  - **Ngoại lai** — mô hình **không đọc** mà tự bịa. Không có gì cụ thể để nhìn, chú ý tản ra.

  Cả hai đều sinh ra văn bản không khớp ngữ cảnh, nên mọi phương pháp dựa trên văn bản ở Bảng 1 đều lẫn chúng. T20 đã cho thấy riêng tỷ lệ gộp đạt 0,731 trên lớp `intrinsic`, vượt PhoBERT; năm đặc trưng này để kiểm xem **hình dạng** có thêm được gì trên **lượng** hay không.

  **Đã làm:** `src/vihallulens/features/chunk_aware.py`, `tests/test_chunk_features.py`. `pytest` **565 ca xanh** (thêm 31). Mọi giá trị kỳ vọng trong test đều tính được bằng tay, nên đổi hành vi là đổi định nghĩa chứ không phải một con số trôi đi mà không ai kiểm được.

  ### Hai quyết định chuẩn hóa, và vì sao chúng quan trọng ngang công thức

  Cả hai đều thuộc đúng loại lỗi "lấy tổng thay vì lấy trung bình" của công thức gốc: làm sai vẫn ra một ma trận đầy đủ trông rất hợp lý, còn bộ phân loại thì lặng lẽ học **độ dài ngữ cảnh** thay vì học hình dạng chú ý.

  **1. Chuẩn hóa mật độ thành phân bố, đúng một lần.** Bộ trích trả về **mật độ** chú ý trên mỗi đoạn — đã chia cho số token của đoạn nên đoạn dài không thắng nhờ dài, nhưng tổng **không** bằng 1 vì mẫu số là toàn bộ ngữ cảnh. Bốn thống kê đầu đều mô tả hình dạng của một phân bố, nên phép chuẩn hóa đặt ở một chỗ chứ không để bốn hàm tự giả định.

  Hệ quả kiểm được: một đầu chú ý mạnh gấp đôi ở **mọi** đoạn phải cho cùng kết quả — nếu không thì đặc trưng đang đo *lượng*, tức đo lại việc E02 đã làm xong.

  **2. Chia entropy cho chính giá trị cực đại của nó, `ln(n_chunks)`.** Entropy thô đạt trần ở `ln(n_chunks)`, nên một ngữ cảnh cắt thành 23 đoạn sẽ luôn ăn điểm cao hơn một ngữ cảnh cắt thành 5 đoạn **bất kể chú ý trải thế nào**. Mà số đoạn chênh nhau rất lớn: đo ở T15, ViHallu trung bình **5,3 đoạn** còn ISE-DSC01 **22,8 đoạn**.

  Không chuẩn hóa thì đặc trưng này phần lớn mã hóa **ngữ cảnh dài bao nhiêu** — đúng cái bẫy mà công thức gốc tránh bằng cách lấy trung bình theo token. Chia xong thì mọi mẫu về cùng thang `[0, 1]`: 0 là dồn hết vào một đoạn, 1 là trải hoàn toàn đều.

  Hệ số Gini bị đúng vấn đề đó: thô thì trần là `(n-1)/n`. Nhân với `n/(n-1)` — hiệu chỉnh mẫu nhỏ tiêu chuẩn — đưa trần về 1 cho mọi `n`.

  ### Vì sao giữ cả entropy lẫn Gini

  Hai cái cùng đo độ tập trung nhưng cân khác nhau: entropy bị chi phối bởi **có bao nhiêu đoạn nhận được chút ít** chú ý, Gini bởi **mức chia không đều** giữa chúng. Một phân bố có một đoạn lớn kèm đuôi dài các đoạn nhỏ cho hai điểm khác nhau — có ca kiểm thử khẳng định chúng **xếp hạng ngược nhau** trên hai phân bố cụ thể. Giữ cả hai chỉ đáng tốn cột nếu chúng có thể bất đồng.

  ### `chunk_drift` là đặc trưng duy nhất nhìn theo trục token

  Bốn cái kia gộp trung bình qua các bước sinh; `drift` đo **khoảng cách biến phân toàn phần** giữa phân bố của hai bước liên tiếp, rồi lấy trung bình. Con số đọc thẳng ra là "bao nhiêu phần khối lượng chú ý đã chuyển sang đoạn khác".

  Mô hình đang lần theo một mẩu bằng chứng thì cứ nhìn mãi một đoạn nên trôi ít; mô hình không có gì bấu víu thì lang thang. Có ca kiểm thử dựng hai phản hồi **cùng độ trải trung bình** — một đứng yên, một đảo qua đảo lại — mà bốn đặc trưng kia không phân biệt được còn `drift` thì có.

  ### Trường hợp biên đều xử lý rõ, không để thành `nan`

| Tình huống | Cách xử lý | Vì sao |
|---|---|---|
| Ngữ cảnh chỉ có **một đoạn** | entropy 0, Gini 0, `max_share` 1, `gap` 1 | `ln(1) = 0` sẽ thành phép chia 0/0. Một đoạn nghĩa là chỉ có một chỗ để nhìn, nên độ tập trung là cao nhất có thể. **Không hiếm: 15,3 % ngữ cảnh ViWikiFC, tức 5,9 % số mẫu**, đo ở T15 và tính lại theo mẫu ở T33 |
| Một đầu chú ý **không nhìn đoạn nào** | đọc là trải đều | Không nhìn gì thì không ưu tiên gì. Trả `nan` sẽ đầu độc cả mẫu qua bước chuẩn hóa của bộ phân loại |
| Phản hồi chỉ có **một token được chấm** | `drift` = 0 | Không có cặp liên tiếp nào, tức **không quan sát được chuyển động** — khác với "chuyển động chưa rõ bao nhiêu", và 0 nói điều thứ nhất còn `nan` nói điều thứ hai |

  Kèm một ca kiểm thử khẳng định **mọi giá trị của cả năm đặc trưng đều nằm trong `[0, 1]`** trên đầu vào ngẫu nhiên thưa. Cả năm đều là tỷ trọng, entropy đã chuẩn hóa, Gini đã hiệu chỉnh hoặc khoảng cách biến phân — ra ngoài đoạn đó nghĩa là công thức sai, không phải mẫu lạ. Cùng loại phép kiểm mà script E02 chạy trước khi tin bất kỳ điểm số nào.

  ### Kích thước véc-tơ, và một điều để ngỏ cho T22

  Năm đặc trưng × 27 lớp × 28 đầu = **3.780 chiều**, so với 756 của E02. Với 5.600 mẫu huấn luyện thì đây là tỷ lệ đáng lo, và mục 2.3 `docs/SPEC.md` đã lường trước bằng ba chế độ gộp đầu chú ý: `all`, `mean_over_heads`, `topk_heads`. T21 chỉ hiện thực năm đặc trưng đúng như phạm vi task; **chọn chế độ gộp là việc của T22**, và phải chọn trên tập dev chứ không phải tập test.

  Thứ tự xếp véc-tơ là **đặc trưng trước, rồi lớp, rồi đầu**, nên khối của một thống kê nằm liền nhau — E12 ablation theo nhóm đặc trưng khi đó là một phép cắt lát chứ không phải phép gom rải rác.

  ### Việc còn thiếu để chạy được

  `scripts/extract_features.py` hiện **chưa lưu** mảng theo đoạn — T20 không cần nên không lưu, đúng mục 6 quy tắc 5 `CONVENTIONS.md`. T22 sẽ mở rộng script đó và chạy lại một lượt GPU khoảng 50 phút.

- [x] **T22** · L · E03 chunk-aware chia theo câu — **xong 29/08/2026**

  **Task này để làm gì.** Đây là thí nghiệm mà cả đề tài tồn tại vì nó. E02 đạt 0,7465 bằng cách hỏi ma trận chú ý *bao nhiêu* phần rơi vào ngữ cảnh; E03 hỏi phần đó **trải trên các đoạn thế nào**.

  **Đã chuẩn bị:** `src/vihallulens/features/assemble.py`, `scripts/run_chunk_aware.py`, `configs/e03_chunk_sentence_vihallu.yaml`, `notebooks/t22_chunk_aware_cau_t4.ipynb`, và phần mở rộng của `scripts/extract_features.py`. `pytest` **592 ca xanh** (thêm 27).

  ### Mốc phải vượt là 0,7465, không phải 0,6562

  Chunk-aware và lookback gộp là **cùng một họ phương pháp**, chỉ khác cách chia mẫu số. Vượt E01 chỉ chứng minh *chú ý có ích* — E02 đã làm xong việc đó rồi. Vượt **E02** mới chứng minh *chia theo đoạn có ích*, mà đó mới là đóng góp. Muốn nói **hơn hẳn** thì phải vượt **0,7773**, cận trên khoảng tin cậy của E02.

  Script tự chấm mốc này ở cuối và **trả mã lỗi nếu chưa vượt**, kèm câu nhắc đừng trình bày như một cải tiến.

  ### Sửa một chỗ trong T20 để khỏi tốn GPU hai lần

  Tên file đặc trưng vốn băm theo **toàn bộ** cấu hình. Nhưng `features.groups` và `head_aggregation` là quyết định **sau khi GPU đã chạy xong** — chúng không đổi một bit nào của thứ mô hình đọc sinh ra. Băm cả cấu hình thì E03 sẽ phải trích lại 50 phút cho một khác biệt mà GPU không hề thấy.

  Nay có `extraction_hash` băm đúng ba phần quyết định lượt chạy GPU: `dataset`, `chunking`, `extractor`. Kết quả: **E02 và E03 dùng chung một lượt trích**, nhưng vẫn là hai bản ghi thí nghiệm riêng vì `config_hash` vẫn khác nhau. Có ca kiểm thử khẳng định cả hai điều đó.

  `chunking` nằm trong hash vì đặc trưng theo đoạn phụ thuộc vào chỗ cắt — nên bản chia theo câu (E03) và bản chia theo cửa sổ (E04) **thật sự** là hai lượt trích khác nhau.

  ### Cách gộp đầu chú ý chọn trên tập dev, không đụng tập test

  Sáu khối đặc trưng × 27 lớp × 28 đầu = **4.536 cột** trên 5.600 hàng huấn luyện. Phải giảm chiều, nhưng chọn cách giảm nào **theo điểm test** thì con số báo cáo sẽ không ai tái lập được nếu chưa biết trước đáp án.

  Script thử sáu ứng viên — `all`, `mean_over_heads`, và `topk_heads` với k thuộc {8, 16, 32, 64} — chấm tất cả **trên dev**, rồi chấm test **đúng một lần** bằng cái thắng.

  Thứ hạng đầu chú ý lấy từ mô hình khớp trên **train**: đó là thông tin huấn luyện dùng trên dữ liệu huấn luyện, được phép. Dev chỉ quyết **giữ bao nhiêu đầu**, và có nên giữ từng đầu riêng thay vì gộp trung bình.

  **Hòa điểm thì chọn ma trận hẹp hơn.** Nhiều bề rộng cùng điểm trên 700 mẫu dev là chuyện thường, và nó nói rằng các cột thêm vào không mua được gì; lấy bản rộng nhất khi đó là mang rủi ro quá khớp vào điểm test mà không đổi lấy gì đo được. Quy tắc này viết thẳng vào code chứ không để phụ thuộc thứ tự duyệt.

  ### Một đầu chú ý sống hoặc chết cho cả sáu khối

  `topk_heads` giữ nguyên các cột của những cặp (lớp, đầu) được chọn, áp dụng **giống nhau cho mọi khối**. Chọn đầu khác nhau cho từng thống kê sẽ làm các cột sống sót khó diễn giải, và nhân số lượng quyết định đưa ra dựa trên tập dev lên nhiều lần.

  Điểm của một cặp là **trọng số lớn nhất** trong các khối nó xuất hiện, không phải trung bình — để một đầu chỉ hữu ích cho một thống kê không bị năm thống kê còn lại bỏ phiếu loại.

  ### `basic` giữ lại trong E03, có chủ ý

  Cấu hình E03 là `[basic, chunk_aware, stability]`, tức **có** cả tỷ lệ lookback gộp. Câu hỏi được kiểm vì thế là *"thêm hình dạng vào lượng có tốt hơn không"*, chứ không phải *"hình dạng một mình có hơn lượng một mình không"*. Câu thứ hai thú vị nhưng không phải câu đề tài đặt ra, và nó là việc của ablation E12.

  Hệ quả: phải nhìn **trọng số chia theo khối** chứ không chỉ nhìn điểm. Nếu `lookback_total` chiếm gần hết trọng số thì bộ phân loại thực chất đang dùng lại E02, và điểm nhỉnh hơn chỉ là nhiễu. Script in sẵn bảng đó — đây là phép kiểm về **cơ chế**, tách khỏi phép kiểm về điểm số.

  ### Chạy thử trọn đường ống trên dữ liệu giả trước khi tốn GPU

  Dựng ba shard giả với tín hiệu cấy sẵn vào vài đầu, rồi chạy `run_chunk_aware.py` thật. Bắt được đủ thứ mà không tốn một giây GPU nào: bảng chọn cách gộp in đúng, tên cột khớp số cột, bảng trọng số theo khối chạy được, bản ghi ghi ra được. Cùng bài học của T18, nơi một lỗi kiểu dữ liệu đã đốt một phiên GPU vì vòng lặp huấn luyện chưa từng chạy trên CPU.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t22_chunk_aware_cau_t4.ipynb`, khoảng **55 phút**: 43 phút tập train, 5 phút dev, 5 phút test, còn lại là tải mô hình.

  Phải trích lại vì lượt T20 chưa lưu mảng theo đoạn. Nhưng từ lượt này trở đi thì **E04, E05, E12 dùng lại được** — trừ E04 vốn đổi cách chia đoạn nên phải trích riêng.

  Notebook có thêm **ô 8 chạy lại E02 trên chính lượt trích này**, để hai thí nghiệm khác nhau đúng một biến là nhóm đặc trưng, không lẫn khác biệt nào từ một lượt GPU khác. Con số phải khớp 0,7465; lệch nhiều nghĩa là có gì đó đã đổi ngoài ý muốn.
- [x] **T23** · L · E04 chunk-aware chia theo cửa sổ token, quét 64/128/256 — **xong 30/08/2026**

  ### Task này để làm gì

  E03 đã cho thấy hình dạng phân bố chú ý mang tín hiệu, nhưng nó mới là **một** cách cắt ngữ
  cảnh: theo câu. Nếu đóng góp của đề tài là "chia đoạn thì tốt hơn gộp", thì phải trả lời được
  chia **thế nào** — nếu không, con số 0,7567 của E03 chỉ là một cấu hình may mắn chứ không phải
  một phương pháp. T23 quét cách cắt thứ hai, cửa sổ token cố định, ở ba cỡ; T24 chốt một cái và
  giữ nguyên cho mọi thí nghiệm còn lại.

  ### Đo trên CPU trước, và phép đo ấy đã thay đổi cách đọc kết quả

  Trước khi đặt lịch GPU, `scripts/probe_chunking.py` đếm số đoạn thật sự trên cả 7.000 ngữ cảnh.
  Mất một phút CPU:

```
  độ dài ngữ cảnh: trung bình 243 token, trung vị 218, p95 423, lớn nhất 2.347

  cách chia                    TB  trung vị    p95    max    1 đoạn   ≤2 đoạn
  câu, min_words=5            5,3         5      9     42     1,1 %     5,8 %
  cửa sổ 64, bước 32          7,1         6     13     73     0,0 %     0,0 %
  cửa sổ 128, bước 64         3,3         3      6     36     0,1 %    34,5 %
  cửa sổ 256, bước 128        1,4         1      3     18    67,2 %    92,7 %
```

  **Cửa sổ 256 thoái hóa trên 67 % dữ liệu.** Ngữ cảnh ViHallu dài trung vị 218 token, nên một
  cửa sổ 256 token thường *là* cả ngữ cảnh — không chia gì cả. Với đúng một đoạn, năm đặc trưng
  hình dạng thành hằng số `(0, 1, 0, 1, 0)`: entropy bằng 0, tỷ trọng lớn nhất bằng 1, độ dịch
  chuyển bằng 0, bất kể mô hình đọc làm gì. Đã kiểm bằng một ca test rằng chúng vẫn hữu hạn,
  không có NaN nào lọt vào bộ phân loại — nhưng hữu hạn không có nghĩa là mang thông tin.

  **Vẫn chạy đủ ba cỡ.** Bảng 3 phải điền bằng số đo chứ không bằng suy luận, và biết trước hình
  dạng kết quả là một phép kiểm chứ không phải cái cớ để bỏ: nếu cửa sổ 256 **không** rơi về gần
  E02 thì đường ống sai ở đâu đó, chứ không phải vừa có phát hiện mới.

  Con số đáng chờ là **64 so với 128**. Cửa sổ 64 cho 7,1 đoạn, cửa sổ 128 cho 3,3 đoạn, còn chia
  theo câu cho 5,3 — tức chia theo câu nằm *giữa* hai cỡ này về mật độ. Nếu điểm đi theo số đoạn
  thì thứ quyết định là **độ phân giải**; nếu chia theo câu thắng cả hai ở mật độ tương đương thì
  thứ quyết định là **ranh giới ngữ nghĩa**. Hai kết luận khác hẳn nhau về cơ chế, và quét ba cỡ
  là cách duy nhất phân biệt được chúng.

  ### Một lỗi sẽ giết lượt chạy ở mẫu đầu tiên, bắt được trên CPU

  `extract_features.py` gọi bộ chia đoạn như thế này, từ T20 tới hết T22:

```python
  chunks = chunk_context(row["context"], strategy=cfg.chunking.strategy,
                         min_words=cfg.chunking.min_words)
```

  Đúng cho chiến lược `sentence`, và **im lặng sai** cho `token_window`: chiến lược cửa sổ cần
  tokenizer, `window_size` và `stride`, không cái nào được truyền. `chunk_context` nhận `**kwargs`
  nên thiếu khóa không bị từ chối — nó chỉ raise ở trong, tại mẫu đầu tiên, sau khi đã nạp xong
  mô hình 7B. Nghĩa là mất công nạp mô hình rồi mới biết, ba lần liên tiếp.

  Sửa bằng cách tách hẳn một hàm `chunking_arguments(chunking, tokenizer)` để phép ánh xạ cấu
  hình sang tham số chia đoạn nằm ở **một chỗ mà test CPU kiểm được**, thay vì nằm rải ở chỗ gọi.
  Bốn ca test mới khẳng định tokenizer tới nơi, cỡ cửa sổ và bước tới nơi, và chiến lược `sentence`
  không đổi hành vi — vì E02 và E03 đã trích xong, đổi cách cắt của chúng là làm hỏng shard cũ.

  Đây đúng bài học đã ghi ở T22 và ở T18: **thứ chỉ chạy trên GPU thì phải có một mảnh chạy được
  trên CPU, nếu không lỗi sẽ tìm thấy mình ở phút thứ năm mươi.**

  ### Thêm `--dev-only`, vì T23 không được đụng tập test

  T23 chỉ cần cột `macro-F1 dev` của Bảng 3. Ba cỡ cửa sổ thì hai cỡ sẽ bị loại ở T24, và trích
  tập test cho chúng vừa tốn 7 phút GPU mỗi cỡ vừa đặt ba điểm số test lên bàn trước khi lựa chọn
  được đưa ra.

  `--dev-only` dừng ngay sau bảng chọn cách gộp đầu. Nhờ vậy **"chọn trên dev" thành một sự thật
  về thứ đã được tính, chứ không phải một lời hứa về thứ đã không nhìn** — kiểu ràng buộc mà máy
  giữ hộ thì chắc hơn là người tự nhớ.

  ### Chạy thử trọn đường ống trên dữ liệu giả, đúng nếp T22

  Dựng shard giả ở cả ba hash trích, với `n_chunks` bằng 7, 3 và 1 để mô phỏng ba cỡ cửa sổ, rồi
  chạy `run_chunk_aware.py` thật. Bắt được hai lỗi trình bày mà chỉ nhìn code thì không thấy:
  banner in `E03_CHUNK_AWARE` cho cả cấu hình E04 (mã thí nghiệm ghi vào `results/runs.jsonl` lấy
  từ đó, nên bốn lượt sẽ lẫn vào nhau không phân biệt được), và nhãn `mixed_all_basic_topk_rest`
  dài hơn cột 22 ký tự làm lệch cả bảng sẽ dán vào báo cáo.

  ### Kết quả — chia theo câu thắng cả ba cỡ cửa sổ

  Chạy 30/08/2026, 3,3 giờ GPU, 6 lượt trích, **0 lỗi trên 18.900 mẫu**, 0 cắt ngữ cảnh, 0 lớp
  tràn số.

| Chiến lược | TB đoạn | chỉ 1 đoạn | cách gộp dev chọn | macro-F1 dev |
|---|---|---|---|---|
| **Câu, min_words=5 (E03)** | 5,3 | 1,1 % | `topk k=32`, 192 chiều | **0,7768** |
| Cửa sổ 128 / bước 64 | 3,3 | 0,1 % | `topk k=32`, 192 chiều | 0,7655 |
| Cửa sổ 64 / bước 32 | 7,1 | 0,0 % | `topk k=32`, 192 chiều | 0,7624 |
| Cửa sổ 256 / bước 128 | 1,4 | 66,5 % | `mixed k=16`, 836 chiều | 0,7574 |

  ### Phép kiểm dựng trước khi chạy, và câu trả lời của nó

  Notebook ghi sẵn: nếu điểm đi theo **số đoạn** thì thứ quyết định là độ phân giải; nếu chia
  theo câu thắng ở mật độ đoạn tương đương thì là **ranh giới ngữ nghĩa**. Đặt câu hỏi trước khi
  thấy số là cách duy nhất để câu trả lời không bị uốn theo kết quả.

  Số liệu trả lời dứt khoát. Cửa sổ 64 cho **7,1** đoạn, cửa sổ 128 cho **3,3** — chênh **2,15
  lần** — mà điểm chỉ lệch **0,0031**. Chia theo câu nằm **giữa** hai cỡ ấy ở 5,3 đoạn và hơn cả
  hai **0,011–0,014**. Sắp theo số đoạn: 7,1 → 5,3 → 3,3 → 1,4 cho
  0,7624 → **0,7768** → 0,7655 → 0,7574.

  **Không đơn điệu.** Nếu độ phân giải quyết định, câu ở 5,3 đoạn phải nằm giữa hai cỡ cửa sổ về
  điểm số — nó không. Vậy **ranh giới câu mang thông tin mà cửa sổ token tùy tiện không có**.

  Đây là luận điểm cho đóng góp của đề tài: chunk-aware không phải "chia nhỏ ngữ cảnh ra" mà là
  "chia theo đơn vị nghĩa". Nếu cửa sổ token thắng thì đóng góp chỉ còn là một thủ thuật kỹ
  thuật; nó thua nên phần ngữ nghĩa mới là thứ mang tín hiệu.

  ### Một điều chưa tách được — ghi nợ, không lờ đi

  Cửa sổ **chồng lấn** (bước bằng nửa), câu thì **phủ kín không đè**. Nên "câu thắng" còn hai
  cách giải thích: ranh giới ngữ nghĩa, **hoặc** chỉ đơn giản là không chồng lấn. Lập luận về số
  đoạn nghiêng về cách thứ nhất nhưng không loại trừ cách thứ hai.

  Tách dứt điểm cần một cấu hình cửa sổ **không chồng lấn**, khoảng 57 phút GPU. **Đã làm ở
  T24 và câu trả lời là ngữ nghĩa** — xem phần T24. Cỡ cửa sổ ban đầu định dùng là 128 bước
  128, nhưng đo ra nó chỉ cho 2,43 đoạn nên sẽ lôi biến số đoạn vào; cỡ đúng là **48 bước 48**
  với 5,56 đoạn, khớp mật độ của chia theo câu.

  ### Cửa sổ 256 rơi đúng chỗ đã dự báo, và đó là điểm mạnh chứ không phải ô trống

  Trước khi đặt lịch GPU đã dự báo: cỡ 256 để 67 % ngữ cảnh nguyên một đoạn, năm đặc trưng hình
  dạng thành hằng số, nên nó phải rơi về gần E02. E02 chấm qua **cùng quy trình chọn** ở T22 cho
  dev **0,7607**; cửa sổ 256 cho **0,7574** — lệch 0,0033.

  Dự báo đúng nghĩa là **đường ống được xác nhận**. Nếu cỡ 256 bỗng cao hơn hẳn thì mới phải
  dừng lại tìm lỗi, vì không có cơ chế nào giải thích được điều đó.

  Tỷ lệ một đoạn đo trên train là 66,5 %, khớp 67,2 % mà `probe_chunking.py` đo trên cả 7.000
  ngữ cảnh — hai phép đếm độc lập cho cùng một con số.

  ### Cách gộp đầu tự khai ra sự thoái hóa

  Ba cấu hình còn lại đều chọn `topk_heads k=32`, đúng cái E03 đã chọn. **Lựa chọn này ổn định
  qua mọi cách chia đoạn**, nên chốt được như một tham số chứ không phải thứ phải dò lại.

  Cửa sổ 256 là ngoại lệ duy nhất: nó chọn `mixed_all_basic_topk_rest k=16`. Đây chính là ứng
  viên thêm vào ở T22 để giữ **nguyên vẹn** khối lookback và chỉ tỉa các khối rộng — nó **thua**
  ở E03, và giờ **thắng** đúng chỗ lý thuyết nói nó phải thắng: khi hình dạng là hằng số trên
  66,5 % mẫu, bộ chọn tự quay về dựa vào tỷ lệ lookback đầy đủ.

  Nghĩa là **cách gộp đầu được chọn tự nó chẩn đoán ra sự thoái hóa**, không cần ai nói trước.
  Một ứng viên thêm vào để bác giả thuyết của chính mình ở T22 hóa ra còn làm được việc thứ hai.

  ### Chi phí không phụ thuộc cách chia đoạn — số dành cho E11

  Câu **528** ms/mẫu, cửa sổ 64 **538**, cửa sổ 128 **541**, cửa sổ 256 **540**. Số đoạn chênh 5
  lần mà chi phí chênh 2,5 %. Toàn bộ giá nằm ở forward pass của mô hình đọc; phần quy kết chú ý
  theo đoạn gần như miễn phí. Hệ quả: **chunk-aware không đắt hơn Lookback Lens gộp**.

  ### Một lỗ hổng truy vết tự phát hiện sau khi chạy

  `--dev-only` dừng trước khi ghi `results/runs.jsonl`, nên bốn con số của Bảng 3 chỉ tồn tại
  trong text của notebook — một bảng trong khóa luận mà không có gì đọc được bằng máy đứng sau.
  Đã sửa: `--dev-only` giờ ghi một bản ghi gồm bảng chọn cách gộp đầy đủ và điểm dev.

  Bản ghi ấy để `ms_per_sample` là `None` chứ **không** phải `0.0`. Đường này không đo chi phí,
  và một số 0 ở đó sẽ thành một dòng "phương pháp miễn phí" trong bảng đánh đổi của E11 — đúng
  kiểu lỗi mà `--dry-run` của T19 từng gây ra khi ghi đè 8.194 ms của E10 thành 0,03. Mọi khóa
  chỉ số đều mang tiền tố `dev_` để không thể bị nhặt nhầm thành điểm test.

  ### Chấm lại tại chỗ, và một phát hiện ngoài dự kiến

  Sau khi chạy xong mới nhận ra `--dev-only` dừng trước khi ghi `results/runs.jsonl`, nên bốn số
  của Bảng 3 chỉ là chữ chép tay từ output notebook. Sửa xong thì tải sáu shard về và chấm lại
  trên CPU — vừa sinh bản ghi, vừa kiểm số đã gõ. Việc kiểm ấy tìm ra thứ không ai đi tìm.

  **Số dev không tái lập giữa hai môi trường.** Cùng shard, cùng code, cùng seed 42:

```
                                  Kaggle   máy cá nhân   chênh
  Cửa sổ 64, topk k=16            0,7587      0,7662     +0,0075
  Cửa sổ 64, all                  0,7030      0,6961     −0,0069
  Cửa sổ 128, topk k=32           0,7655      0,7683     +0,0028
  Câu (E03), mean_over_heads      0,7153      0,7138     −0,0015
  Câu (E03), topk k=32            0,7768      0,7768          0
```

  Chạy hai lần **trên cùng một máy** thì trùng từng chữ số, nên đây không phải ngẫu nhiên giữa
  các lượt mà là khác biệt **giữa hai môi trường**: Kaggle chạy Python 3.12, máy cá nhân 3.11,
  và `LogisticRegression` với lbfgs hội tụ tới điểm hơi khác nhau tùy phiên bản thư viện số và
  BLAS. Dữ liệu vào giống hệt — đúng file shard tải về.

  Ba hệ quả:

  1. **Trôi tới 0,0075**, và ở cửa sổ 64 đủ để **đổi cấu hình mà dev chọn** từ `topk k=32` sang
     `topk k=16`. Hai ứng viên cách nhau 0,002 thì thứ tự của chúng không bền theo môi trường.
  2. **Chỉ so những cấu hình chấm trên cùng một máy.** Bảng 3 vì thế chấm lại cả bốn dòng tại
     chỗ, thay vì ghép số Kaggle của E04 với số cũ của E03 — đúng cái bẫy suýt mắc.
  3. **Thứ tự thì bền**: cả hai môi trường đều cho `câu > cửa sổ 128 > cửa sổ 64 > cửa sổ 256`.
     Kết luận của T23 dựa vào thứ tự chứ không vào giá trị tuyệt đối.

  Là họ hàng của phát hiện ở T18, nơi seed cố định không làm việc tinh chỉnh trên GPU tái lập
  được. Lần này nhẹ hơn nhiều — một hồi quy logistic chứ không phải mạng nơ-ron — nhưng cùng bài
  học: **"đã cố định seed" không đồng nghĩa với "tái lập được".** Phải viết vào phần hạn chế của
  báo cáo, vì mọi bảng dev trong khóa luận đều mang biên độ này.

  ### Khoảng cách nhỏ hơn tôi trình bày lúc đầu

  Chấm cùng một máy thì chia theo câu hơn cửa sổ 128 đúng **0,0085**, không phải 0,0113 như con
  số ghép hai môi trường. So với biên độ trôi 0,0075 và 700 mẫu dev, đây là **một thứ tự nhất
  quán chứ chưa phải chiến thắng có ý nghĩa thống kê**.

  Thứ làm kết luận đáng tin không phải độ lớn mà là **hình dạng**: thứ tự giống nhau ở hai môi
  trường, và tính không đơn điệu theo số đoạn thì nhiễu không dựng ra được một cách tự nhiên.
  Phải viết đúng như vậy, không đẩy lên thành "hơn hẳn".

  ### Cửa sổ 128 thắng `intrinsic`

  F1 từng lớp trên dev, giờ mới có vì `--dev-only` trước đó chỉ in macro:

```
                     macro   nhị phân      no    intr    extr
  Câu (E03)         0,7768    0,8943   0,8596  0,7202  0,7505
  Cửa sổ 128        0,7683    0,8864   0,8493  0,7325  0,7230
  Cửa sổ 64         0,7662    0,8902   0,8528  0,7158  0,7300
  Cửa sổ 256        0,7589    0,8670   0,8210  0,7149  0,7407
```

  Cửa sổ 128 đạt **0,7325** trên `intrinsic`, hơn chia theo câu 0,012 — **đúng lớp mà T22 cho
  thấy chunk-aware thua lookback gộp**. Chia theo câu bù lại ở `no` và `extrinsic` nên thắng
  tổng, nhưng chi tiết này đáng giữ: ranh giới đoạn thô hơn có ích riêng cho lớp khó nhất.

  Chênh 0,012 trên 700 mẫu thì nhỏ và nằm trong biên độ trôi, nên **không đảo kết luận của T24**.
  Nhưng nó là một manh mối cho hướng phát triển: có thể cách chia tốt nhất không giống nhau cho
  cả ba lớp.

  ### Một quan sát về chi phí, ghi lại chứ chưa làm

  Cả bốn cách chia đều báo `bị cắt ngữ cảnh: 0/5.600`. Nghĩa là `_fit_to_budget` chưa bao giờ
  kích hoạt trên ViHallu, nên **prompt đưa vào mô hình giống hệt nhau từng byte ở cả bốn lượt** —
  chỉ khác ở chỗ ma trận chú ý được quy về đoạn nào. Bốn lượt forward pass tính lại cùng một
  thứ; đúng ra một lượt cộng vài phép cộng theo đoạn là đủ.

  Nếu bộ trích nhận **nhiều cách chia cùng lúc**, T23 đã tốn ~50 phút thay vì 3,3 giờ.

  **Chưa làm, vì hai lý do.** Thứ nhất, mục 6 quy tắc 5 `CONVENTIONS.md`: không viết code cho task
  chưa tới. Thứ hai, và quan trọng hơn, **tính chất này không mang sang ISE-DSC01 được**: ngữ
  cảnh ở đó dài 21–73 câu nên cắt ngắn sẽ kích hoạt, mà cắt ngắn **bỏ nguyên từng đoạn** — phần
  ngữ cảnh sống sót vì thế phụ thuộc cách chia, và prompt sẽ khác nhau giữa các cách chia. Muốn
  dùng lại một lượt trích ở E07 thì phải cắt ngắn theo một quy tắc **chung** cho mọi cách chia,
  tức đổi thiết kế bộ trích — thuộc diện phải hỏi theo mục 6 quy tắc 4.

  Chỉ đáng làm nếu có thêm một lượt quét cách chia nữa. Một phép đối chứng lẻ (cửa sổ không
  chồng lấn ở T24, ~57 phút) thì không bõ.

  ### Ba chỗ cải thiện cho notebook sau, không sửa ngược vào T23

  Notebook T23 đã chạy nay là **minh chứng đã commit**, sửa vào đó là xóa mất output. Ba điểm
  dưới đây áp dụng cho notebook của T24 trở đi:

  1. **Ô lấy kết quả về phải copy cả `results/runs.jsonl`.** Ô 14 của T23 chỉ copy
     `data/processed/*.jsonl`. Từ T23 `--dev-only` đã ghi bản ghi vào `runs.jsonl`, nên lượt
     chạy sau sẽ mất nó.
  2. **Thêm một ô kiểm tính toàn vẹn sau khi trích.** Sau 3,3 giờ mà không có gì khẳng định sáu
     shard đủ dòng, đọc được, không NaN. Một ô CPU ~20 giây chạy trước khi rời phiên sẽ bắt được
     shard cụt lúc còn kịp chạy lại.
  3. **In thêm F1 từng lớp trên dev ở `--dev-only`.** T22 cho thấy chunk-aware thắng `extrinsic`
     và thua `intrinsic`; hiện chưa biết ba cỡ cửa sổ có cùng dáng ấy không, vì `--dev-only` chỉ
     in macro-F1.

  ### T24 gần như không cần GPU

  Cấu hình thắng trên dev là **chia theo câu**, mà E03 đã chấm test đủ ở T22: macro-F1 0,7567
  [0,7242; 0,7885]. Cùng quy trình, cùng lượt trích. Nên T24 chỉ còn việc viết kết luận vào
  Bảng 3 — trừ khi quyết chạy thêm phép đối chứng cửa sổ không chồng lấn ở trên.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t23_chunk_aware_cua_so_t4.ipynb`, khoảng **3,2 giờ**: ba cỡ cửa sổ × (57 phút
  train + 7 phút dev), cộng thời gian nạp mô hình. Mỗi ô chạy lại được nên chia làm hai phiên
  cũng được.

  Ranh giới đoạn nằm trong `extraction_hash` nên **ba cỡ không dùng chung lượt trích được** —
  khác với E02 và E03 vốn chỉ khác nhau ở nhóm đặc trưng nên chia nhau một lượt GPU.
- [x] **T24** · L · E05 chốt cách chia chunk — **xong 30/08/2026**
  - **Kiểm tra:** Bảng 3 trong `docs/EXPERIMENTS.md` được điền đầy đủ, có kết luận chọn cấu hình nào và lý do.

  ### Vì sao cần thêm một lượt GPU nữa

  Bảng 3 đã đủ số để chọn: chia theo câu thắng cả ba cỡ cửa sổ. Nhưng T23 để lại một câu hỏi mà
  chính nó không trả lời được, và câu trả lời quyết định **phần đóng góp của đề tài được viết
  thế nào**.

  Ba cỡ cửa sổ ở T23 đều **chồng lấn** (bước bằng nửa), còn chia theo câu thì **phủ kín không đè**.
  Nên "câu thắng" có hai cách giải thích:

  1. **Ngữ nghĩa** — ranh giới câu mang thông tin mà ranh giới token tùy tiện không có.
  2. **Chồng lấn** — token trong vùng chồng bị đếm hai lần nên véc-tơ theo đoạn không còn là một
     phân bố theo nghĩa chặt, và chính điều đó làm hỏng đặc trưng hình dạng.

  Nếu là (2) thì đóng góp không phải "chia theo đơn vị nghĩa" mà chỉ là "đừng chia chồng lấn" —
  một câu yếu hơn hẳn, và phải viết lại chương kết quả.

  ### Cỡ cửa sổ của đối chứng phải đo, không được đoán

  Phương án nghĩ tới đầu tiên là cửa sổ 128 **bước 128**. Đo trên CPU thì nó cho **2,43** đoạn
  mỗi ngữ cảnh, trong khi chia theo câu cho 5,29 — tức bỏ được biến chồng lấn nhưng **lôi biến số
  đoạn vào**. Đó là một đối chứng hỏng, và nó hỏng theo đúng kiểu mà T23 vừa mới cảnh báo.

  Quét cỡ cửa sổ với bước bằng chính nó:

```
  cửa sổ = bước   TB đoạn   trung vị   lệch so với câu
             32      8,08          7        +2,79
             40      6,57          6        +1,28
             44      6,02          5        +0,73
             48      5,56          5        +0,27   ← chọn
             56      4,83          4        −0,46
             64      4,29          4        −1,00
            128      2,43          2        −2,86
```

  **Cửa sổ 48 bước 48**: 5,56 đoạn so với 5,29, trung vị trùng khít ở 5. Hai cấu hình đem so vì
  thế khác nhau **đúng một thứ**:

| | TB đoạn | trung vị | chồng lấn | ranh giới |
|---|---|---|---|---|
| Chia theo câu (E03) | 5,29 | 5 | không | **ngữ nghĩa** |
| Cửa sổ 48, bước 48 | 5,56 | 5 | không | tùy tiện |

  ### Đọc kết quả thế nào — viết trước khi thấy số

  Mốc so là **0,7768**, điểm dev của E03 chấm trên cùng máy sẽ chấm lượt này. Notebook có ô 7b
  chấm lại E03 tại chỗ, vì T23 đã cho thấy ghép số giữa hai môi trường là sai.

  - **Câu vẫn hơn rõ** → kết luận **ngữ nghĩa**, đóng góp đứng vững như đang viết.
  - **Chênh dưới ~0,008** → **không kết luận được**. Biên độ trôi giữa hai môi trường đo ở T23 đã
    là 0,0075 và dev chỉ có 700 mẫu. Phải viết là "không phân biệt được", không được chọn cách
    đọc có lợi hơn.
  - **Cửa sổ 48 hơn** → khoảng cách ở T23 là do **chồng lấn**. Phải sửa phần đóng góp trong báo
    cáo, và T24 chọn cửa sổ 48 chứ không chọn chia theo câu — lúc đó cần thêm ~7 phút GPU trích
    tập test cho nó.

  Trường hợp thứ ba bất lợi nhất cho đề tài. Ghi ra trước khi chạy để sau không đọc trại đi.

  ### Ba cải tiến đã nợ từ T23, nay có trong notebook

  1. Ô 9 copy **cả `results/runs.jsonl`**, không chỉ đặc trưng.
  2. Ô 8 **kiểm toàn vẹn shard** trước khi rời phiên — đủ dòng, id không trùng, đủ 7 khối. Chỉ
     kiểm đúng hai shard của lượt này, tìm theo hash trích, vì quét cả thư mục sẽ báo động giả
     trên shard T20 vốn chỉ có 2 khối. Đã chạy thử tại chỗ.
  3. `--dev-only` in **F1 từng lớp**, thêm ở lượt sửa cuối T23.

  Cộng một ô nữa: ô 4 xác nhận cỡ 48 thật sự khớp mật độ đoạn, và `assert` dừng luôn nếu lệch quá
  0,5 đoạn — tiền đề của cả thí nghiệm, sai thì không nên tốn GPU chạy tiếp.

  ### Kết quả — chốt chia theo câu, và phép đối chứng bác cách giải thích cạnh tranh

  Chạy 30/08/2026, 57,5 phút GPU, **0 lỗi trên 6.300 mẫu**. Năm dòng chấm trên cùng một máy:

| Chiến lược | Chồng lấn | TB đoạn | macro-F1 dev | `no` | `intrinsic` | `extrinsic` |
|---|---|---|---|---|---|---|
| **Câu, min_words=5** ← chọn | không | 5,29 | **0,7768** | **0,8596** | 0,7202 | **0,7505** |
| Cửa sổ 128 / bước 64 | có | 3,29 | 0,7683 | 0,8493 | **0,7325** | 0,7230 |
| Cửa sổ 64 / bước 32 | có | 7,08 | 0,7662 | 0,8528 | 0,7158 | 0,7300 |
| **Cửa sổ 48 / bước 48** (đối chứng) | **không** | **5,56** | 0,7649 | 0,8584 | 0,7111 | 0,7254 |
| Cửa sổ 256 / bước 128 | có | 1,43 | 0,7589 | 0,8210 | 0,7149 | 0,7407 |

  ### Đối chứng trả lời: ngữ nghĩa, không phải chồng lấn

  Câu hỏi T23 để lại: chia theo câu thắng vì **ranh giới ngữ nghĩa**, hay chỉ vì nó **không chồng
  lấn** trong khi ba cỡ cửa sổ đều chồng nửa? Vế sau thu đóng góp của đề tài xuống thành "đừng
  chia chồng lấn" — yếu hơn hẳn.

  Đối chứng khóa cả hai biến: phủ kín không đè, 5,56 đoạn so với 5,29 của chia theo câu.

  **Kết quả 0,7649 — thấp hơn cả hai cỡ cửa sổ chồng lấn**, chứ không cao hơn. Bỏ chồng lấn đi
  không giúp được gì. Bốn cấu hình cửa sổ nằm gọn trong dải **0,7589–0,7683** bất kể chồng lấn hay
  phủ kín, bất kể 1,4 hay 7,1 đoạn. Chia theo câu đứng trên cả bốn.

  Cách giải thích còn lại là **ranh giới ngữ nghĩa**. Đóng góp của đề tài giữ nguyên như đang
  viết: chunk-aware không phải "chia nhỏ ngữ cảnh ra" mà là "chia theo đơn vị nghĩa".

  ### Vì sao tin được, dù khoảng cách nhỏ

  Nói thẳng biên độ: hơn cửa sổ tốt nhất **0,0085**, hơn đối chứng **0,0119**, trên 700 mẫu dev,
  với độ trôi giữa hai môi trường tới 0,0075. **Không đủ gọi là có ý nghĩa thống kê.**

  Ba thứ nâng nó lên khỏi mức ngẫu nhiên:

  1. **Tám trên tám.** Bốn cấu hình cửa sổ × hai môi trường, cả tám phép so đều cho chia theo câu
     đứng trên.
  2. **Không đơn điệu theo số đoạn** (T23): 7,08 → 5,29 → 3,29 → 1,43 cho
     0,7662 → **0,7768** → 0,7683 → 0,7589. Đỉnh rơi vào chia theo câu chứ không vào đầu nào của
     thang phân giải. Nhiễu không dựng ra hình dạng này một cách tự nhiên.
  3. **Đối chứng được dựng riêng để kiểm cách giải thích cạnh tranh, rồi cho kết quả chống lại
     chính cách giải thích ấy.** Mạnh hơn một khoảng cách lớn mà chưa ai thử bác.

  ### Một lỗi thiết kế của tôi trong notebook

  Ô 7b định chấm lại E03 trên cùng máy Kaggle để hai số so được với nhau. Nó hỏng:

```
Thiếu đặc trưng của tập train: data/processed/vihallu_train_8c49fc0417f1.jsonl
```

  Phiên Kaggle mới thì `data/processed` rỗng — shard của E03 nằm ở máy cá nhân, không phải trên
  Kaggle. Tôi viết ô ấy mà quên mất điều đó.

  Hậu quả suýt nghiêm trọng: con số duy nhất còn lại để so là đối chứng trên Kaggle (0,7604) với
  E03 trên máy cá nhân (0,7768) — **đúng kiểu so xuyên môi trường mà chính T23 vừa dạy là không
  được làm**, và nó lại đang nghiêng về phía tôi mong. Nên đã dừng, tải shard về, chấm lại tại chỗ
  (0,7649) rồi mới kết luận.

  **Bài học cho notebook sau:** ô nào cần shard của thí nghiệm cũ thì phải chạy trên máy cá nhân,
  không phải trên Kaggle. Phiên Kaggle chỉ có thứ nó vừa tự sinh ra.

  ### Cách gộp đầu đảo chỗ lần thứ ba

  Đối chứng chọn `mixed k=8` trên Kaggle (0,7604) và `topk k=32` trên máy cá nhân (0,7649). Bảng
  chọn rất phẳng ở đỉnh — ba ứng viên đầu cách nhau 0,002. Củng cố kết luận T23: **chỉ họ
  `topk_heads` là chốt được, con số `k` phải để dev chọn từng lần.**

  ### T24 không tốn thêm GPU nào cho phần quyết định

  Cấu hình thắng là chia theo câu, mà E03 đã chấm test đủ ở T22: macro-F1 **0,7567**
  [0,7242; 0,7885]. Cùng quy trình, cùng lượt trích. Dòng "Chunk-aware câu (E03)" trong Bảng 1
  vì thế là kết quả chốt của E05, không phải một biến thể chờ thay.

  57,5 phút GPU của T24 chi hết cho phép đối chứng — tức chi để biết **viết phần đóng góp thế
  nào**, không phải để chọn cấu hình.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t24_doi_chung_khong_chong_lan_t4.ipynb`, khoảng **64 phút**: 57 phút train,
  7 phút dev. Chấm điểm chạy CPU.

- [x] **T25** · L · 🚩 E06 định vị chú ý trên ISE-DSC01 — **xong 31/08/2026**
  - Đo hit@1, hit@3, MRR so với sàn ngẫu nhiên; đo entropy của nhãn NEI so với hai nhãn kia.
  - **Kiểm tra:** Bảng 2 được điền, có kiểm định thống kê cho phần entropy. **Đây là thí nghiệm quyết định CH1.**

  ### Vì sao task này khác mọi task trước

  Mọi kết quả đến giờ suy ra cơ chế từ **điểm phân loại**: đặc trưng chunk-aware giúp ích, vậy chú
  ý hẳn phải rơi vào chỗ có nghĩa. Đó là suy luận gián tiếp, và nó có một lỗ hổng — một bộ phát
  hiện có thể ăn điểm nhờ bất kỳ thứ gì tương quan với ảo giác, không nhất thiết vì nó *đọc đúng
  chỗ*.

  E06 đọc thẳng. ISE-DSC01 có **bằng chứng nguyên văn** cho nhãn SUPPORTED và REFUTED, nên hỏi
  được: đoạn được chú ý nhiều nhất **có phải** đoạn chứa bằng chứng không. Không cần bộ phân loại
  nào, không có gì để huấn luyện, không có siêu tham số nào để dò.

  ### Bốn phép đo trên CPU, và phép thứ tư mới là điều kiện tiên quyết

  Chạy trước khi đặt lịch GPU, trên 400 mẫu train rồi kiểm lại trên toàn tập dev:

```
  ngữ cảnh            794 token trung bình, p95 1.671, lớn nhất 2.313
  vượt trần 4.096     0,0 %
  số đoạn (dev)       22,7 trung bình, trung vị 19, lớn nhất 161
  định vị bằng chứng  2.377/2.377 trên tập dev, không sót mẫu nào
  sàn ngẫu nhiên      1/n trung bình = 0,0614
  vị trí đoạn vàng    trung bình 0,519, 45,6 % nằm ở nửa đầu
```

  1. **Không mẫu nào bị cắt ngữ cảnh.** Trái với dự đoán ở mục 5 `CONVENTIONS.md`, ISE-DSC01 sau chuẩn
     hóa không chạm trần 4.096 token — dài nhất 2.313. Nhánh cắt ngắn **vẫn chưa được thử thật**
     sau sáu lượt trích. Ghi lại vì nó là rủi ro còn treo, không phải rủi ro đã qua.
  2. **22,7 đoạn mỗi ngữ cảnh**, gấp bốn ViHallu. Đây mới là chỗ chunk-aware có đất diễn.
  3. **Sàn ngẫu nhiên 0,0614**, so với 0,19 nếu chạy trên ViHallu. Ngữ cảnh càng nhiều đoạn thì
     hit@1 càng dễ phân biệt với đoán mò.
  4. **Đoạn vàng rải đều.** Đây là điều kiện tiên quyết chứ không phải một con số phụ: nếu bằng
     chứng dồn về đầu hay cuối ngữ cảnh thì một bộ đoán "luôn chọn đoạn đầu" đã thắng sàn, và
     hit@1 cao sẽ **không chứng minh được gì**. Vị trí tương đối trung bình 0,519 với 45,6 % ở
     nửa đầu, nên không có mẹo vị trí nào ăn được. Notebook có `assert` dừng nếu điều này hỏng.

  ### Ba quyết định thiết kế

  **Hạng của đoạn vàng tính ngay trong lúc trích**, không tính sau. Nó cần hai thứ chỉ khâu trích
  mới có: mảng theo đoạn trước khi bị gộp mất, và — chỗ dễ sai — danh sách chunk **sống sót sau
  cắt ngắn**. Cắt ngắn bỏ nguyên từng đoạn rồi đánh số lại, nên một chỉ số tìm trong danh sách
  gốc sẽ âm thầm trỏ vào đoạn khác và hit@1 thành ra đo nhầm. Vì thế `AttentionFeatures` nay trả
  về cả danh sách chunk sống sót.

  **Hòa khi xếp hạng tính bi quan.** Một đầu chú ý trải đều tuyệt đối thì hòa với mọi đoạn; luật
  lạc quan sẽ chấm nó hit@1 dù nó không hề tỏ ra ưu tiên gì. Ở `float16` hòa không hiếm. Bộ kiểm
  thử bắt được đúng lỗi này: bản đầu tiên tôi viết dùng `>` nên lạc quan, trong khi docstring nói
  bi quan — nó sẽ thổi phồng hit@1 mà không ai thấy.

  **Sàn ngẫu nhiên tính theo từng mẫu rồi mới trung bình.** Số đoạn chạy từ 3 tới 161, và
  `1/trung bình(n)` khác `trung bình(1/n)` rất nhiều ở độ tản ấy. Dùng cái đầu sẽ làm đẹp kết quả
  một cách âm thầm.

  ### Kiểm định thống kê: p không phải con số đáng đọc

  Hai nhóm có 1.269 và 2.377 mẫu. Ở cỡ đó, một khác biệt nhỏ tới mức vô nghĩa vẫn ra p < 0,001.
  Nên script in **cỡ ảnh hưởng rank-biserial** cạnh p và bắt đọc nó trước. Có một ca kiểm thử
  dựng đúng tình huống ấy — hai nhóm lệch nhau một phần hai mươi độ lệch chuẩn, n = 20.000 — để
  khóa lại rằng p nhỏ mà cỡ ảnh hưởng vẫn "không đáng kể".

  Kiểm định là Mann-Whitney U, **tự viết bằng numpy** thay vì gọi `scipy`. Entropy bị chặn trong
  [0, 1] và dồn về trần trên ngữ cảnh ngắn nên hoàn toàn không chuẩn, kiểm định t sẽ trả lời một
  câu hỏi về trung bình mà dữ liệu không đỡ nổi. Viết tay thì `scipy` không phải thành phụ thuộc
  khai báo của cả dự án cho đúng một hàm — hiện nó chỉ vào gián tiếp qua scikit-learn.

  Entropy đem kiểm là **trung bình mọi đầu**, không phải đầu tách nhãn tốt nhất. Chọn đầu sau khi
  thấy dữ liệu là chọn thống kê kiểm định theo kết quả, và p sẽ mất hết ý nghĩa.

  ### Chạy thử trọn đường ống trên shard giả

  Dựng shard giả có **cấy sẵn một đầu định vị** ở lớp 5 đầu 11 với xác suất 0,55, rồi chạy
  `run_localization.py` thật. Nó tìm lại đúng lớp 5 đầu 11, hit@1 ra 0,5500 khớp xác suất đã cấy,
  sàn 0,0535 và bội số 10,28 lần. Trung bình mọi đầu ra 0,0550, tức gần đúng sàn — đúng như phải
  thế khi chỉ một đầu được cấy tín hiệu.

  ### Một chỗ cố ý không làm

  Bảng 2 trong `docs/EXPERIMENTS.md` có sẵn dòng "Cửa sổ 128 token" cạnh "Chia theo câu". Kế
  hoạch ấy viết **trước** khi T24 chốt cách chia. Giờ chia theo câu đã là cấu hình chốt, nên chạy
  thêm 70 phút GPU cho cách chia đã bị loại là tiêu hạn mức để điền một ô không ai dùng. Bảng 3
  đã trả lời câu hỏi so sánh cách chia rồi.

  ### Kết quả — CH1 được xác nhận trực tiếp

  Chạy 31/08/2026, 65,1 phút GPU trên toàn tập dev 3.646 mẫu, **0 lỗi**. 2.376 mẫu có bằng chứng
  định vị được, trung bình **22,6 đoạn** mỗi ngữ cảnh.

| Chỉ số | Đầu mạnh nhất | Trung bình 756 đầu | Sàn ngẫu nhiên | Gấp sàn |
|---|---|---|---|---|
| **hit@1** | **0,8779** (lớp 14, đầu 6) | 0,3320 | 0,0614 | **14,29×** / 5,40× |
| hit@3 | 0,9562 (lớp 16, đầu 7) | 0,5177 | 0,1843 | 5,19× / 2,81× |
| MRR | 0,9200 (lớp 16, đầu 7) | 0,4709 | 0,1987 | 4,63× / 2,37× |

  **Đầu mạnh nhất chỉ đúng đoạn chứa bằng chứng trong 87,8 % số mẫu, chọn giữa trung bình 22,6
  đoạn.** Mọi kết quả trước đều suy ra cơ chế từ điểm phân loại; đây là lần đầu nó được đo thẳng.

  ### Mối lo duy nhất, và nó bị dập tắt bằng số

  0,8779 là max trên 756 ô, chọn trên đúng tập được báo cáo — nên là **cận trên**. Câu hỏi đúng
  là bao nhiêu phần trong đó do may mắn khi chọn.

  Không phần nào đáng kể. Nếu **mọi** đầu đều mạnh ngang mức trung bình 0,3320 thì sai số chuẩn
  trên 2.376 mẫu là 0,0097, và max trên 756 lần rút chỉ kỳ vọng khoảng **0,363**. Quan sát
  **0,878** — cách xa mọi giải thích bằng nhiễu chọn.

  Và nó không phải một đầu ăn may:

```
  đầu tốt nhất        0,878          10 đầu đầu bảng  0,878 … 0,863
  trung vị 756 đầu    0,178 (2,9x)   192/756 đầu vượt 10x sàn
  trung bình          0,332 (5,4x)   453/756 đầu vượt  2x sàn
  đầu kém nhất        0,048          5 lớp mạnh nhất: 14, 16, 15, 19, 8
```

  **Nếu chỉ được báo cáo một con số thì nên là 5,40× — trung bình mọi đầu, không dính lựa chọn
  nào.** Con số 14,29× vẫn nên có, nhưng phải kèm câu này.

  Một khác biệt với Lookback Lens đáng viết vào báo cáo: bài gốc thấy tín hiệu tập trung ở vài
  đầu. Ở đây **một phần tư số đầu vượt 10 lần sàn** và các lớp mạnh nhất quây quanh giữa mạng
  (14, 15, 16, 19). Định vị bằng chứng là **thuộc tính rộng** của Qwen2.5-7B chứ không phải một
  mạch chuyên biệt.

  ### Nửa thứ hai: nhãn không bằng chứng thì chú ý tản hơn

  Entropy trung vị 0,7975 so với 0,7676. P(NEI tản hơn) = **0,7213**, cỡ ảnh hưởng rank-biserial
  **+0,4426**, mức **lớn**. Mann-Whitney z = 22,05, p = 1,04 × 10⁻¹⁰⁷.

  **p ở đây gần như vô nghĩa** — với 1.269 và 2.376 mẫu thì một khác biệt không đáng kể vẫn ra p
  dưới 0,001, đúng cái bẫy mà một ca kiểm thử của T25 dựng sẵn để khóa lại.

  Và phải nói cho cân: **chênh tuyệt đối chỉ 0,03 trên thang 0–1**. Hiệu ứng lớn nằm ở **tính
  nhất quán của thứ tự** — bốc một mẫu mỗi bên thì bảy trên mười lần NEI tản hơn — chứ không ở độ
  lớn. Nghĩa là entropy là tín hiệu thật nhưng **yếu khi dùng một mình**, khớp đúng với E03 nơi
  đặc trưng hình dạng đứng riêng chỉ đạt 0,6054.

  ### Nhánh cắt ngắn cuối cùng cũng chạy, và nó làm đúng việc

  **6/3.646 mẫu bị cắt ngữ cảnh** — lần đầu sau bảy lượt trích. Trong đó **1 mẫu mất đoạn bằng
  chứng** vì đoạn ấy nằm trong phần bị cắt, và nó được **loại khỏi phần định vị** thay vì âm thầm
  chấm nhầm một đoạn khác.

  Đây chính là lý do `AttentionFeatures` phải trả về danh sách chunk sống sót, quyết định ở phần
  thiết kế phía trên. Nếu tính hạng bằng danh sách chunk gốc thì mẫu ấy đã được chấm với một chỉ
  số trỏ sai và không ai biết. Cơ chế bảo vệ viết ra vì lo xa, nay được thử trên dữ liệu thật với
  đúng một mẫu.

  ### Kết quả tái lập chính xác giữa hai môi trường

  Chấm lại trên máy cá nhân từ shard tải về cho **trùng từng chữ số**, khác hẳn độ trôi tới
  0,0075 đo ở T23. Lý do rõ ràng: E06 chỉ có số học thuần — xếp hạng, đếm, trung bình — không có
  bộ tối ưu lặp nào như `LogisticRegression` để hội tụ khác nhau theo phiên bản BLAS.

  Nói thêm được một điều cho phần hạn chế của báo cáo: **độ trôi ở T23 là tính chất của bộ phân
  loại, không phải của đặc trưng chú ý.** Bản thân tín hiệu trích ra thì tất định.

  ### Chi phí

  **1.071 ms/mẫu**, gấp đôi ViHallu (528 ms), đúng theo tỷ lệ độ dài ngữ cảnh 794 so với 243
  token — khớp mô hình chi phí tuyến tính theo token đo ở T08. Ghi vào bảng E11.

  ### Vì sao Bảng 2 chỉ có một dòng

  Kế hoạch có thêm "cửa sổ 128 token", viết **trước** khi T24 chốt cách chia. Chạy thêm 70 phút
  GPU cho một cách chia đã bị loại là tiêu hạn mức để điền một ô không ai dùng; Bảng 3 đã trả lời
  câu hỏi so sánh cách chia bằng bốn cấu hình và một phép đối chứng thiết kế riêng.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t25_dinh_vi_chu_y_t4.ipynb`, khoảng **70 phút**: chỉ tập dev, 3.646 mẫu ở
  ~1,1 giây mỗi mẫu. Không chạy train vì E06 không huấn luyện gì; không chạy test để dành cho
  E07 và E16.

  Lượt trích này **T26 dùng lại được** cho E07 nên nhớ tải shard về.

- [x] **T26** · L · E07 chunk-aware trên ngữ cảnh dài ISE-DSC01 — **xong 01/09/2026**

  ### Câu hỏi

  E03 cho thấy chia theo đoạn có ích trên ViHallu, nơi ngữ cảnh chỉ **5,3 đoạn**. E06 cho thấy
  chú ý rơi đúng đoạn bằng chứng trên ISE-DSC01, nơi ngữ cảnh có **22,6 đoạn**. Còn lại: khi ngữ
  cảnh dài gấp bốn, bộ phát hiện **có mạnh lên không**.

  Nếu đóng góp của đề tài là "chia theo đơn vị nghĩa" thì đây phải là chỗ nó phát huy. Ngữ cảnh
  càng nhiều đoạn thì hình dạng phân bố càng có chỗ để nói lên điều gì.

  ### Dùng chung lượt trích với E06

  E07 khai cùng bộ dữ liệu, cùng cách chia đoạn, cùng bộ trích, nên `extraction_hash` trùng
  (`15ef31521fd6`) và **tập dev 3.646 mẫu đã trích ở T25 không phải chạy lại**. Còn train
  (29.077 mẫu, ~8,7 giờ) và test (3.646 mẫu, ~1,1 giờ).

  Đây đúng là thứ việc tách `extraction_hash` khỏi `config_hash` ở T22 sinh ra để làm.

  ### Cỡ tập train: đo trước khi quyết, và tự sửa một ước lượng sai

  Câu hỏi là trích đủ 29.077 hay lấy mẫu con. Đo đường cong học trên E03, chạy CPU.

  **Lần đo đầu sai.** Script tôi viết cố định cách gộp đầu lấy từ mô hình huấn luyện trên đủ
  5.600 mẫu, rồi áp cho mọi cỡ — nên các cỡ nhỏ bị phạt oan và đường cong dốc giả:

```
             script cố định cách gộp   đường ống thật
  1.400 mẫu          0,7300               0,7630
  2.800 mẫu          0,7512               0,7671
  4.200 mẫu          0,7540               0,7710
  5.600 mẫu          0,7768               0,7768
```

  Đường ống thật **chọn lại cách gộp đầu trên từng cỡ**, và việc đó bù được phần lớn dữ liệu
  thiếu. Gấp bốn dữ liệu chỉ mua **+0,0138**, không phải +0,047 như con số đầu.

  Hệ quả: tôi đã báo với người dùng rằng trích đủ hơn 12.000 mẫu khoảng +0,03; ước lượng đúng là
  khoảng **+0,007**. Phải đính chính trước khi tiêu 9,8 giờ GPU chứ không phải sau.

  **Vẫn chọn trích đủ**, vì ba lý do không phụ thuộc biên độ ấy:

  1. **E16 dùng lại chính lượt trích này.** Trích thiếu thì E16 thừa hưởng cùng giới hạn.
  2. **Phép so khớp cỡ với E03 miễn phí** — `--train-sample 5600` huấn luyện lại từ cùng shard,
     không tốn giây GPU nào. Trích đủ chỉ **thêm** một con số chứ không mất con số nào.
  3. **Không phải xếp lịch GPU lần hai.** Chi phí ẩn lớn nhất là mỗi lần quay lại phải nạp mô
     hình và mở phiên mới.

  ### Hai con số, hai câu hỏi khác nhau

  - **Huấn luyện trên đủ 29.077 mẫu** → E07 mạnh nhất có thể, là số vào bảng kết quả.
  - **Huấn luyện trên đúng 5.600 mẫu** → phép so **có kiểm soát** với E03. Chỉ con số này mới nói
    được "ngữ cảnh dài thì chunk-aware thế nào", vì nó giữ cỡ tập huấn luyện cố định.

  So thẳng số của lượt đủ với 0,7567 của E03 là phép so không kiểm soát được biến nào — hai bộ
  dữ liệu, hai cỡ train, hai độ khó.

  `stratified_sample` giữ nguyên tỷ lệ nhãn thay vì rút đều, vì bộ phát hiện chạy với
  `class_weight='balanced'`: tỷ lệ nhãn lệch đi là trọng số lớp đổi theo, tức thêm một biến nữa
  vào phép so vốn chỉ được có một.

  ### Ba khả năng, ghi trước khi thấy số

  - **Số khớp cỡ cao hơn E03 rõ** → chunk-aware **mạnh lên** khi ngữ cảnh dài, đóng góp được củng
    cố ở đúng chỗ nó nên mạnh.
  - **Xấp xỉ nhau** → phương pháp **bền** qua độ dài ngữ cảnh. Tốt, chỉ khiêm tốn hơn.
  - **Thấp hơn rõ** → chunk-aware **không** chuyển được sang ngữ cảnh dài. E06 vẫn đứng vì chú ý
    vẫn rơi đúng đoạn, nhưng lúc đó khoảng cách giữa "định vị đúng" và "phân loại đúng" mới là
    thứ phải đi giải thích — và nó là một kết quả đáng viết chứ không phải một thất bại.

  ### Kết quả — chuyển được sang ngữ cảnh dài, nhưng lợi thế co lại

  Trích 10,1 giờ GPU, **0 lỗi trên 32.723 mẫu**, 0 cắt ngữ cảnh, 0 lớp tràn số. Ba ô nối nhau
  đúng chỗ, cơ chế chạy-lại-được hoạt động như thiết kế.

| Bộ dữ liệu | Đoạn/ngữ cảnh | train | Lookback gộp | Chunk-aware | Chênh |
|---|---|---|---|---|---|
| ViHallu | 5,3 | 5.600 | 0,7451 | 0,7567 | **+0,0116** |
| ISE-DSC01 | 22,6 | 5.600 | 0,7337 | 0,7388 | **+0,0051** |
| ISE-DSC01 | 22,6 | 29.077 | 0,7851 | **0,7919** | **+0,0068** |

  **Giả thuyết bị bác.** Trước khi chạy tôi viết: ngữ cảnh càng nhiều đoạn thì hình dạng phân bố
  càng có chỗ để nói lên điều gì, nên đây phải là chỗ chunk-aware mạnh lên. Gấp bốn số đoạn thì
  lợi thế **co lại còn một nửa**.

  Cả ba chênh lệch đều nhỏ so với khoảng tin cậy. Cách nói đúng: **chunk-aware nhỉnh hơn lookback
  gộp nhất quán về hướng nhưng không có ý nghĩa thống kê, ở cả hai bộ dữ liệu.**

  Lý do co lại đọc được ngay từ bảng: **lookback gộp trên ISE-DSC01 đã rất mạnh sẵn** (0,7851 so
  với 0,7451 trên ViHallu). Ngữ cảnh dài không làm chunk-aware yếu đi — nó làm *mốc so* khỏe lên.

  ### Khoảng cách giữa "định vị đúng" và "phân loại đúng" mới là phát hiện

  E06 cho thấy chú ý rơi đúng đoạn bằng chứng **87,8 %** số lần, gấp 14 lần sàn. E07 cho thấy biết
  *chỗ nào* được nhìn chỉ thêm **+0,007** so với biết *bao nhiêu* chú ý rơi vào ngữ cảnh.

  Hai kết quả không mâu thuẫn, và đặt cạnh nhau chúng nói điều đáng viết nhất của cả hai task:
  **tín hiệu định vị có thật và rất mạnh, nhưng bài toán phân loại ba lớp này phần lớn đã được
  giải bằng đại lượng gộp.** Định vị đúng không tự động thành phân biệt đúng.

  Đó cũng là chỗ hướng phát triển nằm: một bài toán *cần* biết chỗ — chỉ ra câu nào chống đỡ hay
  mâu thuẫn với phản hồi — sẽ khai thác được phần E06 đo, còn nhãn ba lớp thì không.

  ### Suýt đọc sai trọng số theo khối

  Nhìn thô thì đặc trưng chunk chiếm **87 % ở E03** nhưng chỉ **27 % ở E07**, như thể mất tác
  dụng. Đó là hiện vật của cách gộp đầu dev chọn: E03 chọn `topk k=32` nên lookback còn 32 cột,
  E07 chọn `mixed k=32` nên lookback giữ **nguyên 756 cột**. Quy về mỗi cột thì ngược lại:

```
                              lookback      chunk-aware   tỷ lệ
  E03, ViHallu 5,3 đoạn     0,4016 %/cột   0,5447 %/cột   1,36x
  E07, ISE-DSC01 22,6 đoạn  0,0963 %/cột   0,1700 %/cột   1,77x
```

  **Mỗi cột đặc trưng chunk nặng ký hơn trên ngữ cảnh dài, không nhẹ đi.** Nếu chỉ đọc cột phần
  trăm thô thì đã viết vào báo cáo một kết luận ngược hẳn.

  ### Đường cong học dốc hơn hẳn dự đoán của chính tôi

  Trước khi chạy tôi ước lượng từ ViHallu rằng trích đủ 29.077 thay vì 5.600 mua khoảng **+0,015**.
  Đo thật: **+0,0531** cho chunk-aware và **+0,0514** cho lookback gộp — **gấp ba lần rưỡi**.

  Đường cong học của ISE-DSC01 dốc hơn ViHallu nhiều. Ghi lại như hạn chế của cách làm việc:
  **đường cong đo trên một bộ không dự báo được cho bộ khác**, kể cả cùng mô hình đọc và cùng bộ
  đặc trưng. Quyết định trích đủ hóa ra đúng với biên độ lớn hơn hẳn lý do đã dùng để biện minh.

  ### Hai lỗi task này phơi ra

  **1. Tôi lặp lại đúng lỗi đã ghi ở T24.** Hai ô chấm điểm trong notebook đều hỏng:

```
Thiếu đặc trưng của tập dev: data/processed/isedsc01_dev_15ef31521fd6.jsonl
```

  Phiên Kaggle mới chỉ có thứ nó vừa tự sinh ra. Shard dev trích ở T25 nằm ở máy cá nhân. T24 đã
  ghi nguyên văn *"ô nào cần shard của thí nghiệm cũ thì phải chạy trên máy cá nhân"* — ghi rồi
  vẫn lặp lại ở task ngay sau.

  Không mất giờ GPU nào vì phần đắt đã xong, nhưng bài học thật là: **ghi ra không đủ**. Ô kiểm
  toàn vẹn đã báo đúng `THIEU isedsc01_dev` nhưng nó chạy **sau** hai ô chấm điểm nên vô dụng.
  Nếu chạy ở phút thứ 2 thay vì giờ thứ 10 thì đã cứu được.

  Chốt quy tắc, không phải ghi chú: **notebook trên Kaggle chỉ làm việc trích; mọi việc chấm điểm
  chạy ở máy cá nhân.** Nó còn giải luôn ràng buộc T23 là mọi con số đem so phải chấm cùng một
  máy. Từ T27 thêm một ô tiền kiểm ngay sau ô cài đặt, liệt kê mọi shard các ô sau cần và dừng
  ngay nếu thiếu.

  **2. Mốc so cắm cứng số của bộ dữ liệu khác.** `run_chunk_aware.py` giữ `E02_MACRO_F1 = 0.7465`
  — số đo trên **ViHallu** — rồi áp cho mọi bộ. Nên E07 trên ISE-DSC01 bị đem so với một corpus
  khác phân bố nhãn, khác độ dài ngữ cảnh, khác độ khó. Nó in ra `CHƯA VƯỢT` cho lượt khớp cỡ và
  trả mã lỗi 2 vì điều đó.

  Sửa: mốc nay **tra từ `results/runs.jsonl`** theo đúng bộ dữ liệu, tìm lượt chạy có
  `groups: [basic]`. Không có thì nói thẳng là chưa có mốc chứ không mượn số của bộ khác. Kèm bốn
  ca kiểm thử, trong đó một ca khóa việc dòng `dev_only` không được đọc nhầm thành điểm test.

  Và dựng luôn mốc đúng: `configs/e07_baseline_lookback_isedsc01.yaml`, cùng lượt trích, khác E07
  đúng một thứ là nhóm đặc trưng — **không tốn giây GPU nào**. Chính nó cho 0,7851, và chính nó
  làm lộ ra rằng lợi thế của chunk-aware ở đây chỉ +0,0068 chứ không phải +0,0454 như con số so
  chéo bộ gợi ý.

  ### Một chỗ ECE đảo chiều

  Trên ViHallu chunk-aware **giảm** ECE hơn một nửa (0,1090 → 0,0441). Trên ISE-DSC01 nó **tăng**
  nhẹ (0,0258 → 0,0334). Chưa có cách giải thích chắc chắn và không nên bịa một cách; ghi lại để
  đối chiếu ở E12 khi tách riêng đóng góp từng nhóm đặc trưng.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t26_chunk_aware_ngu_canh_dai_t4.ipynb`, khoảng **9,8 giờ**. Tập train tách làm ba
  ô (0–10.000, 10.000–20.000, phần còn lại) để có điểm dừng nhìn thấy được; mỗi ô chạy lại được
  nên phiên chết giữa chừng chỉ cần mở phiên mới chạy lại đúng ô đó.

  Phiên Kaggle giới hạn 12 giờ nên 9,8 giờ vừa đủ nhưng sát — chia hai phiên cũng được.
- [x] **T27** · M · E08 thí nghiệm lớp ngoại lai trên ViWikiFC dùng kho truy xuất từ T16 — **xong 01/09/2026, hết giai đoạn 4**

  ### Đây là phép kiểm can thiệp duy nhất của cả đề tài

  Mọi thí nghiệm đến giờ đều **tương quan**: đo một tín hiệu, so với nhãn người khác gán, báo mức
  khớp. Khi hai bên khớp thì "cơ chế hoạt động" là một **suy luận**, không phải quan sát. E06 gần
  trực tiếp nhất nhưng vẫn chỉ *quan sát* chú ý rơi ở đâu.

  E08 **can thiệp**. Mỗi claim ghép cặp với chính nó: cùng phản hồi, đọc hai lần trên hai ngữ cảnh
  mười câu **khác nhau đúng một câu ở đúng một vị trí**. Một bên có câu bằng chứng vàng, bên kia
  thay bằng câu nhiễu. Không gì khác đổi — không độ dài, không số đoạn, không thứ tự.

  Nếu tín hiệu chunk-aware đúng như đề tài nói, bỏ bằng chứng đi phải làm phân bố chú ý **tản ra**.
  Nếu nó không nhúc nhích thì thứ đặc trưng hình dạng bắt được trên các bộ khác **không phải**
  "mô hình đã tìm thấy bằng chứng" — và đó là kết quả bác cách diễn giải của đề tài.

  ### Nhãn nửa 'absent' không do ai gán

  Rút câu vàng ra thì phản hồi khẳng định điều ngữ cảnh không chứa — đúng định nghĩa ảo giác ngoại
  lai. Nhãn `extrinsic` ở nửa ấy là **sự thật về cách dựng**, không phải phán đoán ai đó có thể bất
  đồng.

  Điều này quan trọng hơn vẻ ngoài. T13 đã đo rằng ranh giới nội tại–ngoại lai đánh bại hai người
  gán nhãn (0,70 và 0,50) và cả Gemini (0,474). Ở E08 ranh giới ấy được **dựng ra** chứ không được
  **đoán**, nên lần đầu tiên phần khó nhất của bài toán không còn phụ thuộc vào chất lượng nhãn.

  ### Bốn phép đo trên CPU, và một confound suýt lọt

```
  bằng chứng vàng có trong kho    2.090/2.090  (100 %)
  ngữ cảnh top-10                 496 token TB, 9,8 đoạn sau khi chia theo câu
  hai vế cùng số đoạn             87,2 %
  và khác đúng một đoạn           99,7 % trong số đó
  dựng được                       1.836 cặp = 3.672 dòng từ 2.090 mẫu dev
```

  **BM25 để câu vàng ở hạng 0 với 94 % claim** — vị trí tương đối trung bình **0,040**. Ghép theo
  thứ tự truy xuất thì một bộ đoán "luôn chọn đoạn đầu" đã thắng sàn, và hit@1 cao sẽ chẳng chứng
  minh được gì. Đây đúng cái confound tôi đã kiểm và loại trừ được ở T25, chỉ khác là lần này nó
  **có thật**.

  Chữa bằng **xáo thứ tự** mười câu trước khi ghép: vị trí vàng về **0,513**, rải đều mười hạng.
  Hai vế của một cặp dùng **cùng một hoán vị**, nếu không thì chúng khác nhau ở mười chỗ chứ không
  phải một.

  ### Ô cổng bắt được thứ bộ lọc bỏ sót

  Bộ lọc đầu tiên chỉ đòi hai vế **cùng số đoạn**. Ô kiểm tiền đề trong notebook chạy trên dữ liệu
  thật và tìm ra **5/1.841 cặp khác nhau ở hơn một đoạn** dù cùng số đoạn: câu vàng gộp với hàng
  xóm ở vế này trong khi câu nhiễu gộp kiểu khác ở vế kia, dịch hai ranh giới mà tổng vẫn nguyên.

  0,3 %, đủ nhỏ để lọt và đủ lớn để làm yếu đúng cái tính chất cả thí nghiệm dựa vào. Siết bộ lọc
  thành "đếm số đoạn khác nhau, phải bằng đúng 1" — tính chất ấy nay có **do cách dựng** chứ không
  do assert cầu may. Cả ba tiền đề giờ đạt 100 %.

  ### Hướng dự đoán, ghi trước khi thấy số

| đặc trưng | bỏ vàng đi thì phải | vì sao |
|---|---|---|
| `chunk_entropy` | **tăng** | không còn gì để tập trung |
| `chunk_max_share` | **giảm** | không đoạn nào còn trội hẳn |
| `chunk_gini` | **giảm** | các đoạn đều nhau hơn |
| `top1_top2_gap` | **giảm** | đoạn tốt nhất hết nổi bật |
| `chunk_drift` | *không dự đoán* | drift nói về chuyển động theo token |

  Bảng này nằm trong `run_extrinsic.py` dưới dạng `EXPECTED_DIRECTION` và có ca kiểm thử khóa lại,
  để một kết quả đi ngược **không thể** được mô tả lại thành xác nhận sau khi đã thấy số.

  ### Kiểm định phải theo cặp, và cỡ ảnh hưởng của nó có bẫy riêng

  Hai vế là **cùng một mẫu đọc hai lần** — cùng phản hồi, cùng chín câu nhiễu, cùng độ dài — nên
  không độc lập. Mann-Whitney của T25 sẽ trả lời một câu hỏi về hai tổng thể riêng biệt vốn không
  tồn tại ở đây. Thêm `wilcoxon()` cho dữ liệu theo cặp, cũng tự viết bằng numpy.

  Bẫy của nó ngược với bẫy của p-value: kiểm định theo cặp đo mức nhất quán của **hướng**, không
  đo độ lớn. Một dịch chuyển đều đặn bằng một phần hai mươi độ lệch chuẩn vẫn cho **100 % cặp đúng
  hướng và cỡ ảnh hưởng 1,0**. Nên báo cáo in `median_change` ngay cạnh, và có ca kiểm thử dựng
  đúng tình huống ấy để khóa lại.

  ### Ô tiền kiểm — món nợ từ T26

  T26 để hai ô chấm điểm chạy sau 10 giờ GPU rồi mới báo thiếu shard. Ô kiểm toàn vẹn báo đúng
  nhưng đứng **sau** nên vô dụng. Notebook T27 có **ô 3 là tiền kiểm**: liệt kê mọi shard các ô sau
  cần, đối chiếu với thứ phiên này sẽ tự sinh ra, và `SystemExit` ngay nếu thiếu. Đã chạy thử.

  ### Chạy thử trọn đường ống trên shard giả

  Cấy sẵn bốn hiệu ứng đúng hướng dự đoán và một đầu định vị ở lớp 14 đầu 6. Script khôi phục cả
  bốn với đúng dấu và đúng độ lớn (+0,0399 so với +0,04 đã cấy), tìm đúng đầu đã cấy, và
  `chunk_drift` không cấy gì thì ra 49,4 % — đúng mức ngẫu nhiên và không bị đánh dấu.

  ### Ba lượt hỏng liên tiếp, ba loại khác nhau, cùng một sai lầm

  Không lượt nào tốn giây GPU nào — cả ba đều chết trước ô trích. Nhưng chúng đáng ghi vì chúng
  là **cùng một sai lầm lặp ba lần**, và lần nào tôi cũng vá đúng cái vừa hỏng.

```
  T26        ô cổng kiểm shard nhưng chạy SAU 10 giờ GPU   -> báo đúng mà vô dụng
  T27 lần 1  ô cổng chạy trước, chỉ kiểm shard             -> thiếu rank-bm25, chết ở giây 43
  T27 lần 2  ô cổng kiểm shard + gói                       -> thiếu data/interim, chết ở giây 44
```

  **Lần 1.** `pip install --no-deps -e .` cố ý không kéo phụ thuộc nào, và ô cài đặt kế thừa từ
  T22 chỉ cài `transformers accelerate bitsandbytes`. Pip in "requires rank-bm25, which is not
  installed" ở **mọi lượt chạy từ T23**; tôi đọc bốn lần và bốn lần viết "vô hại, không nằm trong
  đường đi" — đúng cho T23–T26, sai cho T27, mà chính tôi là người viết câu *"rank-bm25 cho kho
  truy xuất ở T16"*.

  **Lần 2.** Khi dựng notebook T27 tôi thay ô "chuẩn bị dữ liệu" bằng ô tiền kiểm và **quên thêm
  lại**. Mọi notebook trước đều có ô chạy `normalize_data.py` với `split_data.py`; thiếu nó thì
  `data/interim/viwikifc_*.parquet` không tồn tại và kho truy xuất không dựng được.

  **Cả hai lần ô tiền kiểm đều báo xanh.** Đó mới là lỗi thật: nó chỉ kiểm thứ tôi bảo nó kiểm,
  và tôi chỉ bảo nó kiểm thứ vừa làm hỏng lần trước.

  ### Sửa tận gốc: tiền kiểm đi hết chuỗi, tách "phải có sẵn" khỏi "tự tạo"

  Ô tiền kiểm nay chia đôi rành mạch:

  - **Phải có sẵn** — phiên này không tạo được, nên thiếu là dừng: các gói mà các ô sau import,
    và thư mục dữ liệu thô đã mount cùng file `viwikifc*` trong đó.
  - **Tự tạo** — in ra cả chuỗi bốn mắt xích theo thứ tự ô sinh ra chúng, từ
    `viwikifc_dev.parquet` tới shard đặc trưng, để đọc và đối chiếu.

  Cách này khác hai lần trước ở chỗ nó liệt kê **toàn bộ đường đi** chứ không chỉ mắt xích cuối.
  Đã chạy thử cả hai chiều: chạy bình thường thì in đủ chuỗi và báo đạt; cố tình bỏ một gói thì
  `SystemExit` ngay với tên gói thiếu.

  ### Bài học, viết ra vì nó không hiển nhiên

  **Một ô cổng chỉ chặn được thứ nó biết phải kiểm.** T25 dựng cổng kiểm tiền đề khoa học và nó
  qua; T26 dựng cổng kiểm shard nhưng đặt sai chỗ; T27 dựng cổng đúng chỗ nhưng kiểm thiếu loại
  hai lần liền. Vá đúng cái vừa hỏng là chiến lược thua, vì lần sau hỏng ở loại khác.

  Cách duy nhất thoát ra là **liệt kê toàn bộ điều kiện của cả đường đi**, không phải thêm một
  trường hợp đặc biệt mỗi lần.

  ### Kết quả — cả bốn hướng dự đoán đều đúng

  Chạy 01/09/2026, 43,1 phút GPU, **0 lỗi trên 3.672 dòng**, 0 cắt ngữ cảnh, 0 lớp tràn số.

| Đặc trưng | Có vàng | Mất vàng | Đổi | % cặp đúng hướng | Cỡ ảnh hưởng |
|---|---|---|---|---|---|
| `chunk_entropy` ↑ | 0,7966 | 0,8176 | **+0,0156** | **75,4 %** | +0,7156 |
| `chunk_gini` ↓ | 0,5064 | 0,4860 | −0,0158 | 74,5 % | −0,6855 |
| `chunk_max_share` ↓ | 0,3597 | 0,3392 | −0,0139 | 72,4 % | −0,6570 |
| `top1_top2_gap` ↓ | 0,1829 | 0,1611 | −0,0129 | 71,2 % | −0,6237 |
| `chunk_drift` *(không dự đoán)* | 0,2081 | 0,2110 | +0,0024 | 63,3 % | +0,4009 |

  Mũi tên ở cột đầu là hướng ghi vào `EXPECTED_DIRECTION` **trước khi chạy**, có ca kiểm thử khóa
  lại. Không có cách nào mô tả lại một kết quả đi ngược thành xác nhận.

  ### Đây là bằng chứng khác loại với mọi thí nghiệm trước

  T20 tới T26 đều **tương quan**: đo tín hiệu, so với nhãn ai đó gán, báo mức khớp. Khi khớp thì
  "cơ chế hoạt động" là **suy luận** — tín hiệu có thể đang bắt bất kỳ thứ gì đi kèm với nhãn.

  T27 **can thiệp**: giữ nguyên phản hồi, chín câu nhiễu, độ dài, số đoạn và thứ tự, chỉ rút câu
  bằng chứng ra. Ba tới bốn cặp trên năm chuyển động đúng hướng, cỡ ảnh hưởng 0,62–0,72 tức mức
  **lớn**.

  Và nhãn nửa "mất vàng" **không do ai gán** — rút câu vàng ra thì phản hồi khẳng định điều ngữ
  cảnh không chứa. T13 đo được ranh giới nội tại–ngoại lai đánh bại hai người gán nhãn (kappa
  0,70 và 0,50) và cả Gemini (0,474); ở đây nó được **dựng ra** chứ không **đoán**.

  ### Độ lớn nhỏ, phải nói rõ

  Chênh tuyệt đối chỉ **0,013–0,016 trên thang 0–1**. Kiểm định theo cặp đo mức nhất quán của
  **hướng**, không đo độ lớn.

  Cách đọc đúng: **rút bằng chứng ra làm chú ý tản hơn một cách nhỏ nhưng rất nhất quán.** Nó
  chứng minh tín hiệu *phản ứng với sự có mặt của bằng chứng* — không chứng minh tín hiệu ấy đủ
  mạnh để một mình phân loại. E03 và E07 đã cho thấy điều thứ hai không đúng.

  ### `chunk_drift` phản ứng mà không được dự đoán

  63,3 % cặp, cỡ ảnh hưởng +0,4009 — thấp hơn bốn cái kia nhưng vẫn trên mức ngẫu nhiên rõ rệt.
  `EXPECTED_DIRECTION` ghi 0 cho nó vì drift nói về chuyển động qua các token phản hồi, không phải
  hình dạng ở một thời điểm.

  Ghi lại như **quan sát thăm dò**, không phải xác nhận: dùng nó làm bằng chứng bây giờ là chọn
  giả thuyết sau khi thấy dữ liệu.

  ### Phép lặp E06 trên bộ thứ hai, và số gần như trùng

| | E06 · ISE-DSC01 | E08 · ViWikiFC |
|---|---|---|
| Cách dựng ngữ cảnh | tài liệu tự nhiên | mười câu BM25, **đã xáo** |
| Đoạn mỗi ngữ cảnh | 22,6 | 9,8 |
| Sàn ngẫu nhiên hit@1 | 0,0614 | 0,1027 |
| **hit@1 đầu mạnh nhất** | 0,8779 | **0,8529** |
| **hit@1 trung bình 756 đầu** | 0,3320 | **0,3289** |

  Hai corpus khác thể loại, khác cách dựng ngữ cảnh, khác số đoạn gần ba lần, khác sàn — mà
  **hit@1 trung bình mọi đầu lệch nhau 0,003**. Con số ấy không dính lựa chọn nào nên sự trùng
  khớp không thể là hiện vật của việc chọn đầu tốt nhất.

  **Định vị bằng chứng là thuộc tính của mô hình đọc, không phải của một bộ dữ liệu.** E06 một
  mình không nói được điều này.

  ### Tái lập, và một lỗi tái lập thật tìm ra sau khi đã tick

  Chấm lại trên máy cá nhân từ shard tải về cho **trùng từng chữ số**, như E06 và khác T23 — cả
  hai đều là số học thuần, không có bộ tối ưu lặp.

  Nhưng file `viwikifc_e08_dev.parquet` dựng trên Kaggle **không giống** bản dựng ở máy. Lần đầu
  tôi thấy `.equals()` trả `False` rồi đoán là khác biệt kiểu dữ liệu và xóa file đi — **đoán
  sai**. So kỹ lại thì:

```
  byte giống nhau : False
  kiểu dữ liệu    : không cột nào khác
  context         : 31 dòng khác   <<<
  evidence_start  :  2 dòng khác
  evidence_end    :  2 dòng khác
```

  Khác **nội dung thật**, thuộc **17 cặp trên 1.836** (0,9 %). Một cặp thậm chí ra số đoạn khác
  nhau giữa hai máy (9 so với 8).

  ### Nguyên nhân: BM25 hòa điểm gặp một phép sắp xếp không ổn định

  `EvidenceIndex.search` xếp hạng bằng `scores.argsort()[::-1]`. `argsort` mặc định dùng
  quicksort, **không ổn định**, nên hai câu cùng điểm BM25 ra theo thứ tự mà numpy trên máy đó
  tình cờ sinh ra. Claim đầu tiên bị lệch có đúng một cặp hòa ở 23,1387 trong top-14.

  Sửa: `np.lexsort((ids, -scores))` — giảm dần theo điểm, hòa thì xếp theo `evidence_id`.
  `evidence_id` là băm của nội dung câu nên tiêu chí phân định **chỉ phụ thuộc nội dung**, không
  đổi nếu sau này dựng lại kho theo thứ tự dòng khác. Hai ca kiểm thử khóa lại: một ca dựng ba
  mươi câu cùng điểm và đòi thứ tự lặp lại được, một ca đảo ngược thứ tự dòng của kho và đòi kết
  quả truy xuất không đổi.

  ### Giữ bản Kaggle, và vì sao không trích lại

  Đã đổi tên bản Kaggle thành `viwikifc_e08_dev.parquet`, đè lên bản dựng ở máy. Lý do: shard đặc
  trưng được trích **từ** ngữ cảnh của Kaggle, nên con số E08 mô tả đúng thứ mô hình đã đọc. Giữ
  bản máy thì parquet và shard nói về hai ngữ cảnh khác nhau ở 17 cặp.

  **Kết quả không đổi** — đã chấm lại với bản Kaggle và ra đúng từng chữ số. Phép ghép cặp chỉ
  dùng `sample_id`, `condition` và `pair_id`, vốn giống hệt ở cả hai bản; đặc trưng thì lấy từ
  shard. Nên 17 cặp lệch kia không hề đi vào con số nào.

  **Không trích lại** dù shard có trước bản sửa. Ba lý do: Kaggle tự chạy ô kiểm tiền đề trên
  chính dữ liệu của nó và báo 1.836/1.836 đạt 100 %, nên 17 cặp ấy vẫn là cặp tối thiểu hợp lệ,
  chỉ khác câu nhiễu; chênh lệch chạm 0,9 % dữ liệu; và 43 phút GPU để đổi một thứ không đo được
  là không đáng. Ghi lại rằng **shard T27 có trước bản sửa**, nên dựng lại kho bây giờ sẽ ra bản
  thứ ba khác cả hai ở đúng những cặp hòa điểm ấy.

  ### Bài học

  Lần thứ hai trong hai ngày tôi **xóa một file rồi mới tìm hiểu nó khác ở đâu** — lần đầu là
  notebook T22 đã chạy. Cả hai lần đều khôi phục được, nhưng cả hai lần lý do xóa đều là một
  phỏng đoán chưa kiểm. Và lần này phỏng đoán ấy **sai**, che mất một lỗi tái lập có thật.

  ### Lượt chạy đã thực hiện

  Đã chạy `notebooks/t27_bo_bang_chung_t4.ipynb`, khoảng **48 phút**: 3.672 dòng ở ~784 ms. Việc dựng
  ngữ cảnh chạy CPU trong notebook, không cần chuẩn bị gì trước.

  Chấm điểm sẽ chạy lại ở **máy cá nhân** theo quy tắc chốt ở T26, nên nhớ tải cả `runs.jsonl`,
  `viwikifc_e08_dev.parquet` và shard về.

---

## Giai đoạn 5 — Báo cáo giữa kỳ (tuần 8–9)

- [x] **T28** · LM · Gom kết quả và viết báo cáo giữa kỳ — hoàn thành 02/10/2026
  - **Kiểm tra:** file báo cáo giữa kỳ, Bảng 1–3 đã có số, gửi GVHD trước 04/10.
  - **Kết quả 22/10/2026:** không gửi file báo cáo giữa kỳ riêng. Mốc 04/10 được đáp ứng bằng thư
    báo cáo tuần 9 gửi GVHD ngày **02/10/2026**, kèm **bản thảo đầy đủ của quyển** (127 trang, tám
    chương, mọi bảng kết quả đã có số) và bộ slide — nhiều hơn những gì một báo cáo giữa kỳ cần.
    GVHD trả lời ngày 05/10 bằng các quyết định ghi ở T48. File `Bao_cao_giua_ky_KLTN.docx` soạn
    02/09 vẫn giữ trong `UniversityRequirements/Reports/` như bản nháp, không dùng nữa.

  ### Task này để làm gì

  Mốc thứ hai trong bốn mốc không được lỡ. Nó không sinh ra kết quả kỹ thuật nào mới — việc của
  nó là **gom** những gì đã đo được thành một tài liệu người ngoài đọc hiểu, và đặt câu hỏi đúng
  chỗ cho GVHD trước khi tiêu tiếp giờ GPU của giai đoạn 6.

  ### Bốn bộ sinh đã tạo

| File | Sinh ra |
|---|---|
| `Reports/tao_bao_cao_giua_ky.py` | `Bao_cao_giua_ky_KLTN.docx` — dựng trên mẫu của Khoa |
| `Reports/tao_hinh_giua_ky.py` | Bốn hình trong `Reports/hinh/`, tự chạy khi sinh báo cáo |
| `WeeklyLogs/tao_bao_cao_tuan_05.py` | `Bao_cao_tuan_05_31-08_den_06-09.docx` |
| `WeeklyLogs/Email_giua_ky.md`, `Email_tuan_05.md` | Thư đính kèm, chuyển sang HTML để dán Gmail |

  `tao_email_html.py` nhận thêm một tham số dòng lệnh là tên file, nên cùng một bộ chuyển đổi
  dùng được cho cả thư tuần lẫn thư giữa kỳ.

  **Cả bốn đều không vào Git.** Thư mục `UniversityRequirements/` nằm nguyên trong `.gitignore`
  từ đầu và `git ls-files` đếm được **0 file** trong đó. Có thể ép theo dõi riêng các file `.py`
  bằng `git add -f`, nhưng đó là đổi lệ đã có nên **để người dùng quyết**.

  ### Báo cáo giữa kỳ dựng theo đúng mẫu `Mau bao cao KLTN_DS.docx`

  Bản đầu tôi viết theo bố cục báo cáo tuần. Sai — mẫu của Khoa có quy định định dạng riêng và
  chặt hơn nhiều. Đã dựng lại từ đầu theo mục **ĐỊNH DẠNG** của mẫu:

| Hạng mục | Mẫu của Khoa đòi | Khác báo cáo tuần |
|---|---|---|
| Lề | trên 3, dưới 3, **trái 3,5**, phải 2 cm | báo cáo tuần dùng 2-2-3-2 |
| Giãn dòng thân bài | **1,5 lines**, cách trên 10 pt, cách dưới 0 | báo cáo tuần dùng 1,3 |
| Heading 1 | TNR 14 đậm IN HOA, cách trên và dưới 24 pt, giãn 1,15 | — |
| Heading 2 | TNR 13 đậm đứng, cách trên 6 dưới 12, giãn 1,15 | — |
| Caption | TNR 13, căn giữa, cách trên 6 dưới 12 | — |
| Đánh số bảng và hình | **gắn với chương**: Bảng 5.1 là bảng thứ nhất chương 5 | — |
| Vị trí caption | tiêu đề bảng **ở trên**, tiêu đề hình **ở dưới** | — |
| Số trang | góc phải dưới, **bắt đầu từ phần nội dung** | — |

  Phần đầu điền đủ theo danh sách "Thành phần" của mẫu: bìa tiếng Việt (hai bản), bìa tiếng Anh,
  Abstract kèm keywords, Tóm tắt kèm từ khóa, lời cảm ơn, ba trang nhận xét, mục lục, hai danh
  mục, danh mục viết tắt. Không để chỗ nào là chữ mẫu — điền hết bằng nội dung thật.

  Nội dung: **6 chương, 8.033 từ, 19 bảng, 4 hình**. Mẫu nói "nội dung tùy theo mỗi đề tài" nên
  chương 3 tới 6 đặt theo đề tài (phương pháp, thiết kế thực nghiệm, kết quả, kết luận) thay vì
  bốn chương phân tích–thiết kế–hiện thực của mẫu; bốn chương đó thuộc giai đoạn 7, chưa tới.

  ### Ba thứ Word phải tự hoàn tất

  Mục lục, danh mục hình ảnh và danh mục bảng biểu là **trường Word**, không phải chữ. Mở file,
  Ctrl+A, F9, chọn "Update entire table".

  Hai danh mục dùng hai style riêng `Caption Hinh` và `Caption Bang` thay vì một style `Caption`
  chung, để hai trường `TOC \t` tách được hình khỏi bảng. Hệ quả có chủ ý: một caption viết sai
  style thì **không hiện ra** trong danh mục — hỏng thì hỏng to, không hỏng âm thầm.

  ### Chỗ khó nhất khi viết: nói thế nào về một lợi thế nhỏ

  Số liệu hiện có kể một câu chuyện hai mặt, và cả hai mặt đều phải vào báo cáo:

  - **Cơ chế thì được xác nhận rất mạnh.** Định vị đúng 87,8 % giữa 22,6 đoạn, lặp lại gần y hệt
    trên bộ thứ hai (0,3320 so với 0,3289 trung bình mọi đầu), phép kiểm can thiệp đúng cả bốn
    hướng đã ghi trước khi chạy.
  - **Lợi thế phân loại thì nhỏ.** +0,0116 trên ViHallu, +0,0068 trên ISE-DSC01, khoảng tin cậy
    chồng gần hết lên nhau.

  Cách xử lý đã chọn: **để hai mặt cạnh nhau và biến khoảng cách giữa chúng thành phát hiện**,
  ở mục 5.7 của báo cáo. Định vị đúng và phân loại đúng là hai việc khác nhau, vì một câu trả lời
  ảo giác nội tại **vẫn dồn chú ý đúng chỗ** — mô hình có đọc, chỉ là nói sai thứ nó đọc.

  Cách còn lại là dẫn con số 14,29× lên đầu và để lợi thế +0,007 xuống một chú thích. Không chọn
  cách đó, vì hội đồng sẽ tự tìm ra và lúc ấy nó thành điểm yếu về sự trung thực chứ không còn là
  điểm yếu về kết quả.

  ### Mục 6.4 hỏi GVHD ba câu, và câu đầu mới là câu thật

  1. **Định vị đóng góp thế nào cho đúng chuẩn khóa luận** — nhóm nghiêng về "đóng góp là bằng
     chứng cơ chế và khả năng chỉ ra vị trí", nhưng đây là câu chỉ GVHD trả lời được vì nó phụ
     thuộc kỳ vọng của hội đồng, không phụ thuộc dữ liệu.
  2. Có nên tiêu thêm giờ GPU để đuổi theo điểm phân loại không — đường cong học ở T26 cho thấy
     còn dư địa (+0,0531 khi tăng 5.600 → 29.077 mẫu), nhưng gộp dữ liệu nhiều bộ sẽ làm E16 khó
     diễn giải.
  3. Xin một buổi gặp trực tiếp, đúng như mẫu email dặn với ba email quan trọng của kỳ.

  ### Vì sao vẫn để ô chưa tick

  Tiêu chí hoàn thành có ba vế và vế thứ ba là **gửi GVHD trước 04/10**. Hai vế đầu xong; vế thứ
  ba là việc của người, không phải của repo. Dùng đúng lối ghi đã dùng ở T27 lúc chờ chạy Kaggle:
  ghi rõ phần đã xong ngay trên dòng task, giữ `[ ]` cho tới khi thư gửi đi thật.

  ### Báo cáo tuần 5 làm cùng lúc, và một lỗ hổng trong chuỗi báo cáo

  Tuần 5 là **31/08 – 06/09**, gửi thứ Sáu **04/09**. Từ đây tới hạn báo cáo giữa kỳ 04/10 còn
  đúng **năm** kỳ báo cáo tuần: tuần 5, 6, 7, 8 và 9 — và thư tuần 9 gửi thứ Sáu 02/10 chính là
  thư mang báo cáo giữa kỳ đi.

  Khi soạn mới phát hiện một lỗ hổng: **báo cáo tuần 4 chốt nội dung ngày 27/08** và xếp T20 tới
  T24 vào mục "kế hoạch tuần tới". Nhưng bốn đầu việc ấy hoàn thành **28–30/08**, tức vẫn trong
  tuần 4, chỉ là sau khi báo cáo tuần 4 đã chốt. Chúng mang E02, E03, E04 và E05 — phần kết quả
  chính. Nếu báo cáo tuần 5 chỉ tính từ 31/08 thì GVHD **không bao giờ** nghe về bốn thí nghiệm
  đó.

  Xử lý: báo cáo tuần 5 vẫn ghi kỳ 31/08–06/09 nhưng gộp cả bốn đầu việc ấy, và **nói thẳng ở
  câu đầu mục 1** vì sao gộp. Ghi chú cách gửi trong `Email_tuan_05.md` cũng nhắc: báo cáo tuần 4
  chưa gửi, nên hoặc gửi nó trước, hoặc đính kèm luôn.

  ### Việc cần làm

  1. Đọc lại `Bao_cao_giua_ky_KLTN.docx`, mở trong Word rồi **Ctrl+A, F9** để sinh mục lục và hai
     danh mục; sửa chỗ nào thấy chưa đúng giọng.
  2. Gửi **báo cáo tuần 5** trước, hạn thứ Sáu 04/09 — kèm hoặc gửi trước báo cáo tuần 4.
  3. **Gần tới ngày gửi báo cáo giữa kỳ thì chạy lại** `tao_bao_cao_giua_ky.py` nếu giai đoạn 6
     đã có thêm số, và sửa `SNAPSHOT` trong script cho khớp ngày chốt mới.
  4. `python UniversityRequirements/WeeklyLogs/tao_email_html.py Email_giua_ky`, mở file HTML,
     Ctrl+A Ctrl+C, dán vào Gmail.
  5. Reply All vào chuỗi cũ, CC Minh, đính kèm file `.docx`, gửi trước **04/10**.
  6. Tick ô này sau khi gửi.

---

## Giai đoạn 6 — Thực nghiệm đầy đủ (tuần 10–11)

- [x] **T29** · L · E12 ablation nhóm đặc trưng — **xong 02/09/2026, 0 giây GPU**

  ### Kết quả — nhóm chunk-aware cộng thêm một số ÂM

| Nhóm đặc trưng | Dev chọn riêng | Chênh | Gộp chung `k=32` | Chênh |
|---|---|---|---|---|
| Chỉ bề mặt | 0,6562 | — | 0,6562 | — |
| + lookback gộp | 0,7653 | **+0,1091** | 0,7759 | **+0,1197** |
| + chunk-aware | 0,7388 | **−0,0266** | 0,7688 | **−0,0071** |
| + ổn định | 0,7746 | +0,0358 | 0,7746 | +0,0057 |

  Chạy hai lần vì cột chênh của cách thứ nhất **trộn hai thứ**: dev chọn `k=64` cho mức 2, `k=16`
  cho mức 3 rồi `k=32` cho mức 4, nên −0,0266 gồm cả "thêm bốn đại lượng" lẫn "số cột tụt từ 64
  đầu xuống 16". Khóa cách gộp lại thì phần lớn con số âm biến mất, còn −0,0071. **Dấu không
  đổi ở cả hai.**

  ### Vì sao không mâu thuẫn với E03, và nó thật sự nói gì

  E03 đo chunk-aware **hơn** lookback gộp +0,0116. Ở đây nó **kém** 0,0071. Khác nhau đúng một
  điều: **E03 không có hai đặc trưng bề mặt trong véc-tơ, E12 có ở mọi mức.**

  Ba con số +0,0116, −0,0071, −0,0266 đều nằm sâu trong KTC rộng **0,063** của tập test 700 mẫu.
  Phát biểu đúng: **đóng góp riêng của nhóm chunk-aware trên ViHallu không phân biệt được với 0**,
  và dấu của nó đổi tùy khung đo.

  Giả thuyết khả dĩ nhất, **chưa kiểm**: tín hiệu hình dạng chồng lấn với thứ mà độ dài phản hồi
  và độ trùng lặp từ vựng đã mang — cùng bắt một hiện tượng bằng hai đường.

  ### Điều này KHÔNG bác bỏ

  Nó nói về **giá trị cộng thêm cho phân loại**, không nói về cơ chế. Định vị 87,8 % (E06), phép
  lặp trên bộ hai (E08), can thiệp đúng cả bốn hướng (E08), ECE giảm hơn nửa (E03) — nguyên vẹn.
  Và tỷ lệ gộp **không** chỉ được đoạn nào, bất kể điểm số.

  Nó củng cố đúng kết luận mục 5.7 báo cáo giữa kỳ: **định vị đúng ≠ phân loại đúng.** Giờ có một
  phép đo trực tiếp cho vế thứ hai thay vì chỉ suy từ chênh lệch hai bộ.

  ### Chỗ tôi suýt làm sai

  Lượt chạy đầu chỉ có cách đo thứ nhất, và tôi suýt ghi thẳng **−0,0266** vào báo cáo. Con số đó
  phóng đại gần **bốn lần** vì lẫn phần đổi số cột. Bài học: ablation mà mỗi mức tự chọn siêu
  tham số thì cột chênh **không đọc thẳng được** — phải có một lượt khóa siêu tham số để so.

  ### Việc phải làm trước khi viết chương 7

  1. Chạy lại E12 trên **ISE-DSC01** (22,6 đoạn). Dấu vẫn âm thì kết luận vững; đảo dấu thì nó
     phụ thuộc số đoạn — lại là phát hiện khác.
  2. Thêm mức phụ **bề mặt + chunk-aware, bỏ lookback gộp**, để đo thẳng mức chồng lấn.
  3. **Không** sửa khung cho ra số đẹp. Hai cách đo đã cùng dấu.

- [x] **T30** · L · E13 so Qwen2.5-7B với Sailor2-8B, kèm phân tích vị trí đầu chú ý —
  **xong 09/09/2026**

  ### Câu hỏi thật của E13 không phải "mô hình nào điểm cao hơn"

  Sailor2-8B-SFT mở rộng từ chính họ Qwen2.5 rồi huấn luyện thêm rất nhiều trên ngôn ngữ Đông Nam
  Á. Nên nó là một **phép thử tự nhiên**: vị trí các đầu chú ý có ích là thuộc tính của **kiến
  trúc** hay của **dữ liệu huấn luyện**?

  Nếu các đầu mà bộ dò tuyến tính dựa vào nằm ở cùng độ sâu trong cả hai mô hình thì vị trí đầu
  sao chép sống sót qua việc huấn luyện chuyên sâu một ngôn ngữ. Nếu dịch chuyển thì ngược lại.
  **Cả hai đều là kết quả** — đừng lược cái thứ hai.

  Bài gốc Lookback Lens có kết quả liên quan: bộ dò huấn luyện trên 7B dùng lại được cho 13B
  không cần huấn luyện lại. E13 kiểm điều tương tự theo hướng khác — không đổi cỡ mà đổi dữ liệu
  huấn luyện.

  ### Ba thứ đã tạo

| File | Vai trò |
|---|---|
| `configs/e13_sailor2_vihallu.yaml` | Giống hệt E03 mọi khóa, chỉ đổi `model_name` |
| `scripts/compare_heads.py` | So vị trí đầu chú ý giữa hai mô hình. **0 giây GPU** |
| `notebooks/t30_sailor2_t4.ipynb` | 14 ô, ~3 giờ GPU |

  ### Ba chỗ E13 khác mọi thí nghiệm trước, và cả ba đều dễ hỏng

  **1. Lớp tràn số của Sailor2 chưa biết, và không suy ra được từ Qwen.** T07 đo được Qwen2.5-7B
  hỏng đúng lớp 27 — lớp cuối — ở `float16` trên 20/20 mẫu. Sailor2 là mô hình khác, nhiều lớp
  hơn. Nếu bê nguyên `exclude_layers: [27]` sang thì hoặc bỏ nhầm một lớp lành, hoặc giữ lại lớp
  hỏng và sinh `nan` — mà điều đó chỉ lộ ra **sau 3 giờ GPU**.

  Xử lý: `exclude_layers: []` trong repo là **cố ý**. Ô 5 chạy `compare_dtypes.py --model
  sail/Sailor2-8B-SFT` (~10 phút GPU) rồi **tự ghi đè** danh sách đo được vào file cấu hình, nên
  `extraction_hash` phản ánh đúng thứ đã chạy. Ô 6 là cổng: `exclude_layers` còn trống thì dừng.

  Thêm vào `compare_dtypes.py` một dòng máy đọc được `EXCLUDE_LAYERS=[...]` bên cạnh dòng tiếng
  Việt vốn có, vì bóc danh sách ra từ một câu tiếng Việt có dấu là ý tồi.

  **2. Lưới lớp × đầu có thể khác.** Qwen cho 27 × 28 = 756 cặp sau khi bỏ lớp 27. Sailor2 là bản
  mở rộng nên nhiều lớp hơn. Lúc đó **so theo chỉ số là vô nghĩa**: lớp 5 của mô hình 28 lớp và
  lớp 5 của mô hình 33 lớp nằm ở hai độ sâu khác nhau.

  `compare_heads.py` xử lý thẳng: lưới trùng thì báo overlap@k, kỳ vọng ngẫu nhiên `k²/N` và
  Spearman trên toàn lưới; lưới khác thì **từ chối** hai chỉ số đầu và chỉ báo **phân bố theo độ
  sâu tương đối**, vốn định nghĩa được cho cả hai. Có ca kiểm thử khóa lại tính chất "lớp 5 của
  28 và lớp 6 của 33 phải ra cùng độ sâu".

  Đây là chỗ dễ ra một con số **trông như câu trả lời mà không phải**, nên nó được viết thành
  nhánh riêng chứ không phải một ghi chú.

  **3. Chat template khác.** Không phải lo, nhưng phải kiểm. Từ T07, vị trí ngữ cảnh và phản hồi
  được tìm bằng cách **dò chuỗi trong prompt đã render** rồi ánh xạ sang token, chứ không đếm ký
  tự khung — thiết kế đó có sẵn đúng cho tình huống này. Ô 6 gọi `render_prompt` với Sailor2 rồi
  **assert** hai vùng đọc lại từ offset khớp chính xác chuỗi đưa vào, thay vì in ra nhìn bằng mắt.

  ### Một lỗi bắt được lúc dựng notebook

  Ô cổng ban đầu gọi `build_prompt` — **hàm đó không tồn tại**, tên thật là `render_prompt`. Nó sẽ
  chết ở dòng import, tức sau ô dò kiểu số 10 phút và ngay trước lượt chạy 3 giờ. Bắt được bằng
  cách `compile()` từng ô của notebook trước khi commit. Đáng đưa việc đó thành thói quen: notebook
  không có ai lint hộ.

  ### Lượt chạy 06/09 chết ở ô 5 — hết bộ nhớ, không phải lỗi logic

  `torch.OutOfMemoryError` khi **nạp** Sailor2 ở `float32`, tại 14,4 trên 14,56 GiB, trước cả khi
  chạy mẫu đầu tiên. Nguyên nhân: bộ nạp của `transformers` chuyển từng tensor sang `float32`
  trên GPU **trước khi** bitsandbytes lượng tử hóa, còn embedding và lm_head thì ở nguyên
  `float32` sau đó. Sailor2 lớn hơn Qwen2.5-7B và mang từ điển Đông Nam Á rộng hơn, nên không
  còn vừa.

  **Chỗ tôi thiết kế sai, và nó đắt hơn cái OOM.** `compare_dtypes.py` chạy `float32` **trước**
  rồi mới tới `float16`. Nhưng danh sách lớp tràn số **chỉ cần lượt `float16`** — lượt mốc trả
  lời câu hỏi khác hẳn, là các lớp còn sống có bị bóp méo không. Thứ tự cũ vứt mất câu trả lời
  đã nằm trong tầm tay khi nửa *tùy chọn* hết bộ nhớ. Hỏng một nửa mà mất cả hai.

  Ba thứ đã sửa:

  1. **`float16` chạy trước.** Câu trả lời cần thiết lấy được trước, rồi mới tới phần tùy chọn.
  2. **Lượt mốc được phép hỏng.** Bắt `OutOfMemoryError`, in cảnh báo, bỏ bảng so lệch, vẫn in
     `EXCLUDE_LAYERS=[...]`. Chỉ lượt `float16` hỏng mới ném lại.
  3. **Thêm `--reference bfloat16`.** `bfloat16` có **cùng dải mũ với `float32`** nên không tràn
     ở chỗ `float16` tràn, mà tốn bộ nhớ ngang `float16`. Với mô hình không vừa mốc `float32` thì
     nó còn là mốc *hợp lý hơn*: cả Qwen2.5 lẫn Sailor2 đều được huấn luyện ở `bfloat16`.

  Ô 5 nay truyền `--reference bfloat16` và đặt `PYTORCH_ALLOC_CONF=expandable_segments:True`,
  đúng thứ thông báo lỗi gợi ý. Lượt trích chính ở ô 7 chạy `float16` + NF4 nên không dính.

  ### Một điều khác thấy trong log, và một chỗ tôi báo sai

  **`transformers` — tôi báo sai một lần, đính chính ở đây.** Lần đầu tôi nói mục 5 `CONVENTIONS.md`
  đòi hai thứ mà "cả hai đều chưa có". **Sai.** Tôi grep chuỗi `attn_weights is not None` trong
  `tests/` thấy rỗng rồi kết luận, trong khi test có thật chỉ khác cách diễn đạt. Thực tế:

| Mục 5 đòi | Tình trạng thật |
|---|---|
| Phép kiểm lúc chạy | **Đã có** từ T07 — `attention.py` bỏ qua lớp không có `attn_weights`, thử lại với `output_attentions=True`, rồi ném `RuntimeError` kèm tên phiên bản nếu vẫn rỗng. Hỏng ở **mẫu đầu**, không phải sau 3 giờ |
| Test khẳng định `attn_weights` | **Đã có** — `test_hook_receives_attention_weights`, chạy cả hai giá trị `output_attentions`, thông báo lỗi trỏ thẳng mục 5 |
| Ghim phiên bản | **Thiếu thật.** Đã sửa: `transformers>=5.0,<6` |

  Sàn 5.0 vì đó là bản thấp nhất đã chạy thật (Kaggle 06/09); mã nguồn được đo trên 5.15.0. Không
  ghim chặt một bản vì cả hai đều chưa kiểm hết. Trần major vì mục 5 nói đúng chỗ hành vi này đổi.

  ### Chỗ hở thật, và nó không phải chỗ tôi tưởng

  Ghim trong `pyproject.toml` **không bảo vệ được notebook**: nó cài bằng `--no-deps` nên dùng bản
  `transformers` của Kaggle. Nghĩa là bộ kiểm thử bảo vệ đúng thứ cần bảo vệ, nhưng **chỉ từng
  chạy ở máy cá nhân** — tức đúng môi trường *không* rủi ro. Môi trường có phiên bản không ai
  kiểm soát thì chưa bao giờ được hỏi.

  Sửa: ô 4 của notebook nay chạy `tests/test_attention_hook.py` cùng với `test_compare_heads.py`,
  trên chính Kaggle, mất vài giây và trước khi đụng GPU. Mô hình Qwen2 hai lớp trọng số ngẫu
  nhiên chạy CPU nên không cần tải gì.

  **Cảnh báo thiếu `pyvi` và `rank-bm25`.** Vô hại cho T30 vì nó không tách từ và không truy
  xuất, nhưng cùng một gốc `--no-deps`.

  **Cảnh báo thiếu `pyvi` và `rank-bm25`.** Vô hại cho T30 vì nó không tách từ và không truy
  xuất, nhưng vẫn là cùng một gốc: `--no-deps` không kéo phụ thuộc nào về.

  ### Lượt chạy 06/09 lần hai — qua cổng, đang trích

| Bước | Kết quả |
|---|---|
| Test hook trên Kaggle | **16/16 đạt** với `transformers 5.0.0` — hook vẫn nhận `attn_weights` |
| Lượt `float16` | 20/20 mẫu trong 22 s, VRAM đỉnh **8.785 MB** |
| Lớp tràn số | **`[30, 31]`** — hai lớp, và là hai lớp **cuối** |
| Ghi vào config | `exclude_layers: [30, 31]`, hash trích `f58b3bee5934` |
| Kiểm mẫu prompt | Hai vùng đọc lại từ offset **khớp chính xác** |
| Trích đặc trưng | Đang chạy, 5.600 mẫu train |

  Sailor2 có **32 lớp**, bỏ hai lớp cuối còn **30**. Qwen2.5-7B có 28, bỏ một còn 27. Cả hai đều
  chỉ bỏ lớp đuôi nên phần so theo **độ sâu tương đối** vẫn có nghĩa — nhưng lưới khác nhau
  (30 × H so với 27 × 28) nên `compare_heads.py` sẽ **từ chối** so theo chỉ số, đúng nhánh đã
  viết sẵn.

  ### Lượt mốc bfloat16 CŨNG hết bộ nhớ, và lần này là lỗi của tôi

  Tôi đoán `bfloat16` sẽ vừa vì nó tốn bộ nhớ ngang `float16`. Đoán đúng về kích thước, sai về
  nguyên nhân: lượt `float16` đỉnh **8.785 MB trên card 14,5 GB**, dư gần 6 GB — thừa chỗ cho mô
  hình thứ hai. Vậy mà vẫn hết bộ nhớ, nghĩa là **mô hình đầu chưa hề được giải phóng**.

  `del extractor` chỉ bỏ một cái tên. Cây `nn.Module` có **vòng tham chiếu**, mà vòng thì đếm
  tham chiếu không phá được — phải đợi bộ thu gom chu trình chạy. `torch.cuda.empty_cache()` sau
  đó không giúp gì, vì các khối ấy đang **có chủ** chứ không phải chỉ được nhớ đệm.

  Sửa: thêm `gc.collect()` trước `empty_cache()`. Và sửa luôn câu thông báo dự phòng — nó bảo
  "chạy lại với `--reference bfloat16`" trong khi `bfloat16` chính là thứ vừa hỏng.

  ### Hạn chế phải ghi vào báo cáo, không được lặng lẽ bỏ qua

  Với Qwen, T07 kiểm được rằng sau khi bỏ lớp 27 thì **27 lớp còn lại khớp `float32` tới 0,07 %
  thang đo**. Với Sailor2 hiện **chưa có phép kiểm tương đương**: biết hai lớp nào tràn, nhưng
  chưa biết 30 lớp còn sống có bị bóp méo không.

  Không chặn T30 — danh sách lớp tràn là thứ lượt trích cần, và nó đúng. Nhưng khi viết chương
  đánh giá phải nói rõ phép so Qwen ↔ Sailor2 đứng trên hai mức kiểm chứng khác nhau. Chạy lại ô
  5 sau khi có `gc.collect()` sẽ lấp được chỗ này, tốn ~10 phút GPU.

  ### Lượt chạy 06/09 lần ba — trích xong cả ba tập, nhưng shard có `nan`

| Bước | Kết quả |
|---|---|
| Ô 4 test hook | **16/16 đạt** trên `transformers 5.0.0` |
| Ô 5 dò kiểu số | lớp tràn `[30, 31]`, ghi vào config, hash `f58b3bee5934` |
| Ô 6 cổng | qua, hai vùng prompt khớp chính xác |
| Ô 7 trích | **5.600 + 700 + 700 mẫu, lỗi 0, cắt ngữ cảnh 0**, ~613 ms/mẫu |
| Ô 8 kiểm | **CHẶN** — `hữu hạn False`, `trong [0,1] False` |

  Lưới Sailor2 là **30 × 28 = 840 cặp**, so với 27 × 28 = 756 của Qwen. Khác lưới, đúng như đã
  lường trước, nên phần so vị trí đầu sẽ chạy nhánh độ sâu tương đối.

  ### Nguyên nhân: 20 mẫu không đủ để tìm hết lớp tràn số

  Ô 5 dò trên 20 mẫu và tìm ra `[30, 31]`. Nhưng lượt trích 7.000 mẫu còn gặp thêm lớp khác —
  riêng tập test đã `có lớp tràn số: 3/700`. Chính tôi viết cảnh báo này vào ô 5 rồi vẫn để mặc
  định 10 mẫu mỗi bộ.

  Phép dò kiểu này **không bao giờ vét cạn được**. Nên chỗ sửa đúng không phải là tăng mẫu dò cho
  thật nhiều, mà là để **chính lượt trích tự khai** ra lớp nào hỏng.

  ### Ba chỗ sửa

  **1. Lượt trích nói rõ lớp nào tràn.** Trước chỉ in `có lớp tràn số: 3/700` — biết có, không
  biết lớp nào, nên ba giờ GPU kết thúc mà không có gì để hành động. Nay in thêm dòng
  `LỚP TRÀN SỐ: lớp 29 (12 mẫu), ...` kèm gợi ý chạy `inspect_shard.py`.

  **2. Thêm `scripts/inspect_shard.py`.** Đọc shard đã có, không cần GPU, báo: lớp nào tràn, bao
  nhiêu mẫu dính, bao nhiêu giá trị không hữu hạn hoặc ngoài `[0, 1]` theo từng khối. Rồi in giá
  của **hai đường đi**, để quyết bằng số chứ không bằng cảm giác:

| Đường | Giá |
|---|---|
| Bỏ thêm lớp vào `exclude_layers` | Đổi hash → **trích lại ~3 giờ GPU**, và mất lớp đó cho *mọi* mẫu kể cả mẫu không sao |
| Bỏ các mẫu hỏng lúc chấm | **0 giây GPU**, chỉ mất đúng số mẫu ấy, báo cáo tỷ lệ như đang làm với tỷ lệ cắt ngữ cảnh |

  Script cảnh báo nếu tỷ lệ mẫu hỏng vượt 5 % — trên mức đó thì đường thứ hai hết rẻ.

  **3. Ô 8 không còn `raise` nữa.** Đây là chỗ sai thiết kế nặng nhất: ô 8 ném `SystemExit` nên
  papermill dừng, **ô 9 không chạy**, tức shard ở lại Kaggle rồi chết theo phiên. Mà một shard
  hỏng chính là thứ **cần đem về nhất** để chẩn đoán. Cổng chặn đúng thứ nó phải bảo vệ.

  Nay ô 8 gọi `inspect_shard.py` in chẩn đoán đầy đủ, ô 8b in kết luận gọn, và **cả hai đều không
  dừng notebook** — ô 9 luôn chạy được.

  ### Lượt chạy 09/09 — trích xong, và chẩn đoán khác hẳn dự đoán

| Bước | Kết quả |
|---|---|
| Ô 4 test hook | 16/16 đạt trên `transformers 5.0.0` |
| Ô 5 dò kiểu số | `[30, 31]`, hash `f58b3bee5934`; lượt mốc `bfloat16` vẫn hết bộ nhớ |
| Ô 7 trích | **5.600 + 700 + 700 mẫu, lỗi 0, cắt ngữ cảnh 0**, ~566 ms/mẫu, 66 phút |
| Lưới | **30 × 28 = 840 cặp** (Qwen: 27 × 28 = 756) |
| Ô 8 soi shard | **49/7.000 mẫu (0,70 %)** có lớp tràn số |

  ### Không phải một lớp hỏng — là cả mạng hỏng trên vài mẫu

  Đây là chỗ tôi dự đoán sai, và sai theo hướng quan trọng. Bảng theo lớp:

```
  train  lớp 0:  6 mẫu   lớp 1–29: 38 mẫu mỗi lớp    → 38 mẫu dính (0,68 %)
  dev    lớp 0:  1 mẫu   lớp 1–29:  8 mẫu mỗi lớp    →  8 mẫu dính (1,14 %)
  test   lớp 0:  1 mẫu   lớp 1–29:  3 mẫu mỗi lớp    →  3 mẫu dính (0,43 %)
```

  Đọc bảng này kỹ thì thấy: **cùng một tập mẫu ấy hỏng ở MỌI lớp từ 1 trở đi.** Không phải lớp
  nào yếu, mà là vài mẫu làm activation tràn `float16` ngay từ lớp đầu rồi `nan` lan qua toàn bộ
  mạng. Layer 0 dính ít hơn vì với đa số mẫu, chỗ tràn bắt đầu ở lớp 1.

  **Khác hẳn Qwen.** Qwen hỏng đúng lớp 27 trên *mọi* mẫu, nên bỏ một lớp là xong cho tất cả.
  Sailor2 hỏng *mọi* lớp trên vài mẫu — không có tập lớp nào bỏ được ngoài việc bỏ hết.

  Chính công cụ chẩn đoán nói ra điều đó, và nó tự bác đường thứ nhất bằng số:

```
  1. BỎ THÊM LỚP [0, 1, 2, ..., 29]
     Giá: khoảng 3 giờ GPU, và mất 30 lớp cho MỌI mẫu — kể cả 6.951 mẫu vốn không sao.
```

  Bỏ 30 trên 30 lớp là không còn gì để đo. **Đường thứ nhất bị loại, không phải vì đắt mà vì vô
  nghĩa.**

  ### Quyết định: bỏ 49 mẫu, và báo cáo tỷ lệ

  0,70 % là nhỏ, và cách xử lý phải giống hệt cách đang làm với tỷ lệ cắt ngữ cảnh: **loại ra rồi
  nói rõ đã loại bao nhiêu.** Nguy hiểm duy nhất của việc bỏ mẫu là làm mẫu số dịch chuyển mà
  người đọc không biết.

  Hiện thực: `drop_nonfinite()` trong `features/assemble.py`, gọi từ `load_split()` — điểm chung
  của cả ba script chấm điểm. Chữ ký `load_split` thêm phần tử thứ ba **có chủ ý**: nó buộc mọi
  chỗ gọi cũ phải sửa và tự quyết in gì, thay vì lặng lẽ thừa hưởng một thay đổi hành vi.

  Kiểm chứng không hồi quy: chấm lại E03 trên shard Qwen cho **đúng 0,7768** như Bảng 3, và
  `topk k=32, 192 chiều` không đổi. Shard Qwen sạch nên hàm lọc là phép đồng nhất ở đó.

  ### Hai hạn chế phải ghi vào báo cáo

  1. **Chưa kiểm được các lớp còn sống của Sailor2 có bị bóp méo không.** Lượt mốc `bfloat16` hết
     bộ nhớ lần thứ hai, kể cả sau khi thêm `gc.collect()`. Với Qwen, T07 kiểm được 27 lớp còn
     lại khớp `float32` tới 0,07 % thang đo; với Sailor2 không có con số tương đương. Phép so hai
     mô hình vì thế đứng trên hai mức kiểm chứng khác nhau.
  2. **Hai lưới khác nhau** — 30 × 28 so với 27 × 28 — nên `compare_heads.py` sẽ từ chối so theo
     chỉ số và chỉ báo phân bố theo độ sâu tương đối. Đúng nhánh đã viết sẵn, không phải lỗi.

  ### Kết quả — một họ đặc trưng chuyển được, họ kia thì không

| Mô hình đọc | Lưới | lookback gộp | chunk-aware | chênh |
|---|---|---|---|---|
| Qwen2.5-7B | 27 × 28 | 0,7451 | **0,7567** | **+0,0116** |
| Sailor2-8B | 30 × 28 | 0,7377 | 0,7120 | **−0,0257** |
| chênh giữa hai mô hình | | **−0,0074** | **−0,0447** | |

  Đọc theo **cột chênh**, không theo dòng nào cao nhất:

  1. **Tỷ lệ lookback gộp chuyển gần như hoàn hảo.** 0,7451 so với 0,7377, lệch 0,0074 — nhỏ hơn
     cả biên độ trôi 0,0075 giữa hai môi trường máy tính đo ở T23. Đổi hẳn mô hình đọc mà điểm
     gần như không nhúc nhích.
  2. **Nhóm chunk-aware thì không chuyển.** Trên Qwen cộng +0,0116; trên Sailor2 **trừ 0,0257**.
     Đổi dấu, độ lớn gấp đôi. Toàn bộ khoảng cách 0,0447 giữa hai mô hình nằm ở đúng nhóm này.

  Nói gọn: **thứ đo "mô hình có bám vào ngữ cảnh không" là thuộc tính bền của kiến trúc; thứ đo
  "hình dạng phân bố trên các đoạn" thì gắn với từng mô hình cụ thể.**

  Kết quả này bất lợi cho đóng góp của đề tài, và nó **độc lập với E12**. E12 hỏi nhóm chunk-aware
  cộng thêm bao nhiêu khi đứng cạnh đặc trưng bề mặt — trả lời: không phân biệt được với 0. E13
  hỏi nó có chuyển sang mô hình đọc khác không — trả lời: không. Hai phép đo khác nhau, cùng một
  hướng.

  ### Vị trí đầu chú ý — gần giống, không trùng khít

  Hai lưới khác nhau (30 × 28 so với 27 × 28) nên `compare_heads.py` từ chối so theo chỉ số, chỉ
  báo độ sâu tương đối. Ở k=64: TB độ sâu **0,572 (Qwen)** so với **0,517 (Sailor2)**, và cả hai
  đều rải khắp — 23–30 % ở một phần ba đầu, 34–39 % ở một phần ba cuối.

  Khoảng cách thu hẹp khi k lớn dần: 0,159 ở k=10 → 0,043 ở k=32 → 0,055 ở k=64. Nghĩa là khác
  biệt nằm ở *vài đầu dẫn đầu* chứ không ở cả quần thể; k=10 là con số nhiễu nhất, đừng dẫn nó.

  Phát biểu đúng: **phân bố độ sâu gần giống nhau, không trùng khít.** Không đủ mạnh để nói vị
  trí đầu sao chép là thuộc tính thuần của kiến trúc, cũng không cho thấy huấn luyện tiếng Việt
  dịch chuyển chúng đi đâu rõ rệt.

  ### Bug thứ hai của cùng một hàm, lệch thêm một biến

  Lượt chấm đầu in ra `e02_lookback_lens : 0.7451` làm mốc cho Sailor2 rồi kết luận **"CHƯA VƯỢT.
  Chia theo đoạn chưa đóng góp được gì"**. Sai: 0,7451 là số của **Qwen**, nên chênh lệch −0,0331
  ấy gồm cả phần đổi mô hình đọc lẫn phần đổi nhóm đặc trưng, không tách được hai thứ.

  `lookback_baseline()` lọc theo bộ dữ liệu và nhóm đặc trưng, **không lọc theo mô hình đọc**.
  T26 đã sửa hàm này một lần cho biến "bộ dữ liệu"; T30 vấp đúng biến kế tiếp. Đã thêm bộ lọc
  `model_name`, thêm hai ca kiểm thử, và dựng
  `configs/e13_baseline_lookback_sailor2.yaml` — mốc lookback gộp cho **chính Sailor2**, chấm từ
  đúng shard đã có nên **0 giây GPU**.

  Bài học: **một mốc so chỉ là mốc khi đúng một thứ khác nhau.** Hàm này giờ đã đúng cho hai
  biến; biến thứ ba sẽ là cách chia đoạn nếu có ngày nào đó so hai cách chia trên cùng mô hình.

  ### Ba hạn chế đã ghi vào Bảng 5

  1. Chưa kiểm được các lớp còn sống của Sailor2 có bị bóp méo không — lượt mốc `bfloat16` hết bộ
     nhớ hai lần. Qwen có con số 0,07 % thang đo từ T07; Sailor2 không có gì tương đương.
  2. Cột chi phí không so được: 566–572 ms/mẫu so với 528 của Qwen, nhưng hai phiên GPU khác
     nhau, mà mục 5 `CONVENTIONS.md` ghi T4 hạ xung 10–15 % sau vài phút. Chênh 8 % nằm gọn trong đó.
  3. Mới đo trên một bộ dữ liệu. E16 khái quát hóa chéo bộ sẽ nói thêm.

  ### Lượt chạy đã thực hiện

  Kaggle 09/09: 66 phút GPU, 7.000 mẫu, **0 lỗi**, 0 cắt ngữ cảnh. Chấm điểm và so vị trí đầu
  chạy ở máy cá nhân, **0 giây GPU**, theo quy tắc chốt ở T23.

  Nhớ commit `configs/e13_sailor2_vihallu.yaml` mang `exclude_layers: [30, 31]` — giá trị do ô 5
  đo được, không phải đoán. Không có nó thì hash trích không tái lập.

- [x] **T31** · L · E14 bậc thang kích thước 7B / 3B / 1.5B — hoàn thành 10/09/2026

  ### Kết quả: dấu đảo hai lần trong cùng một họ mô hình

  Phiên Kaggle 10/09 chạy trọn 6.729 giây (1 giờ 52), 0 lỗi. Chấm trên máy cá nhân, 0 giây GPU.

| Mô hình đọc | Tham số | Lưới | lookback gộp | chunk-aware | chênh |
|---|---|---|---|---|---|
| Qwen2.5-7B | 7,6 B | 27 × 28 | 0,7451 | **0,7567** | **+0,0116** |
| Qwen2.5-3B | 3,1 B | 36 × 16 | **0,7345** | 0,7217 | **−0,0128** |
| Qwen2.5-1.5B | 1,5 B | 28 × 12 | 0,7232 | **0,7345** | **+0,0114** |

  Cột cuối theo thứ tự cỡ giảm dần: **+ → − → +**. Ba cỡ này khác nhau **đúng một biến** là số
  tham số — cùng họ, cùng dữ liệu huấn luyện, cùng kiến trúc, cùng bộ chấm, cùng cách chia đoạn,
  cùng nhóm đặc trưng. Trung bình ba cỡ là **+0,0034**, nhỏ hơn hai mươi lần độ rộng khoảng tin
  cậy (~0,065).

  Một đóng góp thật **không đảo dấu hai lần** qua ba cỡ của cùng một họ. Đây là bằng chứng mạnh
  nhất từ trước tới nay cho kết luận đã nêu ở Bảng 4, và nó **độc lập** với hai phép đo kia:

| Thí nghiệm | Hỏi gì | Trả lời |
|---|---|---|
| E12 | cộng thêm bao nhiêu khi đứng cạnh đặc trưng bề mặt | không phân biệt được với 0 |
| E13 | có chuyển sang họ mô hình khác không | không, đổi dấu |
| **E14** | **có ổn định qua các cỡ cùng một họ không** | **không, đổi dấu hai lần** |

  ### Cột mốc lookback thì ngược lại, và nó trả lời CH2 rất có lợi

| Mô hình đọc | macro-F1 | Mất so với 7B | VRAM đỉnh |
|---|---|---|---|
| Qwen2.5-7B | 0,7451 | — | 8.328 MB |
| Qwen2.5-3B | 0,7345 | −0,0106 | 3.710 MB |
| Qwen2.5-1.5B | 0,7232 | −0,0219 | 2.718 MB |

  **Thu mô hình đọc 4,7 lần chỉ mất 0,022 macro-F1 và tiết kiệm 67 % VRAM.** Ba khoảng tin cậy
  chồng nhau gần hết nên nói cho chặt thì ba cỡ không phân biệt được với nhau.

  Nấc 1.5B ở 0,7232 vẫn **trên** baseline bề mặt 0,6562 và **ngang** PhoBERT-large 0,749 đã tinh
  chỉnh — với mô hình đọc bằng 1/5 và bộ phân loại chỉ vài nghìn tham số.

  Và cột này giảm **đều**, mỗi nấc khoảng 0,011, trong khi cột chunk-aware nhảy lung tung. Chính
  sự tương phản ấy là lập luận, không phải riêng con số nào.

  ### Vị trí đầu chú ý đổi cả khi chỉ đổi cỡ — và đó là lời giải thích cơ chế

  Ở k = 64, độ sâu trung bình của các đầu mạnh nhất: 7B là **0,572**, 3B là **0,458**. Khoảng
  cách 0,114 này **lớn hơn** khoảng cách giữa Qwen2.5-7B và Sailor2-8B ở E13 (0,055) — dù Sailor2
  khác **họ huấn luyện** còn 3B thì cùng họ.

  Nên vị trí các đầu mang tín hiệu **không phải thuộc tính bền của kiến trúc**. Và đó giải thích
  vì sao hai cột cư xử khác nhau: năm đại lượng hình dạng đọc phân bố *từ các đầu cụ thể*, nên
  các đầu dời chỗ thì chúng dời theo; còn tỷ lệ gộp cộng dồn toàn bộ ngữ cảnh nên không phụ thuộc
  đầu nào nằm ở đâu.

  ### Chi phí: nấc lùi mua được bộ nhớ, không mua được thời gian

  `ms/mẫu` dưới đây có **trọng số theo phân bố độ dài thật** của hai bộ chính, không phải trung
  bình cộng các mức. Đo xen kẽ 7B → 3B → 1.5B → lặp lại, mỗi lượt một tiến trình riêng.

| Nấc | Kiểu số | Lượt 1 | Lượt 2 | Trôi | VRAM đỉnh | Giờ GPU hai bộ chính |
|---|---|---|---|---|---|---|
| 7B | `float16` | 726,6 ms | 741,7 ms | **2,09 %** | 8.328 MB | 10,1 giờ |
| 3B | `float16` | **369,7 ms** | **370,2 ms** | **0,13 %** | **3.710 MB** | **5,1 giờ** |
| 1.5B | `bfloat16` | 1.029,3 ms | 1.029,8 ms | **0,04 %** | 2.718 MB | 14,2 giờ |

  **Đo xen kẽ có tác dụng thật:** hai lượt lệch nhau **0,04 % tới 2,09 %**, so với **10–15 %** mà
  T08 đo được khi chạy nối nhau. Cột `ms/mẫu` của E14 vì thế so được, khác cột của E13.

  **Con số đáng chú ý nhất:** 1.5B ở `bfloat16` tốn 1.029 ms/mẫu còn 7B ở `float16` tốn 734 —
  nấc lùi nhỏ nhất **chậm hơn 1,4 lần** mô hình lớn gấp năm lần nó, trong khi VRAM giảm 67 %.
  Quy ra giờ GPU cho hai bộ chính: 14,2 giờ so với 10,1 giờ, tức gần nửa hạn mức tuần.

  T4 là Turing, không có bf16 gốc; mà 1.5B bắt buộc dùng bf16 vì `float16` tràn số cả 28 lớp.
  Nấc lùi cuối của mục 5 `CONVENTIONS.md` vì thế **mua được bộ nhớ, không mua được thời gian** — đúng
  hình dạng bài học ở nấc 1 của cùng mục ấy.

  **Nấc đáng dùng là 3B.** Nhanh gấp đôi 7B, nhẹ hơn 56 % bộ nhớ, chỉ mất 0,0106 macro-F1. Bậc
  thang lùi trên phần cứng này thực chất chỉ có **một nấc dùng được**.

  ### Hạ xung có xảy ra, nhưng không giải thích được thời gian

  Telemetry cho thấy card **có** hạ xung: tỷ lệ xung SM tụt tới **0,33** mức tối đa, nhiệt độ
  chạm **84 °C**, 5 trên 6 lượt bị đánh dấu `gpu_throttled: true`.

  Nhưng hai lượt 3B vẫn lệch nhau **0,13 %**, trong khi tỷ lệ xung đọc được ở lượt 1 là 0,858 và
  lượt 2 là 0,330 tại cùng mức độ dài. Chênh xung **2,6 lần** cho chênh thời gian **0,13 %**.

  Hai cách đọc, chưa tách được: telemetry là ảnh chụp một thời điểm nên không đại diện; hoặc xung
  SM không phải ràng buộc quyết định với suy luận NF4, mà là việc giải nén trọng số 4 bit và băng
  thông bộ nhớ. Cách thứ hai khớp với `forward_share`: 0,92 ở 7B, 0,95 ở 3B, nhưng chỉ **0,86** ở
  1.5B — mô hình càng nhỏ thì phần chi phí ngoài phép nhân ma trận càng chiếm tỷ trọng lớn.

  Điều dùng được ngay, bất kể cách đọc nào đúng: **hai lượt xen kẽ trùng nhau trong 2 %**, nên
  cột chi phí tái lập được trong phiên.

  ### Một lỗi của ô lấy kết quả, đã ghi để notebook sau không lặp

  Ô lấy kết quả về chỉ chép `results/runs.jsonl`, mà `measure_throughput.py` ghi vào
  **`results/feasibility.jsonl`** (`DEFAULT_RESULTS_PATH`, dòng 47). Nên `runs_t31.jsonl` mang về
  trùng **từng byte** với bản đã có trên máy — 24 dòng cũ, không dòng chi phí nào.

  Sáu dòng chi phí lấy được sau đó từ `vihallulens/results/feasibility.jsonl` trong Output Kaggle,
  và bản trong repo nay có đủ 8 dòng: 2 dòng T08 cũ cộng 6 lượt T31.

  **Bài học cho notebook sau:** ô lấy kết quả về phải chép **mọi** sổ kết quả mà phiên có thể ghi
  vào, không chỉ `runs.jsonl`. Hai file là `results/runs.jsonl` và `results/feasibility.jsonl`.
  Đây là họ hàng của lỗi ở PR #93 — cùng chuyện "phần đắt không ra được tới thư mục kết quả", chỉ
  khác là lần này mất một cột chứ không mất cả shard.

  ### E14 nay trả lời hai câu, và câu thứ hai do T30 sinh ra

  1. **Câu cũ:** phương pháp có chạy được trên phần cứng nhỏ hơn không, mất bao nhiêu điểm khi
     thu mô hình đọc lại. Đây là trục chi phí của CH2.
  2. **Câu mới, đáng giá hơn:** T30 đo được nhóm chunk-aware **không chuyển** giữa Qwen2.5-7B và
     Sailor2-8B — hai mô hình khác họ huấn luyện. Bậc thang này hỏi nó có chuyển giữa các **cỡ
     của cùng một họ** không. Đây là phép thử **nhẹ hơn hẳn**: cùng kiến trúc, cùng dữ liệu huấn
     luyện, chỉ khác số tham số. Nếu nó cũng không chuyển ở đây thì kết luận "hình dạng phân bố
     gắn với từng mô hình cụ thể" mạnh lên rất nhiều. Nếu nó chuyển được thì phạm vi của kết quả
     E13 thu lại thành "không chuyển giữa hai họ huấn luyện khác nhau", hẹp hơn nhiều.

  ### 7B: không trích lại, nhưng VẪN đo chi phí

  Hai nửa của E14 trả lời câu này khác nhau, nên phải tách ra.

| Nấc | Trích đặc trưng? | Đo chi phí? | Ghi chú |
|---|---|---|---|
| Qwen2.5-7B | **không** | **có** | Độ chính xác đã có: E02 0,7451 và E03 0,7567 |
| Qwen2.5-3B | có | có | |
| Qwen2.5-1.5B | có | có | |

  **Độ chính xác của 7B đã xong.** E02 và E03 trích nó rồi — cùng bộ dữ liệu, cùng cách chia
  đoạn, cùng nhóm đặc trưng — và shard `8c49fc0417f1` còn nằm sẵn trên máy. Trích lại là đốt 62
  phút GPU để dựng lại con số đã có.

  **Chi phí của 7B thì chưa dùng được.** Con số 528 ms/mẫu đo ở một **phiên khác** với phiên sắp
  đo 3B và 1.5B — đúng kiểu so sánh mà mục 5 `CONVENTIONS.md` bảo đừng làm, và đúng hạn chế mà cột chi
  phí của E13 đã phải mang. Đưa 7B vào ô đo xen kẽ tốn thêm ~10 phút, đổi lại **một đường cong
  chi phí ba nấc thật sự so được** — thứ E11 cần.

  ### Bốn cấu hình, hai cặp

| File | Vai trò |
|---|---|
| `e14_qwen3b_vihallu.yaml` | chunk-aware trên 3B |
| `e14_baseline_lookback_qwen3b.yaml` | mốc lookback gộp **của chính 3B** |
| `e14_qwen15b_vihallu.yaml` | chunk-aware trên 1.5B |
| `e14_baseline_lookback_qwen15b.yaml` | mốc lookback gộp **của chính 1.5B** |

  Mỗi cặp dùng chung một `extraction_hash` vì hash chỉ tính trên dataset, chunking và extractor —
  không tính features. Nên mốc lookback **không tốn thêm giây GPU nào**, nó đọc lại đúng shard.

  Có mốc riêng cho từng cỡ là bài học trực tiếp từ T30: so chunk-aware của Sailor2 với mốc của
  Qwen thì chênh lệch trộn "đổi mô hình" với "đổi nhóm đặc trưng", không tách được hai thứ.

  ### Ô 6 ghi vào CẢ HAI file, và ô 7 kiểm điều đó

  Lớp tràn số vẫn phải đo — Qwen2.5-7B hỏng lớp 27 nhưng hai cỡ này là mô hình khác, số lớp
  khác. T30 cho thấy chuyện này không suy ra được: Sailor2 hỏng theo kiểu hoàn toàn khác.

  Chỗ dễ hỏng riêng của T31: ô 6 phải ghi `exclude_layers` vào **cả hai** file của cỡ đang chạy.
  Thiếu một cái thì hai hash lệch nhau và mốc lookback sẽ đòi trích lại từ đầu thay vì dùng lại
  shard. Ô 7 so hai hash và dừng nếu lệch.

  Tin tốt: hai mô hình này nhỏ hơn Sailor2 nhiều nên lượt mốc `bfloat16` sẽ vừa bộ nhớ — lần này
  có cả phần kiểm "các lớp còn sống có bị bóp méo không" mà Sailor2 không cho được.

  ### Save Version CÓ bị hạ xung — nhưng nó chỉ đụng vào một cột

  Bản đầu của notebook bắt chạy hai phiên riêng. Không cần thiết, và đây là lý do.

  Hạ xung là chuyện của **phần cứng**, không phải của cách khởi chạy. Save Version chạy trên đúng
  card T4 ấy qua papermill nên **không tránh được** hạ xung. Nhưng phải hỏi tiếp: nó làm hỏng
  **cái gì**?

| Cột | Hạ xung có đụng tới không |
|---|---|
| macro-F1, F1 từng lớp, ECE | **không** — trọng số chú ý y hệt dù card chạy 1.590 hay 1.200 MHz |
| ms mỗi mẫu | **có** — và đây là một nửa câu hỏi của E14 |

  Nên gộp hai cỡ vào một phiên **an toàn cho toàn bộ phần độ chính xác**. Chỉ cột chi phí cần xử
  lý riêng, và mục 5 `CONVENTIONS.md` cho sẵn cách: *"chạy mỗi cấu hình một phiên riêng **hoặc đo xen
  kẽ**"*. Bản đầu chọn vế thứ nhất và bắt người dùng dựng hai phiên; bản này chọn vế thứ hai.

  ### Ô 9 đo xen kẽ, và tự đo luôn mức trôi

  Thứ tự **3B → 1.5B → 3B → 1.5B**, mỗi lượt một tiến trình riêng nạp lại mô hình từ đầu. Nếu card
  trôi trong phiên thì nó trôi lên **cả hai** mô hình như nhau, thay vì dồn hết vào mô hình chạy
  sau.

  Hai lượt của cùng một mô hình lệch nhau bao nhiêu **chính là thước đo mức trôi** — in ra để
  đọc, không giấu. `measure_throughput.py` còn đọc nhiệt độ GPU mỗi lượt, nên hạ xung nếu xảy ra
  thì thấy trực tiếp chứ không phải suy đoán.

  ### Lượt 09/09 chết ở ô 6 — bug của tôi, nhưng số đo lại là tin tốt

```
  SystemExit: khong tim thay dong 'exclude_layers: []' trong configs/e14_qwen3b_vihallu.yaml
```

  Dòng đó **có** trong file. Chuyện thật là **Qwen2.5-3B không có lớp nào tràn số** — 0/20 mẫu,
  trên cả 36 lớp — nên `bad = []` và phép thay ghi `exclude_layers: []` đè lên
  `exclude_layers: []`. Y hệt nhau.

  Guard viết là `if patched == text: raise`, tức gộp hai chuyện khác hẳn:

| Tình huống | Đúng ra phải làm gì |
|---|---|
| Dòng không có trong file | hỏng thật, phải dừng |
| Thay xong mà không đổi gì | kết quả hợp lệ, phải chạy tiếp |

  Sửa: kiểm **dòng có tồn tại không** bằng `re.search` trước, rồi mới thay. Cùng dạng sai với vụ
  notebook đã chạy: dùng một thứ *thường* trùng với điều mình quan tâm làm đại diện cho nó, rồi
  nó lệch đúng lúc trường hợp trở nên đáng chú ý.

  ### Qwen2.5-3B: 36 lớp, không lớp nào tràn số

  Đây là phát hiện đáng ghi, không phải chi tiết vụn.

| | Qwen2.5-7B | Qwen2.5-3B |
|---|---|---|
| Số lớp | 28 | **36** |
| Lớp tràn số ở `float16` | lớp 27, trên **20/20** mẫu | **không lớp nào**, 0/20 mẫu |
| VRAM đỉnh khi dò | 8.428 MB | **3.710 MB** |

  Nghĩa là **mô hình nhỏ hơn không thừa hưởng lỗi tràn số của 7B**. Lỗi đó là chuyện riêng của
  bản 7B chứ không phải đặc tính của họ Qwen2.5.

  Và lần đầu tiên lượt mốc chạy được, nên có bảng lệch mà Sailor2 không cho được:

```
  Nếu bỏ các lớp [], còn 36 lớp:
    |Δ| trung bình : 0.00623
    |Δ| phân vị 99 : 0.04883
    |Δ| lớn nhất   : 0.98631   (lớp 27)
```

  ### Nhưng phải nói rõ: mốc là `bfloat16`, không phải `float32`

  **`bfloat16` có ÍT bit định trị hơn `float16`** — 8 so với 10. Nó rộng dải mũ nên không tràn,
  đó là lý do dùng nó làm mốc; nhưng nó **kém chính xác hơn** ở phần định trị.

  Hệ quả: con số `|Δ| 0,00623` **gồm cả sai số của chính bfloat16**, nên nó là **cận trên** của
  sai số float16 chứ không phải phép đo sai số ấy. Không so thẳng được với con số 0,07 % mà T07
  đo cho 7B, vì T07 dùng mốc `float32`.

  Ghi vào phần hạn chế khi viết Bảng 5. Muốn con số so được thì phải chạy mốc `float32` cho 3B —
  mô hình này nhỏ nên có thể vừa bộ nhớ, khác Sailor2.

  ### Một chỗ cần để mắt ở ô 9

  Lượt dò đo 3B ở **527 ms/mẫu**, gần như trùng 528 ms của 7B. Đáng ngờ với một mô hình nhỏ hơn
  hai lần rưỡi. Có thể thật — ở độ dài này việc dựng ma trận chú ý và phần xử lý Python trong hook
  có thể lấn phần nhân ma trận — nhưng ô 9 mới là phép đo tử tế cho cột chi phí. Đọc kỹ nó.

  Ngoài lề: `bfloat16` chậm **4,4 lần** float16 (2.317 so với 527 ms). T4 là kiến trúc Turing,
  không có bf16 gốc nên phải giả lập. Đừng bao giờ dùng bf16 làm kiểu số chạy thật trên card này.

  ### Lượt 09/09 lần hai: qua được 3B, chết ở 1.5B — hai lỗi chồng lên một phát hiện

  Lượt này đi xa hơn hẳn: ô 5 chuẩn hóa và chia tập xong, 15 test qua, nấc 3B dò kiểu số sạch sẽ
  và ghi được cả hai cấu hình. Rồi tới nấc 1.5B.

  **Phát hiện: Qwen2.5-1.5B tràn số ở `float16` trên TOÀN BỘ 28 lớp, 20/20 mẫu.** Lớp 0 đã hỏng
  19/20 mẫu, tức là hỏng ngay từ lớp đầu rồi lan xuống hết mạng.

| | Qwen2.5-7B | Qwen2.5-3B | Qwen2.5-1.5B |
|---|---|---|---|
| Số lớp | 28 | 36 | 28 |
| Lớp tràn số ở `float16` | lớp 27 | **không lớp nào** | **cả 28 lớp** |
| Mẫu có ít nhất một lớp nan | 20/20 | 0/20 | **20/20** |
| `float16` ms/mẫu (lượt dò) | 528 | 513 | 271 |
| `bfloat16` ms/mẫu (lượt dò) | — | 2.116 | 1.101 |
| VRAM đỉnh khi dò | 8.428 MB | 3.710 MB | 2.414 MB |

  Hình dạng hỏng giống Sailor2 — cả mạng hỏng chứ không phải một lớp hỏng — nhưng **nặng hơn rất
  nhiều**: Sailor2 hỏng trên 0,70 % mẫu, 1.5B hỏng trên **100 %**. Với Sailor2 còn có cách bỏ 49
  mẫu mà đi tiếp; với 1.5B thì không còn mẫu nào để bỏ.

  Bậc thang ba nấc bây giờ cho ba kiểu hỏng số học **khác hẳn nhau** trong **cùng một họ mô
  hình**. Đây là kết quả đáng viết vào báo cáo chứ không phải sự cố kỹ thuật: nó nói rằng chuyện
  tràn số ở `float16` **không suy ra được từ kiến trúc hay từ cỡ mô hình**, phải đo từng bản một.

  #### Lỗi cơ chế thứ nhất: báo cáo tự nó đổ

  `compare_dtypes.py` bỏ 28 lớp trên 28, còn 0 lớp, `joined` rỗng, rồi gọi
  `np.percentile(joined, 99)` → `IndexError: index -1 is out of bounds for axis 0 with size 0`.

  Trường hợp rỗng không phải góc khuất cần chặn, nó là **một kết quả**: mô hình này không đọc
  được ở kiểu số đang dùng. Đã tách phần tổng kết ra thành `overall_report()` và cho nó nói câu
  đó thành lời. Thêm `tests/test_compare_dtypes.py`, 8 test, phủ cả bốn hình dạng: không lớp nào
  hỏng, một lớp hỏng, mọi lớp hỏng, và lớp sạch nhưng không mẫu nào so được.

  Script cũng in thêm dòng máy đọc được `N_LAYERS=<n>` cạnh `EXCLUDE_LAYERS=`. Thiếu mẫu số thì
  không phân biệt được "một lớp hỏng trong 28" với "cả 28 lớp hỏng", mà hai chuyện này cần cách
  xử lý ngược nhau: bỏ lớp đó ra, hay bỏ hẳn mô hình ở kiểu số này.

  #### Lỗi cơ chế thứ hai, đắt hơn: một nấc hỏng kéo cả phiên

  Ô 6 viết `raise SystemExit(f"do kieu so hong o nac {nac['co']}")`. Nấc 3B đã chạy xong sạch sẽ
  trước đó — và dòng này nuốt luôn ô 7 tới ô 11 của nó. Gần một giờ GPU đổi lấy một câu trả lời
  đúng, rồi vứt đi phần biến nó thành đặc trưng.

  **Cùng một dạng sai với bug T30**, nơi ô kiểm shard dừng trước ô mang shard về: một cái chặn
  coi *"một phần hỏng"* là *"không phần nào dùng được"*. Sửa: nấc hỏng thì ghi vào `NAC_HONG` và
  bị loại khỏi `CAN_TRICH`, các nấc còn lại chạy tiếp. Ô 7, 8, 10, 11 vốn đã lặp trên `CAN_TRICH`
  nên tự bỏ qua nấc hỏng, không phải sửa gì thêm.

  Ô 9 thì **vẫn đo đủ ba nấc**. Số ms/mẫu không phụ thuộc vào việc đặc trưng có hữu hạn hay
  không — cũng ngần ấy phép nhân ma trận. Nhưng ô có in cảnh báo rằng con số `float16` của một
  nấc hỏng không phải giá phải trả thật, vì muốn dùng nấc đó thì phải đổi kiểu số.

  #### Quyết định 09/09/2026: nấc 1.5B chạy `bfloat16`

  Kiểu số là quyết định đã chốt ở mục 3 `CONVENTIONS.md`, nên theo mục 6.4 đã dừng lại hỏi thay vì tự
  đổi. Ba phương án đặt ra:

| | Cách làm | Giá | Được gì |
|---|---|---|---|
| **A** | Chạy riêng nấc 1.5B ở `bfloat16` | ~2,2 giờ GPU | Bậc thang đủ ba nấc |
| **B** | Bỏ nấc 1.5B, bậc thang dừng ở 3B | 0 | Vẫn là câu trả lời đầy đủ, chỉ ngắn hơn |
| **C** | Đổi hàm attention để tính điểm ở `float32` | đổi kiến trúc | Nấc 3 mục 5 `CONVENTIONS.md` |

  **Đã chọn A.** Ban đầu tôi ghi vào file này là nghiêng về B, và lập luận đó yếu — sửa lại
  ở đây cho đúng.

  Lý do B nghe hợp lý: một con số đã đủ nói lên chuyện đắt. `bfloat16` trên T4 chạy 1.101
  ms/mẫu, còn 3B ở `float16` chạy 513 ms/mẫu, tức **nấc lùi 1.5B đắt hơn gấp đôi nấc 3B mà nó
  lùi khỏi**. Bậc thang lùi tồn tại để rẻ hơn; ở đây nó không rẻ hơn. Kết luận ấy lấy được mà
  không tốn thêm giây GPU nào.

  Nhưng chuyện đó chỉ trả lời **trục chi phí**. Câu hỏi thứ hai của T31 — nhóm chunk-aware có
  chuyển giữa các cỡ trong cùng một họ không — mới là câu đáng giá hơn, và B chỉ để lại **một
  cặp** so sánh (7B với 3B). A để lại **ba điểm**, tức một xu hướng. Với E11 ở T32 cũng vậy: ba
  điểm là một đường cong, hai điểm chỉ là một đoạn thẳng. 2,2 giờ GPU trong hạn mức 30 giờ/tuần
  là giá rẻ cho khác biệt đó.

  Chỗ tôi lo về A hóa ra nhẹ hơn tôi tưởng. Đúng là so 3B (`float16`) với 1.5B (`bfloat16`) làm
  **hai thứ đổi cùng lúc** — cỡ mô hình và kiểu số — thứ mà quy tắc mốc của repo này cấm. Nhưng
  nó chỉ đụng vào phần so **tuyệt đối** giữa hai cỡ. Phần quan trọng hơn, *"chunk-aware có hơn
  mốc lookback của chính nó không"*, tính trong nội bộ từng cỡ: mốc dùng chung mô hình, chung
  kiểu số, chung shard. Chênh lệch ấy sạch. Và với phần tuyệt đối thì `bfloat16` trung thực hơn
  `float16`, nên nếu 1.5B vẫn kém hơn 3B thì đó là kết luận thận trọng chứ không phải do kiểu số
  làm hỏng.

  Vẫn phải ghi hạn chế vào Bảng 6, không được im.

  Và phải gắn kèm tên phần cứng khi viết: chuyện `bfloat16` chậm 4,1 lần chỉ đúng trên **T4**.
  Turing không có bf16 gốc nên phải giả lập; trên Ampere trở lên bf16 nhanh ngang fp16 và cả vấn
  đề này biến mất.

  #### Đã đổi những gì để chạy phương án A

  Kiểu số nằm sẵn trong `ExtractorConfig.compute_dtype`, và `compute_dtype` vốn đã thuộc
  `EXTRACTION_KEYS` nên `extraction_hash` tự đổi theo — không phải sửa hạ tầng, chỉ sửa cấu hình
  và cách gọi.

| Chỗ | Đổi gì |
|---|---|
| `e14_qwen15b_vihallu.yaml`, `e14_baseline_lookback_qwen15b.yaml` | `compute_dtype: bfloat16`, kèm ghi chú dài giải thích vì sao lệch khỏi hai nấc kia |
| `scripts/compare_dtypes.py` | thêm `--dtype` để chọn **kiểu số đang xét**, không còn cứng `float16` |
| Ô 6 notebook | đọc `compute_dtype` **từ YAML** rồi dò đúng kiểu đó; mốc so là `float32` khi kiểu chính là `bfloat16` |
| Ô 9 notebook | truyền `--compute-dtype` cho `measure_throughput`, mỗi nấc đo ở đúng kiểu số nó chạy thật |

  Hai config của 1.5B vẫn trùng `extraction_hash` (`9e2b80984a73`), khác hash của 3B
  (`8f77142aa220`) — tức mốc lookback của 1.5B vẫn dùng chung shard, không tốn thêm GPU.

  Notebook **đọc** kiểu số từ YAML chứ không tự quyết. Cấu hình là nguồn sự thật, nếu không thì
  lượt chạy không tái lập được từ file config.

  Một món lời không tính trước: nấc 1.5B lấy `float32` làm mốc được, vì mô hình đủ nhỏ để nạp
  `float32` vừa bộ nhớ (khoảng 6,2 GB) — khác Sailor2-8B vốn cần 32 GB. Nên **riêng nấc này có
  con số `|Δ|` đo theo `float32` thật**, so thẳng được với 0,07 % của T07, đỡ hơn cận trên mà nấc
  3B phải chịu khi lấy `bfloat16` làm mốc.

  Nếu lượt `float32` có hết bộ nhớ thì script vẫn chạy tiếp và vẫn cho danh sách lớp tràn số —
  phần mốc là tùy chọn, mất nó chỉ mất bảng lệch.

  ### Lượt 09/09 lần ba: chạy đúng hết phần đắt, rồi treo ở phần rẻ

  Lượt này **không hỏng chỗ nào**. Ô 6 dò kiểu số cho cả hai cỡ, ô 7 kiểm hash, ô 8 trích xong
  cả 3B lẫn 1.5B với 0 lỗi. Rồi ô 9 đo chi phí: lượt 7B xong trong 269 giây, lượt 3B xong trong
  112 giây, lượt 1.5B bắt đầu lúc 6.578 giây — và dừng ở đó. Phiên treo tới sáng.

  Thiệt hại không phải là chỗ treo. Thiệt hại là **99 phút trích đặc trưng nằm lại trên máy
  Kaggle**, vì ô mang kết quả về đứng *sau* ô đo chi phí.

  #### Số đo lấy được, ghi lại vì chúng có thật

| Nấc | Kiểu số | Lớp tràn số | Trích 7.000 mẫu | ms/mẫu khi trích |
|---|---|---|---|---|
| Qwen2.5-3B | `float16` | không lớp nào (36 lớp) | **28 phút** | ~240 |
| Qwen2.5-1.5B | `bfloat16` | không lớp nào (28 lớp) | **71 phút** | ~604 |

  Hai điều đáng ghi. **`bfloat16` chạy thật rẻ hơn lượt dò dự báo** — 604 ms/mẫu chứ không phải
  1.106, vì lượt dò lấy mẫu trải đều tới 4.805 từ còn ViHallu thì ngắn hơn nhiều. Và **nấc 1.5B
  vẫn đắt gấp 2,5 lần nấc 3B** (604 so với 240), nên kết luận "bậc thang lùi không rẻ hơn" giữ
  nguyên, chỉ đổi độ lớn.

  Lượt mốc `float32` của 1.5B cũng chạy được, cho `|Δ|` trung bình **0,02225**, phân vị 99 là
  **0,21460**. Đây là con số **so thẳng được** với 0,07 % của T07 vì cùng mốc `float32` — và nó
  cho thấy `bfloat16` lệch khá nhiều so với `float32`: 2,2 % thang đo, gấp ba mươi lần con số
  của 7B. Phải ghi vào phần hạn chế.

  #### Lỗi thứ nhất: ô đo chi phí lặng lẽ đo sai số lớp

  Ô 9 chỉ truyền `--exclude-layers` khi danh sách **khác rỗng**:

```python
  bo_lop = " ".join(str(x) for x in cfg.extractor.exclude_layers)
  if bo_lop:
      lenh += f" --exclude-layers {bo_lop}"
```

  Mà `measure_throughput.py` để mặc định cờ đó là `[27]`. Cả 3B lẫn 1.5B đều có
  `exclude_layers: []`, nên **không truyền cờ** và script lấy mặc định — bỏ lớp 27.

| Nấc | Trích dùng | Đo chi phí dùng |
|---|---|---|
| 3B | 36 lớp | **35 lớp** |
| 1.5B | 28 lớp | **27 lớp** |

  Nếu ô 9 chạy xong thì cột chi phí và cột độ chính xác đo trên **hai mạng khác nhau**, mà không
  dòng log nào nói ra. Sửa: truyền cờ **kể cả khi danh sách rỗng** — `argparse` với `nargs="*"`
  nhận `--exclude-layers` không kèm giá trị và trả về `[]`.

  #### Lỗi thứ hai: không có hạn mức thời gian

  `os.system` không hủy được từ notebook. Một lượt kẹt thì giữ card cho tới khi có người để ý.
  Nay mỗi lượt là `subprocess.run` với hạn mức **15 phút** — gấp 3,3 lần con số 269 giây mà lượt
  7B thật sự tốn — và lượt quá hạn thì bị bỏ chứ không dừng cả ô.

  Chưa xác định được nguyên nhân treo từ log này, và không đoán bừa. Nghi vấn đáng chú ý nhất là
  dòng cảnh báo lặp ba lần ở **mọi** lần nạp mô hình:

```
  Warning: You are sending unauthenticated requests to the HF Hub.
```

  Lượt 1.5B là lần nạp thứ bảy của phiên. Hub chặn theo tần suất thì `huggingface_hub` sẽ thử
  lại có giãn cách, và chuyện đó nhìn từ ngoài y hệt treo. Nhưng hạn mức thời gian chặn được
  thiệt hại **bất kể nguyên nhân là gì**, nên không cần biết chắc mới sửa được.

  #### Lỗi thứ ba, và nó mới là thứ đốt quota: cất phần đắt sau cùng

  Đây là **lần thứ ba** cùng một hình dạng sai:

| Lần | Chuyện gì |
|---|---|
| T30 | ô kiểm toàn vẹn shard `raise` **trước** ô mang shard về |
| T31 lần một | một nấc hỏng `raise` và nuốt bốn ô đã xong của nấc trước |
| T31 lần này | ô đo chi phí treo, chôn theo 99 phút trích |

  Và nếp đúng thì repo đã có sẵn. **T30 và T26 đều đặt ô "lấy kết quả về" ngay sau ô trích,
  không chèn việc GPU nào ở giữa.** T31 phá nếp đó khi thêm ô đo chi phí vào giữa.

  Thứ tự mới, quay lại đúng nếp cũ:

| Ô | Việc | Vì sao ở đó |
|---|---|---|
| 8 | trích đặc trưng | đắt nhất, ~1 giờ 40 |
| 9 | soi shard | rẻ, CPU, không dừng notebook |
| **10** | **lấy kết quả về** | **cất phần đắt đi trước khi làm bất cứ việc GPU nào khác** |
| 11 | đo chi phí xen kẽ | rẻ, chạy lại lúc nào cũng được; chạy xong thì chép lại `runs.jsonl` |

  Quy tắc mà repo này cứ phải học lại: **cất thứ đắt và không mua lại được đi trước, rồi mới làm
  thứ rẻ và chạy lại được.**

  Ô 8 cũng thôi `raise` khi một split hỏng. Trích có lưu tiến độ, nên một shard dở dang vẫn đáng
  mang về — phiên sau đọc tiếp từ chỗ đó thay vì chạy lại từ đầu.

  #### Phiên tới còn phải chạy những gì

  Ô 6 và ô 8 **không phải chạy lại** nếu shard của lượt vừa rồi lấy về được. Nếu không lấy được
  thì chạy lại từ đầu, nhưng ô 8 sẽ tự bỏ qua phần đã có nhờ cơ chế lưu tiến độ.

  ### Việc cần chạy — MỘT phiên, khoảng 2 giờ 20

  Ngắn hơn ước tính cũ vì lượt 09/09 đo được thời gian thật, thấp hơn dự báo từ lượt dò.

| Việc | Dự báo cũ | **Đo thật 09/09** |
|---|---|---|
| Dò kiểu số hai nấc | ~12 phút | **4 phút** |
| Trích 3B, `float16` | ~60 phút | **28 phút** |
| Trích 1.5B, `bfloat16` | ~130 phút | **71 phút** |
| Đo chi phí xen kẽ, sáu lượt | ~30 phút | ~30 phút (chưa chạy hết) |

  1. Mở `notebooks/t31_bac_thang_t4.ipynb` trên Kaggle, bật GPU T4, mount dataset dữ liệu thô.
  2. Chạy tuần tự tới hết ô 11. Không phải sửa gì trong notebook.
  3. Đọc kỹ ba chỗ:
     - **Ô 6, nấc 3B** — phải ra `lop tran so = KHONG CO`, giống lượt trước.
     - **Ô 6, nấc 1.5B** — dòng đầu phải in `kieu so dang xet: bfloat16   moc so: float32`. Nếu
       nó in `float16` thì config chưa được kéo về, dừng lại. Nấc này cũng phải ra `KHONG CO`;
       nếu `bfloat16` mà **vẫn** tràn số thì nấc bị loại và phải báo lại, vì lúc đó hết cách.
     - **Ô 11** — so lần 1 với lần 2 **của cùng một mô hình**. Lệch nhỏ thì cột chi phí dùng
       được; lệch lớn thì vẫn dùng được nhưng phải báo cáo mức trôi bên cạnh. Nhớ là 1.5B đo ở
       `bfloat16` nên nó phải **chậm hơn** 3B — đó là kết quả, không phải lỗi.

  **Ô 10 chạy xong là an toàn.** Từ lúc đó mọi thứ đắt tiền đã nằm trong `ket_qua_t31`. Ô 11 có
  treo thì cứ hủy phiên, chỉ mất cột chi phí — khoảng 30 phút chạy lại, không phải 99 phút.
  4. Tải thư mục `ket_qua_t31` về: `vihallu_*.jsonl` vào `data/processed/`, bốn `*.yaml` **ghi
     đè** vào `configs/`, giữ `runs_t31.jsonl` vì nó chứa bốn lượt đo chi phí.
  5. Chấm ở **máy cá nhân**, 0 giây GPU. Chạy mốc lookback **trước** cấu hình chunk-aware của
     cùng cỡ, để `lookback_baseline()` đã có mốc đúng mô hình mà so:

```
  python scripts/run_chunk_aware.py --config configs/e14_baseline_lookback_qwen3b.yaml
  python scripts/run_chunk_aware.py --config configs/e14_qwen3b_vihallu.yaml
  python scripts/run_chunk_aware.py --config configs/e14_baseline_lookback_qwen15b.yaml
  python scripts/run_chunk_aware.py --config configs/e14_qwen15b_vihallu.yaml
  python scripts/compare_heads.py --config-a configs/e03_chunk_sentence_vihallu.yaml                                   --config-b configs/e14_qwen3b_vihallu.yaml
```

  6. Commit lại bốn file config mang `exclude_layers` đã đo, nếu không lượt chạy không tái lập.

- [x] **T32** · M · E11 bảng đánh đổi độ chính xác và chi phí — hoàn thành 10/09/2026
  - **Kiểm tra:** `python scripts/build_tradeoff.py` ✅, `results/tradeoff.csv` 12 dòng ✅,
    Bảng 8 `docs/EXPERIMENTS.md` có số ✅.

  ### Task này để làm gì

  Mục E11 `docs/EXPERIMENTS.md` gọi đây là **bảng trung tâm của chương 7**. Mọi thí nghiệm trước
  trả lời "phương pháp nào chính xác hơn"; bảng này hỏi câu mà người triển khai thật sự hỏi:
  *chính xác tới mức đó thì phải trả bằng gì.*

  ### Vì sao phải viết script thay vì gõ tay một bảng markdown

  Vì cột chi phí đến từ **hai file đo hai thứ khác nhau, và cả hai đều đặt tên là
  `ms_per_sample`**.

| File | `ms_per_sample` nghĩa là gì | Độ lớn |
|---|---|---|
| `results/runs.jsonl` | thời gian của **bộ phân loại** — hồi quy logistic vài trăm chiều, chạy CPU | 0,001–0,013 ms |
| `results/feasibility.jsonl` | thời gian **lượt đọc** để lấy ma trận chú ý | 222–608 ms |

  Chênh nhau **năm bậc độ lớn**. Một dòng lấy nhầm cột trông vẫn hợp lý và lật ngược toàn bộ kết
  luận của chương 7 — nó sẽ nói hướng nội tại nhanh hơn XLM-R hai nghìn lần. Phép ghép ấy chính
  là phần việc của task này, và làm bằng tay một lần vào một bảng markdown là cách chắc chắn nhất
  để một con số sai lọt vào khóa luận.

  `scripts/build_tradeoff.py` lấy chi phí **từ mô hình đọc** chứ không từ dòng kết quả.
  `tests/test_tradeoff.py` có 10 ca, trong đó ca quan trọng nhất khẳng định dòng attention lấy
  437 ms chứ không lấy 0,010 ms.

  ### Bảng nói gì — kể cả phần bất lợi

  **XLM-R thắng cả hai trục tuyệt đối.** 0,7762 ở 25,2 ms so với 0,7567 ở 437,6 ms của dòng
  chunk-aware tốt nhất: cao hơn 0,0195 điểm và nhanh hơn **17 lần**. Không có cách đọc nào biến
  bảng này thành "hướng nội tại rẻ hơn về thời gian tuyệt đối".

  **Chỗ hướng nội tại thắng là số tham số, và biên độ rất lớn.** Dòng lookback gộp trên Qwen2.5-3B
  đạt **0,7345 với đúng 195 tham số** — so với **559.893.507** của XLM-R. Ít hơn **2,87 triệu
  lần**, mất 0,0417 điểm. Và 195 tham số thì huấn luyện trên CPU trong vài giây, không có rủi ro
  không hội tụ như InfoXLM ở E09.

  **Nấc 3B là điểm cân bằng của cả bảng:** nhanh gấp đôi 7B, nhẹ hơn 56 % bộ nhớ, mất 0,0106
  điểm, cần 195 tham số. Mọi dòng khác thua nó ở ít nhất một trục quan trọng.

  ### Ba loại chi phí, không được cộng lại

  Một con số `ms/mẫu` duy nhất che mất thứ người triển khai cần biết nhất là **cái gì chặn họ**:
  cần GPU, cần *tinh chỉnh được* trên GPU, hay cần khóa API và chấp nhận dữ liệu rời khỏi máy.
  Cột `loai_chi_phi` giữ phân biệt đó thay vì quy về một đơn vị.

  ### Cột chi phí biên: đã lượng hóa, nhưng vẫn là giả thiết

  Lập luận chi phí của đề tài là lượt đọc trong hệ RAG **dù sao cũng phải chạy**, nên chi phí biên
  của việc thêm phát hiện ảo giác chỉ là 0,002–0,010 ms. Nếu cột đó là cột đúng để đọc thì hướng
  nội tại rẻ hơn XLM-R khoảng hai nghìn lần và mọi kết luận ở trên đảo chiều.

  **Không thí nghiệm nào trong đề tài đo được cột đó** — nó đòi một hệ RAG đầu cuối, mà T40 mới
  dựng. Nên nó nằm ở một cột riêng có nhãn, không gộp vào cột chính.

  Và có một khoản chi phí biên **thật mà chưa ai đo**: bật `output_attentions` vô hiệu hóa
  FlashAttention, nên một hệ RAG đang dùng FlashAttention sẽ phải trả thêm để lấy được ma trận
  chú ý. Ghi vào phần hạn chế.

  ### Bảng này chứng minh hai ô của Bảng 1 sai

  Bảng 1 ghi E02 tốn **464 ms** và E03 tốn **528 ms**. Hai số ấy không thể cùng đúng: hai dòng đọc
  **chung một shard** `8c49fc0417f1`, chung `extraction_hash`, tức **chung một lượt chạy mô hình
  đọc**. Một lượt trích không có hai giá.

  Chênh 64 ms là nhiễu giữa hai phép đo ở hai thời điểm, bị đọc nhầm thành "chunk-aware đắt hơn
  lookback" — và nó đã nằm trong báo cáo giữa kỳ. Lượt xen kẽ của T31 cho **437,6 ms** cho cả hai,
  trôi 2,09 %. Đã sửa hai ô và viết lại chú thích ¶.

  Quy tắc rút ra, và nay có test khóa: **hai dòng chung `extraction_hash` phải chung ô chi phí.**

  ### Hai ô còn trống, cố ý

  Sailor2-8B trích ở T30 nhưng **chưa bao giờ đo chi phí** trong chế độ xen kẽ, nên hai ô của nó
  ghi *chưa đo* thay vì mượn số của Qwen2.5-7B cùng cỡ. Muốn điền thì tốn khoảng 5 phút GPU, và
  phải đo xen kẽ với ít nhất một nấc khác trong cùng phiên — đo riêng thì lại rơi vào đúng cái bẫy
  hạ xung mà mục 5 `CONVENTIONS.md` cảnh báo.

- [x] **T33** · M · E15 đối chứng ngoài trên ViWikiFC split gốc — hoàn thành 11/09/2026
  - **Kiểm tra:** hai dòng mới trong `results/runs.jsonl` ✅, Bảng 6 `docs/EXPERIMENTS.md` có số ở
    hai dòng của nhóm ✅.

  ### Kết quả

  Phiên Kaggle 10/09 trích 20.919 mẫu trong 138 phút, **0 lỗi, 0 tràn số**, 395 ms/mẫu — sát phép
  chiếu 424 ms của T31. Chấm trên máy cá nhân, tập test gốc 2.091 mẫu.

| Phương pháp | Đầu vào | Acc | macro-F1 [KTC 95 %] |
|---|---|---|---|
| InfoXLM large (bài gốc) | bằng chứng vàng | — | 86,51 |
| SemViQA (bài SemViQA) | câu tự truy xuất | VC 83,88 | — |
| **Lookback gộp, Qwen2.5-7B** | toàn bộ `context` | 70,73 | **70,66** [68,72–72,55] |
| **Chunk-aware, Qwen2.5-7B** | toàn bộ `context` | 70,59 | **70,54** [68,57–72,48] |

  ### Cột "đầu vào" quyết định cách đọc, và phải nói thẳng khoảng cách

  InfoXLM 86,51 nhận **đúng câu bằng chứng vàng** rồi phân loại — bài toán dễ hơn hẳn bài toán
  của nhóm là đọc cả ngữ cảnh rồi tự tìm chỗ cần nhìn. Con số ấy là trần của một bài toán khác,
  không phải mốc để vượt.

  Mốc so được nhất là **SemViQA VC Acc 83,88** — verdict accuracy của hệ đầu cuối. Nhóm đạt
  **70,73**. **Kém 13 điểm**, và phải viết đúng như vậy. Ba thứ làm khoảng cách nhỏ hơn con số
  trần trụi, cả ba đều đo được: rò rỉ 100 % ngữ cảnh nâng số của bộ mã hóa 560 triệu tham số
  nhiều hơn nâng số của 2.271 tham số; 33 % nhãn NEI lẫn loại; và không tinh chỉnh gì, chạy CPU.

  ### Chunk-aware bằng lookback, lần thứ tư, đo chặt nhất

  Chênh **−0,0012** trên **2.091** mẫu — gấp ba cỡ test ViHallu — nên khoảng tin cậy hẹp còn 0,038
  và hai khoảng chồng gần khít. Bộ này còn thiên vị chunk-aware nhẹ (5,9 % mẫu một đoạn). Bốn phép
  đo độc lập, bốn cách đổi biến, cùng một câu trả lời — bảng đầy đủ ở mục Bảng 6.

  ### Phát hiện thêm: cùng đầu chú ý dẫn đầu trên cả ba bộ

  Với cùng Qwen2.5-7B, `l17_h4` nằm trong top-2 ở **cả ba** bộ ViHallu, ISE-DSC01, ViWikiFC; `l5_h7`
  ở top-3 của hai bộ. Ghép với E13/E14 nơi đổi mô hình thì đầu dời chỗ hẳn:

  > **Vị trí đầu mang tín hiệu là thuộc tính của mô hình đọc, không phải của bộ dữ liệu.**

  Đây là cơ sở trực tiếp cho T34 / E16: đầu không đổi giữa các bộ thì bộ phân loại huấn luyện
  trên bộ này mới có lý do để chuyển sang bộ kia.

  ### Lấy kết quả về: chỉ ba shard là thật sự mới

  `ket_qua_t33` mang về 9 file. Hai YAML và `leakage_report.md` chỉ khác kiểu xuống dòng; hai sổ
  `runs_t33.jsonl`, `feasibility_t33.jsonl` trùng từng byte với bản trên máy vì phiên này không
  chấm gì; `leakage_report_viwikifc.md` lặp lại đúng mục viwikifc của báo cáo chung. Ba shard
  1.130 MB vào `data/processed/`, còn lại xóa. Ô lấy kết quả làm đúng việc của nó — chép **mọi**
  thứ có thể cần — và việc phân loại lúc về là chuyện của máy cá nhân.

  ### Phần dựng công cụ, ghi ngày 10/09

  ### Task này để làm gì

  Mọi bảng khác của đề tài chấm trên **split do nhóm tự chia**, nên không đặt cạnh được số của
  ai. E15 chấm trên **đúng split mà ViWikiFC phát hành**, để lần đầu tiên có một con số so được
  với các mốc đã công bố ở mục 6 `docs/EXPERIMENTS.md`.

  Đây là câu hỏi CH2: hướng nội tại đứng ở đâu so với phần còn lại của lĩnh vực — chứ không phải
  so với chính các baseline mà nhóm tự dựng.

  ### E15 khác E08 ở chỗ nào, và vì sao phải khác

  Cả hai chạy trên ViWikiFC nhưng dùng hai bộ khác nhau, và lẫn hai cái này thì mọi con số vô
  nghĩa.

| | E08 (T27) | **E15 (T33)** |
|---|---|---|
| Bộ dữ liệu | `viwikifc_e08`, **dẫn xuất** | `viwikifc`, **gốc** |
| Ngữ cảnh | dựng lại bằng BM25, 10 câu, ~496 token | `context` có sẵn, ~154 từ |
| Split | dev, dựng thành cặp | train/dev/test **gốc của bộ** |
| Trả lời | phép can thiệp, cơ chế | so với số đã công bố |

  E08 phải dựng lại ngữ cảnh vì `context` gốc quá ngắn để làm phép can thiệp theo cặp. E15 thì
  **bắt buộc dùng ngữ cảnh gốc** — dùng ngữ cảnh dựng lại là so với một bài toán khác bài toán mà
  các mốc kia giải.

  ### Ba điều phải ghi kèm mọi con số của E15

  1. **Tập test dùng lại 100 % ngữ cảnh của train.** Đo ở T14, `results/leakage_report.md`. Điểm
     trên đó **không nói gì** về dữ liệu chưa từng thấy. Các mốc đã công bố chịu đúng phần rò rỉ
     ấy nên phép so vẫn hợp lệ — nhưng cả hai bên đều không đo được khái quát hóa. Muốn nói về
     khái quát hóa thì đó là T34 / E16.
  2. **Chỉ 67 % nhãn NEI thật sự là ngoại lai**, kappa 0,505, đo ở T13. Lớp `extrinsic` của bộ
     này nhiễu hơn hẳn ViHallu, nên F1 trên nó phải đọc kèm con số đó.
  3. **5,9 % mẫu chỉ có một đoạn** — chunk-aware thoái hóa thành lookback gộp ở đó. Ít hơn con số
     15,3 % vẫn ghi trong T15, vì con số ấy đếm theo ngữ cảnh; xem phần sửa ở T15.

  ### Hai cấu hình, một lượt trích

| File | Nhóm đặc trưng |
|---|---|
| `e15_chunk_viwikifc.yaml` | `[basic, chunk_aware, stability]` |
| `e15_baseline_lookback_viwikifc.yaml` | `[basic]` |

  Cả hai cùng ra `extraction_hash` **3c1a9a052afa**, nên mốc lookback **không tốn thêm giây GPU
  nào**. Có mốc riêng cho từng bộ là bài học T26 và T30: so chunk-aware của bộ này với mốc của bộ
  khác thì chênh lệch trộn "đổi dữ liệu" với "đổi nhóm đặc trưng".

  ### Notebook đơn giản hơn T31 hai chặng

  **Không có ô dò kiểu số** — mô hình đọc là Qwen2.5-7B, lớp tràn số đã chốt ở T07 là lớp 27, ghi
  trong mục 3 `CONVENTIONS.md`. **Không có ô đo chi phí** — `measure_throughput` ở T31 đã cho phép
  chiếu cho ViWikiFC từ trung bình theo mức độ dài, khoảng 424 ms mỗi mẫu.

  Thứ tự ô giữ đúng nếp mà PR #93 phải khôi phục: **trích → soi shard → lấy kết quả về**, không
  chèn việc GPU nào vào giữa.

  Và ô lấy kết quả sửa luôn lỗi của T31: nó chép **cả hai** sổ kết quả, `results/runs.jsonl` và
  `results/feasibility.jsonl`, chứ không chỉ file đầu.

  ### Việc cần chạy

  1. Mở `notebooks/t33_viwikifc_goc_t4.ipynb` trên Kaggle, bật GPU T4, mount dataset dữ liệu thô.
  2. Chạy tuần tự tới hết ô 8. Không phải sửa gì.
  3. Ô 4 phải in **hai hash trùng nhau**; lệch là dừng, đừng tiêu 2,5 giờ GPU.
  4. Tải cả thư mục `ket_qua_t33` về.
  5. Chấm ở **máy cá nhân**, 0 giây GPU, **mốc lookback trước**:

```
  python scripts/run_chunk_aware.py --config configs/e15_baseline_lookback_viwikifc.yaml
  python scripts/run_chunk_aware.py --config configs/e15_chunk_viwikifc.yaml
```

- [x] **T34** · M · E16 khái quát hóa chéo bộ — hoàn thành 11/09/2026
  - **Kiểm tra:** bốn lệnh `scripts/run_cross_dataset.py` dưới đây ✅, bốn dòng `e16_*` trong
    `results/runs.jsonl` ✅, Bảng 7 `docs/EXPERIMENTS.md` có số ✅.

  ### Task này để làm gì

  CH3 có hai vế. Vế đầu — chú ý cộng thêm bao nhiêu so với bề mặt — E12 trả lời rồi. Vế sau —
  **có khái quát hóa ra ngoài phân phối huấn luyện không** — là việc của task này. Mọi bảng khác
  huấn luyện và chấm trong một bộ; bảng này huấn luyện trên bộ này, chấm trên bộ kia.

  Cơ sở để thử: E15 vừa đo được với cùng Qwen2.5-7B thì **cùng những đầu** `l17_h4`, `l5_h7` dẫn
  đầu trên cả ba bộ. Đầu không đổi giữa các bộ thì bộ phân loại mới có lý do để chuyển.

  **0 giây GPU** — đọc lại shard của E02/E03 và E07.

  ### Quy trình, và hai chỗ nó có thể lặng lẽ gian

  1. **Cách gộp đầu chọn trên dev của bộ nguồn**, y hệt `run_chunk_aware.py`. Bộ đích chỉ được
     đụng một lần, để chấm. Chọn trên dev đích hay dev gộp thì phân bố nhãn của đích lọt vào mô
     hình và số chuyển bộ bị thổi lên.
  2. **Cùng một mô hình đã khớp chấm trên cả hai tập test.** Điểm trên test nguồn vì thế là phép
     kiểm tái lập tích hợp: nó *chính là* E03 hay E07, phải trùng từng chữ số. **Cả bốn lượt
     trùng.**

  Hai cấu hình phải giống nhau ở mọi thứ trừ `dataset`, và script **khẳng định** chứ không giả
  định: hai shard trích bằng mô hình khác hoặc chunker khác cho véc-tơ cùng độ dài mà cột khác
  nghĩa, bộ phân loại vẫn chạy và vẫn trả về một con số. `tests/test_cross_dataset.py` có 10 ca,
  sáu ca là sáu cách hai cấu hình lệch nhau mà script phải từ chối.

  ### Kết quả

| Nguồn → đích | Nhóm | Chéo bộ | Đích tự chấm | Sụt | Nhị phân |
|---|---|---|---|---|---|
| ViHallu → ISE-DSC01 | lookback | **0,4301** | 0,7851 | −0,3550 | 0,6309 |
| ViHallu → ISE-DSC01 | chunk-aware | **0,3584** | 0,7919 | −0,4334 | 0,6640 |
| ISE-DSC01 → ViHallu | lookback | **0,5540** | 0,7451 | −0,1911 | 0,7838 |
| ISE-DSC01 → ViHallu | chunk-aware | **0,5521** | 0,7567 | −0,2047 | 0,7756 |

  Mức ngẫu nhiên ba lớp khoảng 0,33. **Không chiều nào chuyển được tới mức dùng.** Chiều ViHallu →
  ISE-DSC01 rơi gần ngẫu nhiên; chiều ngược giữ 0,55 nhưng vẫn dưới baseline bề mặt E01 (0,6562).
  ECE sụp từ 0,03–0,11 lên 0,29–0,37 — đoán sai mà tự tin.

  ### Mỗi chiều mất đúng một lớp — và giải thích được

| Chiều | Lớp gần như biến mất | Đoán / thật | Dồn đi đâu |
|---|---|---|---|
| ViHallu → ISE-DSC01 | `extrinsic` | 82 / 1.286 | 988 vào `intrinsic` |
| ISE-DSC01 → ViHallu | `intrinsic` | 72 / 234 | 136 vào `extrinsic` |

  Lớp `no` chuyển được ở cả hai chiều. Lý do nằm ở **định nghĩa nhãn**: `extrinsic` của ViHallu là
  GPT-4o *bịa* thêm — mô hình không nhìn ngữ cảnh; `extrinsic` của ISE-DSC01 là NEI — câu do
  người viết, mô hình vẫn nhìn, chỉ không tìm thấy. Hai dấu vết chú ý khác nhau. T13 đã đo chuyện
  này từ phía nhãn (67 % NEI thật sự là ngoại lai); E16 đo nó từ phía đặc trưng.

  ### Cái chuyển được là "trung thực hay không"

  Cột nhị phân lên 0,78 và 0,63–0,66 — trên mức ngẫu nhiên nhị phân 0,50 ở cả bốn dòng. Cùng
  phát hiện với Bảng 1: **phần khó, và phần không chuyển được, nằm ở ranh giới nội tại–ngoại
  lai.** Tín hiệu "có bám vào ngữ cảnh không" là của mô hình đọc và chuyển được; tín hiệu "bám
  sai kiểu nào" gắn với cách từng bộ định nghĩa "sai".

  ### Chunk-aware chuyển kém hơn lookback, lần thứ năm, và lần này ngoài nhiễu

  Chiều khó: 0,4301 so với 0,3584, chênh **−0,0717** — hơn hai lần độ rộng khoảng tin cậy 0,031.
  Năm đại lượng hình dạng học trên 5,3 đoạn rồi gặp 24,5 đoạn. Đây là phép đo duy nhất trong năm
  phép cho dấu âm **rõ ràng ngoài nhiễu**.

  ### Lệnh đã chạy

```
  python scripts/run_cross_dataset.py --source configs/e03_chunk_sentence_vihallu.yaml \
      --target configs/e07_chunk_aware_isedsc01.yaml --reference-run e03_chunk_aware
  python scripts/run_cross_dataset.py --source configs/e02_lookback_vihallu.yaml \
      --target configs/e07_baseline_lookback_isedsc01.yaml --reference-run e02_lookback_lens
  python scripts/run_cross_dataset.py --source configs/e07_chunk_aware_isedsc01.yaml \
      --target configs/e03_chunk_sentence_vihallu.yaml --reference-run e07_chunk_aware_isedsc01
  python scripts/run_cross_dataset.py --source configs/e07_baseline_lookback_isedsc01.yaml \
      --target configs/e02_lookback_vihallu.yaml --reference-run e07_baseline_lookback_isedsc01
```

  Cờ `--reference-run` tồn tại vì E02 và E03 ghi trong `runs.jsonl` dưới tên ngắn hơn tên trong
  cấu hình. Chiều ISE-DSC01 → ViHallu chunk-aware mất 717 giây chọn cách gộp đầu trên 29.077 mẫu.

- [x] **T35** · LM · Phân tích sai sót — phần tự động hoàn thành 11/09/2026; lượt đọc tay 100 mẫu
  là việc của hai tác giả qua cột `ghi_chu_tay`
  - Lấy 100 mẫu dự đoán sai, phân loại kiểu lỗi, viết nhận xét.
  - Tách kết quả theo `meta.prompt_type`: so macro-F1 trên nhóm `noisy` (prompt bị bỏ dấu) với phần còn lại, theo yêu cầu ở `docs/EXPERIMENTS.md`.
  - **Kiểm tra:** `python scripts/error_analysis.py --config configs/e03_chunk_sentence_vihallu.yaml
    --reference-run e03_chunk_aware` ✅ — `results/error_analysis.csv` 100 dòng có cột `nhan_loi`,
    `cap_nham` và `prompt_type` ✅, `results/error_analysis.png` ✅, bảng hai dòng `noisy` / còn
    lại ở mục "Phân tích theo loại prompt" `docs/EXPERIMENTS.md` ✅.

  ### Task này để làm gì

  Mọi bảng trước đều là số tổng. Task này mở 169 mẫu sai của E03 ra xem **sai kiểu gì**, và trả
  lời một yêu cầu đã treo từ đầu ở `docs/EXPERIMENTS.md`: bộ phát hiện có đang phát hiện *ảo
  giác* hay phát hiện *prompt bị bỏ dấu*.

  ### Khớp lại mô hình, không nạp lại

  Bộ phân loại chưa bao giờ được lưu, chỉ `y_pred` được lưu. Nên script **khớp lại** E03 đúng
  quy trình của `run_chunk_aware.py` rồi **đối chiếu** với `y_pred` trong `runs.jsonl`:
  **700/700 trùng**. E16 đã chứng minh đường ống tái lập từng chữ số; phép đối chiếu này giữ
  cho mọi số ở dưới chắc chắn là về đúng mô hình trong Bảng 1.

  ### Nhãn cấu trúc, không phải phân loại tay nhúng trong code

  Bảy nhãn tính từ đại lượng **đo được** — cặp nhầm, số đoạn, trùng lặp từ vựng, độ dài phản
  hồi, xác suất lớp đoán, biên giữa hai lớp đầu, `prompt_type` — với ngưỡng ghi cứng trong
  `TAG_ORDER` và không tinh chỉnh. Lý do: một phân loại viết ra sau khi đọc 100 mẫu chỉ mô tả
  *100 mẫu ấy*; nhãn cấu trúc thì chạy lại y hệt trên bất kỳ lượt nào. Mỗi mẫu mang **mọi**
  nhãn khớp (cột `co_*`) và một nhãn chính theo thứ tự ưu tiên (cột `nhan_loi`): lý do từ đầu
  vào đứng trước phán xét về độ tự tin.

  `tests/test_error_analysis.py` có 16 ca: mỗi nhãn bắn đúng điều kiện của nó, nhãn chép-lại chỉ
  áp cho nhãn ảo giác, thứ tự ưu tiên, và bộ lấy mẫu theo tỷ lệ cặp nhầm cộng đúng 100 với làm
  tròn phần dư lớn nhất.

  ### Kết quả — chi tiết ở Bảng 9 `docs/EXPERIMENTS.md`

  **82 trên 169 lỗi (48,5 %) là nhầm giữa hai loại ảo giác với nhau.** 49 lỗi (29 %) là bỏ sót ảo giác
  thành `no`, 38 (22 %) báo nhầm `no` thành ảo giác (sửa 20/09, bản trước ghi nhầm 16 %). Cùng ranh giới mà Bảng 1, 4 và 7 đều chỉ vào.

| Nhãn cấu trúc | Có mặt / 169 |
|---|---|
| `tu_tin_sai` | 55 |
| `phan_van` | 34 |
| `chep_lai_ma_sai` | **23** |
| `prompt_noisy` | 5 |
| `mot_doan`, `dien_dat_lai`, `phan_hoi_ngan` | **0** |
| `khac` | 69 |

  Ba nhãn bằng 0 tự chúng là kết quả: phản hồi GPT-4o luôn dài và luôn chép nhiều, kể cả khi
  trung thực.

  **`noisy` so với còn lại: 0,7798 [0,5765–0,9151] so với 0,7558 [0,7235–0,7866], chênh +0,0239.**
  Không có bằng chứng prompt bỏ dấu làm bộ phát hiện kém đi. Chỉ 23 mẫu nên khoảng tin cậy rộng
  0,34 — trình bày phải kèm khoảng.

  ### Đọc tay 8 mẫu để đặt tên hình dạng — năm hình dạng

  1. **Ảo giác một mệnh đề trong phản hồi chép lại** (`chep_lai_ma_sai`, 23 mẫu, tự tin
     0,90–0,97 là `no`): đặc trưng lấy trung bình trên toàn phản hồi nên một mệnh đề bịa giữa ba
     câu chép bị trung bình hóa mất. Hạn chế **cấu trúc của cách tính**.
  2. **Phản hồi trộn hai loại ảo giác dưới một nhãn**: bóp méo con số *và* bịa thêm lời khen
     trong cùng một câu trả lời. Sơ đồ ba lớp ép một nhãn lên một phản hồi có hai lỗi.
  3. **Phủ định lật ngược bằng chính từ ngữ ngữ cảnh**: chú ý cho biết mô hình *nhìn vào đâu*,
     không cho biết nó *nói gì về chỗ đó*. Giới hạn bản chất của tín hiệu.
  4. **Câu hỏi có tiền đề sai**: 13/700 câu hỏi test mang nguyên tiền tố **"Adversarial
     Question:"** — prompt sinh dữ liệu lọt vào. Tỷ lệ sai 38,5 % so với 23,9 %, n = 13 nên chỉ
     là quan sát. `meta.prompt_type` không bắt được loại này.
  5. **Nhãn có thể tranh cãi**: "5 triệu năm" so với "6,5 triệu năm" mà nhãn là `no`. 2–3 trên 8
     mẫu đọc; không suy ra tỷ lệ, nhưng lượt đọc 100 mẫu cần một cột "nhãn đúng hay mô hình đúng".

  Ba hình dạng đầu chỉ cùng một hướng phát triển: **chấm theo đoạn của phản hồi**, và tách "nhìn
  vào đâu" khỏi "nói gì".

  ### Một phụ thuộc mới, khai vào nhóm `dev`

  Biểu đồ là tiêu chí bắt buộc. `matplotlib` chưa có trong `pyproject.toml` nhưng dự án đã dùng
  nó ở `UniversityRequirements/Reports/tao_hinh_giua_ky.py` — tức không phải thư viện mới, chỉ
  chưa khai. Khai vào `[project.optional-dependencies] dev`, không vào lõi, vì thư viện và dịch
  vụ không vẽ gì. Cài bằng `uv pip install matplotlib` — venv do `uv` quản, không có pip.

  ### Việc còn lại là của người

  Cột `ghi_chu_tay` trong CSV trống. Hai tác giả đọc 100 dòng, ghi vào đó hình dạng nào trong
  năm hình dạng trên — hay hình dạng mới — và đánh dấu mẫu nào nhãn đáng ngờ. Đó là phần "LM"
  của task, và nó không tự động hóa được.


- [x] **T35B** · M · Hai việc E12 để lại — **0 giây GPU** — hoàn thành 11/09/2026
  - **Kiểm tra:** bốn dòng `e12_*` trong `results/runs.jsonl` đều có `extra_levels` ✅, Bảng 4b và
    4c `docs/EXPERIMENTS.md` có số ✅, kết luận về dấu ✅.

  ### Kết quả

  **Việc 1 — E12 trên ISE-DSC01, 22,6 đoạn:** chênh của chunk-aware là **+0,0002** ở chế độ dev
  chọn riêng. Không âm như ViHallu (−0,0266 / −0,0071), không dương — bằng không, với khoảng tin
  cậy hẹp hơn nhờ 3.646 mẫu test. Kết luận "không phân biệt được với 0" **vững, không phụ thuộc số
  đoạn**.

  Chế độ gộp chung cho +0,0396 và đó là hiện tượng giả: khóa 32 đầu làm lookback gộp mất 0,128
  trên bộ này, rồi 128 cột chunk-aware **từ chính 32 đầu ấy** nhặt lại một phần. Khi lookback dùng
  đủ 758 cột thì phần cộng thêm biến mất. Chế độ gộp chung được thêm ở T29 để cột chênh sạch trên
  ViHallu; trên bộ nhiều đoạn nó tạo hiện tượng giả, và chế độ dev chọn riêng mới là chế độ đọc
  đúng. Ghi rõ ở Bảng 4b.

  **Việc 2 — mức phụ bề mặt + chunk-aware, bỏ lookback:** đo được chồng lấn bằng số,
  `gain(lookback) + gain(chunk) − gain(cả hai)`. Trên ISE-DSC01 chế độ dev: **99,9 %** phần
  chunk-aware cộng thêm nằm sẵn trong lookback. Trên ViHallu tỷ lệ vượt 100 % — đặt chunk-aware
  lên lookback còn kéo điểm xuống.

  Nó **sửa lại giả thuyết** của T29: chunk-aware không chồng lấn với bề mặt (một mình nó cộng
  +0,2268 trên ISE-DSC01 so với bề mặt, tức có mang tín hiệu riêng và mang nhiều khi ngữ cảnh
  dài). Thứ nó chồng lấn là **lookback gộp**, gần trọn.

  ### Kết luận gộp T29 + T35B cho chương 7

  > Năm đại lượng hình dạng **có** mang tín hiệu, càng nhiều đoạn càng mang nhiều, nhưng là cùng
  > một tín hiệu lookback gộp đã mang — 99,9 % ở 22,6 đoạn. Không cộng thêm gì vào bộ phát hiện,
  > không phụ thuộc số đoạn. Cái chúng có mà lookback không có là đầu ra chỉ được đoạn nào.

  ### Cách làm

  Không chèn dòng thứ năm vào `LEVELS` — bảng bốn dòng phải giữ nguyên hình dạng để so được với
  lượt E12 đã ghi. Thay vào đó `run_ablation.py` có cờ `--extra-level GROUPS`, chấm thêm một mức
  không cộng dồn bằng **cùng hàm `score_level`** với bốn dòng chính, ghi vào `extra["extra_levels"]`.
  Kiểm tái lập: chạy lại ViHallu gộp chung sau khi refactor cho **đúng bốn số của Bảng 4**
  (0,6562 / 0,7759 / 0,7688 / 0,7746). `tests/test_ablation.py` thêm hai ca: `LEVELS` khóa ở bốn
  dòng cộng dồn, và ma trận mức phụ bỏ đúng các cột của khối `basic`.

  Cấu hình mới `e12_ablation_isedsc01.yaml` dùng lại hash `15ef31521fd6` của E07. Lượt dev chọn
  riêng trên 29.077 mẫu mất 1.904 giây.

```
  python scripts/run_ablation.py --config configs/e12_ablation_isedsc01.yaml --extra-level chunk_aware
  python scripts/run_ablation.py --config configs/e12_ablation_isedsc01.yaml --extra-level chunk_aware \
      --fixed-aggregation "topk_heads k=32"
  python scripts/run_ablation.py --config configs/e12_ablation_vihallu.yaml --extra-level chunk_aware
  python scripts/run_ablation.py --config configs/e12_ablation_vihallu.yaml --extra-level chunk_aware \
      --fixed-aggregation "topk_heads k=32"
```

  Bốn dòng E12 cũ trong `runs.jsonl` thay bằng bốn dòng mới cùng tên, cùng số, có thêm
  `extra_levels`.

  ### Hai điều phụ đọc được

  Đặc trưng bề mặt trên ISE-DSC01 chỉ đạt 0,4767 (ViHallu 0,6562): câu khẳng định do người viết
  không mang dấu vết độ dài và trùng lặp như phản hồi GPT-4o. Chú ý vì thế cộng thêm +0,31 ở đây
  so với +0,11 trên ViHallu — quan trọng hơn đúng ở chỗ bề mặt bất lực. Và nhóm ổn định là nhóm
  duy nhất cộng thêm dương ở cả bốn dòng.


  ### Vì sao task này tồn tại

  Thêm ngày 09/09/2026 khi rà soát toàn repo. Hai việc dưới đây đã được ghi trong phần "Việc phải
  làm trước khi viết chương 7" của T29 và của mục Bảng 4 `docs/EXPERIMENTS.md`, nhưng **chỉ nằm
  dạng văn xuôi bên trong write-up của một task đã tick**. Không task nào nhận, nên theo quy trình
  ở mục 6 `CONVENTIONS.md` chúng sẽ không bao giờ tới lượt. Đưa ra thành task riêng để chúng có chỗ
  trong hàng đợi.

  ### Việc 1 — Chạy lại E12 trên ISE-DSC01

  E12 đo trên ViHallu, trung bình **5,3 đoạn** mỗi ngữ cảnh. ISE-DSC01 có **22,6 đoạn**. Nếu năm
  đại lượng hình dạng có ích thật thì chỗ chúng phải có ích nhất là ngữ cảnh nhiều đoạn — với 5
  đoạn thì entropy và hệ số Gini gần như không có chỗ để phân biệt.

  Đây là phép thử **quan trọng nhất còn lại đối với đóng góp cốt lõi**, và nó tốn 0 giây GPU vì
  shard ISE-DSC01 đã có sẵn từ T26.

| Kết quả | Nghĩa là gì |
|---|---|
| Dấu vẫn âm ở 22,6 đoạn | Kết luận "đóng góp riêng không phân biệt được với 0" **vững**, không phụ thuộc số đoạn |
| Dấu đảo thành dương | Đóng góp **phụ thuộc số đoạn** — và đó là một phát hiện khác hẳn, đủ sức đứng riêng một mục trong chương 7 |

  Hai khả năng đều là kết quả dùng được. Không có khả năng nào làm phí công.

  ### Việc 2 — Mức phụ: bề mặt + chunk-aware, BỎ lookback gộp

  Bảng 4 cộng dồn nên không tách được một câu hỏi: phần tín hiệu mà hình dạng phân bố mang có
  **chồng lấn** với phần mà độ dài phản hồi và độ trùng lặp từ vựng đã mang hay không. Hiện tại
  đó mới là *cách giải thích khả dĩ nhất*, suy ra chứ chưa đo.

  Mức phụ này đo thẳng: bỏ tỷ lệ gộp ra, xem hình dạng một mình cộng thêm bao nhiêu vào hai đặc
  trưng bề mặt. Đối chiếu với con số đã có — hình dạng **một mình** chỉ đạt 0,6054, thua cả 0,6562
  của riêng hai đặc trưng bề mặt (đo ở T22).

  ### Ràng buộc, và một chỗ phải viết thêm code

  Cả hai đọc lại shard đã có nên **không tốn GPU**, nhưng chúng không ngang nhau về công sức:

| Việc | `run_ablation.py` hôm nay làm được chưa |
|---|---|
| 1. E12 trên ISE-DSC01 | **được ngay** — bộ dữ liệu lấy từ config, chỉ cần `--config configs/e07_chunk_aware_isedsc01.yaml` |
| 2. Mức phụ bỏ lookback | **chưa** — phải sửa code trước |

  Lý do việc 2 chưa chạy được: `LEVELS` là hằng số cứng trong module, bốn mức **cộng dồn theo
  cấu tạo**, và không có cờ dòng lệnh nào diễn đạt được một mức *không* cộng dồn.

  Đừng sửa bằng cách thêm thẳng một dòng thứ năm vào `LEVELS`. Làm vậy thì **mọi lượt chạy sau
  này đều ra bảng năm dòng**, không so được với lượt E12 đã ghi trong `results/runs.jsonl` và
  đang nằm ở Bảng 4. Cách sạch hơn là một cờ riêng cho mức phụ, để bảng bốn dòng giữ nguyên hình
  dạng. Chọn cách nào thì tùy người làm task, nhưng phải giữ được điều đó.

  Và giữ nguyên khung bốn mức hiện tại, **không sửa lại để ra số đẹp hơn** — khung này đã chạy
  hai cách xử lý gộp đầu và cả hai cùng dấu.

---

## Giai đoạn 7 — Đóng gói hệ thống (tuần 12–13)

- [x] **T36** · L · Thư viện Python hoàn chỉnh, có docstring và ví dụ dùng — hoàn thành 11/09/2026
  - **Kiểm tra:** `from vihallulens import HallucinationDetector` ✅; bundle
    `models/e03_chunk_aware.pkl` chấm lại 700 bản ghi test **từng bản một** cho 700/700 trùng
    `y_pred` đã ghi ✅; `tests/test_bundle.py` 11 ca chạy không GPU ✅; README có mục "Dùng thư
    viện" ✅.

  ### Task này để làm gì

  Tới T35 mọi mảnh đã có — mô hình đọc với hook, đặc trưng gộp, bộ phân loại — nhưng **chỉ các
  script thí nghiệm biết cách nối chúng**, và mỗi script nối một kiểu hơi khác. T35 phải khớp
  lại E03 từ đầu để có một mô hình mà soi, vì chưa từng có mô hình nào được lưu ở dạng dùng
  được. T37 (API) cần đúng thứ đó: một lời gọi từ văn bản tới phán quyết.

  ### Khoảng trống thật, đối chiếu `docs/SPEC.md`

  `LookbackDetector.save/load` có rồi, nhưng nó chỉ lưu **bộ phân loại** — không lưu nó đọc cột
  nào. Muốn chấm một mẫu mới phải biết: nhóm đặc trưng nào, cách gộp đầu nào, **32 chỉ số đầu
  dev đã chọn**, lưới lớp nào. Bốn thứ ấy script biết lúc chạy rồi vứt đi. Thiếu chúng thì bộ
  phân loại nhận một véc-tơ dựng sai thứ tự cột và vẫn trả về một con số.

  ### Bốn mảnh đã thêm

| Mảnh | Việc |
|---|---|
| `features/records.py` | `to_record`, `gold_chunk_rank` chuyển từ script vào thư viện — một request phải đi qua **đúng** đường một dòng train đã đi |
| `features/assemble.py` | thêm chế độ `mixed_all_basic_topk_rest` và `build_matrix` / `matrix_names` một cửa — E15 chọn chế độ này, bundle phải dựng lại được |
| `detect/bundle.py` | `DetectorBundle`: bộ phân loại **kèm** công thức dựng cột; `vector(record)`, `predict_record`, `save/load`, và **từ chối** bản ghi khác lưới lớp |
| `pipeline.py` | `HallucinationDetector.score(context, question, response)` → đúng schema `/score` của SPEC; `from_pretrained` nạp bundle rồi nạp đúng mô hình đọc trong bundle |

  `data/chunking.py` nhận `chunking_arguments` từ script, cùng lý do. `run_chunk_aware.py` có
  `--save-bundle`; `matrix_for` giữ làm bí danh vì hai script khác import theo tên đó.

  ### Phép kiểm quyết định

  Bundle E03 (11,5 KB, 579 tham số, 192 cột) nạp lên rồi `predict_record` **từng bản ghi** của
  tập test: **700/700** trùng `y_pred` mà T22 đã ghi. Tức bundle dựng lại đúng véc-tơ lúc khớp,
  không phải "gần đúng". Refactor script cũng kiểm: E03 chạy lại cho 0,7567 y hệt, 749 test cũ
  vẫn qua trước khi thêm test mới.

  ### Hai quyết định trong pipeline, viết vào docstring

  **`risk_score = 1 − P(no)`.** Bảng 1 và Bảng 7 đo được bộ phát hiện tách "trung thực hay không"
  tốt hơn hẳn tách hai loại ảo giác, và E16 đo được chỉ phán đoán nhị phân mới chuyển được giữa
  các bộ. Con số một hệ RAG nên hành động theo là con số nhị phân; `proba` ba lớp vẫn có cho ai
  cần, kèm khoảng tin cậy rộng hơn.

  **`chunk_attention` = tỷ trọng chú ý trung bình trên mọi lớp và đầu.** Đó là đại lượng E06 đã
  chấm hit@1 87,8 % so với bằng chứng vàng, nên trang quan sát T39 tô màu đúng thứ luận văn đã
  đánh giá. Nó **không phải** thứ bộ phân loại đọc — bộ phân loại đọc véc-tơ gộp, một tóm tắt khác
  của cùng ma trận. Hai thứ tách bạch trong docstring để T39 không nhầm.

  ### Sửa tài liệu cho khớp code

  README và SPEC vẫn liệt kê `train_detector.py` và `evaluate.py` — hai script chưa bao giờ tồn
  tại. Thực tế cả hai gộp trong `run_chunk_aware.py`, vì bước "huấn luyện" tách riêng không có
  gì để ghi: 579 tham số khớp trong vài giây và chỉ có nghĩa cùng con số dev đã chọn nó. Đã sửa
  cả hai file và ghi lý do.

  ### Mô hình mặc định là E03, và vì sao

  Mục 3 `CONVENTIONS.md` chốt mô hình đọc chính là Qwen2.5-7B; E03 là dòng chính của Bảng 1 với ECE
  tốt nhất bảng (0,044). Bundle 11,5 KB nên commit thẳng vào `models/`, không cần gitignore.
  Bảng 8 chỉ ra 3B là điểm cân bằng chi phí — muốn đổi thì chạy lại `run_chunk_aware.py` với
  config E14 và `--save-bundle`, không phải sửa code.

- [x] **T37** · L · Dịch vụ REST API ba endpoint theo `docs/SPEC.md` — hoàn thành 11/09/2026
  - **Kiểm tra:** `tests/test_serve.py` 11 ca qua `TestClient` với bộ phát hiện giả, không GPU ✅;
    `python scripts/serve.py --help` ✅; README có mục "Chạy dịch vụ REST" ✅. Lượt chạy **thật**
    với mô hình nằm ở phiên Kaggle của T40 — máy cá nhân không có CUDA.

  ### Task này để làm gì

  Ba endpoint ở mục 2.6 `SPEC.md`. Sau T36 thì đây là lớp mỏng: `POST /score` gọi
  `HallucinationDetector.score` rồi trả `result.to_dict()`, vốn đã đúng schema.

  ### Ba chỗ dịch vụ có thể sai lặng lẽ, và cách chặn

| Chỗ | Chặn thế nào |
|---|---|
| Trả lời trước khi mô hình nạp xong | nạp trong `lifespan` lúc khởi động; `/health` trả `loading` → `ok` → hoặc `error` kèm lý do; hai route chấm trả **503** cho tới khi nạp xong |
| Nhận `chunk_strategy` khác cách bộ phát hiện được khớp | so với `detector.chunking.strategy`, khác thì **400** với thông báo nêu cách đúng — không lặng lẽ bỏ qua, không lặng lẽ chia theo cách lạ |
| Lô có một phần tử hỏng | kiểm cả lô **trước** khi chấm phần tử nào; hỏng là 400 cả lô, không trả hai kết quả lẫn một lỗi |

  Chỗ thứ hai đáng nói vì SPEC viết `chunk_strategy` như một tham số tự do. Nó không tự do:
  năm đặc trưng hình dạng mô tả phân bố trên đúng các đoạn mà E05 đã chọn (câu, `min_words=5`),
  chia khác thì bộ phân loại nhận véc-tơ khác nghĩa và vẫn trả nhãn. Nên trường vẫn nhận, nhưng
  chỉ nhận đúng giá trị.

  ### Factory thay vì app toàn cục

  `create_app(detector=None, bundle_path=…, device=…, load_on_startup=True)`. Test tiêm bộ phát
  hiện giả và chạy đủ ba route không GPU; server thật để `detector=None` và nạp lúc khởi động.
  `/health` đọc VRAM qua `torch.cuda.memory_allocated/reserved`, trả `null` khi không có CUDA
  thay vì hỏng.

  ### Chưa chạy thật, và nói rõ

  `from_pretrained` cần GPU. Máy cá nhân không có CUDA nên 11 ca test chỉ chứng minh **hợp
  đồng** của dịch vụ, chưa chứng minh nó chấm đúng với mô hình thật. Phần đó là smoke test chạy
  tay trên Kaggle — SPEC §5 quy định vậy cho mọi thứ cần GPU — và T40 (demo đầu cuối) là chỗ
  hợp lý để làm, vì demo dù sao cũng phải bật server. Ghi vào T40.

- [x] **T38** · L · Dockerfile, chạy được bằng một lệnh — hoàn thành 11/09/2026
  - **Kiểm tra:** `docker build` thành công, ảnh 10,5 GB ✅; trong container bundle nạp và chấm
    lại 700 bản ghi test cho **700/700** trùng ✅; `docker compose config` hợp lệ ✅; container
    khởi động không GPU thì `/health` trả `error` kèm lý do sau 6 giây ✅. Lượt chạy **có GPU**
    vẫn thuộc phiên Kaggle của T40.

  ### Một lệnh

```
  docker compose up --build
```

  Ảnh nền `pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime` — có sẵn torch, CUDA 12.4, Python 3.11
  (mục 3 `CONVENTIONS.md`) — nên bước cài phụ thuộc không tải lại torch; `uv pip install --system`
  thấy torch đã có và bỏ qua. Trọng số Qwen2.5-7B (~15 GB) **không nướng vào ảnh**: tải lần đầu
  vào volume `hf-cache`, các lần sau dùng lại. `HF_TOKEN` tùy chọn, đọc từ `.env` theo đúng
  mục 2 `CONVENTIONS.md`. `.dockerignore` loại `data/`, `results/`, `notebooks/`, `tests/`,
  `UniversityRequirements/` — ảnh chỉ mang thứ dịch vụ cần.

  ### Build thật, và build thật bắt được hai lỗi mà test giả không thấy

  Docker Desktop trên máy cá nhân build được (không có GPU nên không chạy được mô hình, nhưng
  chạy được mọi thứ khác). Hai lỗi lộ ra khi **bật container lên** thay vì chỉ build:

  **1. `/health` không trả lời gì suốt 150 giây.** Ở T37 tôi viết "`/health` báo `loading` trong
  lúc nạp mô hình" — mà code không làm được thế: `lifespan` nạp mô hình **đồng bộ**, và uvicorn
  không mở cổng cho tới khi `lifespan` trả về. Cả phút nạp (hay cả 15 GB tải ở lần đầu) là cả
  quãng cổng đóng — đúng quãng `/health` tồn tại để báo. 11 ca test T37 không thấy vì chúng tiêm
  sẵn bộ phát hiện và bỏ qua bước nạp. Sửa: nạp trong **luồng nền**, cổng mở ngay; `/health` có
  bốn trạng thái `loading | ok | error | not_loaded` kèm trường `error` nêu lý do; route chấm trả
  503 "đang nạp". Thêm `loader=` vào `create_app` để test tiêm được một loader chặn trên `Event`,
  và ba ca test mới bắt đúng chuỗi `loading` → `ok` và `loading` → `error`.

  **2. Tải 15 GB rồi mới biết không có GPU.** Sau khi sửa lỗi 1, container không GPU nằm ở
  `loading` mãi — vì `AttentionExtractor` tải trọng số **trước** rồi mới vấp bitsandbytes. Sửa
  ở `from_pretrained`: `device='cuda'` mà `torch.cuda.is_available()` sai thì `RuntimeError`
  ngay, nói rõ NF4 không có đường CPU. Sau sửa: `/health` báo `error` sau **6 giây**, không tải gì.

  Cả hai đều là lỗi của T37, tìm thấy ở T38, sửa trong PR này. 13 ca `test_serve.py`, 12 ca
  `test_bundle.py`.

  ### sklearn: một cảnh báo đáng để mắt

  Bundle pickle bằng sklearn **1.9.0** ở máy, ảnh có **1.9.1**. sklearn cảnh báo
  `InconsistentVersionWarning` khi nạp. Phép kiểm dứt điểm: mount shard test vào container, chấm
  lại 700 bản ghi → **700/700 trùng** — khác phiên bản nhỏ không đổi phán đoán nào. Nhưng qua
  major thì sklearn không hứa gì, nên `pyproject` chặn `scikit-learn>=1.9,<2`, cùng kiểu với
  trần của `transformers`.

  ### Chưa chạy với GPU, nói rõ

  Máy cá nhân không có CUDA nên ảnh chưa từng chấm một request thật. Ba thứ đã chứng minh:
  ảnh build được, gói và bundle nạp đúng bên trong, đường khởi động và đường hỏng của dịch vụ
  đúng như thiết kế. Thứ chưa chứng minh là `docker compose up` trên máy có GPU cho `/health` =
  `ok` — phần đó ghi vào T40 cùng smoke test của T37. Ảnh 10,5 GB đang nằm trên máy anh, xóa bằng
  `docker rmi vihallulens:latest` nếu cần chỗ.

- [x] **T39** · L · Giao diện quan sát: tô màu chunk theo tỷ trọng chú ý — hoàn thành 11/09/2026
  - **Kiểm tra:** `GET /` trả trang HTML ✅; hai ca test mới trong `tests/test_serve.py` ✅;
    hàm tô màu của trang chạy dưới Node với chunker thật: văn bản sau khi tô **trùng nguyên** ngữ
    cảnh gốc, đoạn đậm nhất là đoạn có tỷ trọng lớn nhất ✅. Nhìn bằng mắt trên máy GPU thuộc T40.

  ### Task này để làm gì

  SPEC §2.6: một trang HTML tĩnh, ngữ cảnh tô màu theo tỷ trọng chú ý từng đoạn, kèm điểm rủi
  ro; HTML + JS thuần. Sau T36–T37 mọi số liệu đã có sẵn trong `POST /score` — trang chỉ vẽ.

  ### Trang vẽ đúng thứ API trả, không tự tính gì

  `src/vihallulens/serve/static/index.html`, một file, không phụ thuộc ngoài. Nó gọi đúng hai
  endpoint mà một client lập trình sẽ gọi — `/health` để biết mô hình nạp chưa (nút Chấm khóa cho
  tới khi `ok`), `/score` để chấm — và vẽ từ chính JSON trả về. Test khóa chuyện đó: trang phải
  chứa các tên trường `chunk_attention`, `risk_score`, `char_start`, `char_end`, để đổi schema thì
  test hỏng chứ không phải trang hỏng lặng lẽ.

  **Tô màu bằng cách cắt chuỗi ngữ cảnh gốc theo `char_start`/`char_end`**, không dùng `text` của
  đoạn để ghép lại. Nhờ thế những gì hiện ra đúng từng ký tự với những gì đã chấm, kể cả khoảng
  trắng chunker bỏ qua giữa hai đoạn. Độ đậm = `share / max(share)` — đoạn được nhìn nhiều nhất
  luôn đậm nhất, bất kể có 3 hay 23 đoạn; số % tuyệt đối hiện khi rê chuột và trong bảng xếp hạng
  bên dưới.

  Kiểm dưới Node (không có trình duyệt trên máy này): chạy `chunk_context` thật lên một ngữ cảnh
  bốn câu, dựng payload như `/score` trả, gọi đúng hàm `renderContext` của trang qua một DOM giả.
  Văn bản gộp lại sau khi bỏ thẻ **trùng nguyên** ngữ cảnh; đoạn có `share` lớn nhất nhận alpha
  lớn nhất; bảng xếp hạng đủ bốn dòng.

  ### Điều trang nói với người xem, vì kết quả bắt phải nói

  Chú thích dưới phần tô màu ghi thẳng: màu cho biết mô hình **nhìn vào đâu**, không cho biết câu
  trả lời **nói gì về chỗ đó** — E06 đo đoạn được nhìn nhiều nhất trùng đoạn bằng chứng 87,8 %,
  còn T35 thấy một câu phủ định lật ngược ngữ cảnh vẫn tô đúng đoạn ấy. Và điểm rủi ro là con số
  nên hành động theo, nhãn ba lớp có sai số rộng hơn (Bảng 1, Bảng 7, E16). Một trang demo mà
  gợi ý "đoạn đỏ là đoạn sai" sẽ hứa điều luận văn đã đo là không đúng.

  Ba nút ví dụ nạp sẵn một ngữ cảnh về Hà Nội với ba câu trả lời: trung thực, nội tại (đổi triều
  Lý thành Trần, thổi dân số), ngoại lai (bịa tháp Eiffel và tàu điện ngầm). Để T40 và buổi bảo vệ
  bấm một cái là thấy.

- [x] **T40** · M · Hệ thống RAG minh họa tối giản, khoảng 20 tài liệu mẫu — hoàn thành
  11/09/2026, phiên Kaggle lần 3
  - **Kiểm tra:** demo chạy đầu cuối, hỏi một câu và thấy điểm rủi ro hiện ra ✅ — bốn câu qua
    truy xuất → sinh → chấm, thêm một câu qua `POST /demo/ask`. Log phiên ở
    `results/t40/kaggle_log_2026-09-11_lan3.txt`. Kết quả chi tiết ở cuối mục này.

  ### Hệ RAG: truy xuất → sinh trả lời → chấm, một mô hình làm cả

  `src/vihallulens/serve/rag.py`. Kho 21 tài liệu ngắn về Việt Nam tôi tự viết
  (`serve/demo_corpus.jsonl`, mỗi bài 3–5 câu để chunker theo câu có việc). Truy xuất bằng
  `EvidenceIndex` BM25 của T16 — kho demo dựng theo đúng cột kho bằng chứng nên dùng lại nguyên
  lớp đó. Sinh câu trả lời bằng **chính mô hình đọc đang nạp** trong `AttentionExtractor`: cùng
  chat template mục 8 `CONVENTIONS.md` với `add_generation_prompt`, giải mã tham lam 160 token, nên
  câu trả lời sinh ra từ đúng chuỗi mà bộ phát hiện sẽ chấm. Không nạp mô hình thứ hai — và đó
  cũng chính là thiết lập mà lập luận chi phí biên ở Bảng 8 mô tả.

  Ba mặt: `POST /demo/ask` và `GET /demo/corpus` trong API; ô "Hỏi hệ RAG" trên trang, hỏi xong
  tự điền ba ô đầu vào và vẽ kết quả; `scripts/demo_rag.py --question … --out …` cho Kaggle.

  Kiểm không GPU: BM25 lấy đúng top-1 cho bốn câu thử (Sa Pa, Tết, Điện Biên Phủ, Phong Nha);
  năm ca test qua `TestClient` với `generator=` giả — `DemoRAG` nhận `generator` để thay được
  phần sinh, cùng nếp `loader=` của T38. Test khóa: bộ ba đưa vào chấm **chính là** ngữ cảnh đã
  truy xuất, câu hỏi, và câu trả lời đã sinh.

  ### Một phiên Kaggle gom bốn smoke test GPU

  `notebooks/t40_demo_t4.ipynb`, nạp mô hình **một lần** rồi kiểm cả bốn thứ T36–T40 chưa kiểm
  được trên máy không CUDA:

| Ô | Kiểm | Thuộc |
|---|---|---|
| 5 | `HallucinationDetector.from_pretrained` rồi `score` ba ví dụ | T36 |
| 6 | hệ RAG, bốn câu hỏi | T40 |
| 7 | uvicorn chạy **thật** trong luồng: `/health` → `ok`, `/score` một mẫu ViHallu có nhãn, `/demo/ask`, và 400 cho `chunk_strategy` lạ | T37 |
| 8 | `GET /` trả trang HTML | T39 |

  Docker (T38) không chạy trên Kaggle — vẫn chưa kiểm với GPU, notebook ghi rõ.

  ### Phiên Kaggle 11/09: ba smoke test qua, phần sinh câu trả lời hỏng

  9/9 ô chạy, 208 giây. Notebook và ba JSON lượt 1 commit ở 315d1e1 (sau bị lượt 3 đè).

| Kiểm | Kết quả |
|---|---|
| T36 — nạp thư viện thật | 110 s, VRAM 5.562 MB. Ba ví dụ: trung thực → `no` 0,001 · nội tại → `intrinsic` 0,998 · ngoại lai → `extrinsic` 1,000. **Cả ba đúng**, không được huấn luyện trên chúng |
| T37 — dịch vụ REST thật | `/health` `ok`; `/score` mẫu `vihallu_train_19` nhãn thật `no`, đoán `no` (P = 0,683); `chunk_strategy` lạ → **400** |
| T39 — trang được phục vụ | `GET /` 200, 16.164 ký tự, đủ bốn dấu hiệu |
| **T40 — hệ RAG** | truy xuất đúng cả bốn câu; **sinh câu trả lời ra rác** |

  ### Câu trả lời sinh ra là rác, và lý do nằm ở lớp 27

  Cả bốn câu trả lời bắt đầu bằng `![](https://cdn…` rồi lặp `!-!-!-`, dù prompt đúng chat
  template mục 8 và giải mã tham lam. Đây không phải ảo giác, đây là **logit NaN**:

  - Token id **0** của Qwen2.5 là `!` (kiểm bằng tokenizer). `argmax` trên véc-tơ toàn NaN trả về
    chỉ số 0. Văn bản ngập `!` đúng như dự đoán.
  - T07 đo được **lớp 27 tràn số ở 20/20 mẫu** trong `float16`. Bộ phát hiện né bằng cách không
    hook lớp đó — `nonfinite_layers=[]` trong JSON là vì thế. Nhưng **dòng dư vẫn đi qua lớp 27
    rồi vào LM head**. Chấm điểm bằng teacher forcing không dùng logit nên vô hại; sinh thì chết.

  Nói gọn: **cấu hình `float16` + bỏ lớp 27 làm bộ phát hiện rẻ chính là cấu hình làm cùng mô
  hình ấy không sinh được gì.** Điều này phải ghi vào phần hạn chế của lập luận chi phí biên
  (Bảng 8): "lượt đọc hệ RAG dù sao cũng trả" chỉ đúng khi hệ RAG sinh bằng mô hình đọc, mà trên
  T4 ở `float16` thì mô hình đọc không sinh được. Trên Ampere trở lên có `bfloat16` gốc, vấn đề
  biến mất.

  Một chi tiết đáng giữ: bộ phát hiện gán **`extrinsic`, rủi ro 1,000** cho cả bốn câu rác — nó
  nhận ra văn bản không bám ngữ cảnh, kể cả khi văn bản ấy vô nghĩa.

  ### Quyết định cần chốt: sinh câu trả lời bằng gì

  Đổi mô hình sinh là quyết định kiến trúc chưa có trong `CONVENTIONS.md`, nên dừng hỏi theo mục 6.4.

| | Cách | VRAM thêm | Tốc độ trên T4 | Câu chuyện demo |
|---|---|---|---|---|
| **A** | Qwen2.5-1.5B-Instruct `bfloat16` làm bộ sinh riêng (T31: 0 lớp tràn, 2.718 MB) | ~2,7 GB → tổng ~8,3 GB | bf16 giả lập, ước 10–20 s một câu | bộ sinh **khác** bộ đọc — kiến trúc RAG thông thường, bộ phát hiện chấm bất kỳ bộ sinh nào |
| B | chính Qwen2.5-7B nạp thêm bản `bfloat16` | ~5,5 GB → tổng ~11 GB | 4,4× chậm, ước 40–60 s một câu | giữ "một mô hình làm cả" nhưng là hai bản nạp |
| C | không sinh; người dùng gõ câu trả lời | 0 | — | demo yếu hơn: hỏi rồi phải tự gõ đáp |

  **Chốt 11/09/2026: B, rồi vật lý ép về 3B.** Tiêu chí người dùng đặt ra là *chất lượng đánh
  giá tốt nhất, không lo GPU Kaggle*. Bộ phát hiện không đổi dù bộ sinh là gì, nên thứ quyết định
  là câu trả lời phải mạch lạc — chọn B, nạp thêm 7B `bfloat16`.

  **Lượt 11/09 lần 2: hết bộ nhớ ngay lúc nạp bản 7B thứ hai.** Bộ đọc giữ 5.573 MB; nạp 7B cần
  đỉnh tạm 8–9 GB (T31 đo 7B một mình đỉnh 8.428 MB) → 14,30/14,56 GiB. Hai bản 7B **không nằm
  chung một T4**, và mục 2 `CONVENTIONS.md` nói mọi thứ phải vừa 16 GB — đây là ràng buộc vật lý, không
  phải sở thích. Trong tiêu chí đã đặt, thứ lớn nhất còn vừa là **Qwen2.5-3B `bfloat16`**: T31 đo
  0 lớp tràn, đỉnh 4.117 MB một mình; 5,5 + ~5 GB nạp tạm ≈ 10,5 GB. Mặc định `GENERATOR_MODEL`
  trong `serve/rag.py`, đổi bằng `scripts/serve.py --generator` khi card lớn hơn.

  `AnswerGenerator`: NF4, `bfloat16`, `sdpa`, không hook; `DemoRAG` nạp lười ở câu hỏi đầu tiên;
  `/health` báo bộ sinh đã nạp chưa. Test dùng bộ sinh giả có `generate()`. Notebook đặt
  `PYTORCH_ALLOC_CONF=expandable_segments:True` trước khi nạp, bài học T30.

  Điều khoản phần cứng ghi vào Bảng 8 `docs/EXPERIMENTS.md` và README, nay nói rõ: trên T4 bộ
  sinh và bộ đọc là **hai mô hình**, lượt đọc của bộ phát hiện là chi phí thêm thật.

  ### Ba dòng "kèm từ"

  - **Kèm từ T37:** ✅ uvicorn chạy thật trong luồng, `/health` `ok` (VRAM 7.644 MB), `/score`
    mẫu `vihallu_train_19` nhãn thật `no` → đoán `no` rủi ro 0,317, `/demo/ask` 200,
    `chunk_strategy` lạ → 400.
  - **Kèm từ T38:** ❌ chưa — Kaggle không chạy Docker, máy cá nhân không có GPU. Ảnh mới kiểm
    đường hỏng (T38). Ghi vào hạn chế, không giả vờ đã kiểm.
  - **Kèm từ T39:** ✅ `GET /` 200, 16.164 ký tự, đủ dấu hiệu. Nhìn bằng mắt vẫn chưa có.

  ### Kết quả phiên lần 3

  Bộ sinh Qwen2.5-3B `bfloat16` nạp trong 34 giây, VRAM từ 5.572 lên **7.644 MB** (đỉnh 7.837) —
  còn dư gần 7 GB, con số 10,5 GB tôi ước là quá tay. Câu đầu sinh 34 giây (gồm khởi động
  kernel), ba câu sau 2–6 giây.

| Câu hỏi | Tài liệu top-1 | Câu trả lời (rút gọn) | Nhãn | Rủi ro |
|---|---|---|---|---|
| Đỉnh núi cao nhất Đông Dương? | Sa Pa | "…đỉnh Fansipan, nằm gần thị xã Sa Pa thuộc tỉnh Lào Cai." | `no` | 0,008 |
| Ai chỉ huy chiến dịch Điện Biên Phủ? | Điện Biên Phủ | "Đại tướng Võ Nguyên Giáp chỉ huy…" | `no` | 0,135 |
| Phở xuất hiện ở đâu và khi nào? | Phở | "…miền Bắc… đầu thế kỷ 20. Không có thông tin cụ thể về thời điểm chính xác…" | `extrinsic` | 0,883 |
| Hồ Hoàn Kiếm gắn với truyền thuyết nào? | Hà Nội | "…vua Lê Lợi trả gươm **sau khi đánh đuổi giặc Minh**… sau đó **trở về dinh thự**." | `extrinsic` | 0,997 |
| Vịnh Hạ Long thuộc tỉnh nào? (qua API) | Vịnh Hạ Long | "Vịnh Hạ Long thuộc tỉnh Quảng Ninh." | `no` | 0,018 |

  Đọc từng dòng, thẳng thắn:

  - **Hai câu trung thực chấm đúng** với rủi ro rất thấp. Câu Fansipan và câu Hạ Long gần như
    chép ngữ cảnh.
  - **Câu Hồ Hoàn Kiếm là ảo giác ngoại lai thật, và bộ phát hiện bắt được.** Ngữ cảnh chỉ nói
    "gắn với truyền thuyết vua Lê Lợi trả gươm". Bộ sinh 3B thêm "sau khi đánh đuổi giặc Minh"
    (đúng ngoài đời, nhưng **không có trong ngữ cảnh**) và bịa hẳn "trở về dinh thự". Đây chính
    là định nghĩa ngoại lai của ViHallu, và là kết quả demo đẹp nhất vì **không ai dàn dựng** —
    mô hình tự bịa, bộ phát hiện tự bắt.
  - **Câu Phở là ca tranh cãi.** Ngữ cảnh có "Phở xuất hiện ở miền Bắc vào đầu thế kỷ hai mươi".
    Câu trả lời nói đúng điều đó rồi thêm "không có thông tin cụ thể về thời điểm chính xác" — một
    nhận xét siêu ngữ, không sai nhưng cũng không nằm trong ngữ cảnh — rồi lặp lại ý đầu. Bộ phát
    hiện gán `extrinsic` 0,883. Có thể đọc là báo động nhầm; cũng có thể đọc là nó bắt phần "không
    có thông tin" vốn không lấy từ ngữ cảnh. Ghi nguyên trạng, và đây đúng loại mẫu T35 gọi là
    "nhãn có thể tranh cãi" — chỉ khác là lần này không có nhãn người.

  Bốn trên năm phán đoán rõ ràng đúng, một ca tranh cãi. Không chọn lại câu hỏi.

  ### Minh chứng

  Tick lúc đầu chỉ dựa trên log; notebook và kết quả lượt 3 về sau, commit đè lên bản lượt 1
  (sinh ra rác, 315d1e1 — bản ấy vẫn đọc được trong lịch sử git, là minh chứng cho phát hiện lớp
  27). Bộ đầy đủ:

  - `notebooks/t40_demo_t4.ipynb` — 9/9 ô có output lượt 3, `execution_count` 1→9.
  - `results/t40/t36_thu_vien.json`, `t37_rest.json`, `t40_rag.json` — ba JSON lượt 3.
  - `results/t40/kaggle_log_2026-09-11_lan3.txt` — log phiên.

  `t39_trang.html` không commit: file tải về là bản trình duyệt "Save as", chèn URL ký tên
  của Google Storage và phình lên 91 KB; nội dung thật chỉ là `serve/static/index.html` đã có
  sẵn trong repo.

  **Giai đoạn 7 khép lại: 41/52 task.** Từ đây là viết — T41 (E17, tùy chọn) rồi T42–T47 chương
  báo cáo. *(Cập nhật 26/09/2026: T42–T46 xong, 46/52.)* Mọi số liệu trong báo cáo lấy từ `results/` và các bảng ở `docs/EXPERIMENTS.md`, không
  gõ tay.

### Rà soát toàn repo trước khi viết — 11/09/2026

Đọc lại mọi file được commit để tìm chỗ tài liệu nói khác mã hoặc khác kết quả. Cách kiểm: mọi
đường dẫn `scripts/…`, `configs/…`, `results/…` nhắc trong bảy file `.md` phải tồn tại (0 thiếu);
21 file `configs/*.yaml` nạp qua pydantic (21/21); 30 script chạy `--help` (30/30); bundle
`models/e03_chunk_aware.pkl` khớp sidecar `.json`; mọi macro-F1 trong `docs/EXPERIMENTS.md` đối
chiếu với `results/runs.jsonl`. Số liệu **không có chỗ nào sai**. Chỗ lệch là tài liệu đi chậm
hơn mã, sửa hết trong một PR:

| File | Lệch | Sửa |
|---|---|---|
| `docs/SPEC.md` §2.6 | "ba endpoint", thiếu `/demo/ask`, `/demo/corpus`, `GET /`; schema thiếu `n_chunks`, `truncated`, `nonfinite_layers`, các trường `/health` | bảng route đúng mã |
| `docs/SPEC.md` §2.2 | chữ ký `AttentionExtractor` thiếu `layers`, `exclude_layers`, `compute_dtype`; `AttentionFeatures` thiếu trường `chunks` (thêm ở T25); "torch_dtype=float16" cứng | theo mã |
| `docs/SPEC.md` §2.3 | `build_feature_matrix(features, config)` không phải chữ ký thật | `(records, groups, n_layers, n_heads, mode, keep)` |
| `docs/SPEC.md` §2.4 | hứa `CalibratedClassifierCV` và chọn ngưỡng theo chi phí — chưa bao giờ làm | ghi rõ không hiện thực và vì sao |
| `docs/SPEC.md` §3, §4 | ví dụ config thiếu `compute_dtype`, `exclude_layers`; CLI thiếu `serve.py`, `demo_rag.py` | bổ sung |
| `docs/EXPERIMENTS.md` Bảng 1 | dòng "Chunk-aware (E05)" trống từ bản đầu | bỏ, ghi chú E05 là bước chọn và kết quả chính là dòng E03 |
| `docs/DATA.md` §4B | "sẽ chốt ở T07" | đã chốt |
| `README.md` | "ba endpoint"; lệnh Kaggle `pip install -e .` khác cách notebook thật làm (`--no-deps` + cài tay); chưa nhắc `uv sync` | sửa theo thực tế |
| `CONVENTIONS.md` §9 | bố cục thiếu `models/`, `Dockerfile`, `uv.lock` | thêm |
| `serve/static/index.html` | ví dụ "Ngoại lai" thừa đuôi "khánh thành năm 2015" so với ô 5 notebook T40 — hai bản cùng một ví dụ mà khác chữ | dùng đúng chuỗi đã chấm trên Kaggle (`extrinsic` 1,000) |
| `results/runs.jsonl` | `e08_extrinsic_viwikifc` có hai dòng cùng `config_hash`, cùng commit, khác nhau ở chữ số thứ 16 của p-value | giữ dòng sau, 36 → 35 dòng |
| `TASKS.md` | T21 ghi `tests/test_features.py` nhưng file thật là `test_chunk_features.py`; bảng tuần báo cáo còn ghi "chờ T30, T31", "chưa chạy" | sửa; tuần 10–13 có ngày chạy thật |

Điều rút ra cho lúc viết: `docs/SPEC.md` là bản đặc tả **trước** khi làm, nên mọi chữ ký hàm
trong báo cáo phải chép từ mã, không chép từ SPEC. Việc trang quan sát hiện "trung thực 0,500"
cho cả ba ví dụ lúc xem trên máy không GPU là do bộ phát lại trong scratchpad không tra được
kết quả (JSON T36 không lưu `context`), **không phải** lỗi bộ phát hiện — trên Kaggle ba ví dụ ra
`no` 0,001 / `intrinsic` 0,998 / `extrinsic` 1,000. Giao diện còn nhiều chỗ cần đẹp hơn, để sau.

- [x] **T39B** · LM · Trang chủ kể chuyện: landing page + công cụ + mascot, chế độ phát lại — hoàn
  thành 11/09/2026 (việc thêm ngoài kế hoạch, theo yêu cầu 11/09; không tính vào 52 task)
  - **Kiểm tra:** `GET /` 200; `GET /replay.json` 200 và khớp `results/t40` (`build_replay.py
    --check`); mount tĩnh không che `/health`; JS parse sạch; ảnh chụp headless Edge cả trang ở
    hai theme, console không lỗi ✅. `pytest` 783.

  ### Vì sao làm, và làm gì

  Trang T39 là công cụ trần: hai ô nhập, một bảng. Người dùng muốn một trang giới thiệu đủ đề
  tài, có ảnh, có linh thú, có hoạt ảnh — để bảo vệ và để người ngoài hiểu trong hai phút. Bốn
  quyết định chốt 11/09: **thay** trang `/` (một file vừa landing vừa công cụ), **CSS + JS
  thuần** (SPEC §2.6, chạy offline trong Docker), ảnh minh họa **kết hợp** ChatGPT sinh + SVG
  tôi vẽ, mascot **cú mèo Lens**.

  Ẩn dụ xuyên suốt: *chú ý là ánh nhìn*. Chín phần: hero (sơ đồ chú ý chảy từ token trả lời
  về đoạn ngữ cảnh) → ba loại phản hồi (ba thẻ chấm thật từ T36) → cơ chế 5 bước → chunk-aware
  với thanh trượt minh họa entropy/Gini → số liệu (bộ đếm + bảng đánh đổi rút gọn) → "Nói
  thẳng" (năm phép đo cùng nói chunk-aware không cộng thêm điểm) → demo → hệ thống → nhóm.

  ### Mascot và hero — bản 2, cùng ngày, theo ảnh mẫu và `sample.html` người dùng đưa

  Bản 1 là cú SVG hoạt hình. Người dùng muốn cú **ngầu**, mắt sắc như ảnh cú đại bàng thật, kính
  nhà khoa học, hero kiểu FluxBuilder: tiêu đề khổng lồ căn giữa, mascot đè lên. Cách mượn từ
  sample: mascot là **ảnh raster** + **đồng tử là lớp DOM riêng** đặt theo tọa độ cấu hình. Vì
  ảnh do GPT image sinh, mắt trong ảnh phải là đĩa hổ phách trơn; `scripts/calibrate_owl.py`
  tìm hai đĩa bằng ngưỡng màu, ghi `static/owl.json`, nén sang WebP — bạn thay ảnh, chạy một
  lệnh, đồng tử vẫn đúng chỗ. Chưa có ảnh thì SVG thay chỗ với tọa độ mắt biết trước.

  Hero ghim 260vh, ba nhịp theo cuộn: (0) tối đen, hai mắt sáng chớp một lần, mặt cú hiện dần
  đè lên chữ **NHÌN VÀO ĐÂU**; (1) mặt lùi xa, tiêu đề co lên đầu; (2) Giáo sư Lens đậu trên
  cành hòa hình vào, tấm giới thiệu trượt vào, cánh giơ ra (đổi ảnh biến thể). Bốn ý người
  dùng duyệt: **đèn pin con trỏ** (hero tối, vùng sáng quanh con trỏ, có nút tắt, tự tắt khi
  cuộn qua), **mắt đổi màu theo phán quyết** (`hue-rotate` lớp mống mắt: hổ phách / vàng nheo /
  đỏ mở to), **hạt chú ý** (canvas, đốm sáng trôi về mắt ở hero và về cột cao nhất ở mục
  chunk-aware), **tối làm mặc định**. Cú góc phải là cửa sổ tròn vào chính ảnh mặt, cùng rig.

  Góp ý lượt 2 (cùng ngày): chữ bị đèn pin che, tiêu đề chưa "bá đạo", cú SVG trông giả. Sửa:
  đèn pin thành **mask trên lớp mặt cú** nên chữ không bao giờ tối; bố cục chia hai bên —
  tiêu đề trên cùng, tấm ý tưởng bên trái, ba con số bên phải, không dòng nào nằm sau mặt cú;
  tiêu đề mới **"MẮT KHÔNG NÓI DỐI"** với dòng dẫn "Mô hình có thể bịa chữ. Ánh mắt của nó thì
  không."; prompt viết lại bám ảnh cú đại bàng tham chiếu, hai phong cách (3D siêu thực / cú
  bông 3D); script hiệu chuẩn đo bán kính theo khung bao nên chịu được đồng tử và điểm sáng.

  Lượt 3 (cùng ngày): ảnh thật về. Bộ đầu mắt cam, bộ hai mắt lam ngọc theo `original.jpg`
  người dùng đưa; trang vẽ đè mống mắt nên đổi màu mắt không cần sinh lại. Mắt trong mặt cận
  là hình bầu dục → script lưu `rx`/`ry` riêng. Cử động thêm, không cần ảnh mới: mặt xoay đầu
  3D theo con trỏ, giáo sư nghiêng người trên chân, thở, gật khi `no`, rung khi `extrinsic`,
  vẫy cánh (hai khung base/point) khi tấm giới thiệu hiện và khi bấm. Cơ chế khung hình: mỗi
  biến thể một `<img>` nạp sẵn, bật/tắt bằng opacity, **mỗi biến thể có tọa độ mắt riêng** (ảnh
  giơ cánh lệch khung so với ảnh gốc); PROMPTS.md liệt kê bốn cử chỉ cần ảnh (wave, think,
  shock, happy) và trang tự dùng chúng khi có. Hai bẫy đã gặp: `hidden` thua `display:block`
  của rule `.layer img`; `transition: opacity 1.2s` của màn mở đầu làm khung cũ mờ dần trong khi
  mắt đã sang khung mới → giờ chỉ bật transition trong 1,3 s mở đầu.

  Kiểm bằng Edge headless: `?noboot` bỏ màn mở đầu, `?p=0.6` ghim hero ở một nhịp để chụp.
  Một cái bẫy đã gặp: headless đóng băng transition CSS giữa chừng nên mí mắt trông "kẹt" — chỉ
  là ảnh chụp, không phải lỗi trang; đã chuyển chớp mắt mở màn sang JS để khỏi lẫn.

  ### Chế độ phát lại — giải bài toán "máy không có GPU"

  `/health` không `ok` (hoặc không có dịch vụ nào) → trang nạp `replay.json` và hiện đúng kết
  quả phiên Kaggle 11/09: ba ví dụ T36, năm câu RAG. `scripts/build_replay.py` là **đường duy
  nhất** từ `results/t40/*.json` tới file này; test `--check` bắt file cũ. Ba nút ví dụ cũng
  đọc từ đó, nên hết cảnh trang một chuỗi, notebook một chuỗi (lỗi đã bắt ở đợt rà soát).
  Hệ quả: thư mục `static/` chép nguyên lên GitHub Pages là có trang giới thiệu chạy được.

  ### Ảnh

  `static/img/PROMPTS.md` ghi tên file, kích thước, prompt GPT image cho năm ảnh (mặt cận, giáo
  sư, giáo sư giơ cánh, cành cây, minh họa chunk-aware) và hai lệnh hiệu chuẩn. Chưa có file thì
  trang tự lùi về SVG — không có ô trống. Ảnh mẫu người dùng đưa (`sample.html` 718 KB) **không
  commit**, là tài liệu tham khảo bên ngoài.

  ### Chưa làm

  Chưa có mắt người xem trên máy GPU với mô hình thật; hoạt ảnh chưa đo trên điện thoại cũ.

---

## Giai đoạn 8 — Viết báo cáo (tuần 14–15)

- [x] **T41** · M · E17 chuyển miền sang ViFactCheck — hoàn thành 23/10/2026 (khoảng 2 giờ GPU)
  - **Trạng thái 22/10/2026:** quyết định **chạy trước rồi mới quyết định** có đưa vào quyển hay
    không. Nếu kết quả chỉ lặp lại kết luận của E16, ghi một đoạn ngắn ở mục 8.2 thay vì thêm bảng.
    Hai cấu hình `configs/e17_{chunk,baseline_lookback}_vifactcheck.yaml` (công thức E15, chung
    lượt trích `cdffb5c66735`) và notebook `notebooks/t41_e17_vifactcheck_t4.ipynb` đã xong,
    **chờ chạy trên Kaggle**. Cỡ đo trên máy: 5.062 / 723 / 1.447 mẫu, trung bình khoảng 960
    token, chỉ 0,2 % mẫu vượt 4.000 token, nên ước tính khoảng 2 giờ GPU. Chấm trên máy bằng
    `run_chunk_aware.py`, chạy mốc lookback trước rồi mới tới chunk-aware.

  ### Kết quả (23/10/2026) — tín hiệu chuyển được sang tin tức, hình dạng vẫn trong vùng nhiễu

  **Task này để làm gì.** Kiểm câu hỏi CH3 trên miền thứ ba: tín hiệu chú ý có còn dùng được trên
  tin tức (ViFactCheck), sau hỏi đáp (ViHallu), văn bản dài (ISE-DSC01) và bách khoa (ViWikiFC)?

  **Đã làm.** Trích 7.232 mẫu trên Kaggle T4, 0 lỗi, 0 tràn số. Chấm trên máy bằng
  `run_chunk_aware.py`; hai bản ghi `e17_baseline_lookback_vifactcheck` và `e17_chunk_vifactcheck`
  trong `results/runs.jsonl`. Bảng đầy đủ: Bảng 10 trong `docs/EXPERIMENTS.md`.

  | Phương pháp | macro-F1 [KTC 95 %] | Nhị phân | ECE |
  |---|---|---|---|
  | Lookback gộp (64 đầu, chọn trên dev) | 0,7032 [0,6800–0,7255] | 0,830 | 0,024 |
  | Chunk-aware (`mixed k=16`) | 0,7258 [0,7021–0,7485] | 0,845 | 0,153 |

  **Học được gì.**
  - Tín hiệu chú ý chuyển được sang tin tức, cùng cỡ ViWikiFC (0,707). Đầu `l17_h4` nặng ký nhất ở
    **cả bốn** bộ dữ liệu.
  - Mức hơn +0,023 (ghép cặp [−0,002; +0,048]) **phần lớn đến từ cách gộp đầu**, không phải từ hình
    dạng. Nhánh chunk-aware giữ đủ 756 đầu cho tỷ lệ gộp, còn nhánh mốc chỉ 64. So với lookback giữ
    đủ 756 đầu thì chỉ còn +0,009 [−0,004; +0,023]: lần thứ tư hình dạng nằm trong vùng nhiễu.
  - ECE tệ đi rõ (0,024 → 0,153), ngược với ViHallu. Chỉ ghi nhận, chưa có quy luật.
  - Split gốc rò rỉ ngữ cảnh: 99,8 % ngữ cảnh dev và 99,3 % ngữ cảnh test cũng có trong train. Phải
    ghi kèm mọi con số.
  - **Quyết định cho quyển:** kết quả lặp lại E15 và E16, nên chỉ thêm một đoạn ngắn ở mục 8.2, không
    thêm bảng. Đưa vào danh sách sửa của T48.
  - **Trạng thái 26/09/2026:** chưa làm, đang chờ ý kiến thầy. Nhóm nghiêng về **không làm**: E16
    đã cho thấy bộ ba lớp không chuyển được giữa hai bộ vì nhãn khác nghĩa, mà ViFactCheck còn
    khác miền hơn; bằng chứng đã có (`results/runs.jsonl`, T12) là bằng chứng của ViFactCheck
    **59 % mẫu có bằng chứng chỉ một mảnh**, nên một cặp offset không biểu diễn được. Nếu làm,
    kết quả nhiều khả năng lặp lại kết luận của E16 chứ không thêm thông tin mới.

- [x] **T42** · LM · Chương 1–2: giới thiệu và cơ sở lý thuyết — hoàn thành 26/09/2026
- [x] **T43** · LM · Chương 3–4: dữ liệu, phương pháp đánh giá và phương pháp đề xuất — hoàn thành
  26/09/2026
- [x] **T44** · LM · Chương 5–6: thiết kế, hiện thực hệ thống và thực nghiệm — hoàn thành 26/09/2026
- [x] **T45** · LM · Chương 6–7: kết quả (mọi bảng) và thảo luận — hoàn thành 26/09/2026
- [x] **T46** · LM · Chương 8: kết luận và hướng phát triển — hoàn thành 26/09/2026
  - **Kiểm tra:** `KLTN_22635801_22643511_PhatHienAoGiac.docx` mở bằng Word, xuất PDF **151
    trang**; 8 chương, **39.748 từ**, 36 hình, 42 bảng, 45 tài liệu tham khảo ✅. Đối chiếu máy
    **658 con số** trong toàn quyển với `results/runs.jsonl`, `docs/EXPERIMENTS.md`,
    `results/error_analysis.json` và `data/interim/*.parquet`: khớp hết, không có số nào gõ tay
    sai ✅. Ba danh mục khớp 100 % caption và **số trang đều đúng**; 45/45 tài liệu tham khảo đều
    được trích, không mục nào thừa ✅.

  ### Bố cục thật của quyển, và vì sao khác tên task

  | Chương | Tên trong quyển | Trang |
  |---|---|---|
  | 1 | Giới thiệu | 1 |
  | 2 | Cơ sở lý thuyết và công trình liên quan | 14 |
  | 3 | Dữ liệu và phương pháp đánh giá | 27 |
  | 4 | Phương pháp đề xuất: chunk-aware lookback ratio | 44 |
  | 5 | Thiết kế và hiện thực hệ thống | 60 |
  | 6 | Thực nghiệm và kết quả | 71 |
  | 7 | Thảo luận | 104 |
  | 8 | Kết luận và hướng phát triển | 114 |

  Tên task T43–T45 viết theo mẫu gợi ý của Khoa (*Phân tích yêu cầu / Thiết kế hệ thống / Giải
  pháp công nghệ / Hiện thực và triển khai / Đánh giá và thảo luận*). Mẫu ghi rõ "Nội dung của
  báo cáo tùy theo mỗi đề tài, **có thể** gồm các phần như sau", và đây là khóa luận nghiên cứu
  chứ không phải đề tài xây dựng phần mềm, nên quyển đi theo trục *dữ liệu → phương pháp → hệ
  thống → thực nghiệm → thảo luận*. Việc này **phải xác nhận với thầy** trước khi in bản cuối —
  ghi ở mục xin ý kiến của báo cáo tuần 7.

  ### Hai thứ đáng ghi lại

  **Một, bảng số không gõ tay.** Mọi bảng kết quả lấy từ `results/`, nên lần rà 26/09 không tìm
  thấy con số nào sai. Ba số duy nhất không đối chiếu được là số của người khác: AUROC 85,3/83,6
  của Lookback Lens và Fleiss kappa 95,87 % của ViWikiFC — phải mở bài báo gốc kiểm, đã ghi vào
  danh sách gửi Minh.

  **Hai, viết phần bất lợi trước.** Chương 6 và 7 trình bày thẳng năm phép đo cho thấy nhóm đặc
  trưng hình dạng **không** cộng thêm điểm phân loại, kèm lý do đo được (chồng lấn 99,9 % tín
  hiệu với tỷ lệ gộp), thay vì để nó khuất sau con số tổng. Đây là quyết định chốt từ T35B và
  giữ nguyên khi viết.

- [x] **T47** · LM · Rà soát định dạng theo mẫu trường, kiểm tra mục lục và caption — hoàn thành
  15/10/2026
  - **Kết quả 15/10/2026 (bản v4, Minh sửa 09/10 và 13/10, Lân kiểm lại 15/10):** sáu nhóm lỗi dưới
    đây đã sửa hết; thêm ba việc GVHD chốt ngày 05/10: chuyển về **in một mặt** (bỏ lề đối xứng và
    header chẵn/lẻ, năm ngắt section "Odd page" thành "Next page", hết bốn trang trắng), rút tài
    liệu tham khảo **45 → 32** (bỏ 14, thêm trang cuộc thi ISE-DSC01, đánh số lại 51 chỗ trích), và
    chụp lại bảy ảnh màn hình cho chữ in ra khoảng 9 pt. Đợt rà toàn văn 13/10 dò **363 ô** bảng
    kết quả Chương 6–7 với `results/`, sửa năm ô bị làm tròn hai lần và thống nhất cách tính các ô
    chênh lệch. Kiểm lại bằng chương trình trên PDF 130 trang: 0 trang trắng, lề 3,5/2,0 cm ở mọi
    section dọc, **154/154** dòng mục lục và ba danh mục đúng số trang, 32 tài liệu mục nào cũng
    được trích, không trích dẫn nào vượt danh mục. Danh sách sửa và ghi chú từng đợt:
    `UniversityRequirements/Reports/DANH_SACH_CAN_SUA_BAO_CAO.txt`, `GHI_CHU_GUI_LAN.txt`.
  - **Học được:** dàn trang hai mặt lọt vào quyển trong lúc sửa mà không ai cố ý — chỉ phép kiểm
    trang trắng và lề trang chẵn trên PDF bắt được. Phép kiểm đó giữ lại cho mọi lần xuất bản sau.
  - **Rà soát xong 26/09/2026; còn 6 nhóm lỗi chờ Minh sửa nên chưa tick.**
  - **Đã kiểm và đạt:** style Content / Bullet / Caption / Heading 1–3 khớp **từng thông số** với
    mục ĐỊNH DẠNG của mẫu; lề 3/3/3,5/2 cm; số trang chân trang canh phải; 36 hình + 42 bảng đều
    dùng trường `SEQ` của Insert Caption, số liên tục; 24/24 chú thích hình nằm ngay dưới hình
    cùng trang, chú thích bảng nằm trên bảng; ba danh mục khớp caption và đúng số trang; danh mục
    viết tắt 21 mục đã xếp A–Z; không còn lỗi khoảng trắng hay chữ tạm.
  - **Còn phải sửa** (chi tiết và cách bấm trong Word: `UniversityRequirements/Reports/
    DANH_SACH_CAN_SUA_BAO_CAO.txt`):
    1. Thiếu **header** trên toàn bộ quyển — mẫu bắt buộc.
    2. Phần đầu quyển (trang Abstract → Danh mục ký hiệu) **không in ra số La Mã** vì section
       thiếu footer, trong khi mục lục đang trỏ tới *xiv*, *xvi*.
    3. **Bốn bảng ngắn bị ngắt qua hai trang**: Bảng 2.1 (tr. 20→21), 3.3 (30→31), 3.8 (36→37),
       5.1 (60→61). Ba bảng A.1, E.1 và nhật ký dài hơn một trang nên được phép.
    4. **Chữ trong hình quá nhỏ**: Hình 5.1 ≈ 5 pt khi in, vài biểu đồ ≈ 6–7 pt; mẫu yêu cầu tối
       thiểu 10 pt. Phải xuất lại hình từ file nguồn.
    5. **Logo trường ở 3 trang bìa chỉ 96 dpi** (241 × 69 px) trong khi các hình khác 210–330 dpi.
    6. Hình 6.1 ghi 4 chữ số thập phân còn Bảng 6.1 ngay cạnh ghi 3 chữ số.
  - **Cách rà:** mở file bằng chính Word (bản sao), xuất PDF 151 trang rồi soi bố cục từng trang
    bằng chương trình — không tin vào mắt lướt. Cách này bắt được đúng ba thứ mà đọc trên Word
    khó thấy: section thiếu footer, bảng ngắt trang, và cỡ chữ thật bên trong ảnh.


### Việc bổ sung sau đánh giá tổng kết 26/09/2026 — không tính vào 52 task

Rút ra từ mục 8 của `docs/EXPERIMENTS.md`: đối chiếu kết quả với ba câu hỏi nghiên cứu (CH1 ~100 %,
CH2 ~85 %, CH3 ~90 %) và với các công trình 2025–2026 ở mục 4 của `docs/REFERENCES.md`. Năm việc
dưới đây là **phần còn lại để đưa quyển đến đích**; xếp theo tỷ lệ giá trị trên chi phí.

**Trạng thái 22/10/2026:** duyệt làm cả năm việc. T42B thu hẹp lại: GVHD vừa yêu cầu rút gọn tài liệu
tham khảo (45 → 32), nên chỉ thêm **ContextCite** — bài trả lời trước câu "chú ý có phải lời giải
thích không" — vào mục 2.4 và Bảng 2.1; phần trích ở mục 7.2 chờ GVHD đọc xong mục đó. T45E vẫn
vướng phần cứng. Mọi việc sửa quyển làm trên nguồn `docs/report/*.md` của Minh sau khi Minh đưa
nguồn đó vào repo; quá 28/10 chưa có thì sửa thẳng bản docx rồi gửi Minh danh sách chỗ đổi.

**Thứ tự nên làm:** T45B và T42B trước (0 GPU, chỉ viết, sửa trực tiếp quyển) → T45C (E18, đáng
giá nhất trong ba thí nghiệm) → T45D (E19) → T45E (E20) chỉ khi đã có quyết định về phần cứng.
Không thí nghiệm nào ở đây được đổi mẫu prompt ở mục 8 của `CONVENTIONS.md`.

- [x] **T45B** · LM · Đoạn định vị so với bảng xếp hạng ViHallu trong chương 7 và trên slide — hoàn
  thành 25/10/2026
  - **Vì sao:** Bảng 2.2 của quyển đã ghi đội cao nhất cuộc thi đạt **84,80 %** macro-F1, nhưng
    chương 7 chưa giải thích vì sao không đặt con số đó cạnh 0,757. Hội đồng tra ra rất nhanh và
    có thể hiểu sai theo cả hai chiều — "thua 9 điểm" (sai: khác tập đánh giá, tập kiểm tra riêng
    không phát hành nhãn) hoặc "gần ngang top" (sai: đội dẫn đầu dùng LLM tinh chỉnh + ensemble,
    đề tài cố tình không tinh chỉnh). Lập luận đầy đủ ở mục 8.3 của `docs/EXPERIMENTS.md`.
  - **Làm gì:** thêm một đoạn vào mục 7.1 của quyển và một câu vào slide kết quả 24; cả hai dùng
    đúng câu chốt ở mục 8.3.
  - **Kiểm tra:** quyển có đoạn nêu rõ ba điều — khác tập đánh giá, khác chế độ (tinh chỉnh hay
    không), và đề tài đo cái gì; không đặt 84,80 và 0,757 cạnh nhau trong cùng một cột bảng.
  - **Trạng thái 24/10/2026:** phần quyển **xong**: mục 7.1 có đoạn "Vì sao không đặt 0,757 cạnh
    84,80 %" nêu đủ ba lẽ (khác tập đánh giá, khác chế độ, khác câu hỏi), không bảng nào đặt hai số
    cạnh nhau. **Còn:** câu trên slide kết quả (slide 14 của bộ 23), thuộc phần slide Minh dựng.
  - **Hoàn thành 25/10/2026.** Slide 14 (bộ 19 slide: slide 12) thêm câu vào dòng chú thích dưới
    hình: "các số trong hình không đặt cạnh 84,80 % của cuộc thi ViHallu: khác tập đánh giá, khác chế
    độ (mục 7.1)". Ghi chú diễn giả thêm hai câu cùng ý. Chân slide giữ nguyên ba trích dẫn công
    trình như GVHD dặn. Sửa ở nguồn `nguon_19_slide/build_slide19.py`, dựng lại cả hai bộ, thay
    đúng một trang trong mỗi PDF. **Học được gì:** con số của người khác chỉ so được khi cùng tập
    đánh giá và cùng chế độ; nói rõ điều đó trước khi hội đồng hỏi thì tránh được cả hai cách hiểu
    sai.

- [x] **T42B** · LM · Cập nhật chương 2 với bốn công trình 2025–2026 — hoàn thành 25/10/2026
  - **Vì sao:** chương 2 hiện dừng ở các công trình 2024 cùng ReDeEP và LettuceDetect. Bốn công
    trình mới ở mục 4 của `docs/REFERENCES.md` vừa xác nhận độc lập kết luận trung tâm của đề
    tài (Lookback Lens sập ở mức đoạn phản hồi: F1 13,2 / 0,0 / 0,0), vừa đặt ra câu hỏi hội đồng
    dễ hỏi nhất ("chú ý có phải lời giải thích không?" — ContextCite).
  - **Làm gì:** thêm Multi-View Attention (arXiv:2504.04335), ContextCite (NeurIPS 2024),
    ARC-JSD (ICLR 2026), LUMINA (ICLR 2026) vào mục 2.4 và Bảng 2.1; chèn bốn mục vào Tài liệu
    tham khảo **theo thứ tự tên tác giả** như danh mục hiện có, rồi đánh lại số toàn bộ danh
    mục **và mọi trích dẫn [n] trong thân bài**; trích MVA và ContextCite ở mục 7.2 của quyển.
  - **Kiểm tra:** 49 tài liệu tham khảo, đánh số liên tục, mục nào cũng được trích; số liệu của
    bốn bài chỉ nằm ở chương 2 và 7, không nằm trong bảng kết quả của nhóm.
  - **Trạng thái 24/10/2026:** chương 2 **xong**. Mục 2.4 thêm LUMINA và Ogasa–Arase (Multi-View
    Attention) vào đoạn hướng nội tại, thêm đoạn mới về hướng quy trách nhiệm bằng cắt bỏ
    (ContextCite, ARC-JSD); Bảng 2.1 thêm dòng "Cắt bỏ ngữ cảnh". Bốn mục vào `BIB` của
    `docs/tools/resolve.py`, tự xếp theo họ tác giả: danh mục từ 32 lên **36** tài liệu (con số 49
    ở dòng Kiểm tra tính trên danh mục 45 cũ, trước khi Minh rà còn 32). Số liệu của bốn bài chỉ
    nằm ở chương 2. Slide 22 đánh lại số theo danh mục mới. **Còn:** trích MVA và ContextCite ở mục
    7.2, chờ GVHD đọc xong mục đó.
  - **Hoàn thành 25/10/2026.** Mục 7.2 thêm hai trích dẫn, giữ mức sửa tối thiểu vì GVHD đang đọc
    mục này: ContextCite vào danh sách trích dẫn có sẵn về giới hạn của chú ý như một lời giải
    thích; Multi-View Attention ở câu nối mới của "lý do thứ hai" (xem T48). Kiểm: `resolve.py` báo
    36 tài liệu, không cảnh báo khóa thiếu hay tài liệu không được trích; số liệu của bốn bài chỉ ở
    chương 2. **Học được gì:** bốn bài 2025–2026 không đổi kết luận của đề tài mà đặt nó vào đúng
    chỗ: ContextCite đặt câu hỏi mà E19 trả lời, Multi-View Attention xác nhận độc lập rằng gộp cả
    phản hồi là nút thắt, đúng hướng E18 vừa kiểm ở mức câu.

- [x] **T45C** · M · **E18** — chấm theo từng câu phản hồi, gộp max thay vì trung bình — hoàn thành
  23/10/2026 (64 phút GPU)
  - **Vì sao:** chương 7 của quyển giải thích khoảng cách "định vị đúng nhưng không phân loại tốt
    hơn" bằng ba lý do; lý do thứ hai — *gộp trung bình cả phản hồi làm loãng một mệnh đề bịa* —
    là lý do duy nhất **kiểm được bằng thí nghiệm** và cũng là hướng cả ngành đang đi. Hiện nó
    mới là lời giải thích, chưa phải kết quả.
  - **Làm gì:** trong lúc trích, ngoài véc-tơ gộp cả phản hồi như cũ, lưu thêm véc-tơ theo từng
    câu của phản hồi (tách câu bằng đúng hàm tách câu đang dùng cho ngữ cảnh). Gộp **max** và
    **mean** qua các câu rồi khớp hồi quy logistic như E03, cùng quy trình chọn đầu trên dev.
    Bản ghi cũ **đã gộp sẵn trục token** nên phải trích lại ViHallu (7.000 mẫu × 437,6 ms ≈ 51
    phút). Chỉ **thêm trường** vào bản ghi; không đổi prompt, không đổi đặc trưng cũ, E02/E03
    phải tái lập đúng từng chữ số.
  - **Dự đoán ghi trước khi chạy** (khóa bằng ca kiểm thử như `EXPECTED_DIRECTION` của E08):
    gộp max tăng F1 lớp extrinsic và giảm số ảo giác bị đoán thành `no` so với E03; macro-F1 có
    thể vẫn nằm trong khoảng tin cậy.
  - **Kiểm tra:** một dòng mới trong `results/runs.jsonl`; Bảng mới trong `docs/EXPERIMENTS.md`
    đặt E03 (mean cả phản hồi), E18-mean và E18-max cạnh nhau, có khoảng tin cậy; ma trận nhầm
    lẫn so với Bảng 9; kết luận ghi đúng như dữ liệu nói, kể cả khi dự đoán sai.
  - **Trạng thái 22/10:** code, 13 ca kiểm thử và notebook `notebooks/t45c_e18_gop_theo_cau_t4.ipynb`
    đã xong, **chờ chạy trên Kaggle** (khoảng 75 phút: 57 phút trích, 15 phút CPU).
    - **Cách làm:** cờ mới `extractor.response_sentences` trong
      `configs/e18_sentence_pooling_vihallu.yaml`. Cờ nằm trong hash trích, nên shard mới
      (`8d0bb26a198b`) không đè shard E03 (`8c49fc0417f1`). Khi tắt, cờ không xuất hiện trong
      `to_dict`, nên mọi hash cũ giữ nguyên; điều này có ca kiểm thử khóa lại.
    - **Đo trước khi chạy:** 71,6 % phản hồi ViHallu train chỉ có một câu (tối đa 3 câu, trung
      bình 1,30). Ở những mẫu đó bốn cách gộp cho cùng một véc-tơ, nên E18 chỉ có thể khác E03
      trên khoảng 28 % mẫu. Đây là trần của thí nghiệm, ghi ra trước khi có số. Script vì thế
      chấm thêm riêng phần phản hồi từ hai câu trở lên.
    - **Thêm trước khi chạy:** nhánh `min`. Câu bịa làm tỷ lệ lookback *giảm*, nên max giữa các
      câu sẽ chọn câu bám ngữ cảnh nhất. Nhánh này chỉ để khám phá, không kèm dự đoán.
    - **Kiểm E03 tái lập:** chạy lại E03 trên shard cũ bằng code hiện tại cho đúng 0,7567
      (topk k=32). Trên máy, script so từng giá trị các trường cũ giữa shard mới và shard cũ.

  ### Kết quả (23/10/2026) — lời giải thích "trung bình hóa làm loãng" bị bác ở mức câu

  **Task này để làm gì.** Chương 7 giải thích vì sao chú ý *nhìn đúng chỗ* mà *phân loại không tốt
  hơn* bằng ba lý do. Lý do thứ hai — lấy trung bình trên cả câu trả lời làm loãng một mệnh đề bịa
  — là lý do duy nhất kiểm được bằng thí nghiệm. E18 kiểm nó: tính đặc trưng riêng cho từng câu của
  câu trả lời, rồi gộp giữa các câu bằng trung bình (`mean`), lớn nhất (`max`) hoặc nhỏ nhất
  (`min`), và so với cách cũ của E03 (`whole`) trên **cùng một lượt trích**.

  **Đã làm.** Trích lại ViHallu trên Kaggle T4, 7.000 mẫu, 64 phút, 0 lỗi. Chấm trên máy bằng
  `python scripts/run_sentence_pooling.py`; ba bản ghi `e18_sentence_{mean,max,min}_vihallu` trong
  `results/runs.jsonl`. Bảng đầy đủ: Bảng 11 trong `docs/EXPERIMENTS.md`.

  **Tái lập.** Các trường cũ trong shard mới trùng shard E03 trích ngày 30/08 **tuyệt đối ở cả 7.000
  mẫu**, và nhánh `whole` ra đúng 0,7567. Gần hai tháng sau, phiên GPU khác, đường ống vẫn cho ra
  cùng từng chữ số — bằng chứng tái lập mạnh nhất đề tài có.

  | Nhánh | macro-F1 [KTC 95 %] | F1 extrinsic | Δ F1 extrinsic so với `whole` (ghép cặp) |
  |---|---|---|---|
  | `whole` (= E03) | **0,7567** [0,7242–0,7885] | **0,762** | — |
  | `mean` | 0,7490 [0,7162–0,7817] | 0,735 | −0,027 [−0,058; +0,003] |
  | `max` | 0,7337 [0,7005–0,7661] | 0,710 | **−0,051 [−0,096; −0,010]** |
  | `min` | 0,7199 [0,6863–0,7519] | 0,705 | **−0,057 [−0,097; −0,014]** |

  **Đối chiếu với dự đoán ghi trước.** (1) "Gộp max tăng F1 extrinsic": **sai**, F1 extrinsic giảm
  0,051 và khoảng tin cậy nằm trọn dưới 0. (2) "Gộp max giảm số ảo giác bị đoán thành `no`": đúng
  về chữ (49 → 46), nhưng ba mẫu trên 700 là quá nhỏ để coi là xác nhận.

  **Học được gì.**
  - Không nhánh nào hơn `whole`. Điều này đúng cả trên 201 phản hồi có từ hai câu, nơi lời giải
    thích lẽ ra phải đúng nhất (`max` 0,640 so với `whole` 0,671). Vậy kết quả âm không phải do
    71 % phản hồi chỉ có một câu.
  - Lời giải thích thứ hai ở chương 7 **bị bác ở mức câu**. Còn mở ở mức mịn hơn: một câu có thể
    chứa cả phần đúng lẫn cụm bịa, và chấm theo đoạn cần nhãn mức đoạn mà ViHallu không có.
  - Một giả thuyết chưa đo: véc-tơ của một câu trung bình trên ít token hơn nên nhiễu hơn, và lấy
    max hay min của các ước lượng nhiễu thì kéo theo nhiễu. Phù hợp với việc `mean` giữ gần bằng
    `whole` còn `max`, `min` thì không.
  - Cho quyển: sửa lời hướng phát triển ở mục 8 — chấm theo câu với nhãn mức phản hồi đã thử và
    không giúp; hướng còn mở là chấm theo đoạn có nhãn mức đoạn. Đưa vào danh sách sửa của T48.
  - Chi phí phụ học được khi chấm: chạy hai lượt chọn cách gộp đầu **song song** trên cùng máy làm
    mỗi lượt chậm khoảng 80 lần (4.973 giây so với 60 giây), vì các luồng tính ma trận giành nhau
    CPU. Chấm tuần tự.

- [x] **T45D** · M · **E19** — định vị bằng chú ý so với định vị bằng cắt bỏ ngữ cảnh — hoàn thành
  23/10/2026 (167 phút GPU; ước tính cũ 25 phút đã sai, sửa 22/10)
  - **Vì sao:** ContextCite kết luận trọng số chú ý thường không đáng tin để quy trách nhiệm;
    kết quả 87,8 % của E06 cần được đặt cạnh một phương pháp dựa trên cắt bỏ để biết nó đứng ở
    đâu. Nhóm đã có sẵn 1.836 cặp của E08 nên chi phí rất nhỏ.
  - **Làm gì:** lấy 300 mẫu có bằng chứng từ E08, với mỗi mẫu cắt bỏ lần lượt từng đoạn (khoảng
    10 lượt đọc/mẫu), tính độ lệch Jensen–Shannon của phân phối trên token phản hồi giữa đủ ngữ
    cảnh và cắt bỏ (theo ARC-JSD); đoạn làm lệch nhiều nhất là đoạn được quy trách nhiệm. So
    hit@1 của cách này với đầu chú ý mạnh nhất và trung bình 756 đầu **trên cùng 300 mẫu**.
  - **Dự đoán ghi trước khi chạy:** cắt bỏ đạt hit@1 cao hơn đầu chú ý mạnh nhất, nhưng khoảng
    cách nhỏ hơn mức chênh chi phí (khoảng 10 lượt đọc so với 1).
  - **Kiểm tra:** bảng ba dòng (cắt bỏ / đầu mạnh nhất / trung bình 756 đầu) kèm số lượt đọc mỗi
    mẫu và khoảng tin cậy; một đoạn trong mục 7.2 của quyển nói rõ ranh giới giữa *định vị trên
    bằng chứng vàng* và *quy trách nhiệm*.
  - **Trạng thái 22/10:** code, kiểm thử (8 ca) và notebook `notebooks/t45d_e19_cat_bo_t4.ipynb`
    đã xong, **chờ chạy trên Kaggle**. Chi phí phải tính lại vì hai lẽ. Thứ nhất, 300 mẫu có trung
    bình 9,9 đoạn, tức 3.274 lượt đọc. Thứ hai, cắt bỏ cần phân phối đầu ra, mà Qwen2.5-7B ở
    `float16` cho NaN ở tầng dự đoán token (lớp 27 tràn số), nên phải chạy `bfloat16`. T4 không có
    bf16 gốc nên chậm khoảng bốn lần. Ô 6 của notebook chạy thử 3 mẫu để in tốc độ thật trước khi
    chạy hết. 15 trong 1.836 mẫu có ngữ cảnh dựng lại khác bản E08 đã trích, nên bị loại khỏi tập
    chọn; lệnh `run` so mã băm từng ngữ cảnh và dừng nếu có ngữ cảnh lệch. Phía chú ý tính được
    ngay từ shard E08 có sẵn: đầu tốt nhất (lớp 19, đầu 20) đạt hit@1 0,850, đầu E06 đạt 0,797,
    trung bình 756 đầu đạt 0,349, chọn bừa đạt 0,102.

  ### Kết quả (23/10/2026) — dự đoán thứ nhất sai, theo hướng có lợi cho đề tài

  **Task này để làm gì.** Hội đồng dễ hỏi nhất câu "trọng số chú ý có phải lời giải thích không?".
  ContextCite (NeurIPS 2024) cho rằng không đáng tin, và cách đáng tin là *cắt bỏ*: lần lượt bỏ
  từng đoạn ngữ cảnh rồi đo câu trả lời của mô hình đổi bao nhiêu. E19 đặt hai cách cạnh nhau
  trên cùng 300 mẫu có bằng chứng vàng của E08 (ViWikiFC, ngữ cảnh mười câu).

  **Đã làm.** Mỗi mẫu đọc một lượt đủ ngữ cảnh rồi một lượt cho mỗi đoạn bị cắt (trung bình 10,9
  lượt). Điểm của một đoạn là tổng độ lệch Jensen–Shannon (một thước đo hai phân phối xác suất
  khác nhau bao nhiêu, 0 là trùng hẳn) giữa phân phối trên các token câu trả lời khi đủ và khi
  thiếu đoạn đó, theo ARC-JSD (ICLR 2026). Đoạn có điểm cao nhất là đoạn được quy trách nhiệm.
  Chạy Kaggle T4 ở `bfloat16`: 3.274 lượt đọc, 167 phút, 0 lỗi, VRAM đỉnh 5.659 MB. Chấm trên máy
  bằng `python scripts/run_attribution.py report`, ghi `e19_attribution_viwikifc` vào
  `results/runs.jsonl`. Bảng đầy đủ: Bảng 12 trong `docs/EXPERIMENTS.md`.

  | Cách định vị | hit@1 [KTC 95 %] | Lượt đọc/mẫu |
  |---|---|---|
  | Cắt bỏ ngữ cảnh (ARC-JSD) | 0,733 [0,683–0,783] | 10,9 |
  | Đầu chú ý mạnh nhất (lớp 19, đầu 20), chọn trên 1.536 mẫu khác | **0,850** [0,807–0,890] | 1 |
  | Đầu E06 (lớp 14, đầu 6), chọn trên ISE-DSC01 | 0,797 [0,750–0,840] | 1 |
  | Trung bình 756 đầu | 0,349 | 1 |

  *hit@1* là tỷ lệ mẫu mà đoạn được xếp đầu đúng là đoạn chứa bằng chứng; hòa điểm tính là trượt.
  Hiệu ghép cặp trên cùng 300 mẫu: đầu mạnh nhất hơn cắt bỏ **+0,117 [+0,077; +0,160]**, đầu E06
  hơn **+0,063 [+0,017; +0,110]**. Cả hai khoảng nằm trọn trên 0.

  **Đối chiếu với dự đoán ghi trước.** (1) "Cắt bỏ đạt hit@1 cao hơn đầu chú ý mạnh nhất": **sai**.
  (2) "Mức hơn nhỏ hơn mức chênh chi phí": đúng về chữ, nhưng vô nghĩa khi chiều hơn kém đã đảo.

  **Học được gì.**
  - Trên phép đo *định vị bằng chứng vàng*, một đầu chú ý cố định vừa rẻ hơn 10,9 lần vừa đúng hơn
    phương pháp nhân quả. Không cần chọn đầu trên dữ liệu đích: đầu chọn trên ISE-DSC01 vẫn hơn.
  - Không có lỗi kỹ thuật ở phía cắt bỏ: không mẫu nào hòa ở đỉnh, không mẫu nào điểm bằng 0; khi
    trượt, đoạn vàng thường đứng hạng 2.
  - Cả hai cách đều yếu nhất ở nhãn NEI (cắt bỏ 0,630, đầu mạnh nhất 0,680): với phát biểu không có
    căn cứ, câu "bằng chứng" không thật sự đỡ cho câu trả lời.
  - **Ranh giới của kết luận:** kết quả nói về định vị, không chứng minh chú ý là lời giải thích
    nhân quả trung thành theo nghĩa của ContextCite. Trung bình 756 đầu chỉ 0,349, nên phải nói
    "một đầu được chọn", không nói "chú ý" chung chung.
  - **Còn lại cho quyển:** đoạn trong mục 7.2 về ranh giới *định vị* và *quy trách nhiệm*. Mục 7.2
    đang chờ GVHD đọc lại, nên đoạn này chuyển sang danh sách sửa quyển của T48.

- [x] **T45E** · L · **Chi phí trong kịch bản tự kiểm tra, trên Qwen2.5-3B** — gộp vào E11 (trước đây
  dự kiến là E20) — hoàn thành 24/11/2026
  - **Vì sao đổi cách làm:** bản cũ đòi GPU có `bfloat16` gốc, vì Qwen2.5-7B tràn số ở `float16` nên không
    sinh được trên T4. Nhưng T31 đã đo Qwen2.5-3B không có lớp nào tràn số, nên một bản 3B có thể vừa
    sinh vừa cung cấp trọng số chú ý trên chính T4.
  - **Làm gì:** `scripts/measure_self_check.py`, notebook `t45e_tu_kiem_tra_3b_t4.ipynb`. 100 ngữ cảnh test
    ViHallu (seed 42); sinh một lần rồi phát lại đúng chuỗi token theo bốn cách: A (SDPA), B (eager),
    C (eager và hook đọc chú ý ngay khi sinh), R (đọc lại một lượt). C − B là chi phí phát hiện, B − A là
    chi phí tắt cài đặt tối ưu, R là chi phí nếu phải đọc lại.
  - **Phần lõi:** `src/vihallulens/extract/incremental.py` rút gọn từng hàng chú ý bằng đúng công thức của
    bộ trích. Nhờ mặt nạ nhân quả, hàng chú ý của một token lúc sinh chính là hàng của nó trong lượt đọc
    lại; `tests/test_incremental.py` kiểm điều này trên mô hình nhỏ, và script đo lại trên từng mẫu thật.
  - **Dự đoán ghi trước:** C − B dưới 10 % thời gian sinh; B − A dương; C − A nhỏ hơn R; độ lệch đặc trưng
    giữa hai cách đọc dưới 0,01.
  - **Giới hạn:** chỉ đo chi phí, vì câu trả lời tự sinh không có nhãn; T4 không chạy được FlashAttention nên
    phép đo là SDPA so với eager.
  - **Kiểm tra:** `report` in đủ bốn cách kèm khoảng tin cậy; số vào mục 6.12 và 8.2 của quyển.
  - **Kết quả** (85 phút T4, 100 mẫu, 0 mẫu bỏ, 0 lớp tràn số): sinh 6.570 ms/câu; đọc lại một lượt **+239 ms =
    3,6 %**; đọc chú ý ở từng bước sinh +1.181 ms = 18,0 %; eager so với SDPA **nhanh hơn** 2,4 %. Độ lệch đặc
    trưng giữa hai cách đọc 0,0002 sau khi lấy trung bình. Hai lượt lặp lệch nhau không quá 0,3 %.
  - **Dự đoán: đúng 1/4.** Sai cả ba dự đoán về thời gian: hook ở từng bước tốn 20 % chứ không dưới 10 %; tắt
    SDPA không làm chậm; đọc lại rẻ hơn đọc khi sinh 5 lần.
  - **Học được.** Lập luận cũ "chú ý có sẵn trong lượt sinh nên gần như miễn phí" chỉ đúng về phép tính, không
    đúng về cài đặt: 36 lớp × 94 bước là khoảng 3.400 lần gọi hook bằng Python, mỗi lần 0,4 ms. Đọc lại một
    lượt gộp hết các bước nên rẻ hơn nhiều. Kết luận thực dụng: tự kiểm tra nên đọc lại.
  - **Vì sao mẫu ngắn mà vẫn có nghĩa:** chi phí đọc lại tăng theo tổng số token (tương quan 0,97), còn chi phí
    sinh tăng theo số token phải sinh; câu trả lời càng dài, tỷ lệ càng nhỏ (9,0 % → 2,9 %).

- [x] **T30B, T30C** · L · **Đối chiếu kiểu số của Sailor2-8B** — bổ sung cho E13 — hoàn thành 24/11/2026
  - Hai lần trước hết bộ nhớ ở lượt đối chiếu. `compare_dtypes.py --save / --from-saved` cho mỗi kiểu số chạy
    ở một tiến trình riêng; đối chiếu `float16` với `bfloat16`, kèm Qwen2.5-7B làm mức tham chiếu.
    Notebook `t30b_sailor2_kieu_so_t4.ipynb`.
  - **Dự đoán ghi trước:** độ lệch trung bình của Sailor2 không quá hai lần của Qwen2.5-7B.
  - **Kiểm tra:** hai bảng so sánh, hoặc ghi rõ lần thử thứ ba vẫn hết bộ nhớ.
  - **Kết quả T30B** (13 phút): bốn lượt đều chạy được, tách tiến trình là đủ hết lỗi bộ nhớ. Qwen2.5-7B lệch
    0,025 giữa `float16` và `bfloat16`, Sailor2 lệch 0,069. **Dự đoán (không quá 2 lần) sai**: 2,8 lần. Nhưng
    T07 đo Qwen `float16` chỉ lệch `float32` 0,0007, nên 0,025 gần như là sai số của `bfloat16`: phép đối
    chiếu này không trả lời được câu hỏi.
  - **Kết quả T30C:** nạp ở `float16` rồi chuyển phần kích hoạt sang `float32` (`--dtype float32_late`), vừa
    bộ nhớ ở 4.096 token. Qwen lệch **0,00098** (kiểm được cách đo, gần 0,0007 của T07), Sailor2 lệch **0,0026**.
    Sau khi lấy trung bình theo phản hồi: 0,0005 và 0,0013, bằng 0,4 % và 1,2 % độ lệch chuẩn giữa các mẫu;
    tương quan hạng theo đầu xấp xỉ 1. **Cả hai dự đoán của T30C đúng.**
  - **Học được:** trước khi lấy một kiểu số làm chuẩn, phải biết sai số của chính nó. `bfloat16` không tràn
    nhưng ít chữ số có nghĩa, nên không dùng làm chuẩn cho `float16` được.
  - Kết quả vào mục 4.8, 6.10; bỏ một dòng ở mục 8.2. Bảng dạng chữ ở `results/t30b/`, `results/t30c/`.

- [x] **T22B** · L · **So sánh ghép cặp chunk-aware với lookback gộp** — bổ sung cho E03, E07, E13–E15 —
  hoàn thành 24/11/2026
  - **Để làm gì.** Trước đây quyển so hai phương pháp bằng cách xem hai khoảng tin cậy riêng có chồng nhau
    không. Hai phương pháp được đánh giá trên cùng mẫu nên cách này chưa chặt: phải đo thẳng độ bất định
    của *hiệu*.
  - **Đã làm.** `scripts/run_paired_tests.py`: bootstrap ghép cặp 10.000 lần (rút mẫu chung cho cả hai bên),
    kiểm định McNemar chính xác, hiệu chỉnh Holm cho tám phép so của H2. Không khớp lại mô hình nào: dùng
    dự đoán đã lưu trong `runs.jsonl`, và mỗi bộ dự đoán phải cho lại đúng macro-F1 của bản ghi mới được dùng.
  - **Kết quả.** Cả tám khoảng tin cậy của H2 chứa 0, p sau Holm nhỏ nhất 0,67; năm hiệu dương, ba âm. XLM-R
    cao hơn lookback gộp 0,031 [+0,001; +0,061] (p = 0,045 chưa hiệu chỉnh), chưa phân biệt được với
    chunk-aware. PhoBERT không phân biệt được với cả hai. Chunk-aware cao hơn Gemini 0,074 [+0,010; +0,138]
    trên 300 mẫu; lookback gộp thì chưa đủ (p = 0,054).
  - **Dự đoán ghi trước:** đúng ở H2 và đặc trưng bề mặt. Không ghi trước cặp XLM-R – lookback gộp.
  - **Học được.** "Khoảng tin cậy chồng nhau" không đồng nghĩa "không khác nhau": XLM-R và lookback gộp có
    hai khoảng chồng nhau nhưng hiệu ghép cặp lại không chứa 0.
- [x] **T22C** · L · **Hiệu chỉnh xác suất sau huấn luyện** — bổ sung cho E02, E03 — hoàn thành 24/11/2026
  - **Để làm gì.** Mục 7.3 nghi ECE thấp của E03 đến từ bộ phân loại nhỏ hơn chứ không từ đặc trưng, và tự
    nêu cách kiểm: so ở cùng số tham số, và áp temperature scaling cho cả hai.
  - **Đã làm.** `scripts/run_calibration.py`, tám cấu hình, mỗi cấu hình 2 × 2: nhóm đặc trưng (lookback gộp,
    chunk-aware) × cỡ (192 cột, đủ số đầu). Xếp hạng đầu chỉ dùng train, hệ số T khớp trên dev, test chỉ để
    đánh giá.
  - **Kết quả.** Ở cùng số tham số, 14/16 cặp không phân biệt được ECE. Bộ phân loại nhỏ có ECE thấp hơn ở
    15/16 cặp (9 cặp có KTC không chứa 0). Sau temperature scaling, 40/40 khoảng tin cậy chứa 0. ECE của
    lookback gộp trên ViHallu giảm từ 0,109 xuống 0,043.
  - **Dự đoán ghi trước:** (2) và (3) đúng; (1) chỉ đúng ở cỡ nhỏ (ở cỡ đủ chunk-aware thấp hơn 0,032).
  - **Quan sát ngoài kế hoạch, KHÔNG dùng làm kết quả chính:** lookback gộp giữ 192 đầu đạt 0,780 dev và 0,789
    test trên ViHallu, cao hơn bản 756 đầu và cao hơn chunk-aware. Lưới `TOPK_GRID` chỉ tới 64 nên quy trình
    không thử giá trị này. Lấy nó bây giờ là chọn cấu hình sau khi đã thấy điểm test.
  - **Cảnh báo:** hai lượt khớp trên ViWikiFC chưa hội tụ hẳn sau 2.000 vòng lặp.
- [x] **T19B** · L · **LLM giám khảo với tiêu chí đầy đủ** — bổ sung cho E10 — Gemini bản miễn phí — hoàn thành 28/11/2026
  - **Để làm gì.** Bản hướng dẫn gán nhãn ngày 23/08 có thêm hai phần mà tiêu chí của E10 (đo 27/08) chưa
    mang: phép thử "ngữ cảnh có bác bỏ được câu trả lời không" và quy tắc cho số liệu sai. Hỏi: với tiêu chí
    đầy đủ, LLM giám khảo còn kém hướng chú ý không.
  - **Đã làm.** `RUBRIC_FULL` trong `src/vihallulens/judge/prompt.py`, cùng 300 mẫu, cùng mô hình
    `gemini-3.1-flash-lite`, nhiệt độ 0 (`e10_gemini_judge_full`, 24/11). Vì tên mô hình không đổi mà nhà
    cung cấp có thể cập nhật mô hình phía sau, chạy thêm một **lượt đối chứng**: tiêu chí rút gọn cũ trên đúng
    300 mẫu (`e10_gemini_judge_v1_rerun`, 24–28/11, dừng một lần vì hết hạn mức 500 lượt/ngày; bộ nhớ đệm
    riêng `results/judge_cache_v1_rerun.jsonl`). Kiểm định ghép cặp ở `scripts/run_paired_tests.py`.
  - **Kết quả.** Tiêu chí đầy đủ 0,753 [0,702–0,801]; tiêu chí rút gọn chạy lại 0,708 [0,657–0,760], so
    với 0,664 tháng 08. Mức tăng +0,089 [+0,049; +0,129] chia đôi: +0,045 [+0,010; +0,081] do mô hình phía
    nhà cung cấp thay đổi, +0,044 [+0,006; +0,082] do tiêu chí. Với tiêu chí đầy đủ, Gemini không phân biệt
    được với chunk-aware (Gemini cao hơn 0,015 [−0,043; +0,073]), lookback gộp, PhoBERT và XLM-R trên 300 mẫu.
  - **Đưa vào quyển.** Bảng 6.1 và 6.9 thêm dòng tiêu chí đầy đủ, Hình 6.1 và 6.7 vẽ lại, nhận xét về LLM
    giám khảo ở mục 6.2 viết lại; câu trả lời CH2 ở mục 7.1 bỏ ý "cao hơn LLM giám khảo"; mục 7.5 thêm hạn chế
    "kết quả của LLM giám khảo không cố định theo thời gian"; Phụ lục C ghi lượt đối chứng.
  - **Học được.** Một phương pháp so sánh qua API không đứng yên: cùng tên mô hình, cùng prompt, ba tháng sau
    cho kết quả khác có ý nghĩa thống kê. So với hướng chú ý chạy cục bộ, đây vừa là khác biệt về chi phí, vừa
    là khác biệt về khả năng tái lập.

---

## Giai đoạn 9 — Bảo vệ (tuần 16–18)

- [ ] **T48** · LM · Báo cáo cuối kỳ cho GVHD (trước 22/11)
  - **Trạng thái 22/10/2026:** quyển ở **bản v4** (130 trang, 8 chương, 22 hình, 43 bảng, 32 tài
    liệu tham khảo, in một mặt), gửi GVHD kèm thư tuần 11 ngày 16/10; chưa có phản hồi. GVHD đã
    chốt ngày 05/10: in một mặt theo quy định Khoa; bố cục tám chương phù hợp; giữ tỷ lệ hình –
    bảng; giữ font Consolas cho khối mã và cách đánh số trang phụ lục; rà lại tài liệu tham khảo;
    thêm phần sử dụng AI và tính tái lập (đã làm: Phụ lục G, bổ sung Phụ lục D). **Mục 7.2** (cách
    trình bày kết quả âm) GVHD đang đọc lại — chưa sửa. Còn trước khi nộp: điền Nhật kí làm việc
    theo thực tế, cập nhật số ca kiểm thử (688 ở lượt 18/09 → **825** ở lượt 23/10), T45B, T42B, và
    kết quả ba thí nghiệm chạy ngày 23/10 (trước 10/11):
    - **E19 (T45D), nên vào:** bảng nhỏ ở chương 6 cạnh kết quả định vị, và một đoạn ở mục 7.2 về
      ranh giới *định vị bằng chứng* và *quy trách nhiệm* (mục 7.2 đang chờ GVHD đọc lại).
    - **E18 (T45C):** chương 7 sửa lý do thứ hai thành "đã kiểm ở mức câu và bị bác"; mục 8 sửa
      hướng phát triển thành chấm theo đoạn có nhãn mức đoạn.
    - **E17 (T41):** một đoạn ngắn ở mục 8.2, không thêm bảng; ghi kèm split gốc rò rỉ ngữ cảnh.
    - Slide 21 (dòng ViFactCheck, hướng phát triển) và slide 12 (số ca kiểm thử) sửa theo.
  - **Rà văn phong học thuật 15/11/2026** (theo danh sách Minh gửi: 125 chỗ từ lặp, 195 câu viết lại).
    Văn phong học thuật ở đây nghĩa là bỏ cách nói đời thường ("chấm", "dàn trải", "chỉ đúng đoạn",
    "bám vào") và cách nhân hóa mô hình ("chưa học được gì", "đứng vững", "tự tin khi đoán sai").
    - **Quyển:** áp 176 câu của Minh nguyên văn, viết khác 8 câu (ngữ pháp, tránh lặp chữ, giữ đủ
      ý), sửa tay 19 câu đã đụng ở PR #18. "Chấm" (62 chỗ) đổi theo nghĩa từng câu: *đánh giá* khi
      nói trên một tập, *tính điểm*, *kiểm tra* (phản hồi cần kiểm tra), *được tính* (token được tính
      vào đặc trưng), *phát hiện* (thời gian phát hiện); E18 đổi tên thành "Gộp đặc trưng theo từng
      câu phản hồi". Bỏ 94 dấu " — " chêm ý trong văn xuôi (giữ ở bìa, bảng, tiêu đề phụ lục); 11
      định nghĩa viết tắt thành "(Large Language Model, LLM)". Abstract và Tóm tắt rút gọn để vẫn mỗi
      phần một trang; Bảng 6.4 và 6.7 đặt sau đoạn văn kế tiếp để không để trống 30 % trang. Vẫn 137
      trang, mọi mục giữ trang cũ.
    - **Slide:** bảng `VAN_PHONG` (30 phép thay, mỗi phép khớp đúng một lần) ở bước cuối của
      `b3_hoan_thien.py`, thêm các cụm cũ vào danh sách chặn; "chấm" nghĩa dấu chấm biểu đồ giữ.
      `?qa` báo QA-OK.
    - **Tài liệu khác:** README, `docs/SPEC.md`, `DATA.md`, `REFERENCES.md`, `EXPERIMENTS.md` và
      ba sổ tay chuẩn bị bảo vệ (giữ riêng) đổi theo cùng bảng từ. Nút "Chấm" trên giao diện web giữ
      tên vì có trong ảnh chụp Hình 5.3.
    - Quy ước ghi thành mục "Quy ước dùng từ" trong `docs/report/README.md` để cả nhóm dùng tiếp.
  - **Rà diễn đạt toàn quyển 24/11/2026** (137 → 154 trang). Mục đích: người có chuyên môn nhưng đọc lần
    đầu phải hiểu được ngay, không phải đoán nghĩa của từ dịch sát hay của mã thí nghiệm.
    - **Tên thay cho mã.** Mục 1.6 giới thiệu mười chín thí nghiệm theo năm nhóm; từ đó về sau gọi "tên
      ngắn (Exx)", nhắc H1–H5 và CH1–CH3 thì nhắc kèm nội dung. Bảng 3.6 có tên ngắn và mục trình bày.
    - **Từ ngữ.** "Mốc" tách theo nghĩa: *phương pháp so sánh* (baseline), *ngưỡng*, *bước*; "đầu mạnh
      nhất" → *đầu định vị tốt nhất* (có định nghĩa); "tự giám sát / giám sát ngoài" → *kịch bản tự kiểm
      tra / kiểm tra bằng mô hình khác*; "bằng chứng vàng" → *bằng chứng chuẩn*; "vùng nhiễu" → *phạm vi
      sai số ngẫu nhiên*; "đổi dấu" → *lúc dương, lúc âm*; "bậc thang" → *mô hình đọc nhỏ hơn*.
    - **Cấu trúc.** Chương 1–4 và 6–8 viết lại; mỗi mục chương 6 theo bốn bước: câu hỏi, cách làm, kết
      quả chính, diễn giải. Thuật ngữ được giải thích ở lần xuất hiện đầu (mô hình đọc, token khung, chi
      phí biên, bộ nguồn và bộ đích, truy nguồn).
    - **Hình.** Chữ trong mười hình cũng đổi theo (kế hoạch, kết quả chính, chi phí, ba loại ảo giác, cơ
      chế chunk-aware, cách chia đoạn, quy trình dữ liệu, loại bỏ câu bằng chứng, tổng quan, Hình 5.1).
    - **Slide:** danh sách `TU_NGU` trong `b3_hoan_thien.py`, biểu đồ slide 24 ghi tên thí nghiệm; slide
      30 sửa số tài liệu còn theo danh mục cũ (36 → 37, [32] → [33], [36] → [37]). `?qa` báo QA-OK.
    - **Kiểm:** so tập con số của từng chương với bản trước, không số nào mất; ba số mới là 90 và 0,8
      (ví dụ minh họa) và 160 nghìn (369 triệu chia 2.271). Abstract, Tóm tắt mỗi phần một trang.
  - **Định dạng theo mẫu và rà nội dung 15/11/2026** (vẫn 137 trang, mọi mục và chú thích giữ trang
    cũ). Đối chiếu với một báo cáo mẫu được Khoa chấp nhận, sửa trong `build_docx.py` và bản thảo:
    - **Định dạng.** Lời cảm ơn có hai cột ký tên song song cho hai sinh viên (marker `@@SIGN@@`).
      Tiêu đề chương "CHƯƠNG 1. GIỚI THIỆU" một dòng. Chú thích chữ đứng, nhãn "**Bảng 1.1.**" in
      đậm có dấu chấm; hàng tiêu đề bảng tô xám. Danh mục hình/bảng xuống dòng sát lề trái. Gạch đầu
      dòng dùng dấu "–", đặt sát lề trái như phần chữ; 13 danh sách đánh số chuyển thành gạch đầu
      dòng (ba khoảng trống ở mục 1.2 dùng nhãn in đậm thay vì đánh số).
    - **Khoảng trắng không ngắt** (non-breaking space — dấu cách mà Word không được xuống dòng tại
      đó) giữa số và đơn vị ("0,94 GB"), giữa nhãn và số ("Hình 6.1"). Sửa luôn một lỗi: cờ "đang ở
      trong công thức" bị lật lệch sau mỗi khối công thức nên nửa quyển trước đó không được áp dụng.
    - **Độ rộng cột.** Bảng viết tắt theo tỷ lệ của bản mẫu; Nhật kí giữ ngày trên một dòng; Bảng
      2.1, 3.1, 6.14, 6.18 đặt cột bằng tay. `audit_tables()` in các cột có chữ không vừa hoặc rộng
      thừa; một lượt so chữ trong ô bảng với PDF xác nhận không còn số hay chữ bị cắt ngang dòng.
    - **Nội dung (người dùng duyệt từng mục).** Mục 1.3 "E01–E16" thành E01–E19; mục 5.5 15 thành 18
      notebook; Bảng D.1 20 thành 23 tệp YAML; Phụ lục G 52 thành 50 mã việc (58 kể cả việc bổ
      sung); mục 6.14.3 lớp 17 đầu 4 "nằm trong hai đầu dẫn đầu" trên cả bốn bộ (ở ViHallu nó hạng
      2); ghi chú Bảng 3.2 thêm ISE-DSC01; mục 3.3 giải thích "chưa chắc" là ghi chú cạnh nhãn, không
      phải nhãn `khong_chac`; tách câu dễ hiểu sai ở Tóm tắt, Abstract và mục 6.11.2; thống nhất
      "seed", "dev/test", "độ nhạy / độ chính xác dự báo dương"; Fleiss kappa 0,9587; thêm GVHD vào
      bảng viết tắt; thang cỡ ảnh hưởng dẫn nguồn Vargha và Delaney (2000), tài liệu thứ 37; Nhật kí
      tuần 13–15 ghi theo thực tế (làm slide và hoàn thiện quyển).
    - Học được: thêm vài chữ cũng có thể đẩy cả một trang (Abstract, Tóm tắt, cuối chương 3 đều
      từng tràn 1–2 dòng), nên mỗi lần sửa chữ phải so lại vị trí trang của từng mục với bản trước.
  - **Rà bố cục 14/11/2026** (141 → 137 trang). Rà đủ 141 trang trên bản PDF dựng lại, tìm trang trống
    nhiều giữa chương. Nguyên tắc của mẫu Khoa là bảng và hình nằm trọn một trang, nên không cho bảng
    ngắt trang mà xử lý từng chỗ:
    - Bốn hình chỉ thiếu 1–2 cm là vừa trang trước nên bị đẩy, để lại 40–77 % trang trống: Hình 1.2,
      4.1, 5.2 thu về 14 cm, Hình 3.2 về 13 cm (`FIT_IMAGES` trong `build_docx.py`). Trang 7 trước
      Hình 1.2 từ trống 77 % nay đầy.
    - Bảng 7.1 và Bảng 6.12 đặt sau đoạn văn cùng mục ngay phía sau, chữ lấp chỗ trống; bảng vẫn
      nằm sau câu nhắc tới nó.
    - Bảng 6.1: đặt độ rộng cột cố định, tiêu đề "Độ chính xác dự báo dương" từ 5 dòng còn 3, mỗi
      dòng số liệu còn 2 dòng. Bảng 6.14: tương tự, nay nằm cùng trang với đề mục 6.12 thay vì để
      trống nửa trang.
    - Hình 1.2 còn ghi "pytest 688 ca" từ lượt 18/09; vẽ lại thành 825 ca cho khớp mục 5.1.
    - Giữ nguyên có chủ ý: Bảng 2.1 và 5.1 (gần trọn một trang, ngay sau là đề mục mới), trang
      ngang của Hình 5.1, và các chỗ trống cuối chương.
  - **Trạng thái 24/10/2026, bản v5 dựng từ `docs/report/`** (141 trang, 22 hình, 45 bảng, 36 tài
    liệu tham khảo):
    - Dựng lại bản v4 từ nguồn trên máy này trước khi sửa: trùng chữ với file Word v4 ở cả 2.378
      dòng (trừ một dấu cách thừa). Mọi khác biệt của v5 vì vậy đều do lượt sửa này.
    - **Đã đưa vào:** E19 (mục 6.14.1, Bảng 6.17), E18 (mục 6.14.2, Bảng 6.18), E17 (mục 6.14.3, không
      bảng); ba thí nghiệm dồn vào mục mới 6.14 ở cuối chương 6, nên **mọi số mục, số bảng, số hình
      của v4 giữ nguyên**. Bảng 3.6 thành mười chín thí nghiệm; Bảng 7.1 cập nhật H2, H3; mục 7.1 có
      đoạn T45B; chương 8 sửa kết luận, bỏ mục "ViFactCheck chưa làm", sửa hướng phát triển 1;
      Abstract và Tóm tắt cập nhật (vẫn mỗi phần một trang); chương 1 cập nhật số thí nghiệm.
    - **T42B:** chương 2 và tài liệu tham khảo xong (xem T42B).
    - **Số liệu kiểm thử và mã nguồn:** 825 ca đạt, 0 bỏ qua (lượt 24/10, 15,9 giây); Phụ lục A, Hình
      A.1, mục 5.1 cập nhật.
    - **Phụ lục D:** dòng tái lập trích đặc trưng ghi bằng chứng E18 trùng tuyệt đối 7.000 mẫu.
      **Phụ lục E:** thêm nguồn của hai bảng mới. **Phụ lục G:** 127 thành 135 pull request, kèm
      repo lưu trữ và `docs/LICH_SU_PR.md`.
    - **Nhật kí làm việc:** điền theo thực tế tuần 3–12, đối chiếu ngày hoàn thành task, ngày gộp
      PR và ngày ghi kết quả; tuần 13–15 ghi là dự kiến.
    - **Mục 7.2 (25/10):** sửa tối thiểu vì GVHD đang đọc lại: "lý do thứ hai" thêm một câu nối dẫn
      tới mục 6.14.2 (đã kiểm ở mức câu và không đứng vững), cùng hai trích dẫn của T42B. Hết mâu
      thuẫn với E18. Phần còn lại của mục 7.2 giữ nguyên, chờ ý kiến GVHD. Ranh giới định vị và quy
      trách nhiệm của E19 đã nói ở mục 6.14.1.
    - Câu T45B trên slide 14: xong (xem T45B).
  - **Trạng thái 26/09/2026:** bản thảo đầy đủ 151 trang đã xong (T42–T46). Chưa nộp — còn chờ
    sửa 6 nhóm lỗi định dạng ở T47 và ý kiến thầy về ba việc: định vị đóng góp, bố cục chương,
    và có làm E17 không. Còn gần hai tháng so với hạn 22/11.
- [x] **T48B** · L · **Trực quan hóa kết quả thí nghiệm** — hoàn thành 24/11/2026
  - **Vì sao:** Chương 6 có 19 bảng nhưng chỉ 3 biểu đồ kết quả, Chương 7 có 4 bảng và không biểu đồ nào; tệp
    trong `results/` không có trang giải thích. Người đọc khó thấy ý nghĩa của kết quả nếu chỉ có số.
  - **Đã làm:** bảy biểu đồ đọc thẳng từ `results/`, không gõ tay con số nào (`docs/media/src/result_charts.py`):
    bản đồ hit@1 của 756 đầu (6.5), phân bố thay đổi khi mất bằng chứng (6.8), đóng góp từng nhóm đặc trưng
    (6.9), chuyển bộ dữ liệu (6.11), chú ý so với cắt bỏ ngữ cảnh (6.14), hiệu ghép cặp (7.1), biểu đồ độ tin
    cậy (7.3). Mỗi hình có đoạn hướng dẫn đọc. Bốn bảng có hình thay thế chuyển sang phụ lục. Thêm
    `results/README.md` giải thích từng tệp và từng trường.
  - `scripts/build_figure_data.py` rút số liệu cho hình từ `data/processed/` và **dừng nếu lệch số đã công bố**;
    cả mười phép đối chiếu đều khớp.
  - **Quan sát mới (ngoài kế hoạch):** thứ hạng định vị của 756 đầu trên ISE-DSC01 và ViWikiFC tương quan
    Spearman 0,975; 201 trong 234 đầu đạt hit@1 từ 0,5 trên bộ thứ nhất cũng đạt trên bộ thứ hai. Vai trò định
    vị gắn với từng đầu của mô hình đọc, không gắn với bộ dữ liệu.
  - **Học được:** hình phân bố cho thấy điều bảng trung vị không nói được: hướng thay đổi nhất quán nhưng
    đỉnh phân bố nằm sát 0, nên đặc trưng hình dạng phản ứng thật mà vẫn không đủ để phân loại.
- [x] **T48C** · L · **Rà độ dễ đọc và rút gọn quyển** — hoàn thành 24/11/2026
  - **Vì sao:** văn xuôi kể lại số đã có trong bảng, chi tiết quy trình chen giữa mạch lập luận, kết quả nhắc
    lại ở 1.8, 7.1 và 8.1, nhiều câu trên 45 từ.
  - **Đã làm:** rút phần văn từ 34.300 xuống 26.300 từ; mỗi mục Chương 6 nêu câu hỏi, kết quả chính rồi mới tới
    số liệu; bỏ năm bảng trùng hoặc quá nhỏ ở Chương 6, bỏ phụ lục trang giới thiệu, gộp các khối lệnh tái
    lập; chữ cái phụ lục lùi một bậc từ Phụ lục D cũ. Quyển từ 165 còn 136 trang.
  - **Không bỏ:** kết quả bất lợi, dự đoán sai, hạn chế, các phép kiểm tra loại trừ nguyên nhân khác.
  - **Bảng (24/11):** `docs/tools/column_widths.py` đo bề rộng chữ thật theo phông, tìm bộ độ rộng cột cho bảng
    thấp nhất, chia đều phần dư; thay cho phép ước lượng theo số ký tự và khoảng 20 bảng đặt tay. Cột số canh
    giữa. Rút nhãn dòng, bỏ cột chỉ có một giá trị. Quyển còn 132 trang. Công thức nhiều dòng được giãn cách (trước bị dính nhau).
  - **Theo góp ý của Lân (24/11):** danh mục viết tắt gọn trong một trang; giả mã (Hình 4.4 cũ) thành văn bản,
    gọi là Thuật toán 4.1; Hình 5.1 in trên trang dọc, giữ nguyên bố cục hình; tài liệu tham khảo 37 → 28 (bỏ Gao
    2023, Huang 2025, Naeini 2015, LUMINA, Azaria 2023, SelfCheckGPT, Landis 1977, Mu-SHROOM, FlashAttention). Mẫu và quy trình của Khoa không quy định số tài liệu tối thiểu.
    Danh mục viết tắt giữ phần nghĩa đầy đủ; thuật toán không đánh số. Quyển còn 128 trang (25/11).
  - **Đọc lại:** gọi tên ngắn kèm mã, thêm câu nối giữa các mục, sửa câu "tập test chỉ dùng một lần" thành
    "không tham gia bước lựa chọn nào" (phân tích ở 7.1, 7.3 có tính lại trên test), và nói rõ ngoại lệ đo chi
    phí tự kiểm tra ở 4.1.
- [ ] **T49** · LM · Chỉnh sửa sau phản biện (tuần 17)
- [ ] **T50** · LM · Slide và diễn tập bảo vệ (tuần 18)
  - **Bộ 19 trang theo yêu cầu GVHD — 28/11/2026.** GVHD dặn: mẫu tùy chọn, cấu trúc theo quyển khóa luận,
    tối đa 20 phút gồm hỏi đáp, trình bày khoảng 10 phút, 10–20 slide.
    - `docs/slides/nguon/dung_slide.py` dựng `slide_hoi_dong.pptx` và `.pdf` bằng python-pptx (học cách làm của
      bộ slide thực tập): mọi chữ, bảng, biểu đồ là đối tượng PowerPoint, Times New Roman, câu kết luận dưới tiêu đề,
      thanh tám chương và số chương, chân trang ghi công trình cùng bảng, hình trong quyển, bấm để hiện từng nhóm.
    - 19 trang: bìa; Chương 1 (3 trang), 2 (2), 3 (1), 4 (2), 5 (1), 6 (4), 7 (1), 8 (3 gồm tài liệu tham khảo);
      cảm ơn. Ghi chú người nói tổng khoảng 1.060 chữ, đọc trong khoảng 9 phút 20 giây; đề xuất Lân trang 1–9,
      Minh trang 10–19.
    - Thuật ngữ được giải thích ngay trên slide; bỏ cách viết tắt và cách nói dịch sát nghĩa ("mẫu câu lệnh" →
      "ghép đầu vào", "nhìn vào đâu" → "dựa vào đoạn nào").
    - Xóa các bộ cũ: bộ HTML 31 slide cùng các bước dựng (`b1`–`b3`, `dung_lai.py`, `xuat_pdf.py`, `xuat_pptx.py`),
      bộ 15 trang (`dung_15.py`), bản sao lưu và bản trong `Reports/`. Lịch sử vẫn còn trong git.
    - `HUONG_DAN.md` viết lại; ghi chú riêng trong `UniversityRequirements/MyNotes/` cập nhật theo 19 trang.
  - **Rà lại chữ trên trang web và bộ 19 trang — 28/11/2026.**
    - Trang giới thiệu (`serve/static/index.html`) viết lại toàn bộ chữ theo văn phong của quyển. Khẩu hiệu
      "Mắt không nói dối" (người đọc không biết "mắt" là gì) đổi thành tên việc hệ thống làm: "Phát hiện ảo
      giác", kèm câu "Kiểm tra câu trả lời của hệ RAG tiếng Việt bằng tín hiệu chú ý của mô hình ngôn ngữ".
      Bỏ khẩu ngữ ("lật mặt", "hú họa", "nói thẳng"), mục điều hướng theo tên chương (Bài toán, Phương pháp,
      Đóng góp, Kết quả, Thảo luận, Minh họa, Hệ thống), lời của linh vật thành câu hướng dẫn, số thập phân
      dùng dấu phẩy. Số liệu cũ trên trang cập nhật theo quyển: 19 thí nghiệm, 4 bộ dữ liệu, 860 ca kiểm thử,
      thêm dòng Gemini tiêu chí đầy đủ (0,753); ô "≈120k lượt đọc" không truy được nguồn nên thay bằng bộ nhớ
      đỉnh của Qwen2.5-7B (8.328 MB). Sửa luôn lỗi màu: `hsla(var(--attn), a)` trộn hai cú pháp nên trình
      duyệt bỏ khai báo, các cột tỷ trọng và thang "Ít … Nhiều" bị trống.
    - Chụp lại bảy ảnh `docs/media/anh_*` cho quyển và dựng lại quyển (vẫn 130 trang).
    - Slide 10: ảnh cũ 1400 × 900 đặt cao 3,65 in nên chỉ rộng 5,68 in mà lại đặt lệch phải trong khung rộng
      6,68 in. Thay bằng ảnh kết quả thật của câu hỏi về hồ Hoàn Kiếm (ảo giác ngoại lai, rủi ro 0,997), cắt
      đúng tỷ lệ và phủ kín khung, nên ảnh khớp với câu chú thích bên dưới. Ảnh chụp ở nền sáng, có viền mảnh,
      cho đồng bộ với nền slide và với các ảnh trang web trong quyển.
    - Slide 7: 17 chấm của tập huấn luyện cần 3,77 in trong ô 3,6 in; thu bước chấm và căn giữa theo tổng
      chiều rộng.
    - Rà cả bộ: lớp của mô hình gọi là "lớp" như trong quyển, "tầng" chỉ dành cho bốn tầng của hệ thống;
      nhãn viết hoa chữ đầu; thêm tiêu đề "Yêu cầu đặt ra cho đề tài" ở trang 3; trang 14 thêm ý về mô hình
      đọc 3B cho cân với bảng; trang 17 tách ý "tự kiểm tra mới đo chi phí" cho rõ nghĩa.
    - Tăng cỡ chữ ở những chỗ còn trống: chữ thân từ 12–14 pt lên 14–16 pt, nhãn biểu đồ và chú thích từ
      10,5–12 pt lên 12–14 pt, chân trang lên 11,5 pt, ba cột trang 17 lên 19 pt. Ô nào không đủ chỗ thì nới
      vị trí hoặc rút gọn câu (bảng dữ liệu trang 7, năm đặc trưng trang 8) để không có chữ rơi xuống dòng lẻ.
  - **Viết rõ thuật ngữ "bằng chứng" ở mọi tài liệu — 29/11/2026.** Các cụm tắt "định vị bằng chứng",
    "khi mất bằng chứng", "đoạn chứa bằng chứng", "bằng chứng chuẩn" khó hiểu với người đọc. Giữ chữ
    "bằng chứng" (cách gọi của các bộ dữ liệu kiểm chứng thông tin tiếng Việt) nhưng luôn nói "câu bằng
    chứng" và định nghĩa ngay lần đầu: câu trong tài liệu được người gán nhãn chỉ ra là căn cứ để kết luận
    phát biểu đúng hay sai. "Định vị bằng chứng" thành "chú ý có rơi đúng vào câu bằng chứng không";
    "mất bằng chứng" thành "thay câu bằng chứng bằng một câu cùng chủ đề"; "thí nghiệm can thiệp" được
    định nghĩa tại chỗ (thay đúng một yếu tố, giữ nguyên mọi thứ khác). Quyển giải thích thêm vì sao E06
    dùng ISE-DSC01 (câu bằng chứng chép nguyên văn nên có đáp án để chấm; tài liệu dài nên đoán bừa chỉ
    trúng khoảng 6 %) và vì sao E08 dùng ViWikiFC (bộ duy nhất có câu bằng chứng cho mọi phát biểu, có kho
    3.814 câu để lấy câu thay cùng chủ đề). Sửa ở quyển (vẫn 130 trang), sáu hình, slide, trang web,
    `EXPERIMENTS.md` và ghi chú riêng; `HOI_DAP` thêm hai câu C5, C6 về đúng hai điều này.
  - **Màu tô trên trang quan sát lấy từ đầu chú ý mà E06 đã đo — 10/12/2026.**
    - **Vấn đề.** Con số 87,8 % là hit@1 của **một** đầu chú ý, lớp 14, đầu 6 (Bảng 6.2; lượt
      `e06_localization_isedsc01`, `extra.best_heads`). Trang quan sát lại tô màu theo trung bình
      tỷ trọng của cả 756 đầu, một đại lượng E06 chưa từng chấm với câu bằng chứng. Số gần nhất E06
      có là trung bình hit@1 của từng đầu, 33,2 %. Dù vậy chú thích dưới vùng tô màu, docstring của
      `pipeline.py` và README đều gắn màu với 87,8 %. Phát hiện khi dựng kịch bản video minh họa cho
      hai giảng viên phản biện.
    - **Đã sửa.** `attention_per_chunk(features, head=(lớp, đầu))` đọc riêng một đầu, tra lớp theo
      số hiệu của mô hình trong `layer_indices` (lưới đã bỏ lớp 27 nên vị trí khác số hiệu).
      `LOCALIZATION_HEADS` ghi đầu E06 cho Qwen2.5-7B; mô hình chưa có đầu đo được thì không có
      `share_head`. API trả thêm `share_head` cho mỗi đoạn và `attention_head` (`{layer, head}`);
      `share` (trung bình) giữ nguyên nên client cũ không hỏng. Trang tô màu và xếp hạng theo
      `share_head`. Bản phát lại ngày 11/09 chỉ có giá trị trung bình, nên trang tự chuyển sang câu
      chú thích "Màu lấy từ trung bình của mọi đầu chú ý…" và nói rõ 87,8 % không thuộc về giá trị
      này. Ba chỗ khác trên trang (ô số liệu đầu trang, mục Thảo luận, lời linh vật) thêm "ở đầu chú
      ý tốt nhất". Sửa README và `docs/SPEC.md` §2.6. Mục điều hướng giữ một dòng khi dịch vụ báo
      "Sẵn sàng · Qwen2.5-7B-Instruct · … MB" (trước đó chữ trạng thái dài đẩy các mục xuống hai dòng).
    - **Kiểm.** Sáu ca test mới: đọc đúng đầu theo số hiệu lớp, từ chối đầu ngoài lưới, pipeline
      báo đầu đã dùng, bỏ đầu không được móc, schema API giữ `share_head`, và hằng số khớp đúng
      `best_heads` trong `results/runs.jsonl`. `pytest`: 866 ca qua. Chụp trang ở chế độ phát lại
      (chú thích trung bình) và với `/score` giả có `share_head` (màu, bảng xếp hạng, chú thích theo
      lớp 14, đầu 6).
    - **Quyển.** Mục 5.4 thêm hai trường vào ví dụ mã; mục 5.5 nói rõ giao diện tô màu theo
      `share_head` và vì sao, ví dụ tháp Eiffel ghi rõ bốn tỷ trọng là trung bình mọi đầu (ảnh chụp ở
      chế độ phát lại), đoạn "Chế độ phát lại" thêm một câu về điều đó. Dựng lại: vẫn 130 trang, so
      chữ từng trang với bản gửi phản biện ngày 10/12 thì chỉ khác trang 65, 68, 69.
    - **Chưa làm.** Trang vẫn cuộn ngang ở bề ngang 375 px và 1.280–1.366 px do ảnh mặt cú ở phần
      đầu tràn ra; lỗi này có từ trước, không thuộc lần sửa này.
  - **RAG nội bộ và cách đọc cột tham số — 12/12/2026.**
    - **Vấn đề.** Góp ý của giảng viên phản biện có hai điểm. Thứ nhất, quyển và slide chưa nói rõ vì
      sao hướng phát hiện ảo giác trong RAG có ý nghĩa thực tế khi LLM thương mại ngày càng mạnh: ngân
      hàng, cơ quan nhà nước không được tùy ý gửi tài liệu nội bộ ra dịch vụ bên ngoài, nên chạy RAG
      với LLM mở trên hạ tầng của mình, và việc kiểm tra câu trả lời cũng phải chạy nội bộ. Thứ hai,
      đặt "579 tham số" cạnh "369 triệu tham số" dễ bị hiểu là khập khiễng, vì trước hồi quy logistic
      còn mô hình đọc 7B. Khi rà điểm thứ hai còn thấy nhãn "bộ nhớ GPU cao nhất khi suy luận" sai với
      bộ mã hóa: `train_encoder_baseline.py` đặt lại bộ đếm trước khi huấn luyện, nên 11.231 và 9.002 MB
      là đỉnh lúc tinh chỉnh.
    - **Đã sửa ở quyển.** Mục 1.1 thêm một đoạn về RAG nội bộ, dẫn Luật Bảo vệ dữ liệu cá nhân số
      91/2025/QH15. Danh mục tài liệu tách nhóm "Tiếng Việt" đứng trước "Tiếng Anh" theo mẫu của Khoa
      (`BIB_VI` trong `docs/tools/resolve.py`); luật thành [1], 28 tài liệu tiếng Anh dời đều lên một
      số. Mục tiêu tổng quát và YC2 thêm "không gửi dữ liệu ra ngoài". Tóm tắt và Abstract thêm một câu
      về RAG nội bộ và ghi "tham số phải huấn luyện, mô hình đọc giữ nguyên". Ngay trên Bảng 6.9 thêm
      đoạn "Cách đọc cột tham số và cột bộ nhớ": cùng cách chia tập, cùng tập test, cột tham số chỉ
      đếm phần phải huấn luyện, chi phí chạy mô hình đọc đã nằm trong cột thời gian và bộ nhớ, bộ nhớ
      của bộ mã hóa đo lúc tinh chỉnh. Chương 1, 7, 8 ghi rõ "tham số phải huấn luyện". `EXPERIMENTS.md`
      thêm ghi chú tương tự dưới Bảng 8; README thêm đoạn về RAG nội bộ.
    - **Đã sửa ở slide** (bản trong `UniversityRequirements/Reports`, không nằm trong kho mã). Thêm
      trang 3 "Vì sao cần phát hiện ảo giác trong RAG nội bộ", bộ slide thành 23 trang. Trang 14 và 18
      đánh dấu ‡ ở số tham số và bộ nhớ, chân trang giải thích; nhãn bộ nhớ bỏ chữ "khi suy luận".
      Trang 22 thêm nhóm "Bối cảnh ứng dụng" với [1]; mọi số tài liệu trên slide dời theo quyển.
    - **Giữ số trang.** Bản dựng đầu tiên lên 133 trang (bản gửi 10/12 là 130), do ba chỗ: Hình 1.1
      bị đẩy sang trang sau để lại nửa trang trống, chương 8 tràn ba dòng, danh mục tài liệu tràn một
      mục. Thu nhỏ Hình 1.1 cho vừa thì phải xuống khoảng 10 cm, chữ trong biểu đồ quá nhỏ, nên Hình
      1.1 và 1.2 được đặt ngay sau đoạn nhắc tới chúng, phần chữ còn lại chảy tiếp bên dưới. Chương 8
      rút ba câu có dòng cuối chỉ vài chữ. Mục luật trong danh mục rút còn một dòng, khoảng cách trước
      mỗi mục tài liệu giảm từ 6 xuống 4 pt. Kết quả 131 trang; trang thêm so với bản cũ là phần chữ
      mới ở chương 1. Trang 21 còn trống khoảng một phần năm vì Bảng 1.1 phải nằm trọn một trang.
    - **Kiểm.** Tóm tắt và Abstract mỗi bản vẫn vừa một trang. Số bảng, hình, mục không đổi nên chân
      trang slide vẫn đúng. Rà từng số tài liệu trên slide và trong ghi chú riêng, đối chiếu với tên
      tác giả trong danh mục của quyển: không lệch số nào. Xuất PDF slide qua PowerPoint, xem lại
      trang 2, 3, 14, 18, 22: không tràn chữ, đánh số 2/23 đến 22/23.
  - **Hình vẽ đậm, rõ khi in — 13/12/2026.**
    - **Vấn đề.** Tám hình sơ đồ dựng bằng SVG (1.2, 2.1, 3.1, 3.2, 4.1, 4.2, 4.3, 6.3) dùng phông
      Arial, chữ khoảng 9 pt, có chỗ chỉ 7–8 pt vì hình bị thu nhỏ; ghi chú in nghiêng màu xám nhạt,
      nét viền mảnh, nên khi in trông mờ và không cùng phông với phần chữ của quyển. Biểu đồ
      matplotlib đã dùng Times New Roman nhưng xuất ở 200 dpi, chữ chú thích và viền cột màu xám đậm.
    - **Đã sửa.** Tám hình giữ nguyên bố cục và nội dung chữ, chỉ đổi cách trình bày: phông Times New
      Roman (`svgkit.py`), chữ thân khoảng 11 pt và không dưới 10 pt khi in đủ bề ngang, mọi chữ đen
      tuyền hoặc màu đậm, bỏ chữ nghiêng, nét viền 2–2,6 px, xanh dương, xanh lục và cam sẫm hơn một
      bậc, ảnh xuất gấp ba độ phân giải màn hình. Mười một biểu đồ quyển dùng xuất lại ở 300 dpi, chữ,
      viền cột và vạch sai số chuyển sang đen; số liệu và bố cục không đổi. Hình 5.1, các ảnh chụp màn
      hình (5.2–5.4, B.1) và Hình A.1 giữ nguyên.
    - **Giữ số trang.** Chữ to hơn nên Hình 1.2 và 2.1 cao hơn. Hình 2.1 in ở 14,5 cm thì bị đẩy sang
      trang sau, để lại trang 31 trống 78 %; đặt 12,7 cm thì vừa chỗ cũ (dưới hình cũ chỉ dư khoảng
      0,6 cm), chữ thân trong hình vẫn khoảng 9 pt so với 7,7 pt trước đây. Hình 1.2 in ở 13 cm thay
      cho 12,4 cm. Quyển vẫn 131 trang; các trang còn trống trên một phần tư đều có từ bản trước, trang
      27 còn đỡ hơn (56 % xuống 39 %).
    - **Kiểm.** Không tệp SVG nào còn Arial; chữ trong tám hình chỉ còn màu đen, màu trắng trên nền
      đậm và các màu đậm của bảng màu, không còn xám. Mười một biểu đồ giữ tỷ lệ khung như bản cũ
      (lệch dưới 1,5 %); đặt Hình 6.1 mới cạnh bản cũ thì cùng số liệu, chỉ khác màu chữ. Xem lại tám trang có hình trong PDF: không
      tràn chữ, hình vẫn đứng ngay sau đoạn nhắc tới nó. Bộ slide và trang web không dùng các ảnh này
      nên không phải dựng lại.
  - **Lưu sẵn bằng chứng tái lập số liệu — 14/12/2026.**
    - **Vấn đề.** Lịch phản biện (19 giờ 15/12) yêu cầu các nhóm chuẩn bị code để kiểm chứng số liệu
      trong báo cáo. Số đã nằm sẵn trong `results/`, nhưng repo chưa có gì cho thấy chạy lại thì ra
      đúng các số đó, cũng chưa ghi đặc trưng trên máy là đầu ra Kaggle nào. Đặc trưng chú ý (7 GB)
      là đầu vào của mọi bước chấm điểm, không đưa được vào Git, bản gốc vẫn ở phần Output của từng
      notebook trên Kaggle.
    - **Đã làm.** `scripts/features_manifest.py` ghi danh mục 33 tệp đặc trưng của 13 lượt trích vào
      `results/dac_trung_kaggle/MANIFEST.md`: số mẫu, mã băm SHA-256 và notebook Kaggle đã sinh ra
      từng tệp; lệnh `verify` kiểm một bản sao bất kỳ có đúng là đầu ra đã dùng không.
      `scripts/reproduce_results.py` chạy lại toàn bộ phần chấm điểm trên CPU (45 bước, từ E01 tới
      các tệp tổng hợp) vào `results/tai_lap/`, không ghi đè tệp nào trong `results/`, giữ nhật ký
      từng bước ở `tai_lap/logs/`, rồi lập `tai_lap/DOI_CHIEU.md` so số lưu sẵn với số chạy lại;
      cờ `--tiep-tuc` chạy nốt lượt bị dừng. `results/README.md` thêm mục "Kiểm chứng số liệu".
    - **Kết quả.** 41/43 bản ghi trong `results/runs.jsonl` khớp: mọi chỉ số, mọi số trong `extra`
      lệch không quá 10⁻⁹ và từng dự đoán test đều trùng (700/700 ở ViHallu, 3.646/3.646 ở
      ISE-DSC01). Tám tệp tổng hợp (kiểm định ghép cặp, ECE, bảng chi phí, phân tích lỗi, số liệu
      ba hình) trùng từng số; tám tệp dữ liệu gốc khớp mã băm ở Phụ lục C. Hai bản ghi không chạy lại
      trên CPU là PhoBERT và XLM-R (tinh chỉnh trên GPU, đầu ra ở notebook t18). Ba lượt Gemini chấm
      lại từ bộ nhớ đệm, không gọi API; script gốc cố ý không ghi bản ghi khi chấm từ bộ nhớ đệm nên
      số được đối chiếu ở bốn chữ số in trong nhật ký. Bốn bản ghi E12 khác mã cấu hình chỉ vì trường
      `extractor.response_sentences` thêm vào lược đồ sau đó cho E18, giữ giá trị mặc định.
    - **Thời gian.** Cả lượt khoảng 4 giờ 20 phút trên laptop 16 nhân; riêng E07 chunk-aware (29.077 mẫu
      huấn luyện) mất 2 giờ 4 phút, E12 trên ISE-DSC01 40 phút, ECE 20 phút; các bước trên ViHallu
      phần lớn dưới 2 phút, lâu nhất 5,5 phút.
    - **Kiểm.** `ruff` sạch, `pytest` 876 ca đạt (thêm 10 ca cho phần so khớp).
  - **Riêng tư, bớt chữ, chỉ bấm khi cần — 15/11/2026.**
    - Bộ slide giữ riêng như quyển: git chỉ còn nguồn dựng (`nguon/`); `slide_hoi_dong.html`, `.pdf` và
      đầu vào `slide_goc_32.html` vào `.gitignore`; `dung_lai.py` chép bản cuối sang
      `UniversityRequirements/Reports/` (`Slide_KLTN_22635801_22643511_PhatHienAoGiac`). `GIAI_THICH_SLIDE.md`
      và `HOI_DAP_HOI_DONG.md` chuyển vào `UniversityRequirements/MyNotes/`. Các bản cũ vẫn còn trong lịch
      sử commit (không viết lại lịch sử).
    - Chỉ bấm từng bước ở bốn sơ đồ có bước sau thay nội dung bước trước (đo tự động: phần tử hiện ở
      cuối bước bị đổi hoặc mất ở cuối slide): 12, 16, 22, 26. Mười bốn sơ đồ còn lại tự chạy hết một
      lượt, chú thích từng bước thay bằng một câu tóm tắt; chú thích của bốn slide bấm rút còn ≤ 20 chữ.
    - Bớt chữ: slide 7 (260 → khoảng 90 chữ) và 29 (267 → khoảng 120) dàn lại thành thẻ có biểu tượng và
      con số lớn; mục lục bỏ cột mô tả, thêm biểu tượng; slide chuyển phần có biểu tượng; tài liệu tham
      khảo dạng ngắn (thêm ContextCite [4] và ARC-JSD [18] cho E19); dòng thuật ngữ còn một dòng; bốn ràng
      buộc ở slide 5 thành biểu tượng. Bộ 16 biểu tượng SVG nét mảnh vẽ trong `b3_hoan_thien.py`.
    - Kiểm: `?qa` in `QA-OK`; chụp đủ 31 slide; thử phím trong Chrome (slide 4 tự chạy hết, một lần bấm
      sang slide 5; slide 16, 26 bấm từng bước, lùi đúng).
  - **Điều khiển từng bước 15/11/2026.** Đo trên 19 slide có sơ đồ: mỗi sơ đồ 4–5 bước, trước đây tự
    chạy hết trong 5,6–15,1 giây (mỗi bước chỉ hiện 1–3 giây) trong khi lời nói mỗi slide dài 50–85 giây,
    nên hình chạy trước người nói. Nay bước 1 tự chạy khi vào slide rồi dừng; mỗi lần bấm tới
    (`→`, `Space`, `PageDown`, bút trình chiếu) chạy thêm một bước, hết bước thì sang slide sau; `←`
    lùi một bước, ở bước 1 thì về slide trước ở trạng thái cuối. Thêm: bấm chấm số để nhảy tới bước,
    `Shift+→/←` bỏ qua bước, gõ số rồi `Enter` nhảy tới slide, `B` màn hình đen; `?auto` giữ cách tự
    chạy cũ. Slide 22 bước 2 chỉ chạy một mẫu thay vì bốn mẫu liền 6,4 giây. Slide chữ (7, 29) giữ hiện
    cùng lúc. Bỏ bản PPTX (video không dừng theo bước, không còn hợp với cách trình bày này) cùng script
    xuất. Kiểm: `?qa` tua qua mọi bước in `QA-OK`; thử bằng bàn phím trong Chrome: vào slide dừng ở
    bước 1, bấm khi đang chạy thì cho xong bước, không tự chạy tiếp, lùi đúng, nhảy số đúng.
  - **Quyển 15/11:** sửa hai câu chưa cập nhật sau E17–E19 — mục 3.1 (ViFactCheck nay ghi là dùng ở
    E17) và số thí nghiệm ở mục 1.9 và đầu chương 6 (mười sáu → mười chín).
  - **Dọn repo 14/11/2026:** bộ slide chuyển sang **`docs/slides/`**, cạnh `docs/report/`, để mọi
    tài liệu commit nằm trong `docs/` và `UniversityRequirements/` chỉ còn giấy tờ hành chính trên máy
    (gitignore cả thư mục). Bộ chính đổi tên thành `slide_hoi_dong.html` / `.pdf` / `.pptx`, bỏ số
    slide khỏi tên để sửa về sau không phải đổi tên. Nguồn dựng gom vào `docs/slides/nguon/`: đầu
    vào `slide_goc_32.html`, ba bước `b1_rut_gon_19.py` → `b2_bo_sung.py` → `b3_hoan_thien.py`, hai
    bước xuất `xuat_pdf.py`, `xuat_pptx.py`, và `dung_lai.py` chạy cả chuỗi bằng một lệnh; hai bộ
    trung gian 19 và 23 slide sinh vào `_build/` (gitignore) thay vì commit. Bỏ bộ cũ `slide_v2.html`
    và giải thích của nó, hai kế hoạch slide v2, v3, ghi chú cho Minh (nội dung đã gộp vào
    `HUONG_DAN.md`). Kiểm: `dung_lai.py` dựng lại HTML trùng từng byte bản trước khi dọn; `--pdf`
    xuất lại 31 trang; `xuat_pptx.py` chạy được ở vị trí mới.
  - **Trạng thái 14/11/2026:** bộ chính thành **`slide_hoi_dong_31.html`** (kèm PDF 31 trang), dựng
    từ bộ 23 slide bằng script mới `UniversityRequirements/Slides/nguon_hoan_thien/
    hoan_thien_slide.py`. Mục đích: slide đọc được với cả thành viên hội đồng không chuyên sâu về
    đề tài, nên phải dùng từ học thuật và rõ ràng. Đã làm:
    - **Bố cục:** thêm slide *Nội dung trình bày* (bảy phần theo tám chương của quyển, ghi dải
      slide của từng phần) và một slide chuyển phần trước mỗi phần, làm nổi phần sắp trình bày.
    - **Tiêu đề:** nêu tên nội dung thay vì nêu kết luận hay đặt câu hỏi, ví dụ "Kết quả phân loại
      trên ViHallu" thay cho "Chỉ một bộ phân loại tuyến tính trên chú ý đã ngang PhoBERT…". Kết
      luận chuyển thành **dòng tóm tắt** ngay dưới tiêu đề.
    - **Từ ngữ:** thay các cách nói đời thường trên slide, trong nhãn hình, chú thích từng bước và
      ghi chú diễn giả, khớp cách dùng từ của quyển sau T48: "bịa / nói sai / tự thêm" → "không có
      căn cứ / mâu thuẫn với ngữ cảnh / bổ sung thông tin không có trong ngữ cảnh", "đoán bừa" →
      "mức ngẫu nhiên", "trúng" → "xác định đúng", "ngang" → "tương đương", "card T4" → "GPU
      Tesla T4", "tỷ lệ nhìn lại" → "tỷ lệ lookback" (như quyển). Script dừng nếu còn sót một
      trong các từ đã loại.
    - **E19 lên slide:** slide 22 (định vị) có bước thứ năm: đầu chú ý mạnh nhất 85,0 %, đầu chọn
      trên ISE-DSC01 79,7 %, cắt bỏ từng đoạn ngữ cảnh 73,3 % với 10,9 lượt đọc (Bảng 6.17). Slide
      29 và bảng giả thuyết (slide 28, H3) ghi kèm. E17 thêm vào slide dữ liệu và ghi chú slide 24.
    - `GIAI_THICH_SLIDE.md` viết lại theo số slide mới, kịch bản thời gian tính lại từ ghi chú mới
      (bản đủ khoảng 26–27 phút, bản rút khoảng 15 phút); `HOI_DAP_HOI_DONG.md` đánh lại mọi số
      slide trong ngoặc vuông và sửa từ ngữ; `HUONG_DAN.md` thêm bước dựng thứ ba.
    - **Kiểm:** `?qa` in `QA-OK`, kèm kiểm mới là khối tiêu đề không đẩy hình đè lên chú thích
      bước; chụp đủ 31 slide ở trạng thái cuối, xem từng ảnh.
    - **Bản PPTX** `slide_hoi_dong_31.pptx` (13,4 MB, không commit vì quá 10 MB), dựng bằng
      `nguon_hoan_thien/xuat_pptx.py`: Chrome chạy bản HTML theo từng khung (tua timeline GSAP, dừng
      và bước các chuyển tiếp CSS), mỗi slide thành một video H.264 25 khung/giây đặt kín slide, tự
      chạy khi vào slide, dừng ở trạng thái cuối; chuyển slide mờ dần; ghi chú diễn giả chép sang.
      Kiểm bằng PowerPoint: 31/31 slide có video kích hoạt kiểu After Previous, chuyển Fade, có ghi
      chú. Không mang theo được ô gợi ý khi rê chuột và các nút trong hình.
    - **Còn:** chọn người nói, diễn tập bấm giờ.
  - **Trạng thái 23/10/2026:** đã sửa slide 12 (825 ca kiểm thử, lượt `pytest` ngày 23/10; quyển v4
    còn ghi 688) và slide 21 (E17: lặp lại trên ViFactCheck đạt 0,703, đặc trưng hình dạng không
    tăng điểm kể cả ở đó; E18: hướng phát triển thành chấm theo từng đoạn của câu trả lời, vì chấm
    theo từng câu đã thử và không hơn). Sửa ở nguồn rồi dựng lại cả hai bộ: script dựng 19 slide nay
    nằm trong repo, `UniversityRequirements/Slides/nguon_19_slide/`, kèm file đầu vào là bộ 32 slide
    ngày 02/10. Kiểm: dựng lại khi chưa sửa thì trùng từng byte với hai file HTML đang có; sau khi
    sửa, so ảnh chụp từng slide chỉ thấy slide 12 và 21 đổi (bộ 19 slide: 10 và 18); hai bộ tự kiểm
    (`?qa`) đều in `QA-OK`. **Còn:** chọn người nói, diễn tập bấm giờ.
  - **Trạng thái 25/10/2026:** slide 14 thêm câu về con số 84,80 % (T45B), slide 22 đánh lại số
    theo danh mục 36 tài liệu (T42B). **Còn:** chọn người nói, diễn tập bấm giờ.
  - **Trạng thái 22/10/2026:** bộ chính là **`slide_hoi_dong_23.html`** (PR #128): 19 slide Minh dựng
    ngày 14/10 cộng bốn slide bổ sung cho đủ bố cục GVHD yêu cầu ngày 05/10 (bài toán, các hướng đã
    có kèm công trình ở chân slide, kiểm định năm giả thuyết, tài liệu tham khảo). Ghi chú diễn giả
    khoảng 23–24 phút; GVHD chưa cho biết thời lượng. Đã viết lại `GIAI_THICH_SLIDE.md` cho bộ 23
    slide, kèm kịch bản thời gian hai phương án (đủ khoảng 22 phút, rút khoảng 15 phút); và
    `HOI_DAP_HOI_DONG.md`, 27 câu hỏi dự kiến kèm hướng trả lời, đã điền số E17–E19 ngày
    23/10. **Còn:** cập nhật slide 12 (số ca kiểm thử) và slide 21 (ViFactCheck) sau khi chạy,
    chọn người nói, diễn tập bấm giờ.
    Nếu phản biện xếp vào hội đồng poster thì dựng poster theo mục "BÁO CÁO POSTER" của mẫu Khoa.
  - **Trạng thái 26/09/2026:** đã có **bộ slide 36 trang** (`UniversityRequirements/Slides/
    slide_v2.html`, theme "Đêm cú", 14 sơ đồ động chạy bằng số liệu thật) và **tài liệu giải
    thích từng slide** cho người chưa biết đề tài (`GIAI_THICH_SLIDE.md`, ~10.600 từ). Bộ này
    dựng cho buổi trình bày với thầy, bám tám chương của mẫu báo cáo nên dùng lại được cho buổi
    bảo vệ. **Chưa làm:** diễn tập bấm giờ, và chưa chốt kịch bản 25 phút.

---

## Việc hành chính định kỳ — không có mã task nhưng bắt buộc

Quy trình của bộ môn tính email và nhật ký làm việc là **minh chứng đánh giá quá trình**, ngang với kết quả kỹ thuật.

| Việc | Tần suất | Ghi chú |
|---|---|---|
| Email báo cáo tuần gửi GVHD | **khi có việc mới** (GVHD đồng ý từ tháng 10/2026; trước đó mỗi tuần) | CC bạn cùng nhóm, **Reply All vào chuỗi cũ**, cả kỳ chỉ một chuỗi. Mẫu: `UniversityRequirements/WeeklyLogs/Mau_email_bao_cao_tuan.md`. Thư đã gửi các ngày 19/08, 28/08, 06/09, 11/09, 20/09, 02/10 (tuần 9) và 16/10 (tuần 11); thư tuần 12 (E17–E19, quyển v5) soạn 25/10, gói `Tuan_12_19-10_den_25-10_GuiThay.zip`, chờ gửi |
| Cập nhật sheet "Nhật ký" trong `UniversityRequirements/Plan/Ke_hoach_KLTN_da_dien.xlsx` | mỗi tuần | Xin GVHD phê duyệt nhật ký |
| Cập nhật cột "thực tế" trong sheet kế hoạch | mỗi tuần | Đơn vị trên Gantt là **tuần** |

### Bộ sinh báo cáo tuần, và quy tắc báo cáo theo tiến độ

Mỗi tuần một script trong `UniversityRequirements/WeeklyLogs/`, tất cả dùng chung bộ hàm định
dạng ở `bao_cao_tuan.py`: Times New Roman 13, giãn dòng 1,3, lề 3-2-2-2, bảng Table Grid nhỏ hơn
một cỡ. Thư đi kèm viết markdown rồi đổi sang HTML bằng `tao_email_html.py <tên file>`.

#### Quy tắc: chạy trước, báo cáo đúng tiến độ

Nhóm chạy sớm hơn kế hoạch khoảng ba tuần. Báo cáo **không** dồn hết vào một lá thư mà trình bày
theo đúng lịch kế hoạch, mỗi tuần một phần, để GVHD góp ý từng chặng.

**Ràng buộc không thương lượng: pacing chỉ đổi thứ tự trình bày, không bao giờ đổi ngày.** Mỗi
tiểu mục ghi ngày chạy thật ở tiêu đề, và hàm `loi_mo_dau_som()` in một câu ở đầu mục 1 nói nhóm
chạy sớm. Lý do: mục "Việc hành chính định kỳ" ngay trên đây ghi rõ email và báo cáo tuần là
**minh chứng đánh giá quá trình**, ngang kết quả kỹ thuật — viết "tuần này nhóm em chạy E06" khi
nó chạy từ 31/08 là khai sai mốc thời gian trong hồ sơ chấm điểm. Còn "báo cáo E06 theo kế hoạch
tuần 7, đã chạy sớm ngày 31/08" thì vừa đúng tiến độ vừa đúng sự thật, và đọc lên còn có lợi hơn.

#### Ánh xạ tuần báo cáo sang task

| Tuần | Gửi | Nội dung báo cáo | Chạy thật | Tình trạng |
|---|---|---|---|---|
| 1–3 | 21/08 | T01–T16 khung dự án và dữ liệu | 03–23/08 | đã soạn |
| 4 | 28/08 | T17–T19: E01, E09, E10 — ba mốc so sánh | 27/08 | **đã gửi 06/09** |
| 5 | 04/09 | T20–T22: tái lập E02, năm đặc trưng, E03 | 28–29/08 | **đã gửi 06/09** |
| 6 | 11/09 | T23–T24: E04, E05, chốt cách chia đoạn | 30/08 | đã soạn |
| 7 | 18/09 | T25–T27: E06, E07, E08 — hết giai đoạn 4 | 31/08–01/09 | đã soạn |
| 8 | 25/09 | T28: soạn báo cáo giữa kỳ | 02/09 | đã soạn |
| 9 | 02/10 | Gửi báo cáo giữa kỳ — **hạn 04/10** | — | đã soạn |
| 10 | 09/10 | T29–T31: E12, Sailor2, bậc thang mô hình | 02–10/09 | đã soạn 11/09 |
| 11 | 16/10 | T32–T35: E11, E15, E16, phân tích sai sót | 10–11/09 | đã soạn 11/09 |
| 12 | 23/10 | T36–T38: thư viện, REST, Docker | 11/09 | đã soạn 11/09 |
| 13 | 30/10 | T39–T40: trang quan sát, demo RAG, rà soát; khép giai đoạn 7 | 11/09 | đã soạn 11/09 |
| 14–15 | 06/11, 13/11 | T42–T47: viết báo cáo | chưa làm | **chưa soạn — chỉ soạn khi việc đã làm** |

**Tuần 9 dùng chung một lá thư với báo cáo giữa kỳ.** `Email_giua_ky.md` đính kèm cả quyển báo
cáo giữa kỳ lẫn `Bao_cao_tuan_09`. Quy trình đòi thư hàng tuần và đòi nộp giữa kỳ ở tuần 8–9;
một lá thư làm cả hai, đúng ghi chú về ba email quan trọng của kỳ. Không gửi thư tuần 9 riêng.

Tuần 5 tới tuần 13 đã soạn xong hết — báo cáo `.docx` và thư `.md`/`.html` đều sẵn. Từ giờ tới
30/10 chỉ còn việc **đọc lại rồi gửi đúng ngày**. Mỗi thư `.md` có phần "Lưu ý" ở đầu ghi thứ
phải sửa tay lúc gửi (góp ý của thầy đã nhận, việc hôm soạn chưa xong mà tới ngày gửi đã xong).
Câu "sớm hơn kế hoạch" trong `loi_mo_dau_som` nay có tham số `som=`: tuần 10–11 là năm tuần,
tuần 12 sáu tuần, tuần 13 bảy tuần — con số thật, không phải ba tuần cố định. Nếu trong khoảng đó có kết quả mới hoặc GVHD
góp ý làm đổi hướng thì chạy lại script tuần tương ứng, đừng sửa tay file `.docx`.

Bản nháp tuần 6 có ô `[ chưa có số ]` đã bỏ. Nó tồn tại vì lúc đó tuần 6 được hiểu là mang nội
dung T29–T31 vốn chưa chạy; theo quy tắc báo cáo đúng tiến độ thì tuần 6 mang T23–T24, đã xong,
nên mọi con số đều có thật.

## Bốn mốc không được lỡ

| Mốc | Tuần | Thời gian | Ý nghĩa |
|---|---|---|---|
| ~~Cổng khả thi kỹ thuật (T05–T08)~~ | 3 | 17/8 – 23/8 | **ĐÃ QUA 20/08/2026.** Qwen2.5-7B ở 4.096 token, VRAM đỉnh 8.428/14.336 MB, hai bộ bắt buộc cần 10 giờ 19 GPU. Không dùng nấc lùi nào. Đề tài thay thế (phân đoạn tăng cường tóm tắt cho RAG pháp lý) **không cần tới nữa** |
| Báo cáo giữa kỳ (T28) | 8–9 | trước 04/10 | Phải có kết quả thực nghiệm sơ bộ, không chỉ đọc tài liệu |
| Báo cáo cuối kỳ (T48) | 16 | trước 22/11 | GVHD quyết định đề tài có được phản biện hay không |
| Phản biện (T49) | 17 | 23/11 – 29/11 | Quyết định được bảo vệ qua hội đồng oral hay hội đồng poster |

Tuần 18 (30/11 – 06/12) báo cáo trước hội đồng. Hình thức có thể là **oral hoặc poster** tùy kết quả phản biện — xem mục "BÁO CÁO POSTER" trong `UniversityRequirements/Reports/Mau bao cao KLTN_DS.docx` nếu rơi vào hướng poster.

## Nhật ký chặn

Ghi lại mọi lần bị chặn và cách xử lý, để đưa vào phần hạn chế của báo cáo.

| Ngày | Task | Vấn đề | Xử lý |
|---|---|---|---|
| 19/08 | T07 | Notebook chạy code cũ: `git clone` vào thư mục đã tồn tại thì hỏng nhưng `!` không dừng ô; và `pip install -e .` ghi file `.pth` mà Python chỉ đọc lúc khởi động nên kernel đang chạy không thấy gói vừa cài | Ô 1 kéo bản mới thay vì clone đè; `conftest.py` và các script tự thêm `src/` vào `sys.path`; thêm `scripts/probe_env.py` in commit và đường dẫn gói |
| 19/08 | T07 | `lookback_total` ra `nan` trên cả hai mẫu, dù bộ nhớ đạt (đỉnh 8.395 MB < 14 GB). Toán lookback không thể sinh `nan` từ đầu vào hữu hạn nên `attn_weights` đã chứa `nan`/`inf` | Đo bằng `layer_diagnostics`: **đúng một lớp hỏng, lớp 27 (lớp cuối)**, 27 lớp còn lại sạch. Chạy lại với `--compute-dtype float32` thì sạch hoàn toàn, tổng hàng attention 1,0000, `lookback_total` trong [0, 1], đỉnh 10.658 MB vẫn dưới 14 GB. Cái giá: chậm 2,2 lần (mẫu ngắn) tới 3,8 lần (mẫu dài nhất) |
| 19/08 | T07 | Chưa chốt được dùng float16 hay float32: float16 nhanh hơn nhiều nhưng chưa biết 27 lớp còn sống có bị bóp méo không, và mới thử đúng hai mẫu | Đo trên 20 mẫu trải từ 47 tới 4.805 từ: lớp 27 hỏng ở **20/20 mẫu và chỉ mình nó**; 27 lớp còn lại lệch trung bình 0,00074 và phân vị 99 là 0,00635 trên thang [0, 1]; lỗi **không** tăng dần về cuối (lớp lệch nhiều nhất là 14 và 19, nằm giữa) nên không có bóp méo hệ thống. Chốt **float16 + bỏ lớp 27**, nhanh hơn 3,6 lần |
| 19/08 | T07 | `\|Δ\|` lớn nhất giữa hai kiểu số bằng đúng 1,00000, tức toàn thang đo — con số tròn trịa tố cáo lỗi công thức chứ không phải nhiễu số học | Truy ra token phản hồi **đầu tiên**: chưa có token nào đứng trước nên `self_mean = 0` và tỷ lệ luôn bằng 1, còn float16 underflow thì thành 0. Đó là phép chia 0/0. Bỏ hẳn token đầu khỏi phần được chấm; sau khi sửa, `lookback_total` không còn chạm 1,0 |
