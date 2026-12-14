#!/usr/bin/env python3
"""把 PPTX 的标准文本框/图片/线条转成可缩放的 HTML 幻灯片。

只处理普通文本框、图片、线条、矩形和渐变遮罩；SmartArt、图表、动画不在这里处理。
生成结果是一个 1600x900 的固定画布，外层用 transform 等比缩放。
"""
from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.enum.dml import MSO_FILL
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

W, H = 1600, 900
FONT_PX_PER_PT = W / ((13.319444444444445) * 72)
FONT_MAP = {
    "Noto Sans SC": "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif",
    "Noto Serif SC": "'Noto Serif SC', 'Songti SC', 'SimSun', serif",
    "Inter": "Inter, 'Helvetica Neue', Arial, sans-serif",
    "方正公文小标宋": "'Noto Serif SC', 'Songti SC', 'SimSun', serif",
}
SERIF_FONTS = {"Noto Serif SC", "方正公文小标宋"}


def rgb(color) -> str | None:
    try:
        return "#" + str(color.rgb)
    except Exception:
        return None


def px(value) -> float:
    return float(value) / 914400 * W / 13.319444444444445


def py(value) -> float:
    return float(value) / 914400 * H / 7.5


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def alpha_of(color_element) -> float:
    alpha = color_element.find(".//" + qn("a:alpha"))
    if alpha is None:
        return 1.0
    return int(alpha.get("val", "100000")) / 100000


def gradient_css(shape, slide_index: int) -> str | None:
    fill = shape.fill
    if fill.type != MSO_FILL.GRADIENT:
        return None
    stops = []
    for stop in fill.gradient_stops:
        color = rgb(stop.color)
        if not color:
            continue
        a = alpha_of(stop.color._xFill)
        # convert #RRGGBB + alpha to rgba()
        r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        stops.append((float(stop.position), f"rgba({r},{g},{b},{a:.3f})"))
    if not stops:
        return None
    angle = float(getattr(fill, "gradient_angle", 0) or 0)
    # DrawingML angle: 0 = left-to-right, 90 = top-to-bottom, 270 = bottom-to-top.
    # 底部压暗的遮罩在 PPT 里常写成 270，视觉上要的是自上而下变深，这里按形状位置兜底。
    bottom_anchored = abs((shape.top + shape.height) - PRESENTATION_HEIGHT_EMU) < 30000
    if bottom_anchored and 260 <= angle <= 280:
        direction = "to bottom"
    else:
        direction = {0: "to right", 90: "to bottom", 180: "to left", 270: "to top"}.get(round(angle) % 360, "to bottom")
    return f"linear-gradient({direction}, " + ", ".join(f"{c} {p * 100:.1f}%" for p, c in stops) + ")"


def run_html(run, default_font="Noto Sans SC") -> str:
    text = run.text
    if not text:
        return ""
    font_name = run.font.name or default_font
    css_font = FONT_MAP.get(font_name, FONT_MAP["Noto Sans SC"])
    size = run.font.size.pt if run.font.size else 14
    size_px = size * FONT_PX_PER_PT
    weight = 700 if run.font.bold else 400
    color = rgb(run.font.color) or "#1F2937"
    style = [
        f"font-family:{css_font}",
        f"font-size:{size_px:.2f}px",
        f"font-weight:{weight}",
        f"color:{color}",
    ]
    # OOXML spc 单位是 1/100 pt，转成 px。
    rPr = run._r.find(qn("a:rPr"))
    if rPr is not None and rPr.get("spc"):
        style.append(f"letter-spacing:{int(rPr.get('spc')) / 100 * FONT_PX_PER_PT:.2f}px")
    if run.font.italic:
        style.append("font-style:italic")

    def span(chunk: str, latin: bool = False) -> str:
        extra = " class=\"latin\"" if latin else ""
        return f"<span{extra} style=\"{';'.join(style)}\">{esc(chunk)}</span>"

    # 标题/衬线字体里的拉丁字母，原稿看起来更接近无衬线；单独切出来。
    if font_name in SERIF_FONTS:
        pieces = re.split(r"([A-Za-z0-9][A-Za-z0-9 .&+/%-]*)", text)
        out = []
        for i, piece in enumerate(pieces):
            if not piece:
                continue
            out.append(span(piece, latin=(i % 2 == 1)))
        return "".join(out)
    return span(text)


