"""Build the A0 thesis poster (841 x 1189 mm, portrait) as one vector PDF.

    python docs/poster/nguon/dung_poster.py           # plain background
    python docs/poster/nguon/dung_poster.py --kinh    # glass ribbons (nen/nen.jpg) behind frosted panels

Contact details are read from lien_he.json, which stays out of git.
"""

import base64
import csv
import io
import json
import sys
from pathlib import Path

import segno
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KINH = "--kinh" in sys.argv
HEAD = "kinh" if "--thau-kinh" in sys.argv else "sao"  # abstract header picture: constellation or lens
OUT = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else \
    HERE.parent / f"Poster_KLTN_22635801_22643511_PhatHienAoGiac{'_NenKinh' if KINH else ''}.pdf"
TITLE = ("Nghiên cứu và xây dựng hệ thống phát hiện ảo giác cho mô hình ngôn ngữ lớn "
         "tăng cường truy xuất tiếng Việt dựa trên tín hiệu chú ý nội tại")
REPO = "https://github.com/wsunicorn/vihallulens"

INK, RULE, TINT = "#111B2E", "#C9D1DA", "#EEF3F6"
DEEP = "#0A5F5D"  # panel of the main result
BLUE, TEAL, AMBER, RED = "#153898", "#0B7F7C", "#D98200", "#C23B2A"
GREY = "#7C8797"
AMBD = "#A86200"  # amber for text on white
if KINH:  # darker inks, the panels are not pure white
    TEAL, AMBD, RED = "#076562", "#8C5000", "#B23223"
PT = 0.352778  # mm


def vn(v, d=3):
    return f"{v:.{d}f}".replace(".", ",")


def t(x, y, s, size, fill=INK, w=400, anchor="start", extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size * PT:.3f}" fill="{fill}" '
            f'font-weight="{w}" text-anchor="{anchor}" {extra}>{s}</text>')


def r(x, y, w, h, fill, rx=0.0, extra=""):
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" '
            f'fill="{fill}" {extra}/>')


def ln(x1, y1, x2, y2, c=INK, w=0.6, extra=""):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" '
            f'stroke-width="{w}" {extra}/>')


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'style="width:{w}mm;height:{h}mm;display:block">{body}</svg>')


# ------------------------------------------------------------------ 3D pictures
PX = 2.4  # scene pixels per mm
HINH = ROOT / "docs" / "slides" / "nguon" / "hinh3d" / "hinh"
VT = json.loads((HINH / "vi_tri.json").read_text("utf8"))


def pic(name, x, y, s=1.0):
    """Picture of a 3D scene whose top left corner is at (x, y), scaled by s."""
    x0, y0, x1, y1 = (v / PX * s for v in VT[name]["boxes"][0])
    return (f'<image x="{x + x0:.2f}" y="{y + y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" '
            f'preserveAspectRatio="none" href="{data_uri(HINH / f"{name}_0.png", "image/png")}"/>')


def pic_centre(name, cx, cy, s=1.0):
    """Picture of a 3D scene with the centre of its content at (cx, cy)."""
    x0, y0, x1, y1 = VT[name]["boxes"][0]
    return pic(name, cx - (x0 + x1) / 2 / PX * s, cy - (y0 + y1) / 2 / PX * s, s)


def aura(cx, cy):
    """A soft light behind the header picture, so that it stands apart from the ribbons of the glass background."""
    if not KINH:
        return []
    return ['<defs><radialGradient id="aura"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".92"/>'
            '<stop offset=".6" stop-color="#FFFFFF" stop-opacity=".7"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>'
            f'</radialGradient></defs><ellipse cx="{cx}" cy="{cy}" rx="112" ry="86" fill="url(#aura)"/>']


def mix(a, b, k):
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(pa, pb, strict=True))


