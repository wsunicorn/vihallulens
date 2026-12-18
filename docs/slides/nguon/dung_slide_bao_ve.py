"""Build the defence deck (18 pages and 7 backup pages) on the glass background, wording from the 23-page review deck.

    uv run --no-project --with python-pptx==1.0.2 --with cairosvg==2.7.1 --with pillow --with pywin32 \\
        python docs/slides/nguon/dung_slide_bao_ve.py [--pdf] [--out path.pptx]

3D pictures come from hinh3d/ (dung_hinh.py), backgrounds from nen/ (dung_nen.py). Every word and number is native text;
numbers of the results are read from results/. The PPTX and PDF stay out of git.
"""
# ruff: noqa: E501
import csv
import io
import json
import re
import sys
from pathlib import Path

import cairosvg
from lxml import etree
from PIL import Image, ImageDraw, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "docs" / "slides" / "nguon"
HINH = SRC / "hinh3d" / "hinh"
POS = json.loads((HINH / "vi_tri.json").read_text("utf8"))
LOGO = ROOT / "docs" / "media" / "logo_iuh.png"
OUT = ROOT / "docs" / "slides" / "slide_bao_ve.pptx"

FONT = "Times New Roman"
INK, MUTED, RULE, CREAM, WHITE = "18202E", "4A5262", "D9D3C7", "F7F5EF", "FFFFFF"
NAVY, GOLD, TEAL, AMBER, RED, GREEN = "153898", "F2B200", "0F7C7C", "B86E00", "C0412D", "2F8A55"
TEALS, AMBERS, REDS, NAVYS = "D7ECEA", "F6E6CC", "F6DDD7", "E3E8F6"
CHAPTERS = ["Giới thiệu", "Cơ sở lý thuyết", "Dữ liệu", "Phương pháp", "Hệ thống", "Thực nghiệm", "Thảo luận", "Kết luận"]
TOTAL = 18
L, C, R = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
TOP, MID = MSO_ANCHOR.TOP, MSO_ANCHOR.MIDDLE

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def rgb(h):
    return RGBColor.from_string(h)


def no_style(s):
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)


def box(sh, x, y, w, h, fill=None, line=None, lw=1.0, r=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = sh.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    no_style(s)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.5, r / max(0.01, min(w, h)))
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb, s.line.width = rgb(line), Pt(lw)
    else:
        s.line.fill.background()
    return s


def rect(sh, x, y, w, h, fill):
    return box(sh, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE)


def _run(p, t, size, color, bold, italic):
    for k, part in enumerate(re.split(r"\*\*", t)):
        if not part:
            continue
        r = p.add_run()
        r.text = part
        f = r.font
        f.size, f.bold, f.italic, f.name = Pt(size), bold or k % 2 == 1, italic, FONT
        f.color.rgb = rgb(color)


def text(sh, x, y, w, h, paras, size=16, color=INK, bold=False, align=L, anchor=TOP, italic=False, after=0, spacing=None):
    tb = sh.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate([paras] if isinstance(paras, str) else paras):
        o = dict(size=size, color=color, bold=bold, align=align, italic=italic, after=after)
        if isinstance(it, tuple):
            it, extra = it
            o.update(extra)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.space_after = o["align"], Pt(o["after"])
        if spacing:
            p.line_spacing = spacing
        _run(p, it, o["size"], o["color"], o["bold"], o["italic"])
    return tb


def line(sh, x1, y1, x2, y2, color=MUTED, w=1.25, head=False):
    c = sh.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    no_style(c)
    c.line.color.rgb, c.line.width = rgb(color), Pt(w)
    if head:
        etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd")).set("type", "triangle")
    return c


def picture(sh, src, x, y, w=None, h=None):
    if isinstance(src, Image.Image):
        buf = io.BytesIO()
        src.save(buf, "PNG" if src.mode == "RGBA" else "JPEG", quality=90)
        buf.seek(0)
        src = buf
    return sh.add_picture(src, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def icon(sh, name, x, y, s, color):
    svg = (SRC / "icons" / f"{name}.svg").read_text("utf8").replace("currentColor", f"#{color}")
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=192, output_height=192)
    return sh.add_picture(io.BytesIO(png), Inches(x), Inches(y), Inches(s), Inches(s))


def scene(sh, name, group=0):
    """A rendered 3D group at its place on the 1920 x 1080 page (144 px per inch)."""
    b = POS[name]["boxes"][group]
    return picture(sh, str(HINH / f"{name}_{group}.png"), b[0] / 144, b[1] / 144, (b[2] - b[0]) / 144)


def anchor(name, key):
    x, y = POS[name]["anchors"][key]
    return x / 144, y / 144


# ------------------------------------------------------------------------------ glass
BG = {}
K = 288  # background pixels per inch (3840 x 2160)


def bg(name):
    if name not in BG:
        BG[name] = Image.open(SRC / "nen" / f"nen_{name}.jpg").convert("RGBA")
    return BG[name]