def text_box_html(shape) -> str:
    left, top = px(shape.left), py(shape.top)
    width, height = px(shape.width), py(shape.height)
    wrap = "nowrap" if shape.text_frame.word_wrap is False else "pre-wrap"
    parts = []
    for para in shape.text_frame.paragraphs:
        runs = "".join(run_html(r) for r in para.runs)
        if not runs:
            continue
        align = {
            PP_ALIGN.LEFT: "left",
            PP_ALIGN.RIGHT: "right",
            PP_ALIGN.CENTER: "center",
            PP_ALIGN.JUSTIFY: "justify",
        }.get(para.alignment, "left")
        sizes = [r.font.size.pt for r in para.runs if r.font.size]
        base_size = max(sizes) if sizes else 14
        line = para.line_spacing
        if isinstance(line, (int, float)):
            value = float(line)
            # 0.96 的多段落标题在 PowerPoint 里是“接近单倍行距”，
            # 但网页按 0.96em 会压在一起，这里补到 1.30。
            if len(shape.text_frame.paragraphs) > 1 and 0.95 <= value <= 0.97 and base_size < 50:
                value = 1.30
            line_css = f"{value:.3f}"
        elif line is not None:
            line_css = f"{float(line.pt) * FONT_PX_PER_PT:.2f}px"
        else:
            line_css = "1"
        margin = ""
        if para.space_before is not None:
            margin += f"margin-top:{float(para.space_before.pt) * FONT_PX_PER_PT:.2f}px;"
        if para.space_after is not None:
            margin += f"margin-bottom:{float(para.space_after.pt) * FONT_PX_PER_PT:.2f}px;"
        parts.append(
            f"<p style=\"margin:0;text-align:{align};line-height:{line_css};font-size:{base_size * FONT_PX_PER_PT:.2f}px;{margin}\">{runs}</p>"
        )
    if not parts:
        return ""
    return (
        f'<div class="shape text" style="left:{left:.2f}px;top:{top:.2f}px;'
        f'width:{width:.2f}px;height:{height:.2f}px;white-space:{wrap};">'
        + "".join(parts)
        + "</div>"
    )


def picture_html(shape, assets_dir: Path, slide_no: int) -> str:
    image = shape.image
    ext = "webp"
    out = assets_dir / f"slide{slide_no:02d}-{shape.shape_id}.{ext}"
    if not out.exists():
        import io
        img = Image.open(io.BytesIO(image.blob)).convert("RGB")
        # 控制在 2200px 以内，避免网页图片过大。
        if max(img.size) > 2200:
            img.thumbnail((2200, 2200), Image.LANCZOS)
        img.save(out, "WEBP", quality=88, method=6)

    box_w, box_h = px(shape.width), py(shape.height)
    img_w, img_h = image.size
    crop_l = float(shape.crop_left or 0)
    crop_r = float(shape.crop_right or 0)
    crop_t = float(shape.crop_top or 0)
    crop_b = float(shape.crop_bottom or 0)
    visible_w = max(0.001, 1 - crop_l - crop_r)
    visible_h = max(0.001, 1 - crop_t - crop_b)
    # 按可见区域做 cover，保证容器里刚好是 PPT 裁完的那块。
    scale = max(box_w / (visible_w * img_w), box_h / (visible_h * img_h))
    render_w, render_h = img_w * scale, img_h * scale
    off_x, off_y = -crop_l * render_w, -crop_t * render_h
    return (
        f'<div class="shape photo-frame" style="left:{px(shape.left):.2f}px;top:{py(shape.top):.2f}px;'
        f'width:{box_w:.2f}px;height:{box_h:.2f}px;">'
        f'<img src="./assets/{out.name}" alt="" style="left:{off_x:.2f}px;top:{off_y:.2f}px;'
        f'width:{render_w:.2f}px;height:{render_h:.2f}px;">'
        f"</div>"
    )