def waffle(x, y, n, cell, gap, on, off):
    """10 x 10 squares, the first n filled: one square per 100 samples."""
    return "".join(r(x + (k % 10) * (cell + gap), y + (k // 10) * (cell + gap), cell, cell, on if k < n else off, cell * 0.12)
                   for k in range(100))


def at(name, key, x, y, s=1.0):
    ax, ay = VT[name]["anchors"][key]
    return x + ax / PX * s, y + ay / PX * s


def box(x, y, w, body, style=""):
    return f'<div style="position:absolute;left:{x}mm;top:{y}mm;width:{w}mm;{style}">{body}</div>'


# ------------------------------------------------------------------ central figure
SENTS = [["Vịnh Hạ Long nằm", "ở tỉnh Quảng Ninh."], ["Vịnh gồm 1.969", "hòn đảo lớn nhỏ."],
         ["UNESCO công nhận", "lần đầu năm 1994."], ["UNESCO công nhận", "lần hai năm 2000."]]
ANSWERS = [  # label, colour, colour for text, quote, attention share of each sentence, reading
    ("Trung thực", TEAL, TEAL, ("“…là Di sản thế giới lần đầu năm ", "1994", ".”"), [6, 9, 71, 14],
     "Tập trung vào câu bằng chứng"),
    ("Ảo giác nội tại", "#C27400", AMBD, ("“…là Di sản thế giới lần đầu năm ", "2000", ".”"), [5, 8, 29, 58],
     "Tập trung vào câu khác"),
    ("Ảo giác ngoại lai", RED, RED, ("“…mỗi năm đón hơn ", "bảy triệu", " khách.”"), [24, 27, 26, 23],
     "Phân tán trên các câu"),
]
FEATS = [("MAX", "Tỷ trọng của câu", "được chú ý nhất", (0.71, 0.58, 0.27)),
         ("ENT", "Mức phân tán", "của chú ý", (0.65, 0.74, 1.00)),
         ("GINI", "Mức chênh lệch", "giữa các câu", (0.67, 0.60, 0.05)),
         ("GAP", "Cách biệt giữa", "hai câu cao nhất", (0.57, 0.29, 0.01)),
         ("DRIFT", "Thay đổi giữa", "hai token liền nhau", ())]


def sentences(y):
    """The four sentences of the document, numbered as the columns below."""
    b = []
    w, g = 186.5, 11.67
    for k, lines in enumerate(SENTS):
        x, ev = 30 + k * (w + g), k == 2
        b.append(r(x, y, w, 28, TEAL if ev else "#FFFFFF", 3, f'stroke="{TEAL if ev else INK}" stroke-width=".8"'))
        b.append(f'<circle cx="{x + 14}" cy="{y + 14}" r="8.6" fill="{"#FFFFFF" if ev else INK}"/>')
        b.append(t(x + 14, y + 17.9, str(k + 1), 32, TEAL if ev else "#FFFFFF", 800, "middle"))
        for j, line in enumerate(lines):
            b.append(t(x + 27, y + 12 + j * 12.2, line, 28, "#FFFFFF" if ev else INK, 700 if ev else 500))
        if ev:
            b.append(r(x + w - 57, y + 8.4, 52, 11.2, "#FFFFFF", 5.6) + t(x + w - 31, y + 16.7, "bằng chứng", 22, TEAL, 800, "middle"))
    return "".join(b)


def columns(y):
    """Three answers, four flat bars each: one bar per sentence, all on one scale from zero."""
    b, unit, base, bw, gap = [], 1.45, y + 166, 34, 12  # unit: mm per percent
    for i, (lab, col, ct, (q0, q1, q2), share, rd) in enumerate(ANSWERS):
        cx = 30 + 125 + i * 265
        b.append(t(cx, y + 12, lab, 42, ct, 800, "middle"))
        b.append(t(cx, y + 25, f'{q0}<tspan font-weight="800" fill="{ct}">{q1}</tspan>{q2}', 28, INK, 500, "middle"))
        left = cx - (4 * bw + 3 * gap) / 2
        b.append(ln(left - 8, base, left + 4 * bw + 3 * gap + 8, base, INK, 0.6))
        for k, v in enumerate(share):
            x, h, top = left + k * (bw + gap), v * unit, v == max(share) and i < 2
            b.append(r(x, base - h, bw, h, col if top else mix(col, "#FFFFFF", 0.38 if i == 2 else 0.6), 1.6))
            b.append(t(x + bw / 2, base - h - 3, f"{v} %", 46 if top else 31, ct, 800, "middle"))
            b.append(t(x + bw / 2, base + 9.5, str(k + 1), 26, INK, 800, "middle"))
        b.append(t(cx, y + 189, rd, 34, ct, 800, "middle"))
    return "".join(b)


def features(y):
    """Five shape features; bars are the values for the three answers above."""
    b, x = [], 30
    for name, d1, d2, vals in FEATS:
        w = 160 if vals else 117
        b.append(ln(x, y, x, y + 42, BLUE, 1.2))
        b.append(t(x + 5, y + 10.5, name, 36, BLUE, 800))
        b.append(t(x + 5, y + 25, d1, 25, INK, 500) + t(x + 5, y + 36, d2, 25, INK, 500))
        for i, v in enumerate(vals):
            xx = x + 92 + i * 22
            h = max(v * 27, 0.8)
            b.append(r(xx, y + 42 - h, 13, h, ANSWERS[i][1], 0.8))
            b.append(t(xx + 6.5, y + 42 - h - 2.4, vn(v, 2), 24, ANSWERS[i][2], 800, "middle"))
        x += w + (6 if vals else 0)
    return "".join(b)


def pipeline(y):
    s = 0.9
    ox, oy = 26, y
    b = [pic("p_quy", ox, oy, s)]
    for a, c in ((240, 345), (582, 665), (870, 952)):  # flat arrows between the icons, scene px; the 3D scene has none
        x1, x2, yy = ox + a / PX * s, ox + c / PX * s, oy + 140 / PX * s
        b.append(ln(x1, yy, x2 - 4.5, yy, "#8C98B0", 1.6, 'stroke-linecap="round"')
                 + f'<polygon points="{x2:.2f},{yy:.2f} {x2 - 5.5:.2f},{yy - 3:.2f} {x2 - 5.5:.2f},{yy + 3:.2f}" fill="#8C98B0"/>')
    for px, a, c in ((135, "Tạo đầu vào", "tài liệu, câu hỏi, câu trả lời"), (440, "Qwen2.5-7B", "27 lớp × 28 head"),
                     (765, "192 đặc trưng", "32 head × 6 giá trị"), (1035, "Hồi quy logistic", "579 tham số")):
        x = ox + px / PX * s
        b.append(t(x, y + 85, a, 28, INK, 800, "middle") + t(x, y + 95.5, c, 26, INK, 500, "middle"))
    return "".join(b)


def memory(y):
    """GPU memory at 4.096 tokens, on one scale from zero: attention of all layers (computed) and the measured total."""
    x0, u = 474, 7.0  # mm per GB
    gx = lambda gb: x0 + gb * u  # noqa: E731
    b = []
    for gb in (0, 8, 16, 24):
        for y0, y1 in ((y + 28, y + 47), (y + 60, y + 80)):  # gridlines only beside the bars, not through the labels
            b.append(ln(gx(gb), y0, gx(gb), y1, BLUE if gb == 16 else RULE, 1.6 if gb == 16 else 0.5))
        b.append(t(gx(gb), y + 88, "GPU 16 GB" if gb == 16 else f"{gb} GB", 26 if gb == 16 else 24, BLUE if gb == 16 else INK,
                   800 if gb == 16 else 500, "middle"))
    b.append(t(x0, y + 26, "Giữ ma trận chú ý cả 28 lớp (tính toán)", 26, INK, 700))
    b.append(r(x0, y + 30, 26.3 * u, 15, mix(RED, "#FFFFFF", 0.12), 1.5))
    b.append(t(gx(26.3) - 3, y + 41.5, "26,3 GB", 36, "#FFFFFF", 800, "end"))
    b.append(t(x0, y + 58, "Dùng forward hook (đo, gồm trọng số)", 26, INK, 700))
    b.append(r(x0, y + 62, 5.3 * u, 15, BLUE, 1.5) + r(gx(5.3), y + 62, 3.1 * u, 15, TEAL, 1.5))
    b.append(t(x0 + 5.3 * u / 2, y + 72, "trọng số", 22, "#FFFFFF", 700, "middle"))
    b.append(t(gx(8.4) + 3, y + 73.5, "8,4 GB", 36, TEAL, 800))
    return "".join(b)


# ------------------------------------------------------------------------- results
def tradeoff():
    with open(ROOT / "results" / "tradeoff.csv", encoding="utf8") as f:
        return {row["run_name"]: row for row in csv.DictReader(f)}


def chart_f1():
    d = tradeoff()
    rows = [("e09_xlmr", "XLM-R", "560 triệu", GREY), ("e03_chunk_aware", "Chunk-aware", "579", TEAL),
            ("e09_phobert", "PhoBERT", "369 triệu", GREY), ("e02_lookback_lens", "Lookback Lens", "2.271", TEAL),
            ("e01_surface_baseline", "Đặc trưng bề mặt", "9", GREY)]
    W, H = 298, 72
    x0, x1, lo, hi = 98, 196, 0.60, 0.83
    sx = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)  # noqa: E731
    b = [t(x0, 7, "Macro-F1, khoảng tin cậy 95 %", 24, INK, 600), t(W, 7, "Tham số", 24, INK, 600, "end")]
    for v in (0.6, 0.7, 0.8):
        b.append(ln(sx(v), 11, sx(v), 64, RULE, 0.5))
        b.append(t(sx(v), 71.5, vn(v, 1), 24, INK, 500, "middle"))
    for i, (k, lab, par, col) in enumerate(rows):
        y = 16.5 + i * 11
        v, a, c = (float(d[k][f]) for f in ("macro_f1", "macro_f1_lo", "macro_f1_hi"))
        own = col == TEAL
        fg, wt = (TEAL, 800) if own else (INK, 500)
        b.append(t(0, y + 3.5, lab, 27, fg, wt))
        b.append(ln(sx(a), y, sx(c), y, col, 1.8))
        b.append(f'<circle cx="{sx(v):.2f}" cy="{y}" r="3.1" fill="{col}"/>')
        b.append(t(203, y + 3.5, vn(v), 27, fg, 800))
        b.append(t(W, y + 3.5, par, 27, fg, wt, "end"))
    return svg(W, H, "".join(b))


def chart_intervene():
    W, H = 298, 43
    b, x0, sc = [], 62, 1.9
    for i, (lab, v) in enumerate((("ENT tăng", 75.4), ("GINI giảm", 74.5), ("MAX giảm", 72.4),
                                  ("GAP giảm", 71.2))):
        y = i * 11
        b.append(t(0, y + 7.2, lab, 27, INK, 600))
        b.append(r(x0, y, 100 * sc, 8, "#E3E9ED"))
        b.append(r(x0, y, v * sc, 8, TEAL))
        b.append(t(W, y + 7.3, vn(v, 1) + " %", 28, TEAL, 800, "end"))
    xm = x0 + 50 * sc
    b.append(ln(xm, -1, xm, 43, INK, 1, 'stroke-dasharray="2.6 2"'))
    return svg(W, H, "".join(b))


def hero(x, y, w, h):
    """The main result: attention finds the evidence sentence."""
    W_, Y_ = "#FFFFFF", "#FFC845"
    b = [] if KINH else [r(x, y, w, h, DEEP, 5)]
    b.append(t(x + 14, y + 17, "Câu được chú ý nhất đúng là câu bằng chứng", 41, W_, 800))
    b.append(waffle(x + 16, y + 27, 88, 9.2, 1.2, Y_, "rgba(255,255,255,.2)"))
    tx = x + 147
    b.append(t(tx - 2, y + 73, "87,8 %", 152, Y_, 800, extra='letter-spacing="-1.6"'))
    for j, s in enumerate(("số mẫu, ở attention", "head tốt nhất")):
        b.append(t(tx + 203, y + 49 + j * 13, s, 31, W_, 700))
    for k, (nm, v, d1, d2) in enumerate((("33", "33,2 %", "trung bình", "756 head"), ("6", "6,1 %", "chọn", "ngẫu nhiên"))):
        xx = tx + k * 155
        b.append(waffle(xx + 2, y + 84, int(nm), 4.1, 0.5, Y_, "rgba(255,255,255,.2)"))
        b.append(t(xx + 59, y + 101, v, 46, W_, 800))
        b.append(t(xx + 59, y + 115, d1, 27, W_, 500) + t(xx + 59, y + 126, d2, 27, W_, 500))
    b.append(t(x + 14, y + 143, "Mỗi ô là 1 trong 100 mẫu. ISE-DSC01: 2.376 mẫu, trung bình 22,6 câu mỗi tài liệu.", 25, W_, 500))
    b.append(t(x + 14, y + 158, "Cùng 300 mẫu ViWikiFC: chính xác hơn context ablation (ARC-JSD)", 30, W_, 800))
    yy = y + 163
    b.append(r(x + 6, yy, w - 12, h - 169, "#FFFFFF", 3))
    b.append(r(x + 34, yy + 9.5, 12, 12, TEAL, 1.4))
    b.append(t(x + 62, yy + 14.3, "85,0 %", 42, TEAL, 800) + t(x + 62, yy + 25.2, "đọc 1 lượt", 26, INK, 600))
    b.append("".join(r(x + 148 + k * 16, yy + 9.5, 12 * min(1.0, 10.9 - k), 12, AMBER, 1.4) for k in range(11)))
    b.append(t(x + 335, yy + 14.3, "73,3 %", 42, AMBD, 800) + t(x + 335, yy + 25.2, "đọc 10,9 lượt", 26, INK, 600))
    return "".join(b)


def forest(w):
    """Eight paired differences (proposal minus Lookback Lens), Table E.6."""
    rows = [(0.0116, -0.0233, 0.0453), (-0.0128, -0.0442, 0.0186), (0.0114, -0.0056, 0.0286), (-0.0258, -0.0570, 0.0053),
            (0.0068, -0.0010, 0.0144), (0.0050, -0.0045, 0.0145), (-0.0012, -0.0132, 0.0106), (0.0226, -0.0029, 0.0478)]
    sx = lambda v: (v + 0.06) / 0.11 * w  # noqa: E731
    b = [ln(sx(0), 0, sx(0), 36, INK, 1.2), t(sx(0), 45, "0", 24, INK, 800, "middle")]
    for i, (v, lo, hi) in enumerate(rows):
        y = 3 + i * 4.3
        b.append(ln(sx(lo), y, sx(hi), y, RED, 1.5) + f'<circle cx="{sx(v):.2f}" cy="{y}" r="1.9" fill="{RED}"/>')
    return svg(w, 46, "".join(b))


def plan():
    W, H = 781, 24
    phases = [("Khảo sát", 1, 2), ("Dữ liệu", 3, 4), ("Tái lập", 5, 5), ("Đề xuất, kiểm chứng", 6, 9),
              ("Mở rộng", 10, 11), ("Hệ thống", 12, 13), ("Viết quyển, phản biện", 14, 18)]
    cols = [BLUE, BLUE, BLUE, TEAL, TEAL, BLUE, INK]
    x0 = 135
    b, u = [t(0, 10, "Kế hoạch thực hiện", 34, INK, 800), t(0, 22, "18 tuần, 03/08 – 06/12/2026", 24, INK, 500)], (W - x0) / 18
    for (lab, a, z), c in zip(phases, cols, strict=True):
        x, w = x0 + (a - 1) * u, (z - a + 1) * u - (1.2 if z < 18 else 0)
        b.append(r(x, 0, w, 14, c))
        b.append(t(x + w / 2, 9.8, lab, 24, "#FFFFFF", 700, "middle"))
        b.append(t(x, 22, f"Tuần {a}" + (f"–{z}" if z != a else ""), 24, INK, 500))
    return svg(W, H, "".join(b))


def data_uri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(p).read_bytes()).decode()


