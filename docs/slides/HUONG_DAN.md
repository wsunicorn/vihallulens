# Bộ slide và poster bảo vệ — cách dùng

Cập nhật 18/12/2026. Bộ trình bày trước Hội đồng ngày 23/12/2026 là `slide_bao_ve.pptx` (và bản `.pdf`):
18 trang chính và 7 trang dự phòng. Poster khổ A0 nằm ở `docs/poster/`.

## Yêu cầu của GVHD

- Cấu trúc slide theo cấu trúc quyển khóa luận (thư ngày 05/10 và 28/11/2026).
- Tổng thời gian tối đa 20 phút gồm cả hỏi đáp; phần trình bày khoảng **10 phút**, còn lại dành cho câu hỏi.
- Từ 10 đến 20 slide; mẫu tùy chọn.

## Bố cục

Thanh đầu trang có tám mục theo tám chương của quyển, chương đang trình bày in đậm; số lớn bên trái tiêu đề là
số chương. Dưới tiêu đề là một câu kết luận, hoặc giả thuyết đang xét kèm nhãn kết luận; chân trang ghi công
trình được dùng và bảng, hình, mục tương ứng trong quyển. Thanh vàng trên cùng dài dần theo số trang.

| Trang | Chương | Nội dung |
|---|---|---|
| 1 | — | Bìa |
| 2–5 | 1 Giới thiệu | Từ LLM đến RAG; RAG nội bộ và yêu cầu không gửi dữ liệu ra ngoài; các hướng phát hiện ảo giác; khoảng trống, câu hỏi, giả thuyết |
| 6 | 2 Cơ sở lý thuyết | Phương pháp nền Lookback Lens |
| 7 | 3 Dữ liệu | Bốn bộ dữ liệu, chia tập theo ngữ cảnh, kiểm chứng nhãn |
| 8–10 | 4 Phương pháp | Chunk-aware lookback ratio; năm đặc trưng hình dạng; quy trình một lượt đọc và forward hook |
| 11 | 5 Hệ thống | Bốn tầng, cách dùng, minh họa RAG |
| 12–15 | 6 Thực nghiệm | Kết quả phân loại; câu bằng chứng; thí nghiệm can thiệp; chi phí và chuyển giao |
| 16 | 7 Thảo luận | Chú ý trùng câu bằng chứng nhưng macro-F1 không tăng |
| 17 | 8 Kết luận | Năm giả thuyết; đạt được, hạn chế, hướng phát triển |
| 18 | — | Cảm ơn |
| D1–D7 | — | Dự phòng: ba loại câu trả lời; năm giả thuyết; cách đo hit@1; so với context ablation; bảng kết luận cỡ lớn; kết quả đạt được đầy đủ; tài liệu tham khảo |

Trang dự phòng đặt sau trang cảm ơn, chỉ mở khi Hội đồng hỏi tới; góc dưới ghi "Dự phòng N".

## Trình chiếu

Mở bằng PowerPoint, trình chiếu như bình thường. Bộ slide không có hiệu ứng xuất hiện và không có ghi chú người
nói: mỗi trang hiện đủ nội dung ngay. Phần giải thích từng trang, từng con số nằm trong một tệp riêng,
`UniversityRequirements/BaoVe_23-12/Giai_thich_slide_bao_ve.pdf` (nguồn Markdown ở `UniversityRequirements/MyNotes/`).

## Dựng lại slide

Mọi chữ, bảng, biểu đồ là đối tượng PowerPoint nên sửa thẳng được, nhưng lần dựng lại sau sẽ ghi đè. Sửa lâu
dài thì sửa `nguon/dung_slide_bao_ve.py` rồi chạy ở thư mục gốc của repo:

```
uv run --no-project --with python-pptx==1.0.2 --with cairosvg==2.7.1 --with pillow --with pywin32 \
    python docs/slides/nguon/dung_slide_bao_ve.py --pdf
```

`--pdf` xuất PDF bằng PowerPoint (cần Windows có Office); `--out đường_dẫn.pptx` để dựng thử ra chỗ khác.
Số liệu trang 12 và 15 đọc từ `results/tradeoff.csv` và `results/paired_tests.json`. Bản cuối được chép sang
`UniversityRequirements/Reports/Slide_KLTN_22635801_22643511_PhatHienAoGiac.pptx` / `.pdf`.

## Hình 3D và nền

- `nguon/hinh3d/`: cảnh 3D viết bằng three.js (`canh.js`). `dung_hinh.py` dựng từng cảnh thành PNG nền trong
  suốt trong `hinh3d/hinh/`, kèm `vi_tri.json` ghi khung cắt và điểm neo nhãn. Cần cài three.js một lần:
  `npm install --prefix <thư_mục> three@0.170.0`, rồi
  `uv run --no-project --with playwright --with pillow python docs/slides/nguon/hinh3d/dung_hinh.py --three <thư_mục>/node_modules/three [tên_cảnh ...]`.
- `nguon/nen/`: nền dải kính (`dai.js`), dựng bằng `dung_nen.py` cùng tham số `--three` ra `nen_bia2.jpg`
  (bìa, trang cảm ơn) và `nen_trang.jpg` (trang nội dung).
- `nguon/icons/`: biểu tượng Lucide, giấy phép ISC. `nguon/img/`: logo trường và ảnh giao diện hệ thống.

## Poster

```
uv run --no-project --with playwright --with pypdf --with "qrcode[pil]" --with segno \
    python docs/poster/nguon/dung_poster.py [--kinh]
```

Không có `--kinh` là nền thường, có `--kinh` là nền dải kính. Thông tin liên hệ đọc từ
`docs/poster/nguon/lien_he.json`, tệp này và hai PDF poster không vào git.

## Giữ riêng

Bộ slide và poster giữ riêng như quyển: git chỉ có nguồn dựng; `.pptx`, `.pdf` nằm ngoài git. Tài liệu chuẩn bị
bảo vệ (giải thích slide, sổ tay kiến thức) ở `UniversityRequirements/BaoVe_23-12/` và `UniversityRequirements/MyNotes/`.