def fallback_html(slide_no: int, fallback_source: Path, assets_dir: Path) -> str:
    src = fallback_source / f"{slide_no:02d}.webp"
    if not src.exists():
        raise FileNotFoundError(f"fallback slide not found: {src}")
    out = assets_dir / f"fallback-{slide_no:02d}.webp"
    out.write_bytes(src.read_bytes())
    return (
        f'<section class="slide slide-fallback" data-page="{slide_no}" aria-label="第 {slide_no} 页（图片兜底）">'
        f'<div class="canvas"><img class="fallback-img" src="./assets/{out.name}" alt=""></div>'
        f"</section>"
    )


def line_html(shape) -> str:
    color = rgb(shape.line.color) or "#D9E2EC"
    width_pt = shape.line.width.pt if shape.line.width else 1
    thickness = max(1.0, float(width_pt) * FONT_PX_PER_PT)
    left, top = px(shape.left), py(shape.top)
    length_x, length_y = px(shape.width), py(shape.height)
    cx, cy = left + length_x / 2, top + length_y / 2
    rotation = float(shape.rotation or 0) % 360
    if 80 <= rotation <= 100 or 260 <= rotation <= 280:
        length = max(length_x, length_y)
        return (
            f'<div class="shape line" style="left:{cx - thickness / 2:.2f}px;'
            f'top:{cy - length / 2:.2f}px;width:{thickness:.2f}px;height:{length:.2f}px;'
            f'background:{color};"></div>'
        )
    return (
        f'<div class="shape line" style="left:{left:.2f}px;top:{cy - thickness / 2:.2f}px;'
        f'width:{length_x:.2f}px;height:{thickness:.2f}px;background:{color};"></div>'
    )