def shot():
    """Result panel of the web interface, cropped to the label and the coloured text."""
    from PIL import Image
    im = Image.open(ROOT / "docs" / "media" / "anh_giao_dien_quan_sat.png").convert("RGB")
    im = im.crop((92, 618, 1476, 852))
    if KINH:  # turn the white page into transparency, colours over white stay the same
        import numpy as np
        a = np.asarray(im, float) / 255
        al = 1 - a.min(axis=2, keepdims=True)
        rgb = np.where(al > 0, (a - 1 + al) / np.maximum(al, 1e-6), 1)
        im = Image.fromarray((np.concatenate([rgb, al], axis=2) * 255).round().astype("uint8"), "RGBA")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


CSS = """
@page{size:841mm 1189mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:841mm;height:1189mm;background:#fff}
body{font-family:'BVN';color:VINK;font-size:32pt;line-height:1.3;font-weight:500;position:relative;
 -webkit-print-color-adjust:exact;font-feature-settings:'tnum'}
svg text{font-family:'BVN'}
b{font-weight:800}
h2{font-size:50pt;line-height:1.12;font-weight:800;letter-spacing:-.012em}
h3{font-size:32pt;line-height:1.16;font-weight:800}
.s{font-size:26pt;line-height:1.28}
.card{background:#fff;border:.7mm solid VRULE;border-radius:5mm}
.pill{display:inline-block;color:#fff;font-weight:700;font-size:24pt;line-height:1;padding:1.5mm 0 1.9mm;width:88mm;text-align:center;border-radius:6mm}
"""
QUEST = [("Tách theo chunk có giúp ích không?",
          [("H2", "Macro-F1 tăng", "Không được ủng hộ", RED),
           ("H3", "Chú ý tập trung vào câu bằng chứng", "Được ủng hộ", TEAL),
           ("H4", "Thay câu bằng chứng, chú ý phân tán hơn", "Ủng hộ về hướng", AMBD)]),
         ("Hiệu quả so với cách khác?",
          [("H1", "Hơn đặc trưng bề mặt, tương đương PhoBERT", "Được ủng hộ", TEAL)]),
         ("Đổi dữ liệu còn dùng được?", [("H5", "Hiệu năng được duy trì", "Ủng hộ một phần", AMBD)])]