def frost(sh, name, x, y, w, h, r=0.16, tint=0.58, accent=None):
    """A frosted glass card: the background under it blurred and whitened, a soft shadow, a white rim."""
    im, m = bg(name), 0.24
    X0, Y0 = max(0, round((x - m) * K)), max(0, round((y - m) * K))
    X1, Y1 = min(im.width, round((x + w + m) * K)), min(im.height, round((y + h + m) * K))
    base = im.crop((X0, Y0, X1, Y1))
    bx, by = round(x * K) - X0, round(y * K) - Y0
    box_ = (bx, by, bx + round(w * K), by + round(h * K))
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box_, round(r * K), fill=255)
    sh_a = Image.new("L", base.size, 0)
    ImageDraw.Draw(sh_a).rounded_rectangle((box_[0], box_[1] + 14, box_[2], box_[3] + 14), round(r * K), fill=255)
    sh_a = sh_a.filter(ImageFilter.GaussianBlur(26)).point(lambda v: v * 0.2)
    out = Image.merge("RGBA", (*[Image.new("L", base.size, c) for c in (24, 44, 96)], sh_a))
    fro = Image.blend(base.filter(ImageFilter.GaussianBlur(30)), Image.new("RGBA", base.size, (255, 255, 255, 255)), tint)
    out.paste(fro, (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle(box_, round(r * K), outline=(255, 255, 255, 235), width=4)
    if accent:
        a = tuple(int(accent[i:i + 2], 16) for i in (0, 2, 4))
        top = Image.new("L", base.size, 0)
        ImageDraw.Draw(top).rectangle((box_[0], box_[1], box_[2], box_[1] + 16), fill=255)
        top = Image.composite(top, Image.new("L", base.size, 0), mask)
        out.paste(Image.new("RGBA", base.size, (*a, 255)), (0, 0), top)
    picture(sh, out, X0 / K, Y0 / K, (X1 - X0) / K)


def card(sh, x, y, w, h, accent=None):
    frost(sh, "trang", x, y, w, h, accent=accent)


# ------------------------------------------------------------------------------ page frame
def new_page(chapter=None, n=None, title=None, sub=None, src=None, cover=False):
    """Frame of the review deck: navy bar with progress, chapter navigation, numbered title, source line."""
    s = prs.slides.add_slide(BLANK)
    sh = s.shapes
    picture(sh, str(SRC / "nen" / f"nen_{'bia2' if cover else 'trang'}.jpg"), 0, 0, 13.333)
    if cover:
        return s, sh
    rect(sh, 0, 0, 13.333, 0.07, NAVY)
    rect(sh, 0, 0.07, 13.333 * (n / TOTAL if isinstance(n, int) else 1), 0.04, GOLD)
    picture(sh, str(LOGO), 0.55, 0.2, 1.12)
    text(sh, 1.75, 0.27, 2.8, 0.3, "Báo cáo khóa luận tốt nghiệp", 11, MUTED)
    tb = sh.add_textbox(Inches(4.45), Inches(0.27), Inches(8.33), Inches(0.3))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = R
    for k, c in enumerate(CHAPTERS):
        _run(p, ("   " if k else "") + c, 10.5, NAVY if k == chapter - 1 else "7A8292", k == chapter - 1, False)
    line(sh, 0.55, 0.72, 12.78, 0.72, RULE, 0.75)
    text(sh, 0.55, 0.8, 0.85, 0.62, f"{chapter:02d}", 30, NAVY, True)
    rect(sh, 1.38, 0.88, 0.05, 0.5, GOLD)
    text(sh, 1.55, 0.78, 11.2, 0.5, title, 25, INK, True)
    text(sh, 1.55, 1.27, 11.2, 0.35, sub, 15.5, TEAL)
    line(sh, 0.55, 7.0, 12.78, 7.0, RULE, 0.75)
    text(sh, 0.55, 7.06, 10.8, 0.4, src, 9.5, MUTED)
    text(sh, 11.4, 7.06, 1.38, 0.3, f"{n}/{TOTAL}" if isinstance(n, int) else f"Dự phòng {n[1:]}", 9.5, MUTED, align=R)
    return s, sh



# ------------------------------------------------------------------------------ page 4: gaps, questions, hypotheses
GAPS = [("search", "Khoảng trống về phương pháp", "Chưa tách theo chunk (đoạn ngữ cảnh), chưa đối chiếu câu bằng chứng", TEAL),
        ("scale", "Khoảng trống về đánh giá", "Chưa so sánh cả hiệu năng lẫn chi phí trên cùng dữ liệu", AMBER),
        ("flag", "Khoảng trống về ngôn ngữ", "Tiếng Việt chưa có công trình dùng tín hiệu bên trong mô hình", "6B4FA0")]
QUEST = [["Tách theo chunk có tăng macro-F1?", "Chú ý có tập trung vào câu bằng chứng?"],
         ["So với fine-tune encoder và LLM-as-a-judge, hiệu năng và chi phí ra sao?"],
         ["Chú ý có dùng được cho tiếng Việt?", "– hơn đặc trưng bề mặt bao nhiêu?", "– giữ hiệu năng khi đổi bộ dữ liệu?"]]


def hyp(sh, key, x, y, w, h, color):
    card(sh, x, y, w, h)
    box(sh, x + 0.12, y + (h - 0.4) / 2, 0.4, 0.4, NAVY, r=0.2)
    text(sh, x + 0.12, y + (h - 0.4) / 2, 0.4, 0.4, key, 12.5, WHITE, True, C, MID)
    text(sh, x + 0.64, y, w - 0.78, h, HYP[key], 15, INK, anchor=MID)


def page4():
    _, sh = new_page(1, 5, "Khoảng trống, câu hỏi nghiên cứu và năm giả thuyết",
                     "Ba khoảng trống dẫn tới ba câu hỏi nghiên cứu, cụ thể hóa thành năm giả thuyết kiểm chứng được",
                     "Mục 1.2–1.3, Bảng 1.1 · [3], [16] · dự đoán chính được ghi vào kho mã nguồn trước khi chạy, để tránh diễn giải theo hướng có lợi")
    W, G = 3.95, 0.19
    for k, (ic, head, body, col) in enumerate(GAPS):
        x = 0.55 + k * (W + G)
        card(sh, x, 1.8, W, 1.1, accent=col)
        icon(sh, ic, x + 0.2, 1.95, 0.34, col)
        text(sh, x + 0.66, 1.95, W - 0.8, 0.34, head, 16.5, col, True, anchor=MID)
        text(sh, x + 0.2, 2.36, W - 0.4, 0.5, body, 14.5, INK)
        line(sh, x + W / 2, 2.94, x + W / 2, 3.14, col, 2, True)
        card(sh, x, 3.2, W, 1.25)
        text(sh, x + 0.22, 3.29, W - 0.4, 0.3, f"Câu hỏi {k + 1}", 16.5, col, True)
        text(sh, x + 0.22, 3.62, W - 0.4, 0.8, QUEST[k], 15 if k < 2 else 14, INK)
    x1, x2, x3 = 0.55, 0.55 + W + G, 0.55 + 2 * (W + G)
    for k, x in enumerate((x1, x2, x3)):  # straight arrows only: H1 spans the columns of questions 2 and 3
        line(sh, x + W / 2, 4.49, x + W / 2, 4.68, GAPS[k][3], 2, True)
    for j, key in enumerate(["H2", "H3", "H4"]):
        hyp(sh, key, x1, 4.74 + j * 0.7, W, 0.62, TEAL)
    hyp(sh, "H1", x2, 4.74, 2 * W + G, 0.62, AMBER)
    hyp(sh, "H5", x3, 5.44, W, 1.32, "6B4FA0")
    box(sh, x2, 5.44, W, 1.32, None, "9AA6BD", 1, r=0.1).line.dash_style = 4
    icon(sh, "scale", x2 + 0.2, 5.6, 0.34, AMBER)
    text(sh, x2 + 0.66, 5.56, W - 0.85, 1.1, [("Chi phí không đặt giả thuyết", dict(bold=True, color=AMBER)),
                                            "Thời gian, bộ nhớ, số tham số được đo và so sánh trực tiếp (E11)"], 15, INK)




# ============================================================================== round 2 pages
VIOLET = "6B4FA0"
CAU = ["Vịnh Hạ Long nằm ở tỉnh Quảng Ninh.", "Vịnh gồm 1.969 hòn đảo lớn nhỏ.", "UNESCO công nhận là Di sản thế giới năm 1994.",
       "Năm 2000, vịnh được công nhận lần hai."]
HYP = {"H1": "Lookback ratio gộp tốt hơn đặc trưng bề mặt, tương đương encoder fine-tuned",
       "H2": "Chia theo chunk làm tăng macro-F1, tăng nhiều hơn khi ngữ cảnh dài",
       "H3": "Chú ý tập trung vào câu bằng chứng",
       "H4": "Thay câu bằng chứng thì chú ý phân tán hơn",
       "H5": "Giữ hiệu năng khi chuyển sang bộ dữ liệu khác"}
VERD = {"ok": ("Được ủng hộ", GREEN), "no": ("Không được ủng hộ", RED), "dir": ("Ủng hộ về hướng", "9A6A00"),
        "part": ("Ủng hộ một phần", "9A6A00")}


def mix(a, b, t):
    pa, pb = [int(a[i:i + 2], 16) for i in (0, 2, 4)], [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def vn(v, d=3):
    return f"{v:.{d}f}".replace(".", ",")


def sgn(v, d=3):
    return ("+" if v > 0 else "−") + vn(abs(v), d)


def pill(sh, x, y, w, h, label, fill, size=12.5):
    box(sh, x, y, w, h, fill, r=h / 2)
    text(sh, x, y, w, h, label, size, WHITE, True, C, MID)


def hyp_inline(sh, x, key, verdict, tw, y=1.27, size=13.5):
    """Hypothesis badge, its text and the verdict pill on one line; tw is the width kept for the text."""
    box(sh, x, y, 0.36, 0.36, NAVY, r=0.18)
    text(sh, x, y, 0.36, 0.36, key, 11.5, WHITE, True, C, MID)
    text(sh, x + 0.46, y, tw, 0.36, HYP[key], size, INK, anchor=MID)
    lab, col = VERD[verdict]
    pill(sh, x + 0.5 + tw, y + 0.02, 1.5, 0.32, lab, col, 11)


def hyp_line(sh, key, verdict, y=1.27, x=1.55):
    box(sh, x, y, 0.36, 0.36, NAVY, r=0.18)
    text(sh, x, y, 0.36, 0.36, key, 11.5, WHITE, True, C, MID)
    lab, col = VERD[verdict]
    pill(sh, x + 0.46, y + 0.02, 1.75, 0.32, lab, col, 12)
    text(sh, x + 2.33, y, 8.5, 0.36, HYP[key], 15.5, INK, anchor=MID)


# ------------------------------------------------------------------------------ page 7, flat bars
ROWS = [("Trung thực", TEAL, "“UNESCO công nhận vịnh là Di sản thiên nhiên thế giới năm 1994.”", "Tập trung vào câu 3", "câu làm căn cứ", [6, 9, 71, 14]),
        ("Ảo giác nội tại", AMBER, "“UNESCO công nhận vịnh là Di sản thiên nhiên thế giới năm 2000.”", "Tập trung vào câu 4", "mâu thuẫn với câu 3", [5, 8, 29, 58]),
        ("Ảo giác ngoại lai", RED, "“Vịnh Hạ Long mỗi năm đón hơn bảy triệu lượt khách.”", "Phân tán trên cả bốn câu", "không câu nào làm căn cứ", [24, 27, 26, 23])]


def page7():
    _, sh = new_page(4, 8, "Phương pháp đề xuất: chunk-aware lookback ratio",
                     "Lookback Lens gộp cả tài liệu thành một khối; tách theo từng chunk để biết chú ý tập trung vào đâu",
                     "Mục 2.3.2, 4.4, Hình 2.1 · mở rộng từ [3] · số trên hình là ví dụ minh họa nguyên lý")
    text(sh, 0.55, 1.78, 0.95, 0.6, "Tài liệu", 15, TEAL, True, anchor=MID)
    for k, t in enumerate(CAU):
        x = 1.5 + k * 2.83
        card(sh, x, 1.75, 2.71, 0.66)
        if k == 2:
            box(sh, x + 0.03, 1.78, 2.65, 0.6, TEALS, r=0.13)
        text(sh, x + 0.14, 1.75, 2.5, 0.66, f"**Câu {k + 1}**  {t}", 12.5, INK, anchor=MID)
    text(sh, 0.55, 2.46, 3.7, 0.3, "Câu trả lời", 13, MUTED, True)
    text(sh, 4.45, 2.46, 2.4, 0.3, "Lookback Lens: cả tài liệu", 13, MUTED, True)
    text(sh, 7.0, 2.46, 3.2, 0.3, "Chunk-aware: chú ý theo từng câu", 13, MUTED, True)
    unit = 0.66 / 71  # inches per percent, the same for every row
    for i, (lab, col, quote, v1, v2, vals) in enumerate(ROWS):
        y = 2.9 + i * 1.2
        card(sh, 0.55, y, 12.23, 1.12)
        pill(sh, 0.78, y + 0.12, 1.9, 0.34, lab, col, 13)
        text(sh, 0.78, y + 0.5, 3.5, 0.62, quote, 13.5, INK, italic=True)
        box(sh, 4.45, y + 0.47, 1.6, 0.22, "E3E7EC", r=0.04)
        box(sh, 4.45, y + 0.47, 1.6 * 0.62, 0.22, TEAL, r=0.04)
        text(sh, 6.12, y + 0.39, 0.75, 0.38, "62 %", 15, INK, True, anchor=MID)
        base = y + 0.9
        line(sh, 7.0, base, 9.7, base, "B8C0CC", 1)
        top = max(vals)
        for k, v in enumerate(vals):
            x, h = 7.1 + k * 0.66, v * unit
            hot = v == top and i < 2
            rect(sh, x, base - h, 0.46, h, col if hot else mix(col, "FFFFFF", 0.55 if i == 2 else 0.7))
            text(sh, x - 0.15, base - h - 0.25, 0.76, 0.24, f"{v} %", 12, col if hot else INK, hot, C)
            text(sh, x - 0.15, base + 0.01, 0.76, 0.2, f"câu {k + 1}", 9.5, MUTED, align=C)
        text(sh, 10.05, y + 0.25, 2.6, 0.75, [(v1, dict(bold=True, color=col, size=14.5)), (v2, dict(size=13.5))])
    text(sh, 0.55, 6.66, 12.23, 0.3, "**Lookback Lens:** cả ba câu trả lời cùng 62 %, không phân biệt được.   **Chunk-aware:** cho biết chú ý tập trung vào câu nào, hay phân tán.", 13.5, INK)


# ------------------------------------------------------------------------------ page 9, pipeline and forward hook
def scene_fit(sh, name, group, top, scale, cx=960):
    """Place a rendered group scaled about the page centre line; return a map from page px to inches."""
    b = POS[name]["boxes"][group]
    f = lambda px, py: ((cx + (px - cx) * scale) / 144, top + (py - b[1]) * scale / 144)  # noqa: E731
    x0, y0 = f(b[0], b[1])
    picture(sh, str(HINH / f"{name}_{group}.png"), x0, y0, (b[2] - b[0]) * scale / 144)
    return f


def page9():
    _, sh = new_page(4, 10, "Quy trình phát hiện và cách trích xuất chú ý tiết kiệm bộ nhớ",
                     "Đặc trưng được tính ngay tại từng lớp rồi giải phóng attention matrix: bộ nhớ cao nhất 8,4 GB trên GPU 16 GB",
                     "Mục 4.1, 4.2, 4.7, 4.8, Bảng 2.2 · [19], [6] · 26,3 GB là phép tính; 8,4 GB (8.428 MB) đo trên GPU Tesla T4 ở 4.096 token")
    card(sh, 0.55, 1.72, 12.23, 2.5)
    f = scene_fit(sh, "m_quy", 0, 1.84, 0.8)
    hx, hy = f(*POS["m_quy"]["anchors"]["hook"])
    text(sh, hx + 0.06, hy - 0.28, 1.4, 0.26, "forward hook", 12, AMBER, True)
    for a, b in ((400, 625), (915, 1085), (1335, 1525)):  # flat arrows between the icons, scene px
        (xa, ya), (xb, _) = f(a, 415), f(b, 415)
        line(sh, xa, ya, xb, ya, "8C98B0", 2.5, True)
    steps = [("Tạo đầu vào", "Tài liệu, câu hỏi, câu trả lời theo mẫu prompt cố định"),
             ("Một forward pass", "Qwen2.5-7B 4-bit, giữ nguyên; 27 lớp × 28 head"),
             ("192 đặc trưng", "32 attention head (chọn trên tập dev) × 6 giá trị"),
             ("Hồi quy logistic", "Ba lớp nhãn và điểm rủi ro; 579 tham số")]
    for k, (head, body) in enumerate(steps):
        x = 1.6 + k * 2.65
        box(sh, x, 3.36, 0.3, 0.3, NAVY, r=0.15)
        text(sh, x, 3.36, 0.3, 0.3, str(k + 1), 12, WHITE, True, C, MID)
        text(sh, x + 0.4, 3.33, 2.1, 0.34, head, 15, INK, True, anchor=MID)
        text(sh, x, 3.7, 2.55, 0.45, body, 12.5, MUTED)
    # memory, flat bars on one scale from zero
    card(sh, 0.55, 4.36, 6.75, 2.52)
    text(sh, 0.75, 4.44, 6.4, 0.32, "Bộ nhớ GPU khi đọc 4.096 token (Qwen2.5-7B)", 14.5, INK, True)
    X0, U = 2.6, 0.16  # inches per GB
    gx = lambda gb: X0 + gb * U  # noqa: E731
    for gb in (0, 8, 16, 24):
        line(sh, gx(gb), 5.05, gx(gb), 6.3, "D3D9E2", 0.75)
        text(sh, gx(gb) - 0.3, 6.31, 0.6, 0.22, f"{gb} GB", 10, MUTED, align=C)
    text(sh, 0.75, 5.12, 1.8, 0.5, [("Lưu cả 28 lớp", dict(bold=True, size=13)), ("chỉ attention matrix", dict(size=11, color=MUTED))])
    rect(sh, X0, 5.16, 26.3 * U, 0.38, mix(RED, "FFFFFF", 0.15))
    text(sh, X0, 5.16, 26.3 * U - 0.1, 0.38, "26,3 GB · tính toán", 13, WHITE, True, R, MID)
    text(sh, 0.75, 5.75, 1.8, 0.5, [("Dùng forward hook", dict(bold=True, size=13)), ("toàn bộ, đo trên T4", dict(size=11, color=MUTED))])
    rect(sh, X0, 5.79, 5.3 * U, 0.38, "3A5BB8")
    rect(sh, gx(5.3), 5.79, 3.1 * U, 0.38, TEAL)
    text(sh, gx(8.4) + 0.08, 5.79, 1.3, 0.38, "8,4 GB · đo", 13, TEAL, True, anchor=MID)
    text(sh, X0, 5.79, 5.3 * U, 0.38, "trọng số", 10, WHITE, align=C, anchor=MID)
    line(sh, gx(16), 4.92, gx(16), 6.3, NAVY, 1.75)
    text(sh, gx(16) + 0.06, 4.84, 2.0, 0.26, "Giới hạn GPU 16 GB", 11.5, NAVY, True)
    text(sh, 0.75, 6.55, 6.4, 0.28, "Cùng thang đo, từ 0. Phần xanh đậm là 5,3 GB trọng số; cột trên chưa tính phần này.", 11, MUTED)
    # forward hook, flat diagram
    card(sh, 7.48, 4.36, 5.3, 2.52)
    text(sh, 7.68, 4.44, 5.0, 0.32, "Forward hook: tính đặc trưng ngay tại từng lớp", 14.5, TEAL, True)
    for k, (lab, fill) in enumerate([("Lớp n − 1", WHITE), ("Lớp n", NAVY), ("Lớp n + 1", WHITE)]):
        box(sh, 7.72, 5.0 + k * 0.46, 1.1, 0.36, fill, "9AA6BD", 0.75, r=0.06)
        text(sh, 7.72, 5.0 + k * 0.46, 1.1, 0.36, lab, 12, WHITE if fill == NAVY else INK, fill == NAVY, C, MID)
    line(sh, 8.82, 5.64, 9.1, 5.64, NAVY, 1.5, True)
    for r_ in range(5):
        for c_ in range(5):
            v = ((r_ * 3 + c_ * 7) % 10) / 10
            rect(sh, 9.15 + c_ * 0.11, 5.37 + r_ * 0.11, 0.1, 0.1, mix("D7ECEA", TEAL, v * (c_ <= r_)))
    text(sh, 8.9, 5.96, 1.1, 0.22, "attention matrix", 10, MUTED, align=C)
    box(sh, 9.32, 4.98, 0.26, 0.26, RED, r=0.13)
    text(sh, 9.32, 4.98, 0.26, 0.26, "✕", 11, WHITE, True, C, MID)
    text(sh, 9.64, 4.96, 3.0, 0.3, "Giải phóng ngay, trước lớp n + 1", 12, RED, True, anchor=MID)
    line(sh, 9.45, 5.25, 9.45, 5.35, RED, 1.25)
    line(sh, 9.76, 5.64, 10.3, 5.64, AMBER, 1.75, True)
    text(sh, 9.72, 5.68, 0.62, 0.25, "hook", 11, AMBER, True, C)
    box(sh, 10.36, 5.33, 1.0, 0.62, WHITE, TEAL, 1, r=0.06)
    text(sh, 10.36, 5.33, 1.0, 0.62, "6 giá trị mỗi head", 11, INK, align=C, anchor=MID)
    line(sh, 11.36, 5.64, 11.62, 5.64, TEAL, 1.5, True)
    box(sh, 11.66, 5.33, 0.92, 0.62, TEAL, r=0.06)
    text(sh, 11.66, 5.33, 0.92, 0.62, "Bảng đặc trưng", 11, WHITE, True, C, MID)
    text(sh, 7.68, 6.5, 5.0, 0.3, "Mỗi lúc chỉ giữ ma trận của một lớp", 13, INK, italic=True, align=C)


# ------------------------------------------------------------------------------ page 11, classification results
def load_results():
    rows = {r["run_name"]: r for r in csv.DictReader(open(ROOT / "results" / "tradeoff.csv", encoding="utf8"))}
    pairs = {q["name"]: q for q in json.loads((ROOT / "results" / "paired_tests.json").read_text("utf8"))["others"]}
    return rows, pairs


def page11():
    rows, pairs = load_results()
    _, sh = new_page(6, 12, "Kết quả phân loại trên ViHallu", "",
                     "Bảng 6.1, Hình 6.1, Bảng E.6 · tập test ViHallu 700 mẫu; Gemini chấm 300 trong 700 mẫu, so sánh với Gemini chỉ trên 300 mẫu đó")
    hyp_line(sh, "H1", "ok")
    card(sh, 0.55, 1.85, 7.85, 5.0)
    text(sh, 0.78, 1.95, 7.4, 0.32, "Macro-F1 ba lớp và khoảng tin cậy 95 %", 15, INK, True)
    meth = [("Đặc trưng bề mặt", "9 tham số huấn luyện", "e01_surface_baseline", "7A8292"),
            ("PhoBERT fine-tuned", "369 triệu tham số huấn luyện", "e09_phobert", AMBER),
            ("XLM-R fine-tuned", "560 triệu tham số huấn luyện", "e09_xlmr", AMBER),
            ("Gemini · LLM-as-a-judge", "0 tham số huấn luyện · 300 mẫu", "e10_gemini_judge_full", VIOLET),
            ("Lookback Lens", "2.271 tham số huấn luyện", "e02_lookback_lens", TEAL),
            ("Chunk-aware", "579 tham số huấn luyện", "e03_chunk_aware", TEAL)]
    X0, X1, V0, V1 = 3.6, 7.75, 0.60, 0.85
    px = lambda v: X0 + (v - V0) / (V1 - V0) * (X1 - X0)  # noqa: E731
    top, step = 2.4, 0.58
    box(sh, 0.68, top + 5 * step - 0.04, 7.6, 0.6, TEALS, r=0.06)
    for k in range(6):
        v = V0 + k * 0.05
        line(sh, px(v), top - 0.05, px(v), top + 6 * step - 0.05, "D3D9E2", 0.75)
        text(sh, px(v) - 0.35, top + 6 * step - 0.02, 0.7, 0.25, vn(v, 2), 11, MUTED, align=C)
    text(sh, X0 - 0.3, top + 6 * step + 0.2, X1 - X0 + 0.6, 0.26, "Macro-F1 (trục bắt đầu từ 0,60; dự đoán ngẫu nhiên ≈ 0,33)", 11, MUTED, align=C)
    text(sh, 0.8, 6.47, 7.45, 0.28, "Hai hướng chú ý chỉ huấn luyện hồi quy logistic; Qwen2.5-7B giữ nguyên (chi phí chạy ở trang 15)", 12, TEAL, italic=True)
    for k, (name, par, run, col) in enumerate(meth):
        r_ = rows[run]
        v, lo, hi = float(r_["macro_f1"]), float(r_["macro_f1_lo"]), float(r_["macro_f1_hi"])
        y = top + k * step
        text(sh, 0.8, y, 2.75, 0.28, name, 14, INK, True)
        text(sh, 0.8, y + 0.27, 2.75, 0.24, par, 11.5, MUTED)
        cy = y + 0.24
        line(sh, px(lo), cy, px(hi), cy, col, 2)
        for e in (lo, hi):
            line(sh, px(e), cy - 0.08, px(e), cy + 0.08, col, 2)
        box(sh, px(v) - 0.08, cy - 0.08, 0.16, 0.16, col, r=0.08)
        text(sh, px(hi) + 0.08, cy - 0.15, 0.7, 0.3, vn(v), 13, col if col != "7A8292" else INK, True, anchor=MID)
    # same-sample differences
    card(sh, 8.58, 1.85, 4.2, 5.0)
    text(sh, 8.8, 1.95, 3.8, 0.32, "So sánh trên cùng các mẫu", 15, INK, True)
    text(sh, 8.8, 2.27, 3.8, 0.26, "Hiệu macro-F1 và khoảng tin cậy 95 %", 11.5, MUTED)
    diffs = [("Chunk-aware so với PhoBERT", "PhoBERT − chunk-aware"), ("Chunk-aware so với XLM-R", "XLM-R − chunk-aware"),
             ("Lookback Lens so với XLM-R", "XLM-R − lookback gộp"), ("Chunk-aware so với Gemini", "Gemini tiêu chí đầy đủ − chunk-aware")]
    D0, D1, W0, W1 = 8.85, 12.5, -0.08, 0.08
    dx = lambda v: D0 + (v - W0) / (W1 - W0) * (D1 - D0)  # noqa: E731
    for k, (lab, key) in enumerate(diffs):
        q = pairs[key]
        d, lo, hi = -q["delta"], -q["hi"], -q["lo"]
        y = 2.7 + k * 0.85
        col = RED if hi < 0 else TEAL
        text(sh, 8.8, y, 3.0, 0.28, lab, 13, INK)
        text(sh, 11.7, y, 0.9, 0.28, sgn(d), 13, col, True, align=R)
        cy = y + 0.48
        line(sh, D0, cy, D1, cy, "E3E7EC", 1)
        line(sh, dx(0), cy - 0.17, dx(0), cy + 0.17, MUTED, 1)
        line(sh, dx(lo), cy, dx(hi), cy, col, 2)
        box(sh, dx(d) - 0.07, cy - 0.07, 0.14, 0.14, col, r=0.07)
    text(sh, D0 - 0.1, 6.02, D1 - D0 + 0.2, 0.25, "← thấp hơn          0          cao hơn →", 11, MUTED, align=C)
    text(sh, 8.8, 6.3, 3.9, 0.5, [("**Chứa 0:** chưa có khác biệt có ý nghĩa thống kê", dict(color=TEAL)),
                                  ("**Nằm trọn dưới 0:** thấp hơn", dict(color=RED))], 11.5)


# ------------------------------------------------------------------------------ page 12, evidence sentences
def hbar(sh, x, y, w, h, v, col, track="E3E7EC"):
    box(sh, x, y, w, h, track, r=0.04)
    box(sh, x, y, max(w * v, 0.04), h, col, r=0.04)


def page12():
    _, sh = new_page(6, 13, "Chú ý có tập trung vào đúng câu bằng chứng không?", "",
                     "Bảng 6.2, Hình 6.2, 6.9, mục 6.5, 6.14.1 · head tốt nhất: cao nhất trong 756 head trên cùng tập; đo lặp lại trên ViWikiFC được 85,3 % và 32,9 % · ARC-JSD [14] · [9], [28]")
    hyp_line(sh, "H3", "ok")
    card(sh, 0.55, 1.85, 6.0, 5.0)
    text(sh, 0.78, 1.95, 5.6, 0.32, "Tỷ lệ chọn đúng câu bằng chứng", 15, INK, True)
    text(sh, 0.78, 2.27, 5.6, 0.26, "ISE-DSC01, 2.376 mẫu, trung bình 22,6 câu mỗi tài liệu", 11.5, MUTED)
    text(sh, 0.78, 2.7, 5.6, 0.55, "Đúng khi câu nhận chú ý cao nhất là câu bằng chứng do người gán nhãn chỉ ra", 13.5, INK)
    for k, (lab, v, col) in enumerate([("Head tốt nhất", 0.878, TEAL), ("Trung bình 756 head", 0.332, "5FA8A5"), ("Chọn ngẫu nhiên", 0.061, "7A8292")]):
        y = 3.48 + k * 0.56
        text(sh, 0.78, y, 1.9, 0.36, lab, 13.5, INK, k == 0, anchor=MID)
        hbar(sh, 2.72, y + 0.06, 2.9, 0.24, v, col)
        text(sh, 5.68, y, 0.8, 0.36, f"{vn(v * 100, 1)} %", 14, col, True, anchor=MID)
    for k, (big, small) in enumerate([("×14,3", "head tốt nhất so với chọn ngẫu nhiên"), ("×5,4", "trung bình 756 head so với chọn ngẫu nhiên")]):
        x = 0.78 + k * 2.85
        box(sh, x, 5.3, 2.7, 1.35, "F1F5F8", r=0.08)
        text(sh, x, 5.36, 2.7, 0.6, big, 28, TEAL, True, C, MID)
        text(sh, x + 0.15, 5.95, 2.4, 0.6, small, 12, MUTED, align=C)
    # against context ablation
    card(sh, 6.73, 1.85, 6.05, 5.0)
    text(sh, 6.95, 1.95, 5.6, 0.32, "So với context ablation (ARC-JSD)", 15, INK, True)
    text(sh, 6.95, 2.27, 5.6, 0.26, "Cùng 300 mẫu ViWikiFC; head được chọn trên 1.536 mẫu khác", 11.5, MUTED)
    blocks = [("Dùng chú ý · head tốt nhất", "Một forward pass qua tài liệu và câu trả lời; chọn chunk nhận nhiều chú ý nhất", 1, "1", 0.850, TEAL),
              ("Context ablation · ARC-JSD", "Bỏ lần lượt từng chunk, mỗi lần chạy lại; chọn chunk làm câu trả lời thay đổi nhiều nhất", 10.9, "≈ 10,9", 0.733, AMBER)]
    for k, (head, how, n, nlab, acc, col) in enumerate(blocks):
        y = 2.75 + k * 2.0
        text(sh, 6.95, y, 5.6, 0.3, head, 14.5, col, True)
        text(sh, 6.95, y + 0.32, 5.6, 0.5, how, 12, INK)
        text(sh, 6.95, y + 0.86, 2.2, 0.3, "Số forward pass mỗi mẫu", 11.5, MUTED, anchor=MID)
        for j in range(11):
            f = min(1.0, max(0.0, n - j))
            if f > 0:
                rect(sh, 9.2 + j * 0.25, y + 0.92, 0.19 * f, 0.19, col)
        text(sh, 9.2 + (1 if n == 1 else 11) * 0.25 + 0.05, y + 0.86, 0.8, 0.3, nlab, 13, col, True, anchor=MID)
        text(sh, 6.95, y + 1.24, 2.2, 0.3, "Tỷ lệ chọn đúng chunk", 11.5, MUTED, anchor=MID)
        hbar(sh, 9.2, y + 1.3, 2.6, 0.22, acc, col)
        text(sh, 11.85, y + 1.21, 0.85, 0.36, f"{vn(acc * 100, 1)} %", 14, col, True, anchor=MID)


# ------------------------------------------------------------------------------ page 16, conclusion
def page16():
    _, sh = new_page(8, 17, "Kết luận: kiểm định năm giả thuyết",
                     "H1, H3 được ủng hộ; H4 được ủng hộ về hướng; H5 được ủng hộ một phần; H2 không được ủng hộ",
                     "Bảng 1.1, 7.1, mục 7.5, 8.1–8.3 · các dự đoán chính được ghi vào kho mã nguồn trước khi chạy thí nghiệm")
    card(sh, 0.55, 1.75, 12.23, 3.05)
    text(sh, 0.8, 1.83, 5.0, 0.26, "Giả thuyết", 12, MUTED, True)
    text(sh, 6.95, 1.83, 3.8, 0.26, "Kết quả làm căn cứ", 12, MUTED, True)
    text(sh, 10.95, 1.83, 1.7, 0.26, "Kết luận", 12, MUTED, True, C)
    rows = [("H1", "0,745 so với 0,656; tương đương PhoBERT (0,749), thấp hơn XLM-R 0,031", "ok"),
            ("H2", "Cả tám khoảng tin cậy chứa 0", "no"),
            ("H3", "87,8 %, gấp 14,3 lần ngẫu nhiên", "ok"),
            ("H4", "4/4 đặc trưng đúng hướng; thay đổi nhỏ", "dir"),
            ("H5", "Macro-F1 ba lớp giảm mạnh; nhị phân 0,63–0,78", "part")]
    for k, (key, ev, vd) in enumerate(rows):
        y = 2.12 + k * 0.52
        if k:
            line(sh, 0.8, y - 0.02, 12.55, y - 0.02, "DDE2EA", 0.75)
        box(sh, 0.8, y + 0.06, 0.36, 0.36, NAVY, r=0.18)
        text(sh, 0.8, y + 0.06, 0.36, 0.36, key, 11.5, WHITE, True, C, MID)
        text(sh, 1.3, y, 5.5, 0.5, HYP[key], 14.5, INK, anchor=MID)
        text(sh, 6.95, y, 3.9, 0.5, ev, 13, INK, anchor=MID)
        lab, col = VERD[vd]
        pill(sh, 10.95, y + 0.07, 1.7, 0.34, lab, col, 11.5)
    # what was achieved comes first, so the page does not end on the limits only
    W = (12.23 - 2 * 0.17) / 3
    for k, (head_, ic, col, items) in enumerate([
            ("Đạt được", "circle-check", GREEN, ["Chạy trên một GPU 16 GB, không gửi dữ liệu ra ngoài",
                                                  "Tương đương PhoBERT với 579 tham số huấn luyện",
                                                  "Thư viện Python, REST API, Docker"]),
            ("Hạn chế", "triangle-alert", RED, ["Chunk-aware không làm tăng macro-F1", "Chuyển bộ dữ liệu: ba lớp giảm mạnh",
                                                 "Chưa chỉ ra vị trí ảo giác trong câu trả lời", "Tự kiểm tra: mới đo thời gian"]),
            ("Hướng phát triển", "rocket", TEAL, ["Phát hiện ảo giác theo từng mệnh đề", "Kết hợp chú ý với encoder fine-tuned",
                                                   "Chỉ tính chú ý của câu trả lời, để xử lý tài liệu dài hơn"])]):
        x = 0.55 + k * (W + 0.17)
        card(sh, x, 4.95, W, 1.93, accent=col)
        icon(sh, ic, x + 0.2, 5.06, 0.32, col)
        text(sh, x + 0.62, 5.04, W - 0.8, 0.36, head_, 16, col, True, anchor=MID)
        text(sh, x + 0.22, 5.46, W - 0.4, 1.38, [f"•  {t}" for t in items], 14, INK, after=2)



# ============================================================================== cover and closing page
def abstract_scene(sh, name, scale=1.12):
    b = POS[name]["boxes"][0]
    w = (b[2] - b[0]) / 144 * scale
    cx, cy = (b[0] + b[2]) / 288, (b[1] + b[3]) / 288
    h = (b[3] - b[1]) / 144 * scale
    picture(sh, str(HINH / f"{name}_0.png"), cx - w / 2, cy - h / 2, w)


def cover():
    _, sh = new_page(cover=True)
    abstract_scene(sh, "b_sao")
    picture(sh, str(LOGO), 0.7, 0.6, 1.75)
    text(sh, 0.7, 1.35, 6.4, 0.3, "TRƯỜNG ĐẠI HỌC CÔNG NGHIỆP THÀNH PHỐ HỒ CHÍ MINH", 13, NAVY, True)
    text(sh, 0.7, 1.65, 6.4, 0.3, "Khoa Công nghệ Thông tin · Ngành Khoa học dữ liệu", 12, MUTED)
    text(sh, 0.7, 2.2, 6.4, 0.3, "BÁO CÁO KHÓA LUẬN TỐT NGHIỆP", 13.5, TEAL, True)
    text(sh, 0.7, 2.55, 6.2, 2.3, "Nghiên cứu và xây dựng hệ thống phát hiện ảo giác cho mô hình ngôn ngữ lớn tăng cường truy xuất tiếng Việt dựa trên tín hiệu chú ý nội tại",
         28, INK, True, spacing=1.04)
    for k, (role, name, extra) in enumerate([("Sinh viên thực hiện", "Nguyễn Ngọc Lân", "MSSV 22635801"),
                                             ("Sinh viên thực hiện", "Nguyễn Tấn Minh", "MSSV 22643511"),
                                             ("Giảng viên hướng dẫn", "ThS. Trương Vĩnh Linh", "Khoa Công nghệ Thông tin")]):
        x = 0.7 + k * 2.2
        rect(sh, x, 5.15, 0.04, 0.78, GOLD)
        text(sh, x + 0.16, 5.13, 2.0, 0.85, [(role, dict(size=10.5, color=MUTED)), (name, dict(size=14, bold=True)), (extra, dict(size=10.5, color=MUTED))])
    text(sh, 0.7, 6.25, 6.0, 0.3, "Thành phố Hồ Chí Minh, tháng 12 năm 2026", 12, MUTED)


def thanks():
    _, sh = new_page(cover=True)
    abstract_scene(sh, "b_kinh")
    picture(sh, str(LOGO), 0.7, 0.6, 1.75)
    text(sh, 0.7, 2.0, 6.5, 1.5, [("Nhóm em xin chân thành cảm ơn", dict(size=32, bold=True)),
                                  ("quý thầy cô đã lắng nghe", dict(size=32, bold=True, italic=True, color=TEAL))], spacing=1.05)
    text(sh, 0.7, 3.55, 6.5, 0.4, "Rất mong nhận được câu hỏi và góp ý của Hội đồng", 17, MUTED)
    rect(sh, 0.7, 5.0, 0.04, 0.95, GOLD)
    text(sh, 0.86, 4.98, 6.2, 1.0, [("Nguyễn Ngọc Lân · Nguyễn Tấn Minh", dict(size=15, bold=True)),
                                    ("Giảng viên hướng dẫn: ThS. Trương Vĩnh Linh", dict(size=12.5, color=MUTED)),
                                    ("Mã nguồn: github.com/wsunicorn/vihallulens", dict(size=12.5, color=MUTED))])


def head(sh, x, y, w, label, color, icon_name=None):
    """Title of a card: an optional icon and a coloured heading."""
    if icon_name:
        icon(sh, icon_name, x, y + 0.02, 0.3, color)
        x, w = x + 0.4, w - 0.4
    text(sh, x, y, w, 0.34, label, 15.5, color, True, anchor=MID)


def chip(sh, x, y, w, h, label, fill=WHITE, line_=RULE, color=INK, size=12.5, bold=False):
    box(sh, x, y, w, h, fill, line_, 0.75, r=0.06)
    text(sh, x, y, w, h, label, size, color, bold, C, MID)


def arrow(sh, x1, y1, x2, y2, color=MUTED, w=1.5):
    line(sh, x1, y1, x2, y2, color, w, True)


# ============================================================================== 2: from LLM to RAG
def p_rag():
    _, sh = new_page(1, 2, "Từ LLM đến RAG", "RAG cung cấp tài liệu làm căn cứ cho câu trả lời, nhưng không loại bỏ được ảo giác",
                     "Mục 1.1, 2.2 · [13], [10], [3] · xác suất trên hình là minh họa")
    W, Y, H = 3.9, 1.8, 3.85
    xs = [0.55, 4.72, 8.88]
    for x, col in zip(xs, [NAVY, TEAL, RED]):
        card(sh, x, Y, W, H, accent=col)
    for k in range(2):
        arrow(sh, xs[k] + W + 0.04, Y + H / 2, xs[k + 1] - 0.04, Y + H / 2)
    # LLM
    x = xs[0] + 0.22
    head(sh, x, Y + 0.18, W - 0.4, "LLM (mô hình ngôn ngữ lớn)", NAVY)
    for t_, cx, cw in (("Hà Nội", 0, 0.8), ("từng", 0.88, 0.6), ("mang tên", 1.56, 0.95), ("…", 2.59, 0.45)):
        chip(sh, x + cx, Y + 0.68, cw, 0.36, t_, "EEF0F4")
    text(sh, x, Y + 1.15, W - 0.4, 0.28, "Xác suất của token kế tiếp:", 13, MUTED)
    for k, (t_, v, c_) in enumerate((("Thăng Long", 0.72, NAVY), ("Đông Đô", 0.18, "5FA8A5"), ("Hoa Lư", 0.06, "B8C0CC"))):
        yy = Y + 1.48 + k * 0.33
        text(sh, x, yy, 1.1, 0.26, t_, 12.5, INK, anchor=MID)
        box(sh, x + 1.15, yy + 0.05, 2.2, 0.17, "E3E7EC", r=0.03)
        box(sh, x + 1.15, yy + 0.05, max(2.2 * v, 0.04), 0.17, c_, r=0.03)
    text(sh, x, Y + 2.55, W - 0.4, 0.6, "Sinh từng token theo xác suất, không tra cứu nguồn đã kiểm chứng.", 13.5, INK)
    text(sh, x, Y + 3.15, W - 0.4, 0.6, "**Hạn chế:** trôi chảy nhưng có thể không có căn cứ (ảo giác)", 13.5, RED)
    # RAG
    x = xs[1] + 0.22
    head(sh, x, Y + 0.18, W - 0.4, "RAG (tăng cường truy xuất)", TEAL)
    chip(sh, x, Y + 0.72, 0.95, 0.42, "Câu hỏi")
    chip(sh, x + 1.2, Y + 0.72, 1.05, 0.42, "Retriever")
    chip(sh, x + 2.5, Y + 0.66, 0.95, 0.54, "Tài liệu liên quan", TEALS, TEAL, size=11.5)
    chip(sh, x + 1.95, Y + 1.5, 1.5, 0.5, "Prompt: tài liệu + câu hỏi", TEALS, TEAL, size=11)
    chip(sh, x + 1.2, Y + 1.54, 0.55, 0.42, "LLM", TEAL, TEAL, WHITE, bold=True)
    chip(sh, x, Y + 1.54, 0.95, 0.42, "Câu trả lời")
    arrow(sh, x + 0.95, Y + 0.93, x + 1.2, Y + 0.93, TEAL)
    arrow(sh, x + 2.25, Y + 0.93, x + 2.5, Y + 0.93, TEAL)
    arrow(sh, x + 2.97, Y + 1.2, x + 2.97, Y + 1.5, TEAL)
    arrow(sh, x + 1.95, Y + 1.75, x + 1.75, Y + 1.75, TEAL)
    arrow(sh, x + 1.2, Y + 1.75, x + 0.95, Y + 1.75, TEAL)
    for n_, cx, cy in ((1, x + 1.1, Y + 0.6), (2, x + 3.38, Y + 1.38), (3, x + 1.1, Y + 1.42)):
        box(sh, cx, cy, 0.26, 0.26, TEAL, r=0.13)
        text(sh, cx, cy, 0.26, 0.26, str(n_), 10.5, WHITE, True, C, MID)
    text(sh, x, Y + 2.25, W - 0.4, 0.6, ["① Truy xuất   ② Đưa vào prompt", "③ Sinh câu trả lời"], 14, INK)
    text(sh, x, Y + 3.15, W - 0.4, 0.6, "**Ưu điểm:** câu trả lời có tài liệu làm căn cứ", 13.5, TEAL)
    # hallucination still happens
    x = xs[2] + 0.22
    head(sh, x, Y + 0.18, W - 0.4, "Ảo giác vẫn xảy ra", RED)
    text(sh, x, Y + 0.68, W - 0.4, 0.6, "Tài liệu trong prompt không bắt buộc LLM phải dựa vào.", 14, INK)
    for k, (lab, col, d) in enumerate((("Nội tại", "9A6A00", "Mâu thuẫn với thông tin trong tài liệu"),
                                       ("Ngoại lai", RED, "Đưa ra thông tin không có trong tài liệu"))):
        yy = Y + 1.45 + k * 0.78
        pill(sh, x, yy + 0.08, 1.0, 0.32, lab, col, 12)
        text(sh, x + 1.12, yy, 2.5, 0.6, d, 13.5, INK, anchor=MID)
    text(sh, x, Y + 3.15, W - 0.4, 0.6, "**RAG làm giảm nhưng không loại bỏ ảo giác**", 14, RED)
    box(sh, 0.55, 5.9, 12.23, 0.85, INK, r=0.1)
    tb = text(sh, 0.8, 5.9, 11.8, 0.85, "**Bài toán của khóa luận:** câu trả lời có căn cứ trong tài liệu đã truy xuất không? Nếu không, thuộc loại ảo giác nào?",
              16, WHITE, align=C, anchor=MID)
    tb.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(GOLD)


# ============================================================================== 3: approaches
def dots(sh, x, y, n, col):
    for k in range(5):
        box(sh, x + k * 0.2, y, 0.15, 0.15, col if k < n else WHITE, col if k < n else "9AA6BD", 0.75, r=0.075)


def p_approaches():
    _, sh = new_page(1, 4, "Các hướng phát hiện ảo giác và hướng của khóa luận",
                     "Khóa luận dùng attention weights (trọng số chú ý) của một forward pass, chỉ huấn luyện bộ phân loại tuyến tính",
                     "Mục 1.1, 1.2, 2.4, Bảng 2.1 · [17], [5], [29], [4], [14], [3], [21], [18] · yêu cầu chạy nội bộ: trang 3")
    for x, w, t_ in ((0.75, 2.8, "Hướng"), (3.73, 2.5, "Tham số cần huấn luyện"), (6.48, 2.3, "Chi phí mỗi mẫu"), (8.93, 3.8, "Hạn chế chính")):
        text(sh, x, 1.75, w, 0.3, t_, 13, MUTED, True)
    rows = [("Đặc trưng bề mặt", "độ dài, mức trùng từ", 1, "vài", "≈ 0", "Chỉ phản ánh đặc điểm đơn giản của văn bản", "7A8292"),
            ("Fine-tune encoder", "PhoBERT, XLM-R", 5, "hàng trăm triệu", "1 lượt encoder", "Cần dữ liệu có nhãn; đổi miền phải huấn luyện lại", AMBER),
            ("LLM-as-a-judge", "GPT-4, Gemini", 0, "không cần", "1 lần gọi API", "Chi phí theo từng lần gọi; dữ liệu phải gửi ra ngoài", VIOLET),
            ("Context ablation", "ContextCite, ARC-JSD", 0, "không hoặc rất ít", "1 lượt mỗi đoạn", "Chi phí tăng theo số đoạn; không trực tiếp phát hiện ảo giác", AMBER)]
    for k, (nm, ex, n, pn, cost, lim, col) in enumerate(rows):
        y = 2.08 + k * 0.66
        card(sh, 0.55, y, 12.23, 0.58)
        rect(sh, 0.62, y + 0.1, 0.05, 0.38, col)
        text(sh, 0.8, y + 0.04, 2.8, 0.3, nm, 14.5, INK, True)
        text(sh, 0.8, y + 0.31, 2.8, 0.24, ex, 11.5, MUTED, italic=True)
        dots(sh, 3.75, y + 0.215, n, col)
        text(sh, 4.85, y, 1.6, 0.58, pn, 12.5, INK, anchor=MID)
        text(sh, 6.48, y, 2.3, 0.58, cost, 12.5, INK, anchor=MID)
        text(sh, 8.93, y, 3.75, 0.58, lim, 12.5, RED, anchor=MID)
    card(sh, 0.55, 4.82, 12.23, 1.0, accent=TEAL)
    text(sh, 0.75, 4.98, 2.3, 0.7, [("Hướng của khóa luận", dict(bold=True, color=TEAL, size=14)), ("Lookback Lens (EMNLP 2024), ReDeEP (ICLR 2025)", dict(size=10.5, color=MUTED, italic=True))])
    steps = ["Tài liệu, câu hỏi, câu trả lời", "Mô hình mã nguồn mở, một forward pass", "Attention weights", "Bộ phân loại tuyến tính", "Nhãn ba lớp, điểm rủi ro"]
    x = 3.15
    for k, s_ in enumerate(steps):
        hot = k == 2
        chip(sh, x, 5.0, 1.68, 0.5, s_, TEAL if hot else WHITE, TEAL, WHITE if hot else INK, 11.5, hot)
        if k < 4:
            arrow(sh, x + 1.68, 5.25, x + 1.86, 5.25, TEAL)
        x += 1.88
    text(sh, 3.15, 5.53, 9.4, 0.26, "**Hạn chế:** cần mô hình mã nguồn mở để truy cập được attention weights", 12, MUTED)
    text(sh, 0.55, 5.92, 6, 0.28, "Yêu cầu đặt ra cho đề tài", 13, INK, True)
    for k, (ic, t_) in enumerate((("users", "Không dùng LLM-as-a-judge"), ("lock", "Không fine-tune LLM"), ("cpu", "Chạy trên GPU 16 GB"), ("flag", "Tiếng Việt, ba lớp nhãn"))):
        x = 0.55 + k * 3.1
        box(sh, x, 6.25, 2.95, 0.6, INK, r=0.1)
        icon(sh, ic, x + 0.18, 6.4, 0.3, WHITE)
        text(sh, x + 0.55, 6.25, 2.38, 0.6, t_, 13, WHITE, True, anchor=MID)


# ============================================================================== 5: Lookback Lens
def heatmap(cols=28, rows=27, cell=10, seed=7):
    from PIL import Image as Im
    import random
    rnd = random.Random(seed)
    im = Im.new("RGB", (cols * cell, rows * cell), (255, 255, 255))
    d = ImageDraw.Draw(im)
    lo, hi = (215, 236, 234), (15, 124, 124)
    for r_ in range(rows):
        for c_ in range(cols):
            v = min(1.0, rnd.random() ** 1.6 * (0.6 + 0.5 * r_ / rows))
            col = tuple(round(a + (b - a) * v) for a, b in zip(lo, hi))
            d.rectangle((c_ * cell + 1, r_ * cell + 1, c_ * cell + cell - 1, r_ * cell + cell - 1), fill=col)
    return im


def p_lookback():
    _, sh = new_page(2, 6, "Phương pháp nền: Lookback Lens",
                     "Mỗi attention head tạo ra một lookback ratio (tỷ lệ chú ý vào ngữ cảnh), là đầu vào của bộ phân loại",
                     "Mục 2.1, 2.5, 4.3 · [3], [27], [19] · số trên hình là ví dụ minh họa nguyên lý")
    card(sh, 0.55, 1.78, 6.0, 5.05)
    text(sh, 0.78, 1.9, 5.6, 0.3, "Một attention head, khi xử lý token “1994” của câu trả lời", 13.5, TEAL, True)
    doc = ["Vịnh", "Hạ Long", "UNESCO", "công nhận", "năm", "1994"]
    gen = ["UNESCO", "công", "nhận", "năm"]
    cx, cy = 3.5, 3.45  # midway between the two word lists, level with their centres
    for k, w_ in enumerate(doc):
        y = 2.35 + k * 0.38
        chip(sh, 0.8, y, 1.25, 0.3, w_, WHITE, TEAL, size=12)
        line(sh, 2.05, y + 0.15, cx - 0.42, cy, TEAL, 3.5 if k == 2 else 1.0)
    for k, w_ in enumerate(gen):
        y = 2.73 + k * 0.38
        chip(sh, 4.95, y, 1.3, 0.3, w_, WHITE, AMBER, size=12)
        line(sh, cx + 0.42, cy, 4.95, y + 0.15, AMBER, 1.0)
    chip(sh, cx - 0.42, cy - 0.2, 0.84, 0.4, "1994", AMBERS, AMBER, INK, 15, True)
    text(sh, 0.8, 4.65, 1.5, 0.26, "Tài liệu", 12.5, TEAL, True)
    text(sh, 4.3, 4.27, 2.2, 0.26, "Phần câu trả lời đã sinh", 12, AMBER, True, R)
    W = 2.3  # inches for 0,10: both bars share the scale
    for k, (lab, v, col) in enumerate((("Chú ý trung bình mỗi token của tài liệu", 0.10, TEAL), ("Chú ý trung bình mỗi token đã sinh trước", 0.06, AMBER))):
        y = 5.05 + k * 0.68
        text(sh, 0.8, y, 3.4, 0.26, lab, 11.5, MUTED)
        box(sh, 0.8, y + 0.3, W, 0.22, "E3E7EC", r=0.04)
        box(sh, 0.8, y + 0.3, W * v / 0.10, 0.22, col, r=0.04)
        text(sh, 3.2, y + 0.22, 0.8, 0.36, vn(v, 2), 15, col, True, anchor=MID)
    box(sh, 4.15, 5.1, 2.2, 1.3, TEALS, r=0.1)
    text(sh, 4.15, 5.15, 2.2, 1.2, [("Lookback ratio", dict(size=12, color=MUTED)), ("0,10 ÷ (0,10 + 0,06)", dict(size=12.5)),
                                    ("≈ 62 %", dict(size=22, bold=True, color=TEAL))], align=C, anchor=MID)
    card(sh, 6.73, 1.78, 6.05, 5.05)
    text(sh, 6.95, 1.9, 5.6, 0.3, "Mọi attention head của mô hình đọc", 13.5, NAVY, True)
    picture(sh, heatmap(), 6.95, 2.35, 2.6)
    text(sh, 6.95, 5.02, 3.0, 0.28, "27 lớp × 28 head = 756 giá trị", 13.5, INK, True)
    arrow(sh, 9.7, 3.6, 10.35, 3.6, MUTED, 1.75)
    box(sh, 10.4, 3.05, 2.2, 1.1, WHITE, INK, 1, r=0.08)
    text(sh, 10.4, 3.05, 2.2, 1.1, [("Hồi quy logistic", dict(size=15, bold=True)), ("Ba lớp nhãn", dict(size=13, color=MUTED))], align=C, anchor=MID)
    text(sh, 6.95, 5.45, 5.65, 1.35, ["•  **Vì sao chọn:** công bố tại EMNLP 2024 [3]; hiệu quả cả khi chuyển từ hỏi đáp sang tóm tắt; chỉ cần một forward pass và hồi quy logistic",
                                     "•  **Khóa luận:** tái lập cho tiếng Việt, ba lớp nhãn"], 14.5, INK, after=3)


# ============================================================================== 6: data
def p_data():
    _, sh = new_page(3, 7, "Bốn bộ dữ liệu tiếng Việt và cách chia tập",
                     "Chia tập theo ngữ cảnh để tài liệu của tập test không xuất hiện khi huấn luyện",
                     "Chương 3, Bảng 3.1–3.5 · [16], [25], [12], [24]")
    cols = [(0.55, 1.75, "Bộ dữ liệu"), (2.3, 5.0, "Vai trò trong khóa luận"), (7.3, 1.25, "Số mẫu"), (8.55, 4.23, "Cách chia")]
    box(sh, 0.55, 1.75, 12.23, 0.42, INK, r=0.06)
    for x, w, t_ in cols:
        text(sh, x + 0.15, 1.75, w - 0.25, 0.42, t_, 13.5, WHITE, True, R if t_ == "Số mẫu" else L, MID)
    rows = [("ViHallu", "Bộ chính: nhãn ba lớp, câu trả lời do GPT-4o sinh", "7.000", "Tự chia 80/10/10 theo ngữ cảnh", False),
            ("ISE-DSC01", "Ngữ cảnh dài; có câu bằng chứng", "36.369", "Tự chia 80/10/10 theo ngữ cảnh", False),
            ("ViWikiFC", "Đối chiếu kết quả công bố; thí nghiệm can thiệp", "20.919", "Chia gốc; test trùng ngữ cảnh 100 %", True),
            ("ViFactCheck", "Lĩnh vực tin tức", "7.232", "Chia gốc; test trùng ngữ cảnh 99,3 %", True)]
    card(sh, 0.55, 2.2, 12.23, 1.95)
    for k, (nm, role, n, split, warn) in enumerate(rows):
        y = 2.25 + k * 0.47
        if k == 0:
            box(sh, 0.6, y, 12.13, 0.45, TEALS, r=0.05)
        if k:
            line(sh, 0.7, y, 12.63, y, "DDE2EA", 0.75)
        text(sh, 0.7, y, 1.6, 0.45, nm, 14, INK, True, anchor=MID)
        text(sh, 2.45, y, 4.8, 0.45, role, 13.5, INK, anchor=MID)
        text(sh, 7.3, y, 1.1, 0.45, n, 13.5, INK, align=R, anchor=MID)
        text(sh, 8.7, y, 4.0, 0.45, split, 13.5, RED if warn else INK, warn, anchor=MID)
    text(sh, 0.55, 4.25, 12.2, 0.3, "**Câu bằng chứng:** câu trong tài liệu mà người gán nhãn chỉ ra là căn cứ.", 13.5, MUTED)
    card(sh, 0.55, 4.68, 7.0, 2.15, accent=TEAL)
    text(sh, 0.78, 4.86, 6.6, 0.32, "Chia theo ngữ cảnh, không chia theo từng câu trả lời", 15, TEAL, True)
    pal = [TEAL, AMBER, VIOLET, "5FA8A5", NAVY, RED, "9A6A00", "3A5BB8", "7A8292"]
    groups = [(0.78, 3.45, [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5]), (4.4, 1.35, [6, 6, 6]), (5.95, 1.35, [8, 8])]
    for (x, w, members), lab in zip(groups, ["Huấn luyện 80 %", "Dev 10 %", "Test 10 %"]):
        box(sh, x, 5.35, w, 0.5, WHITE, RULE, 0.75, r=0.08)
        n = len(members)
        for j, g in enumerate(members):
            dx = (w - n * 0.21) / 2 + j * 0.21
            box(sh, x + dx + 0.02, 5.53, 0.15, 0.15, pal[g], r=0.075)
        text(sh, x, 5.9, w, 0.28, lab, 13, INK, True, C)
    text(sh, 0.78, 6.3, 6.6, 0.3, "Mỗi màu là một tài liệu: mọi câu trả lời của nó nằm chung một tập.", 13, INK)
    card(sh, 7.73, 4.68, 5.05, 2.15, accent=AMBER)
    text(sh, 7.95, 4.86, 4.7, 0.32, "Kiểm chứng nhãn thủ công", 15, AMBER, True)
    text(sh, 7.95, 5.22, 4.7, 0.6, "NEI (thiếu thông tin) → ảo giác ngoại lai. Hai người kiểm tra độc lập 100 mẫu:", 13, INK)
    for k, (big, small) in enumerate((("67/100", "Cả hai đồng ý là ngoại lai"), ("0,505", "Hệ số kappa của Cohen"))):
        text(sh, 7.95 + k * 2.4, 5.85, 2.3, 0.9, [(big, dict(size=22, bold=True, color=AMBER)), (small, dict(size=11.5, color=MUTED))])


# ============================================================================== 8: five shape features
FEAT_ROWS = [("MAX", "Tỷ trọng chú ý lớn nhất của một chunk", (0.71, 0.58, 0.27)),
             ("ENT", "Mức phân tán của chú ý (entropy chuẩn hóa)", (0.65, 0.74, 1.00)),
             ("GINI", "Mức không đồng đều giữa các chunk (hệ số Gini)", (0.67, 0.60, 0.05)),
             ("GAP", "Chênh lệch giữa hai chunk cao nhất", (0.57, 0.29, 0.01)),
             ("DRIFT", "Thay đổi phân bố giữa hai token liên tiếp của câu trả lời", None)]


def glyph(sh, x, y, kind):
    """Small flat sketch of what each feature measures (0,6 x 0,32 in)."""
    base = y + 0.32
    if kind == "MAX":
        for k, h in enumerate((0.04, 0.05, 0.3, 0.08)):
            rect(sh, x + k * 0.17, base - h, 0.12, h, NAVY if k == 2 else "C9CFD8")
    elif kind == "ENT":
        for k in range(4):
            rect(sh, x + k * 0.17, base - 0.1, 0.12, 0.1, "5FA8A5")
    elif kind == "GINI":
        for k, h in enumerate((0.03, 0.06, 0.1, 0.3)):
            rect(sh, x + k * 0.17, base - h, 0.12, h, NAVY if k == 3 else "C9CFD8")
        line(sh, x, base - 0.02, x + 0.62, base - 0.3, RED, 0.75)
    elif kind == "GAP":
        for k, h in enumerate((0.04, 0.06, 0.3, 0.1)):
            rect(sh, x + k * 0.17, base - h, 0.12, h, NAVY if k >= 2 else "C9CFD8")
        line(sh, x + 0.6, base - 0.3, x + 0.6, base - 0.1, RED, 1)
    else:
        for k, h in enumerate((0.08, 0.2, 0.06)):
            rect(sh, x + k * 0.12, base - h, 0.09, h, "5FA8A5")
        line(sh, x + 0.38, base - 0.12, x + 0.5, base - 0.12, MUTED, 0.75, True)
        for k, h in enumerate((0.05, 0.25, 0.04)):
            rect(sh, x + 0.54 + k * 0.12, base - h, 0.09, h, NAVY)


def p_features():
    _, sh = new_page(4, 9, "Năm đặc trưng hình dạng của phân bố chú ý",
                     "Mỗi attention head tạo ra sáu giá trị: lookback ratio và năm đặc trưng mô tả hình dạng phân bố theo chunk",
                     "Mục 4.5, Bảng 4.1 · số trên hình là ví dụ minh họa, tính từ ba phân bố ở trang 8")
    card(sh, 0.55, 1.75, 12.23, 4.4)
    xs = [8.7, 10.05, 11.4]
    for k, (lab, col, vals) in enumerate((("Trung thực", TEAL, [6, 9, 71, 14]), ("Nội tại", AMBER, [5, 8, 29, 58]), ("Ngoại lai", RED, [24, 27, 26, 23]))):
        x = xs[k]
        for j, v in enumerate(vals):
            h = v / 71 * 0.42
            rect(sh, x + 0.25 + j * 0.2, 2.32 - h, 0.15, h, col if v == max(vals) and k < 2 else mix(col, "FFFFFF", 0.45))
        pill(sh, x, 2.37, 1.25, 0.3, lab, col, 12)
    for x, t_ in ((0.78, "Đặc trưng"), (2.05, "Minh họa"), (3.3, "Đo gì")):
        text(sh, x, 2.37, 1.5, 0.3, t_, 13, MUTED, True, anchor=MID)
    for k, (nm, what, vals) in enumerate(FEAT_ROWS):
        y = 2.78 + k * 0.66
        line(sh, 0.75, y - 0.04, 12.6, y - 0.04, "DDE2EA", 0.75)
        text(sh, 0.78, y, 1.2, 0.6, nm, 17, NAVY, True, anchor=MID)
        glyph(sh, 2.08, y + 0.12, nm)
        text(sh, 3.3, y, 5.2, 0.6, what, 13.5, INK, anchor=MID)
        for j, x in enumerate(xs):
            text(sh, x, y, 1.25, 0.6, vn(vals[j], 2) if vals else "—", 16, INK, align=C, anchor=MID)
    text(sh, 0.55, 6.25, 12.23, 0.65, ["Trung thực và nội tại tập trung (MAX cao, ENT thấp); ngoại lai phân tán (ngược lại).",
                                      "**Vì sao chuẩn hóa:** ENT và GINI chia theo số chunk, để đo hình dạng phân bố chứ không đo độ dài ngữ cảnh."], 13.5, INK)


# ============================================================================== 10: system
def p_system():
    _, sh = new_page(5, 11, "Hệ thống ViHalluLens",
                     "Bốn tầng, tầng trên chỉ sử dụng chức năng của tầng dưới; dùng qua thư viện Python, REST API hoặc Docker",
                     "Chương 5, Bảng 5.2, 5.3, Hình 5.2–5.4 · retriever BM25 [20] · minh họa chạy trên GPU Tesla T4 ngày 11/09/2026")
    layers = [("Tầng 4 · Phục vụ", VIOLET, None, "nhãn, điểm rủi ro"), ("Tầng 3 · Bộ phát hiện", AMBER, "CPU", "đặc trưng"),
              ("Tầng 2 · Đặc trưng", TEAL, "CPU", "trọng số chú ý"), ("Tầng 1 · Trích xuất chú ý", NAVY, "GPU", None)]
    for k, (nm, col, hw, below) in enumerate(layers):
        y = 1.8 + k * 1.12
        card(sh, 0.55, y, 4.85, 0.86)
        rect(sh, 0.6, y + 0.1, 0.06, 0.66, col)
        text(sh, 0.8, y + 0.06, 3.5, 0.36, nm, 16, col, True)
        if hw:
            chip(sh, 4.55, y + 0.1, 0.65, 0.28, hw, WHITE if hw == "CPU" else NAVY, NAVY, NAVY if hw == "CPU" else WHITE, 10.5, True)
        if k == 0:
            for j, (ic, t_, w) in enumerate((("book-open", "Thư viện Python", 1.72), ("server", "REST API", 1.22), ("layers", "Docker", 1.05))):
                x = 0.8 + (0, 1.82, 3.14)[j]
                chip(sh, x, y + 0.46, w, 0.32, "", WHITE)
                icon(sh, ic, x + 0.09, y + 0.51, 0.2, INK)
                text(sh, x + 0.38, y + 0.46, w - 0.42, 0.32, t_, 12, INK, anchor=MID)
        elif k == 1:
            for j, (t_, c_) in enumerate((("Trung thực", TEAL), ("Nội tại", "9A6A00"), ("Ngoại lai", RED))):
                pill(sh, 0.8 + j * 1.05, y + 0.48, 0.98, 0.28, t_, c_, 11)
            text(sh, 3.98, y + 0.46, 1.3, 0.32, "+ điểm rủi ro", 11.5, MUTED, anchor=MID)
        elif k == 2:
            for j, h in enumerate((0.1, 0.18, 0.34, 0.12, 0.08)):
                rect(sh, 0.82 + j * 0.16, y + 0.8 - h, 0.12, h, TEAL if j == 2 else "8FC9C4")
            text(sh, 1.75, y + 0.46, 3.0, 0.32, "lookback ratio theo từng đoạn", 12, INK, anchor=MID)
        else:
            for j in range(10):
                rect(sh, 0.82 + j * 0.13, y + 0.5 + (j % 2) * 0.13, 0.11, 0.11, mix("C7D1EE", NAVY, (j * 37 % 10) / 12))
            text(sh, 2.25, y + 0.46, 3.0, 0.32, "mô hình đọc, một forward pass", 12, INK, anchor=MID)
        if below:
            arrow(sh, 1.0, y + 1.12, 1.0, y + 0.9, MUTED, 1.25)
            text(sh, 1.15, y + 0.88, 3.0, 0.24, below, 11, MUTED)
    text(sh, 0.6, 6.35, 4.8, 0.3, "**Đầu vào:** tài liệu, câu hỏi, câu trả lời", 13, INK)
    arrow(sh, 1.0, 6.33, 1.0, 6.18, MUTED, 1.25)
    card(sh, 5.65, 1.8, 7.13, 4.45)
    picture(sh, str(SRC / "img" / "giao_dien_rag.png"), 5.8, 1.95, 6.83)
    text(sh, 5.65, 6.35, 7.13, 0.3, "Ảnh: câu trả lời có chi tiết ngoài tài liệu được phân loại là **ảo giác ngoại lai**.", 13, INK, align=C)


# ============================================================================== 13: intervention
def p_intervene():
    _, sh = new_page(6, 14, "Thí nghiệm can thiệp: thay câu bằng chứng", "",
                     "Bảng 6.5, Hình 6.3, 6.4 · 1.836 cặp ViWikiFC · Wilcoxon signed-rank test, độ lớn hiệu ứng [11]")
    hyp_inline(sh, 1.55, "H3", "ok", 3.2)
    hyp_inline(sh, 6.95, "H4", "dir", 3.5)
    card(sh, 0.55, 1.85, 5.9, 5.0, accent=NAVY)
    text(sh, 0.78, 2.03, 5.5, 0.32, "Thiết kế thí nghiệm", 15, NAVY, True)
    for k, (lab, col, hl) in enumerate((("Tài liệu A: có câu bằng chứng", TEAL, "Câu bằng chứng"), ("Tài liệu B: thay câu đó bằng câu cùng chủ đề", AMBER, "Câu thay thế"))):
        y = 2.5 + k * 1.42
        text(sh, 0.78, y, 5.5, 0.3, lab, 13.5, col, True)
        for j in range(10):
            box(sh, 0.8 + j * 0.53, y + 0.38, 0.45, 0.62, col if j == 4 else "EEF1F4", None if j == 4 else "C9CFD8", 0.75, r=0.05)
        text(sh, 0.8 + 4 * 0.53 - 0.6, y + 1.03, 1.65, 0.26, hl, 12, col, True, C)
    text(sh, 0.78, 5.42, 5.5, 1.3, ["•  Cùng một phát biểu, đọc với A rồi với B: chỉ khác đúng một câu.",
                                     "•  Dự đoán (ghi trước khi chạy): thay câu bằng chứng thì chú ý phân tán hơn."], 13.5, INK, after=3)
    card(sh, 6.63, 1.85, 6.15, 5.0, accent=GREEN)
    text(sh, 6.85, 2.03, 5.8, 0.32, "Tỷ lệ cặp thay đổi đúng hướng dự đoán", 15, GREEN, True)
    text(sh, 6.85, 2.36, 5.8, 0.26, "Giá trị khi đọc với B so với khi đọc với A", 11.5, MUTED)
    text(sh, 8.8, 2.68, 1.5, 0.26, "Trung vị A → B", 11.5, MUTED, True)
    text(sh, 10.35, 2.68, 2.3, 0.26, "Tỷ lệ cặp đúng hướng", 11.5, MUTED, True)
    rows = [("ENT tăng", "chú ý phân tán hơn", "0,797 → 0,818", 75.4), ("GINI giảm", "các chunk đồng đều hơn", "0,506 → 0,486", 74.5),
            ("MAX giảm", "tỷ trọng lớn nhất nhỏ đi", "0,360 → 0,339", 72.4), ("GAP giảm", "hai mức cao nhất sát hơn", "0,183 → 0,161", 71.2)]
    BX, BW = 10.35, 1.9  # bar from 0 % to 100 %
    for k, (nm, d, med, pct) in enumerate(rows):
        y = 3.02 + k * 0.62
        text(sh, 6.85, y, 1.9, 0.3, nm, 14, INK, True)
        text(sh, 6.85, y + 0.28, 1.95, 0.25, d, 10.5, MUTED)
        text(sh, 8.8, y + 0.05, 1.5, 0.3, med, 12.5, INK)
        box(sh, BX, y + 0.06, BW, 0.32, "E3E7EC", r=0.03)
        box(sh, BX, y + 0.06, BW * pct / 100, 0.32, GREEN, r=0.03)
        text(sh, BX + 0.06, y + 0.06, 0.9, 0.32, f"{vn(pct, 1)} %", 12.5, WHITE, True, anchor=MID)
    line(sh, BX + BW / 2, 2.98, BX + BW / 2, 5.5, INK, 1)
    text(sh, BX - 0.4, 5.5, 2.7, 0.26, "50 %: mức ngẫu nhiên", 11, MUTED, align=C)
    text(sh, 6.85, 5.82, 5.8, 0.3, "•  Nhất quán: cả 4 đặc trưng thay đổi đúng hướng ở đa số cặp.", 13, INK)
    text(sh, 6.85, 6.2, 2.6, 0.45, "Nhưng mức thay đổi nhỏ:", 13.5, INK, True, anchor=MID)
    # the per-pair median changes on the 0..1 scale of the features
    X0, XW = 9.45, 3.1
    box(sh, X0, 6.32, XW, 0.22, "EEF1F4", "C9CFD8", 0.75, r=0.03)
    rect(sh, X0, 6.32, XW * 0.016, 0.22, AMBER)
    text(sh, X0 - 0.2, 6.56, 0.3, 0.22, "0", 10.5, MUTED, align=C)
    text(sh, X0 + XW - 0.1, 6.56, 0.3, 0.22, "1", 10.5, MUTED, align=C)
    text(sh, X0 + 0.15, 6.56, 2.8, 0.25, "trung vị thay đổi từng cặp: 0,013–0,016", 10.5, AMBER, True)


# ============================================================================== 14: cost and transfer
def p_cost():
    rows_, _ = load_results()
    _, sh = new_page(6, 15, "Chi phí và khả năng chuyển giao sang bộ dữ liệu khác", "",
                     "Bảng 6.7, 6.9, 6.10, Hình 6.6, Bảng E.5 · thời gian đo trên GPU Tesla T4 · Gemini chấm 300 mẫu · hướng chú ý chỉ huấn luyện hồi quy logistic, mô hình đọc giữ nguyên")
    text(sh, 1.55, 1.27, 4.6, 0.36, "Mô hình đọc 3B cân bằng chi phí và hiệu năng", 15, TEAL, anchor=MID)
    hyp_inline(sh, 6.35, "H5", "part", 4.2)
    card(sh, 0.55, 1.85, 6.6, 2.75)
    hdr = [(0.75, 2.6, "Phương pháp", L), (3.0, 1.0, "Macro-F1", R), (3.95, 1.0, "ms/mẫu", R), (5.05, 1.95, "Tham số huấn luyện", R)]
    for x, w, t_, al in hdr:
        text(sh, x, 1.95, w, 0.3, t_, 12, MUTED, True, al)
    tab = [("XLM-R fine-tuned", "e09_xlmr", "560 triệu"), ("PhoBERT fine-tuned", "e09_phobert", "369 triệu"),
           ("Gemini · LLM-as-a-judge", "e10_gemini_judge_full", "0"), ("Chunk-aware, mô hình 7B", "e03_chunk_aware", "579"),
           ("Lookback Lens, mô hình 3B", "e14_baseline_lookback_qwen3b", "195")]
    for k, (nm, run, par) in enumerate(tab):
        y = 2.32 + k * 0.44
        r_ = rows_[run]
        hot = k == 4
        if hot:
            box(sh, 0.62, y - 0.02, 6.46, 0.42, TEALS, r=0.05)
        ms = float(r_["ms_moi_mau"])
        cells = [(nm, 0.75, 2.6, L), (vn(float(r_["macro_f1"])), 3.0, 1.0, R), (f"{ms:,.0f}".replace(",", "."), 3.95, 1.0, R), (par, 5.5, 1.5, R)]
        for t_, x, w, al in cells:
            text(sh, x, y, w, 0.38, t_, 13, INK, hot, al, MID)
    card(sh, 0.55, 4.75, 4.6, 2.1)
    text(sh, 0.75, 4.85, 4.3, 0.3, "Bộ nhớ GPU cao nhất (MB)", 13, INK, True)
    mem = [("XLM-R", "e09_xlmr", AMBER), ("PhoBERT", "e09_phobert", AMBER), ("Mô hình đọc 7B", "e03_chunk_aware", TEAL), ("Mô hình đọc 3B", "e14_baseline_lookback_qwen3b", TEAL)]
    X0, U = 2.15, 2.1 / 11231
    for k, (nm, run, col) in enumerate(mem):
        y = 5.22 + k * 0.3
        v = float(rows_[run]["vram_mb"])
        text(sh, 0.75, y, 1.4, 0.26, nm, 11.5, INK, anchor=MID)
        rect(sh, X0, y + 0.04, v * U, 0.18, col)
        text(sh, X0 + v * U + 0.05, y, 1.6, 0.26, f"{v:,.0f}".replace(",", ".") + (" (−55 % so với 7B)" if "3B" in nm else ""), 11, col, True, anchor=MID)
    text(sh, 0.75, 6.38, 4.3, 0.42, ["Encoder đo lúc fine-tune, mô hình đọc đo lúc trích đặc trưng", "Gemini gọi API, không dùng GPU cục bộ"], 10.5, MUTED, italic=True)
    card(sh, 5.3, 4.75, 1.85, 2.1)
    text(sh, 5.3, 4.88, 1.85, 1.9, [("Mô hình tự kiểm tra", dict(size=12, bold=True)), ("+3,6 %", dict(size=22, bold=True, color=TEAL)),
                                    ("thời gian sinh", dict(size=11, color=MUTED)), ("không thêm mô hình", dict(size=11, color=MUTED))], align=C)
    # transfer: dot (trained on the source) and diamond (trained on the target), one axis for both tasks
    card(sh, 7.33, 1.85, 5.45, 5.0, accent=NAVY)
    text(sh, 7.55, 2.02, 5.1, 0.3, "Huấn luyện trên một bộ, đánh giá trên bộ khác", 14.5, NAVY, True)
    box(sh, 7.58, 2.42, 0.13, 0.13, RED, r=0.065)
    text(sh, 7.75, 2.35, 2.0, 0.26, "huấn luyện trên bộ nguồn", 11.5, INK)
    box(sh, 9.78, 2.42, 0.13, 0.13, NAVY, r=0.02)
    text(sh, 9.95, 2.35, 2.7, 0.26, "huấn luyện trên chính bộ đích", 11.5, INK)
    panels = [(9.15, "Ba lớp", 1 / 3), (10.85, "Nhị phân", 0.5)]
    PW, A0, A1 = 1.45, 0.3, 0.9
    for x, lab, chance in panels:
        text(sh, x, 2.65, PW, 0.28, lab, 13, INK, True, C)
        cx = x + (chance - A0) / (A1 - A0) * PW
        text(sh, cx - 0.6, 6.05, 1.2, 0.22, f"ngẫu nhiên {vn(chance, 2)}", 10.5, MUTED, align=C)
    data = [("Nguồn ViHallu → đích ISE-DSC01", [("lookback gộp", (0.430, 0.785), (0.631, 0.848)), ("chunk-aware", (0.358, 0.792), (0.664, 0.854))]),
            ("Nguồn ISE-DSC01 → đích ViHallu", [("lookback gộp", (0.554, 0.745), (0.784, 0.843)), ("chunk-aware", (0.552, 0.757), (0.776, 0.864))])]
    y = 3.0
    for title, items in data:
        text(sh, 7.55, y, 5.0, 0.26, title, 12, INK, True)
        y += 0.32
        for nm, three, two in items:
            text(sh, 7.6, y, 1.6, 0.4, nm, 12.5, MUTED, italic=True, anchor=MID)
            for (x, _, chance), (a, b) in zip(panels, (three, two)):
                cx = x + (chance - A0) / (A1 - A0) * PW  # chance line only beside the rows, never across a title
                line(sh, cx, y - 0.04, cx, y + 0.46, "B8C0CC", 0.75)
                xa, xb = x + (a - A0) / (A1 - A0) * PW, x + (b - A0) / (A1 - A0) * PW
                line(sh, xa, y + 0.2, xb, y + 0.2, "C9CFD8", 2.5)
                box(sh, xa - 0.06, y + 0.14, 0.12, 0.12, RED, r=0.06)
                box(sh, xb - 0.06, y + 0.14, 0.12, 0.12, NAVY, r=0.02)
                text(sh, xa - 0.52, y + 0.09, 0.44, 0.22, vn(a), 10.5, RED, True, R, MID)
                text(sh, xb + 0.1, y + 0.09, 0.5, 0.22, vn(b), 10.5, NAVY, True, L, MID)
            y += 0.5
        y += 0.1
    text(sh, 7.55, 6.32, 5.1, 0.5, "Macro-F1 ba lớp giảm mạnh, có thể do hai bộ định nghĩa ảo giác ngoại lai khác nhau; nhị phân vẫn đạt 0,63–0,78.", 12.5, INK)


# ============================================================================== 15: discussion
def p_discuss():
    pt = json.loads((ROOT / "results" / "paired_tests.json").read_text("utf8"))["h2"]
    names = ["ViHallu, Qwen2.5-7B", "ViHallu, Qwen2.5-3B", "ViHallu, Qwen2.5-1.5B", "ViHallu, Sailor2-8B", "ISE-DSC01, huấn luyện 29.077",
             "ISE-DSC01, huấn luyện 5.600", "ViWikiFC", "ViFactCheck"]
    _, sh = new_page(7, 16, "Thảo luận: chú ý trùng câu bằng chứng, macro-F1 không tăng", "",
                     "Mục 7.1–7.3, Hình 7.1, Bảng E.6, 7.2 · so sánh trên cùng mẫu, lấy mẫu lại 10.000 lần, hiệu chỉnh Holm cho tám phép so sánh · [9], [28]")
    hyp_line(sh, "H2", "no")
    card(sh, 0.55, 1.85, 6.0, 5.0, accent=RED)
    text(sh, 0.78, 2.02, 5.6, 0.3, "Chênh lệch macro-F1 (chunk-aware − Lookback Lens)", 14, RED, True)
    X0, X1, V0, V1 = 3.3, 6.3, -0.06, 0.06
    px = lambda v: X0 + (v - V0) / (V1 - V0) * (X1 - X0)  # noqa: E731
    for v in (-0.04, -0.02, 0.0, 0.02, 0.04):
        line(sh, px(v), 2.45, px(v), 5.75, MUTED if v == 0 else "DDE2EA", 1 if v == 0 else 0.75)
        text(sh, px(v) - 0.35, 5.78, 0.7, 0.24, sgn(v, 2) if v else "0", 10.5, MUTED, align=C)
    for k, q in enumerate(pt):
        y = 2.55 + k * 0.4
        col = TEAL if q["delta"] >= 0 else AMBER
        text(sh, 0.78, y - 0.13, 2.5, 0.26, names[k], 12, INK, anchor=MID)
        line(sh, px(q["lo"]), y, px(q["hi"]), y, col, 1.75)
        box(sh, px(q["delta"]) - 0.07, y - 0.07, 0.14, 0.14, col, r=0.07)
    text(sh, X0 - 0.3, 6.02, 3.6, 0.24, "← chunk-aware thấp hơn      chunk-aware cao hơn →", 10, MUTED, align=C)
    text(sh, 0.78, 6.35, 5.6, 0.4, "**Mọi khoảng tin cậy đều chứa 0:** chưa có khác biệt có ý nghĩa thống kê.", 12.5, INK)
    card(sh, 6.73, 1.85, 6.05, 5.0, accent=NAVY)
    text(sh, 6.95, 2.02, 5.6, 0.3, "Vì sao macro-F1 không tăng?", 15, NAVY, True)
    for k, (t_, y) in enumerate((("Tín hiệu trùng lặp", 2.5), ("Chỉ ra nơi dựa vào, không chỉ ra đúng sai", 3.72), ("Ranh giới nội tại – ngoại lai không rõ ràng", 5.35))):
        box(sh, 6.95, y, 0.3, 0.3, NAVY, r=0.15)
        text(sh, 6.95, y, 0.3, 0.3, str(k + 1), 11.5, WHITE, True, C, MID)
        text(sh, 7.35, y - 0.03, 5.3, 0.36, t_, 14.5, NAVY, True, anchor=MID)
    s1 = sh.add_shape(MSO_SHAPE.OVAL, Inches(7.4), Inches(2.95), Inches(1.4), Inches(0.62))
    no_style(s1)
    s1.fill.solid()
    s1.fill.fore_color.rgb = rgb(TEALS)
    s1.line.color.rgb = rgb(NAVY)
    s2 = sh.add_shape(MSO_SHAPE.OVAL, Inches(7.47), Inches(2.99), Inches(1.3), Inches(0.54))
    no_style(s2)
    s2.fill.background()
    s2.line.color.rgb = rgb(TEAL)
    s2.line.dash_style = 7
    text(sh, 9.0, 2.9, 3.6, 0.7, "Đặc trưng hình dạng trùng **99,9 %** với lookback ratio gộp (ISE-DSC01)", 12, INK, anchor=MID)
    chip(sh, 7.35, 4.18, 2.5, 0.36, "✓ “…triều Lý” · trung thực", "E6F2EE", GREEN, size=11.5)
    chip(sh, 7.35, 4.62, 2.5, 0.36, "✗ “…triều Trần” · nội tại", "FBEFE2", AMBER, size=11.5)
    chip(sh, 10.55, 4.2, 1.85, 0.76, "Câu 2 của tài liệu", "EEF1F4", MUTED, size=12, bold=True)
    arrow(sh, 9.85, 4.36, 10.55, 4.5)
    arrow(sh, 9.85, 4.8, 10.55, 4.66)
    text(sh, 7.35, 5.02, 5.3, 0.26, "Cả hai cùng dựa vào câu 2, nên chú ý gần như nhau", 11, MUTED, italic=True)
    X0, XW = 7.45, 4.9
    box(sh, X0, 5.92, XW, 0.18, "EEF1F4", "C9CFD8", 0.75, r=0.03)
    rect(sh, X0, 5.92, XW * 0.505, 0.18, AMBER)
    text(sh, X0 + XW * 0.505 - 0.8, 5.66, 1.6, 0.24, "kappa 0,505", 11.5, AMBER, True, C)
    text(sh, X0 - 0.25, 6.12, 0.3, 0.22, "0", 10, MUTED, align=C)
    text(sh, X0 + XW - 0.05, 6.12, 0.3, 0.22, "1", 10, MUTED, align=C)
    text(sh, X0, 6.36, XW, 0.25, "Kappa của Cohen giữa hai người gán nhãn", 11, MUTED, align=C)


# ============================================================================== backup pages
def b_internal():
    _, sh = new_page(1, 3, "Vì sao cần phát hiện ảo giác trong RAG nội bộ",
                     "Dữ liệu không được rời tổ chức, nên cả RAG lẫn việc kiểm tra câu trả lời phải chạy nội bộ",
                     "Mục 1.1 · Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 [1] · LLM làm giám khảo [29]")
    cols = [("Dữ liệu ở lại nội bộ", NAVY, "shield-check", ["Ngân hàng, cơ quan nhà nước: tài liệu chứa dữ liệu cá nhân và thông tin nghiệp vụ.",
                                                            "Luật Bảo vệ dữ liệu cá nhân (hiệu lực 01/01/2026) điều chỉnh việc xử lý và chuyển dữ liệu cá nhân ra nước ngoài."],
             "Không tùy ý gửi tài liệu tới dịch vụ LLM bên ngoài"),
            ("RAG nội bộ", TEAL, "server", ["Hạ tầng của tổ chức: kho tài liệu nội bộ, bộ truy xuất, LLM mã nguồn mở.",
                                            "Dùng để tra cứu quy định, hồ sơ, hỗ trợ ra quyết định."], "Dữ liệu không rời hạ tầng"),
            ("Vẫn cần kiểm tra", RED, "triangle-alert", ["LLM mở vẫn có thể trả lời trôi chảy nhưng không có căn cứ trong tài liệu.",
                                                        "Nhờ một LLM bên ngoài làm giám khảo nghĩa là gửi chính dữ liệu cần bảo vệ ra ngoài."],
             "Phát hiện ảo giác phải chạy nội bộ")]
    for k, (h, col, ic, body, end) in enumerate(cols):
        x = 0.55 + k * 4.15
        card(sh, x, 1.8, 3.95, 3.95, accent=col)
        head(sh, x + 0.22, 2.0, 3.6, h, col, ic)
        text(sh, x + 0.22, 2.5, 3.55, 2.4, body, 16.5, INK, after=10)
        text(sh, x + 0.22, 4.92, 3.55, 0.7, end, 16.5, col, True)
    box(sh, 0.55, 5.95, 12.23, 0.8, INK, r=0.1)
    tb = text(sh, 0.8, 5.95, 11.8, 0.8, "**Yêu cầu đặt ra:** phát hiện ảo giác bằng chính LLM mở chạy nội bộ, không cần gửi dữ liệu cho bên ngoài chấm", 17, WHITE, align=C, anchor=MID)
    tb.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(GOLD)


def b_types():
    _, sh = new_page(1, "D1", "Ảo giác trong hệ RAG", "Câu trả lời có thể trung thực, mâu thuẫn với tài liệu, hoặc chứa thông tin tài liệu không có",
                     "Mục 1.1, 2.3 · nội tại (intrinsic), ngoại lai (extrinsic) [10], [15] · nhãn ba lớp [16] · điểm rủi ro do hệ thống tính")
    card(sh, 0.55, 1.8, 4.75, 5.0, accent=NAVY)
    text(sh, 0.78, 1.97, 4.4, 0.3, "Tài liệu được truy xuất (ngữ cảnh)", 14, NAVY, True)
    sents = ["Hà Nội là thủ đô của Việt Nam, nằm bên bờ sông Hồng.", "Thành phố có lịch sử hơn một nghìn năm, từng mang tên Thăng Long dưới triều Lý.",
             "Dân số nội thành khoảng tám triệu người.", "Khí hậu Hà Nội có bốn mùa rõ rệt, mùa đông có thể xuống dưới mười độ."]
    for k, s_ in enumerate(sents):
        text(sh, 0.8, 2.45 + k * 1.05, 4.3, 0.95, [(f"Câu {k + 1}", dict(size=11.5, color=MUTED, bold=True)), (s_, dict(size=13.5))])
    items = [("Trung thực", TEAL, "Hà Nội từng mang tên Thăng Long dưới triều Lý.", "Mọi ý đều có trong tài liệu (câu 2)"),
             ("Ảo giác nội tại", "9A6A00", "Hà Nội từng mang tên Thăng Long dưới triều Trần, khi dân số đã lên tới hai mươi triệu người.", "Dựa vào câu 2, câu 3 nhưng mâu thuẫn với tài liệu"),
             ("Ảo giác ngoại lai", RED, "Hà Nội nổi tiếng với tháp Eiffel thu nhỏ ở hồ Tây và tuyến tàu điện ngầm dài nhất Đông Nam Á.", "Thông tin không có trong tài liệu, không có căn cứ")]
    for k, (lab, col, ans, why) in enumerate(items):
        y = 1.8 + k * 1.7
        card(sh, 5.5, y, 7.28, 1.55)
        rect(sh, 5.56, y + 0.12, 0.06, 1.3, col)
        pill(sh, 5.78, y + 0.15, 1.9, 0.32, lab, col, 12)
        text(sh, 5.78, y + 0.55, 6.8, 0.6, f"“{ans}”", 14, INK, italic=True)
        text(sh, 5.78, y + 1.15, 6.8, 0.3, why, 12.5, col, True)


def b_hypotheses():
    _, sh = new_page(1, "D2", "Năm giả thuyết nghiên cứu", "Ba câu hỏi được cụ thể hóa thành năm giả thuyết kiểm chứng được",
                     "Mục 1.3, Bảng 1.1 · dự đoán chính được ghi vào kho mã nguồn trước khi chạy, để tránh diễn giải theo hướng có lợi")
    groups = [("Câu hỏi 1", TEAL, ["H2", "H3", "H4"]), ("Câu hỏi 2", AMBER, ["H1"]), ("Câu hỏi 3", VIOLET, ["H1", "H5"])]
    y = 1.85
    for q, col, keys in groups:
        h = len(keys) * 0.6
        card(sh, 0.55, y, 12.23, h + 0.1)
        rect(sh, 0.62, y + 0.12, 0.06, h - 0.14, col)
        text(sh, 0.8, y, 1.7, h + 0.1, q, 15, col, True, anchor=MID)
        for j, key in enumerate(keys):
            yy = y + 0.05 + j * 0.6
            box(sh, 2.6, yy + 0.09, 0.42, 0.42, NAVY, r=0.21)
            text(sh, 2.6, yy + 0.09, 0.42, 0.42, key, 12.5, WHITE, True, C, MID)
            text(sh, 3.2, yy, 9.4, 0.6, HYP[key], 16, INK, anchor=MID)
        y += h + 0.25
    text(sh, 0.55, y + 0.05, 12.2, 0.3, "H1 trả lời cả câu hỏi 2 (so với encoder) và câu hỏi 3 (so với đặc trưng bề mặt).", 12.5, MUTED, italic=True)


def b_hit1():
    _, sh = new_page(6, "D3", "Cách đo: câu được chú ý nhất có phải câu bằng chứng?", "",
                     "Bảng 6.2, Hình 6.2, mục 3.5.3, 6.5 · head tốt nhất: lớp 14, head 6 · đo lặp lại trên ViWikiFC: head tốt nhất 85,3 % (lớp 19, head 20), trung bình 32,9 %; Spearman 0,975")
    hyp_line(sh, "H3", "ok")
    card(sh, 0.55, 1.85, 6.6, 5.0, accent=NAVY)
    text(sh, 0.78, 2.02, 6.2, 0.3, "Cách đánh giá trên ISE-DSC01", 15, NAVY, True)
    steps = ["Câu bằng chứng do người gán nhãn chỉ ra", "Một attention head: chú ý dành cho từng câu", "Câu nhận chú ý cao nhất là câu bằng chứng → đúng"]
    for k, s_ in enumerate(steps):
        y = 2.5 + k * 0.6
        box(sh, 0.8, y, 0.32, 0.32, NAVY, r=0.16)
        text(sh, 0.8, y, 0.32, 0.32, str(k + 1), 12, WHITE, True, C, MID)
        text(sh, 1.25, y - 0.02, 5.7, 0.36, s_, 14.5, INK, anchor=MID)
    for side, (x0, vals, ok) in enumerate(((1.3, [8, 12, 70, 10, 14, 9, 6, 11], True), (4.1, [8, 40, 22, 10, 14, 9, 6, 11], False))):
        base = 5.05
        for j, v in enumerate(vals):
            h = v / 70 * 0.7
            rect(sh, x0 + j * 0.28, base - h, 0.2, h, (TEAL if ok else RED) if v == max(vals) else "B8C0CC")
        rect(sh, x0 + 2 * 0.28, base + 0.04, 0.2, 0.05, NAVY)
        text(sh, x0, base + 0.12, 2.24, 0.3, "✓ Đúng" if ok else "✗ Sai", 13, GREEN if ok else RED, True, C)
    text(sh, 0.8, 5.65, 6.2, 0.26, "Vạch dưới chân cột: vị trí câu bằng chứng", 11.5, MUTED)
    text(sh, 0.8, 6.1, 6.2, 0.4, "Xét từng head trong 756 head, trên 2.376 mẫu; chỉ số này gọi là hit@1", 12.5, INK)
    card(sh, 7.33, 1.85, 5.45, 5.0)
    text(sh, 7.55, 2.02, 5.0, 0.3, "Tỷ lệ chọn đúng câu bằng chứng", 15, INK, True)
    for k, (lab, v, col) in enumerate((("Head tốt nhất", 0.878, TEAL), ("Trung bình 756 head", 0.332, "5FA8A5"), ("Chọn ngẫu nhiên", 0.061, "7A8292"))):
        y = 2.6 + k * 0.75
        text(sh, 7.55, y, 1.9, 0.36, lab, 13.5, INK, k == 0, anchor=MID)
        hbar(sh, 9.5, y + 0.06, 2.3, 0.24, v, col)
        text(sh, 11.85, y, 0.85, 0.36, f"{vn(v * 100, 1)} %", 14, col, True, anchor=MID)
    text(sh, 7.55, 5.0, 5.0, 1.6, ["Mười head đứng đầu đều đạt 86,3–87,8 %; 453 head vượt 2 lần mức ngẫu nhiên.",
                                   "Nếu cả 756 head đều có mức thật 33,2 %, giá trị lớn nhất do ngẫu nhiên chỉ khoảng 36,3 %."], 12.5, INK, after=4)


def b_ablation():
    _, sh = new_page(6, "D4", "Xác định câu bằng chứng: chú ý so với context ablation", "",
                     "Mục 6.14.1, Hình 6.9 · 300 mẫu ViWikiFC; head chọn trên 1.536 mẫu khác · ARC-JSD [14] · giới hạn của chú ý khi làm lời giải thích [9], [28]")
    hyp_line(sh, "H3", "ok")
    for k, (title, col, steps, n, nlab, acc) in enumerate((
            ("Dùng chú ý · attention head tốt nhất", TEAL, ["① Một forward pass qua tài liệu và câu trả lời", "② Chọn chunk nhận nhiều chú ý nhất"], 1, "1", 0.850),
            ("Context ablation · ARC-JSD (ICLR 2026)", AMBER, ["① Bỏ lần lượt từng chunk, mỗi lần chạy lại một forward pass",
                                                               "② Chọn chunk mà khi bỏ đi, phân phối xác suất của câu trả lời thay đổi nhiều nhất"], 10.9, "≈ 10,9", 0.733))):
        x = 0.55 + k * 6.18
        card(sh, x, 1.85, 6.05, 4.25, accent=col)
        text(sh, x + 0.22, 2.02, 5.6, 0.32, title, 15, col, True)
        text(sh, x + 0.22, 2.5, 5.6, 1.6, steps, 14, INK, after=6)
        text(sh, x + 0.22, 3.9, 5.6, 0.28, "Số forward pass mỗi mẫu", 12.5, MUTED)
        for j in range(11):
            f = min(1.0, max(0.0, n - j))
            if f > 0:
                rect(sh, x + 0.25 + j * 0.36, 4.28, 0.28 * f, 0.28, col)
        text(sh, x + 0.25 + (1 if n == 1 else 11) * 0.36 + 0.05, 4.22, 1.0, 0.4, nlab, 16, col, True, anchor=MID)
        text(sh, x + 0.22, 4.95, 5.6, 0.28, "Chọn đúng chunk chứa câu bằng chứng", 12.5, MUTED)
        hbar(sh, x + 0.25, 5.38, 4.4, 0.3, acc, col)
        text(sh, x + 4.75, 5.3, 1.1, 0.45, f"{vn(acc * 100, 1)} %", 17, col, True, anchor=MID)


def conclusion_table(sh, y0, row_h):
    text(sh, 0.8, y0, 5.0, 0.26, "Giả thuyết", 12, MUTED, True)
    text(sh, 6.95, y0, 3.8, 0.26, "Kết quả làm căn cứ", 12, MUTED, True)
    text(sh, 10.95, y0, 1.7, 0.26, "Kết luận", 12, MUTED, True, C)
    rows = [("H1", "0,745 so với 0,656; tương đương PhoBERT (0,749), thấp hơn XLM-R 0,031", "ok"),
            ("H2", "Cả tám khoảng tin cậy chứa 0", "no"),
            ("H3", "87,8 %, gấp 14,3 lần ngẫu nhiên", "ok"),
            ("H4", "4/4 đặc trưng đúng hướng; thay đổi nhỏ", "dir"),
            ("H5", "Macro-F1 ba lớp giảm mạnh; nhị phân 0,63–0,78", "part")]
    for k, (key, ev, vd) in enumerate(rows):
        y = y0 + 0.35 + k * row_h
        if k:
            line(sh, 0.8, y - 0.04, 12.55, y - 0.04, "DDE2EA", 0.75)
        box(sh, 0.8, y + (row_h - 0.46) / 2 + 0.03, 0.36, 0.36, NAVY, r=0.18)
        text(sh, 0.8, y + (row_h - 0.46) / 2 + 0.03, 0.36, 0.36, key, 11.5, WHITE, True, C, MID)
        text(sh, 1.3, y, 5.5, row_h - 0.05, HYP[key], 14, INK, True, anchor=MID)
        text(sh, 6.95, y, 3.9, row_h - 0.05, ev, 12.5, INK, anchor=MID)
        lab, col = VERD[vd]
        pill(sh, 10.95, y + (row_h - 0.42) / 2, 1.7, 0.34, lab, col, 11.5)


def b_conclusion():
    _, sh = new_page(8, "D5", "Kết luận: kiểm định năm giả thuyết",
                     "H1, H3 được ủng hộ; H4 được ủng hộ về hướng; H5 được ủng hộ một phần; H2 không được ủng hộ",
                     "Bảng 1.1, 7.1, mục 8.1 · các dự đoán chính được ghi vào kho mã nguồn trước khi chạy thí nghiệm")
    card(sh, 0.55, 1.75, 12.23, 5.05)
    conclusion_table(sh, 1.9, 0.9)


def b_outcomes():
    _, sh = new_page(8, "D6", "Kết quả đạt được, hạn chế và hướng phát triển",
                     "Tín hiệu chú ý đủ để phát hiện ảo giác với rất ít tham số cần huấn luyện, và tập trung đúng vào câu bằng chứng",
                     "Mục 8.1–8.3, mục 7.5")
    cols = [("Kết quả đạt được", GREEN, "circle-check", ["Tương đương PhoBERT, chỉ huấn luyện một bộ phân loại tuyến tính",
                                                        "Chú ý trùng câu bằng chứng, vượt xa ngẫu nhiên và hơn context ablation",
                                                        "Một GPU: thư viện Python, REST API, Docker, kiểm thử tự động"]),
            ("Hạn chế", RED, "triangle-alert", ["Chunk-aware không làm tăng macro-F1", "Chuyển bộ dữ liệu: ba lớp giảm mạnh, nhị phân còn giữ được",
                                                "Một nhãn cho cả câu trả lời, chưa chỉ ra vị trí ảo giác", "Tự kiểm tra: mới đo thời gian, chưa đo hiệu năng"]),
            ("Hướng phát triển", TEAL, "rocket", ["Gán nhãn và phát hiện từng mệnh đề", "Kết hợp chú ý (mạnh ở nội tại) với encoder (mạnh ở ngoại lai)",
                                                  "Chỉ tính chú ý của câu trả lời, để xử lý tài liệu dài hơn"])]
    for k, (h, col, ic, items) in enumerate(cols):
        x = 0.55 + k * 4.15
        card(sh, x, 1.8, 3.95, 4.6, accent=col)
        head(sh, x + 0.22, 2.0, 3.6, h, col, ic)
        text(sh, x + 0.22, 2.6, 3.55, 3.7, [f"•  {t_}" for t_ in items], 16, INK, after=12)


def b_refs():
    _, sh = new_page(8, "D7", "Tài liệu tham khảo chính", "Số trong ngoặc theo danh mục 29 tài liệu của quyển khóa luận",
                     "Danh mục đầy đủ ở cuối quyển khóa luận")
    left = [("PHƯƠNG PHÁP NỀN VÀ HƯỚNG LIÊN QUAN", [("[3]", "Chuang và cộng sự (2024). Lookback Lens. EMNLP 2024"), ("[27]", "Vaswani và cộng sự (2017). Attention Is All You Need. NeurIPS 30"),
                                                  ("[21]", "Sun và cộng sự (2025). ReDeEP. ICLR 2025"), ("[18]", "Ogasa và Arase (2025). Multi-View Attention Features. arXiv"),
                                                  ("[14]", "Li và cộng sự (2026). ARC-JSD. ICLR 2026")]),
            ("DỮ LIỆU", [("[16]", "Nguyen và cộng sự (2026). ViHallu Challenge. arXiv:2601.04711"), ("[25]", "UIT Data Science Challenge 2023 (ISE-DSC01)."),
                         ("[12]", "Le và cộng sự (2024). ViWikiFC. arXiv:2405.07615"), ("[24]", "Tran và cộng sự (2025). ViFactCheck. AAAI 2025")])]
    right = [("PHƯƠNG PHÁP SO SÁNH", [("[17]", "Nguyen và Nguyen (2020). PhoBERT. Findings of EMNLP 2020"), ("[5]", "Conneau và cộng sự (2020). XLM-R. ACL 2020"),
                                    ("[29]", "Zheng và cộng sự (2023). LLM-as-a-Judge. NeurIPS 36")]),
             ("MÔ HÌNH VÀ NỀN TẢNG", [("[19]", "Qwen Team (2024). Qwen2.5 Technical Report. arXiv:2412.15115"), ("[13]", "Lewis và cộng sự (2020). Retrieval-Augmented Generation. NeurIPS"),
                                     ("[10]", "Ji và cộng sự (2023). Survey of Hallucination in NLG. ACM CSUR")]),
             ("BỐI CẢNH ỨNG DỤNG", [("[1]", "Quốc hội (2025). Luật Bảo vệ dữ liệu cá nhân. Luật số 91/2025/QH15")])]
    for x, groups in ((0.55, left), (6.75, right)):
        card(sh, x, 1.75, 6.03, 5.05)
        y = 1.92
        for g, items in groups:
            text(sh, x + 0.22, y, 5.6, 0.3, g, 12, TEAL, True)
            y += 0.36
            for key, ref in items:
                text(sh, x + 0.22, y, 0.6, 0.3, key, 12.5, NAVY, True)
                text(sh, x + 0.8, y, 5.1, 0.3, ref, 12.5, INK)
                y += 0.38
            y += 0.15


# ============================================================================== build
PAGES = [cover, p_rag, b_internal, p_approaches, page4, p_lookback, p_data, page7, p_features, page9, p_system, page11, page12,
         p_intervene, p_cost, p_discuss, page16, thanks,
         b_types, b_hypotheses, b_hit1, b_ablation, b_conclusion, b_outcomes, b_refs]


def export_pdf(path):
    """PDF through PowerPoint itself, so that what is checked is what will be shown."""
    import win32com.client
    app = win32com.client.DispatchEx("PowerPoint.Application")
    pres = app.Presentations.Open(str(path.resolve()), True, False, False)
    pres.SaveAs(str(path.resolve().with_suffix(".pdf")), 32)
    pres.Close()
    app.Quit()


def main():
    for f in PAGES:
        f()
    prs.core_properties.title = "Phát hiện ảo giác cho LLM tăng cường truy xuất tiếng Việt dựa trên tín hiệu chú ý nội tại"
    prs.core_properties.author = "Nguyễn Ngọc Lân, Nguyễn Tấn Minh"
    prs.core_properties.last_modified_by = "Nguyễn Ngọc Lân"
    prs.core_properties.comments = ""
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    print(out, len(prs.slides), "trang")
    if "--pdf" in sys.argv:
        export_pdf(out)


if __name__ == "__main__":
    main()