def shape_html(shape, assets_dir: Path, slide_no: int) -> str:
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return picture_html(shape, assets_dir, slide_no)
    if shape.shape_type == MSO_SHAPE_TYPE.LINE:
        return line_html(shape)
    if getattr(shape, "has_text_frame", False) and shape.has_text_frame and shape.text_frame.text.strip():
        return text_box_html(shape)
    if shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
        left, top = px(shape.left), py(shape.top)
        width, height = px(shape.width), py(shape.height)
        background = None
        try:
            if shape.fill.type == MSO_FILL.SOLID:
                background = rgb(shape.fill.fore_color)
            elif shape.fill.type == MSO_FILL.GRADIENT:
                background = gradient_css(shape, slide_no)
        except Exception:
            pass
        radius = ""
        try:
            if shape.auto_shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
                adj = float(shape.adjustments[0]) if len(shape.adjustments) else 0
                if adj > 0:
                    radius = f"border-radius:{adj * min(width, height):.2f}px;"
        except Exception:
            pass
        if background:
            return (
                f'<div class="shape block" style="left:{left:.2f}px;top:{top:.2f}px;'
                f'width:{width:.2f}px;height:{height:.2f}px;background:{background};{radius}"></div>'
            )
    return ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pptx", required=True)
    parser.add_argument("--slides", required=True, help="1-based, comma separated")
    parser.add_argument("--out", required=True)
    parser.add_argument("--title", default="课件 HTML 预览")
    parser.add_argument("--fallback-slides", default="", help="1-based, comma separated; use rendered slide images")
    parser.add_argument("--fallback-source", default="public/lectures/library/decks/ai-real-work/slides")
    args = parser.parse_args()

    global PRESENTATION_HEIGHT_EMU
    prs = Presentation(args.pptx)
    PRESENTATION_HEIGHT_EMU = prs.slide_height
    out_dir = Path(args.out)
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    selected = [int(x.strip()) for x in args.slides.split(",") if x.strip()]
    fallback = {int(x.strip()) for x in args.fallback_slides.split(",") if x.strip()}
    fallback_source = Path(args.fallback_source)
    slides_html = []
    all_text = []
    for idx in selected:
        if idx in fallback:
            slides_html.append(fallback_html(idx, fallback_source, assets_dir))
            continue
        slide = prs.slides[idx - 1]
        pieces = []
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                all_text.append(shape.text_frame.text)
            pieces.append(shape_html(shape, assets_dir, idx))
        slides_html.append(
            f'<section class="slide" data-page="{idx}" aria-label="第 {idx} 页">'
            f'<div class="canvas">{"".join(p for p in pieces if p)}</div></section>'
        )
    # 封面需要深蓝底，第三页白底；按页取背景。
    bg_map = {}
    for n in selected:
        try:
            bg_map[n] = rgb(prs.slides[n - 1].background.fill.fore_color)
        except Exception:
            bg_map[n] = None
    for n, color in bg_map.items():
        if n == 1:
            color = "#072A56"
        elif not color:
            color = "#FFFFFF"
        if n in fallback:
            color = "#FFFFFF"
        slides_html = [
            s.replace(
                f'<section class="slide" data-page="{n}"',
                f'<section class="slide slide-dark" data-page="{n}" data-bg="{color}" style="background:{color}"',
                1,
            ) if (n == 1 or color.upper() not in ("#FFFFFF", "#FFF")) else s.replace(
                f'<section class="slide" data-page="{n}"',
                f'<section class="slide" data-page="{n}" data-bg="{color}" style="background:{color}"',
                1,
            )
            if f'data-page="{n}"' in s else s
            for s in slides_html
        ]

    # 字体子集需要的字符
    ui_text = ("课件库返回上一页下一页全屏退出放映HTML 版预览第页共页左右方向键翻页Esc退出全屏"
               "文字是文字图片是图片第页为图片兜底其余为HTML 文本可直接改文字后重新发布")
    all_text.append(ui_text)
    subset_text_path = out_dir / ".subset-text.txt"
    subset_text_path.write_text("\n".join(all_text), encoding="utf-8")

    css = (Path(__file__).parent / "html_deck.css").read_text(encoding="utf-8")
    js = (Path(__file__).parent / "html_deck.js").read_text(encoding="utf-8")
    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{esc(args.title)} · MICANG AI</title>
<link rel="stylesheet" href="./deck.css">
</head>
<body>
<div class="deck-app">
  <header class="deck-bar">
    <a class="deck-back" href="../../../">← 课件库</a>
    <div class="deck-title"><strong>HTML 版预览</strong><span>{len(selected)} 页 · 文字是文字，图片是图片</span></div>
    <div class="deck-tools">
      <button type="button" data-prev aria-label="上一页">←</button>
      <span class="deck-counter" data-counter>1 / {len(selected)}</span>
      <button type="button" data-next aria-label="下一页">→</button>
      <button type="button" class="deck-full" data-full>全屏</button>
    </div>
  </header>
  <main class="deck-stage" data-stage>
    {''.join(slides_html)}
  </main>
  <footer class="deck-foot">
    <span>MICANG AI · 课件库 HTML 原型</span>
    <span>第 2 页为图片兜底，其余为 HTML 文本；可直接改文字后重新发布</span>
  </footer>
</div>
<script src="./deck.js?v=20261214-key"></script>
</body>
</html>
"""
    (out_dir / "deck.css").write_text(css, encoding="utf-8")
    (out_dir / "deck.js").write_text(js, encoding="utf-8")
    (out_dir / "index.html").write_text(doc, encoding="utf-8")
    print(f"wrote {out_dir / 'index.html'}")


if __name__ == "__main__":
    main()