# frosted panels of the glass version: x, y, w, h, radius, tint, opacity of the tint
PANELS = [(16, 262, 809, 87, 7, "#FFFFFF", 0.52), (16, 354, 809, 415, 7, "#FFFFFF", 0.46),
          (16, 798, 469, 200, 7, "#075553", 0.84), (493, 798, 332, 114, 7, "#FFFFFF", 0.58),
          (493, 918, 332, 80, 7, "#FFFFFF", 0.58), (16, 1003, 809, 174, 7, "#FFFFFF", 0.54)]


def glass():
    """Background picture with the frosted panels baked in, so that every PDF viewer and printer agrees."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im = Image.open(HERE / "nen" / "nen.jpg").convert("RGB")
    k = im.width / 841
    soft = im.filter(ImageFilter.GaussianBlur(1.7 * k))

    def mask(x, y, w, h, rad, grow=0.0):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([(x - grow) * k, (y - grow) * k, (x + w + grow) * k, (y + h + grow) * k],
                                            (rad + grow) * k, fill=255)
        return m.filter(ImageFilter.GaussianBlur(0.6))

    for x, y, w, h, rad, tint, op in PANELS:
        m = mask(x, y, w, h, rad)
        shadow = mask(x, y + 2, w, h, rad).filter(ImageFilter.GaussianBlur(4 * k))
        shadow = ImageChops.multiply(shadow, ImageChops.invert(m)).point(lambda v: v * 0.22)
        im.paste(Image.new("RGB", im.size, "#33508F"), (0, 0), shadow)
        im.paste(Image.blend(soft, Image.new("RGB", im.size, tint), op), (0, 0), m)
        rim = ImageChops.subtract(m, mask(x, y, w, h, rad, -0.7))
        im.paste(Image.new("RGB", im.size, "#FFFFFF"), (0, 0), rim.point(lambda v: v * 0.9))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92, dpi=(k * 25.4, k * 25.4))
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def questions(w):
    rows = []
    for q, hs in QUEST:
        inner = "".join(
            f'<div style="display:flex;align-items:center;height:14.2mm;font-size:27pt;line-height:1">'
            f'<b style="color:{BLUE};width:17mm">{a}</b><span style="flex:1;white-space:nowrap">{c}</span>'
            f'<span class="pill" style="background:{col}">{v}</span></div>' for a, c, v, col in hs)
        rows.append(f'<div style="display:flex;border-top:.6mm solid {INK};align-items:center">'
                    f'<b style="width:140mm;padding-right:4mm;font-size:25pt;line-height:1.2">{q}</b><div style="flex:1">{inner}</div></div>')
    return f'<div style="width:{w}mm;border-bottom:.6mm solid {INK}">{"".join(rows)}</div>'


def html():
    lh = json.loads((HERE / "lien_he.json").read_text("utf8"))
    phone = lh["phone"][:4] + " " + lh["phone"][4:7] + " " + lh["phone"][7:]
    faces = "".join(
        f"@font-face{{font-family:'BVN';font-weight:{w};src:url({data_uri(HERE / 'fonts' / f'BeVietnamPro-{n}.ttf', 'font/ttf')})}}"
        for n, w in (("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)))
    css = CSS.replace("VINK", INK).replace("VRULE", RULE)
    qr = io.BytesIO()
    segno.make(REPO, error="m").save(qr, kind="svg", border=0, dark=INK, xmldecl=False, svgns=True, omitsize=True)
    logo = data_uri(ROOT / "docs" / "slides" / "nguon" / "img" / "logo.svg", "image/svg+xml")
    Y_HEAD, Y_PROB, Y_METH, Y_RES, Y_LOW = 128, 271, 352, 775, 1006
    y_pipe = Y_METH + 317
    # header picture: larger on the glass background, inside the dark band on the plain one
    hc = (725 if HEAD == "sao" else 708, Y_HEAD + 58, 1.35) if KINH else (752, Y_HEAD + 64, 1.18)
    plain = [r(0, 0, 841, 8, BLUE), r(0, Y_HEAD, 841, 132, INK), r(0, Y_METH, 841, 417, TINT)]
    back = [f'<image x="-0.5" y="-0.7" width="842" height="1190.4" href="{glass()}"/>'] if KINH else plain
    c1, c2, c3 = (INK, BLUE, "#056B68") if KINH else ("#FFFFFF", "#FFC845", "#FFC845")
    # results: the glass panels reach 14 mm further out on both sides
    hx, hw, cw = (16, 469, 332) if KINH else (30, 455, 318)
    card = "padding:6mm 17mm" if KINH else f"padding:6mm 10mm;background:#fff;border:.7mm solid {RULE};border-radius:5mm"
    g = [*back, *aura(*hc[:2]), pic_centre(f"p_{HEAD}", *hc),
         sentences(Y_METH + 30), columns(Y_METH + 66), features(Y_METH + 264), pipeline(y_pipe), memory(y_pipe),
         hero(hx, Y_RES + 23, hw, 200)]
    parts = [
        box(30, 16, 781, f"""<div style="display:flex;align-items:center;justify-content:space-between">
 <div style="display:flex;align-items:center;gap:11mm"><img src="{logo}" style="height:25mm">
 <div style="font-size:28pt;line-height:1.28;font-weight:700"><span style="color:{BLUE};font-weight:800">TRƯỜNG ĐẠI HỌC CÔNG NGHIỆP THÀNH PHỐ HỒ CHÍ MINH</span><br>
 Khoa Công nghệ Thông tin · Bộ môn Khoa học dữ liệu</div></div>
 <div style="font-size:28pt;line-height:1.28;font-weight:700;text-align:right">Khóa luận tốt nghiệp<br>Tháng 12 năm 2026</div></div>"""),
        box(30, 46, 781, "Nghiên cứu và xây dựng hệ thống phát hiện ảo giác cho mô hình ngôn ngữ lớn<br>"
            "tăng cường truy xuất tiếng Việt dựa trên tín hiệu chú ý nội tại",
            f"white-space:nowrap;font-size:57pt;line-height:1.15;font-weight:800;letter-spacing:-.015em;color:{BLUE}"),
        box(30, 96.5, 640, """<div style="display:flex;gap:16mm;line-height:1.25;white-space:nowrap">
 <div><h3>Nguyễn Ngọc Lân</h3><span class="s">MSSV 22635801 · DHKHDL18A</span></div>
 <div><h3>Nguyễn Tấn Minh</h3><span class="s">MSSV 22643511 · DHKHDL18A</span></div>
 <div><h3>ThS. Trương Vĩnh Linh</h3><span class="s">Giảng viên hướng dẫn</span></div></div>"""),
        box(30, Y_HEAD + 4, 660, f"""<div style="font-size:97pt;line-height:1.05;font-weight:800;letter-spacing:-.02em;white-space:nowrap">
 Trọng số chú ý của một lượt đọc<br>giúp <span style="color:{c2}">phát hiện ảo giác</span><br>và <span style="color:{c3}">tìm ra câu bằng chứng</span></div>
 <p style="font-size:33pt;margin-top:3mm">ViHalluLens kiểm tra câu trả lời của hệ RAG tiếng Việt ngay trong nội bộ tổ chức.</p>""", f"color:{c1}"),
        box(30, Y_PROB, 262, f"""<h2 style="font-size:37pt;white-space:nowrap">RAG giảm nhưng không loại bỏ ảo giác</h2>
 <p style="margin-top:3mm;font-size:30pt">RAG đưa tài liệu cho mô hình trả lời, nhưng câu trả lời vẫn có thể <b style="color:{AMBD}">mâu&nbsp;thuẫn</b> với tài liệu hoặc <b style="color:{RED}">thêm thông tin</b> tài liệu không có. Dữ liệu nội bộ thì phải kiểm tra tại chỗ.</p>"""),
        box(308, Y_PROB + 1, 503, questions(503)),
        box(30, Y_METH + 7, 781, "<h2>Đề xuất: chunk-aware lookback ratio, đo bằng năm đặc trưng</h2>"),
        box(611, Y_METH + 8, 200, "Cột cao: câu được chú ý nhiều.<br>Số liệu của hình là ví dụ minh họa.",
            "text-align:right;font-size:24pt;line-height:1.25;font-weight:600"),
        box(250, y_pipe - 3, 200, "<h3 style='font-size:34pt'>Đọc một lượt,<br>chỉ huấn luyện 579 tham số</h3>"),
        box(690, y_pipe + 18, 121, f"""<h3 style='font-size:34pt'>Forward hook giữ bộ nhớ dưới 16 GB</h3>
 <p class="s" style="margin-top:3mm">Lấy đặc trưng ở từng lớp rồi bỏ ma trận chú ý. <span style="color:{BLUE};font-weight:700">Vạch xanh: GPU 16 GB.</span></p>"""),
        box(30, Y_RES, 781, """<div style="display:flex;justify-content:space-between;align-items:baseline"><h2>Kết quả</h2>
 <span style="font-weight:600;font-size:28pt">4 bộ dữ liệu tiếng Việt · 71.520 mẫu · 19 thí nghiệm · 4 mô hình đọc</span></div>"""),
        box(493, Y_RES + 23, cw, f"""<h3 style="font-size:30pt;white-space:nowrap;margin-bottom:2mm">Tương đương PhoBERT với 579 tham số huấn luyện</h3>{chart_f1()}
 <p style="font-size:24pt;line-height:1.2;margin-top:2mm;white-space:nowrap">XLM-R còn đọc nhanh hơn. Cùng 300 mẫu: Gemini 0,753, chunk-aware 0,737.</p>""",
            f"height:114mm;{card}"),
        box(493, Y_RES + 143, cw, f"""<h3 style="font-size:30pt;white-space:nowrap;margin-bottom:2.5mm">Thay câu bằng chứng, chú ý phân tán hơn</h3>{chart_intervene()}
 <p style="font-size:24pt;line-height:1.2;margin-top:1.5mm;white-space:nowrap">Tỷ lệ cặp đổi đúng hướng (vạch: 50 %). Mức thay đổi nhỏ: 0,013–0,016.</p>""",
            f"height:80mm;{card}"),
        box(30, Y_LOW, 296, f"""<div style="display:flex;justify-content:space-between;align-items:center"><h3 style="font-size:34pt">Hệ thống ViHalluLens</h3>
 <span class="pill" style="background:{TEAL};width:150mm">Trung thực · điểm rủi ro 0,135</span></div>
 <p style="font-size:24pt;line-height:1.2;margin-top:2mm;white-space:nowrap">“Đại tướng Võ Nguyên Giáp chỉ huy chiến dịch Điện Biên Phủ.”</p>
 <img src="{shot()}" style="width:292mm;margin:2mm 0 1.5mm;display:block">
 <p style="font-size:24pt;line-height:1.2;white-space:nowrap">Tô màu câu được chú ý. Dùng qua Python, REST hoặc Docker.</p>"""),
        box(344, Y_LOW, 232, f"""<h3 style="font-size:34pt;color:{RED}">Thảo luận: chưa đạt như kỳ vọng</h3>
 <div style="display:flex;gap:7mm;margin-top:3mm"><div style="width:88mm;flex:none">{forest(88)}</div>
 <p class="s"><b>H2.</b> Chunk-aware chưa làm tăng macro-F1: cả 8 khoảng tin cậy đều chứa 0.</p></div>
 <p class="s" style="margin-top:1mm"><b>H5.</b> Đổi bộ dữ liệu: ba lớp giảm còn 0,36–0,55, nhị phân đạt 0,63–0,78.</p>"""),
        box(594, Y_LOW, 217, """<h3 style="font-size:34pt">Kết luận</h3>
 <p class="s" style="margin-top:2mm">Chú ý giúp phát hiện ảo giác và chỉ ra căn cứ, với chi phí huấn luyện rất nhỏ.</p>
 <h3 style="font-size:34pt;margin-top:4mm">Hướng phát triển</h3>
 <p class="s" style="margin-top:2mm">Phát hiện theo từng đoạn của câu trả lời; kết hợp chú ý với bộ mã hóa.</p>"""),
        box(30, 1101, 781, plan()),
        box(30, 1130, 781, f"""<div style="display:grid;grid-template-columns:1fr 172mm 36mm;column-gap:14mm;padding-top:3.5mm;border-top:1mm solid {INK}">
 <div style="font-size:22pt;line-height:1.32"><b>Tài liệu tham khảo chính.</b> [3] Chuang và cộng sự (2024), Lookback Lens, EMNLP. [14] Li và cộng sự (2026), ARC-JSD, ICLR. [16] Nguyen và cộng sự (2026), ViHallu. [17] Nguyen, Nguyen (2020), PhoBERT. [5] Conneau và cộng sự (2020), XLM-R. [19] Qwen Team (2024), Qwen2.5.<br><b>Mã nguồn:</b> github.com/wsunicorn/vihallulens (mã QR bên phải).</div>
 <div style="font-size:26pt;line-height:1.35"><b>Liên hệ: Nguyễn Ngọc Lân</b><br>{phone}<br>{lh['email']}</div>
 <div style="width:36mm;height:36mm">{qr.getvalue().decode()}</div></div>"""),
    ]
    page = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 841 1189" style="position:absolute;left:0;top:0;'
            f'width:841mm;height:1189mm">{"".join(g)}</svg>')
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>{TITLE}</title><style>{faces}{css}</style>'
            f'</head><body>{page}{"".join(parts)}</body></html>')


def main():
    page_html = HERE / "poster.html"
    page_html.write_text(html(), "utf8")
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        pg = br.new_page()
        pg.goto(page_html.as_uri())
        pg.evaluate("document.fonts.ready")
        raw = pg.pdf(width="841mm", height="1189mm", print_background=True, prefer_css_page_size=True)
        br.close()
    rd, wr = PdfReader(io.BytesIO(raw)), PdfWriter()
    assert len(rd.pages) == 1, f"{len(rd.pages)} pages"
    wr.add_page(rd.pages[0])
    wr.metadata = {"/Title": TITLE, "/Author": "Nguyễn Ngọc Lân, Nguyễn Tấn Minh", "/Producer": "",
                   "/Creator": ""}
    with open(OUT, "wb") as f:
        wr.write(f)
    print(OUT, round(OUT.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
