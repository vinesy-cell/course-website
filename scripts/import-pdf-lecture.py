#!/usr/bin/env python3
"""把一份 PDF 课件导入 MICANG AI 课程课件库，并生成 HTML 版。

做法：
1. 原页渲染为 slides/NN.webp（图片版兜底和封面）；
2. 去掉 PDF 文字层，留下背景图 assets/bg-NN.webp；
3. 用 HTML/SVG 文字层按原始坐标重新排版，保留可选中的文字；
4. 生成 html-preview/index.html、slides.json，并更新 decks.json。

PDF 里的文字如果是 Type3 字体（字形轮廓），浏览器无法直接复用原字体；
脚本按字号和层级映射到 Noto Serif SC / Noto Sans SC，版面位置和换行保持不变。
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
from collections import Counter
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LIBRARY = ROOT / "public" / "lectures" / "library"
W, H = 1600, 900


def rgb_hex(value: int) -> str:
    return f"#{value & 0xFFFFFF:06X}"


def is_gray(hex_color: str) -> bool:
    return hex_color.upper() in {"#78849B", "#8FA3B8", "#A6A6A6", "#71879B"}


def collect_page(page: fitz.Page) -> tuple[list[dict], list[tuple[float, float, float, float]]]:
    """读取页面文字，返回 span 列表和需要擦除的文字行 bbox。"""
    spans: list[dict] = []
    line_rects: list[tuple[float, float, float, float]] = []
    data = page.get_text("dict")
    for block in data.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            line_spans = [s for s in line.get("spans", []) if s.get("text", "").strip()]
            if not line_spans:
                continue
            line_rects.append(tuple(line["bbox"]))
            line_text = "".join(s.get("text", "") for s in line_spans).strip()
            max_size = max(float(s.get("size", 0)) for s in line_spans)
            first_color = rgb_hex(int(line_spans[0].get("color", 0)))
            # 大标题用宋体；正文和章节标题用黑体。字号阈值来自这份课件的层级：
            # 20pt 以上是封面/篇章标题，12pt 左右是正文小标题。
            if max_size >= 18:
                family = "Noto Serif SC"
                weight = 700
            elif is_gray(first_color):
                family = "Noto Sans SC"
                weight = 400
            elif first_color.upper() in {"#FFFFFF", "#FF6A00", "#FF0000"}:
                family = "Noto Sans SC"
                weight = 700
            elif first_color.upper() == "#003F88" and max_size >= 10.5 and len(line_text) <= 24:
                family = "Noto Sans SC"
                weight = 700
            elif first_color.upper() == "#0F2346" and max_size >= 10.5 and len(line_text) <= 14:
                family = "Noto Sans SC"
                weight = 700
            else:
                family = "Noto Sans SC"
                weight = 400
            for span in line_spans:
                x0, y0, x1, y1 = span["bbox"]
                ox, oy = span["origin"]
                spans.append({
                    "text": span["text"],
                    "x": ox,
                    "y": oy,
                    "w": max(0.1, x1 - x0),
                    "size": float(span["size"]),
                    "color": rgb_hex(int(span.get("color", 0))),
                    "family": family,
                    "weight": weight,
                    "italic": False,
                })
    return spans, line_rects


def render_page(page: fitz.Page, out: Path, width: int = W, quality: int = 88) -> None:
    zoom = width / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    tmp = out.with_suffix(".png")
    pix.save(str(tmp))
    Image.open(tmp).convert("RGB").save(out, "WEBP", quality=quality, method=6)
    tmp.unlink()


def edge_color(image_path: Path) -> str:
    im = Image.open(image_path).convert("RGB")
    w, h = im.size
    pixels: list[tuple[int, int, int]] = []
    for x in range(0, w, 8):
        for y in (2, h - 3):
            pixels.append(im.getpixel((x, y)))
    # 取边缘出现最多的颜色；照片延伸页会得到近似主色，不影响正常 16:9 显示。
    return "#%02X%02X%02X" % Counter(pixels).most_common(1)[0][0]


def text_svg(spans: list[dict], page_width: float) -> str:
    scale = W / page_width
    parts = [
        '<svg class="text-layer" viewBox="0 0 1600 900" preserveAspectRatio="none" '
        'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    ]
    for s in spans:
        text = s["text"]
        if not text.strip():
            continue
        attrs = [
            f'x="{s["x"] * scale:.2f}"',
            f'y="{s["y"] * scale:.2f}"',
            f'font-size="{s["size"] * scale:.2f}"',
            f'font-family="{html.escape(s["family"], quote=True)}"',
            f'font-weight="{s["weight"]}"',
            f'fill="{s["color"]}"',
            f'textLength="{s["w"] * scale:.2f}"',
            'lengthAdjust="spacingAndGlyphs"',
        ]
        if s["italic"]:
            attrs.append('font-style="italic"')
        parts.append(f'<text {" ".join(attrs)}>{html.escape(text)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def update_decks(library: Path, deck: dict) -> None:
    decks_path = library / "decks.json"
    data = {"updated": dt.date.today().isoformat(), "decks": []}
    if decks_path.exists():
        try:
            data = json.loads(decks_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    items = [item for item in data.get("decks", []) if item.get("slug") != deck["slug"]]
    items.append(deck)
    items.sort(key=lambda item: item.get("date", ""), reverse=True)
    data["updated"] = dt.date.today().isoformat()
    data["decks"] = items
    decks_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="把 PDF 课程课件导入 MICANG AI 课件库")
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--category", default="课程课件")
    parser.add_argument("--date", required=True)
    parser.add_argument("--description", default="")
    parser.add_argument("--version", required=True)
    parser.add_argument("--template", type=Path, default=DEFAULT_LIBRARY / "decks" / "phd-policy-park" / "html-preview")
    parser.add_argument("--titles-json", type=Path)
    parser.add_argument("--library", type=Path, default=DEFAULT_LIBRARY)
    args = parser.parse_args()

    pdf = Path(args.pdf).expanduser().resolve()
    if not pdf.exists():
        raise SystemExit(f"找不到 PDF：{pdf}")
    if not re.fullmatch(r"[a-z0-9_-]+", args.slug):
        raise SystemExit("slug 只能包含小写字母、数字、短横线和下划线。")

    library = args.library.resolve()
    deck_dir = library / "decks" / args.slug
    html_dir = deck_dir / "html-preview"
    assets_dir = html_dir / "assets"
    slides_dir = deck_dir / "slides"
    for folder in (deck_dir, html_dir, assets_dir, slides_dir):
        folder.mkdir(parents=True, exist_ok=True)

    titles = None
    if args.titles_json:
        titles = json.loads(Path(args.titles_json).read_text(encoding="utf-8"))
    doc = fitz.open(str(pdf))
    if doc.page_count == 0:
        raise SystemExit("PDF 没有页面。")
    if titles is not None and len(titles) != doc.page_count:
        raise SystemExit(f"titles 数量 {len(titles)} 与页数 {doc.page_count} 不一致")

    page_data: list[tuple[int, list[dict], str, float]] = []
    for index, page in enumerate(doc, 1):
        print(f"处理第 {index}/{doc.page_count} 页", flush=True)
        render_page(page, slides_dir / f"{index:02d}.webp", W, 88)
        if index == 1:
            render_page(page, deck_dir / "cover.webp", 1280, 88)

        spans, line_rects = collect_page(page)
        for rect in line_rects:
            page.add_redact_annot(fitz.Rect(rect), fill=False)
        page.apply_redactions(
            images=fitz.PDF_REDACT_IMAGE_NONE,
            graphics=fitz.PDF_REDACT_LINE_ART_NONE,
            text=fitz.PDF_REDACT_TEXT_REMOVE,
        )
        bg = assets_dir / f"bg-{index:02d}.webp"
        render_page(page, bg, W, 82)
        page_data.append((index, spans, edge_color(bg), page.rect.width))

    # 复制通用样式、脚本和字体。
    for name in ("deck.css", "deck.js"):
        shutil.copy2(args.template / name, html_dir / name)
    fonts_src = args.template / "fonts"
    if fonts_src.exists():
        shutil.copytree(fonts_src, html_dir / "fonts", dirs_exist_ok=True)

    if titles is None:
        titles = [f"第 {i} 页" for i in range(1, doc.page_count + 1)]

    sections = []
    for index, spans, bg_color, page_width in page_data:
        title = titles[index - 1]
        if spans:
            section_class = "slide slide-bg"
            content = (
                f'<img class="slide-bg-img" src="./assets/bg-{index:02d}.webp" alt="">'
                + text_svg(spans, page_width)
            )
        else:
            # 极少数整页信息图没有可提取文字，保留整页图片兜底。
            section_class = "slide slide-fallback"
            content = f'<img class="fallback-img" src="./assets/bg-{index:02d}.webp" alt="">'
        sections.append(
            f'<section class="{section_class}" data-page="{index}" data-bg="{bg_color}" '
            f'style="background:{bg_color}" aria-label="第 {index} 页：{html.escape(title)}">'
            f'<div class="canvas">{content}</div></section>'
        )

    deck_title = args.title
    index_html = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{html.escape(deck_title)} · MICANG AI</title>
<link rel="stylesheet" href="./deck.css">
</head>
<body>
<div class="deck-app">
  <header class="deck-bar">
    <a class="deck-back" href="../../../">← 课件库</a>
    <div class="deck-title"><strong>HTML 版课件</strong><span>{doc.page_count} 页 · 背景图 + 可选中文字</span></div>
    <div class="deck-tools">
      <button type="button" data-prev aria-label="上一页">←</button>
      <span class="deck-counter" data-counter>1 / {doc.page_count}</span>
      <button type="button" data-next aria-label="下一页">→</button>
      <button type="button" class="deck-full" data-full>全屏</button>
    </div>
  </header>
  <main class="deck-stage" data-stage>
    {''.join(sections)}
  </main>
  <footer class="deck-foot">
    <span>MICANG AI · 课程课件库</span>
    <span>键盘 ← → 翻页 · F 全屏 · 网址加 ?page=N 直达</span>
  </footer>
</div>
<script src="./deck.js"></script>
</body>
</html>
'''
    (html_dir / "index.html").write_text(index_html, encoding="utf-8")

    (deck_dir / "slides.json").write_text(
        json.dumps({"titles": titles, "notes": [""] * doc.page_count}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    update_decks(library, {
        "slug": args.slug,
        "version": args.version,
        "title": args.title,
        "subtitle": args.subtitle,
        "category": args.category,
        "date": args.date,
        "description": args.description,
        "slides": doc.page_count,
        "cover": f"decks/{args.slug}/cover.webp",
        "htmlPreview": f"decks/{args.slug}/html-preview/?v={args.version}",
        "htmlPreviewLabel": f"HTML 版（{doc.page_count} 页）",
        "htmlPreviewNote": "可选中文字 · 电脑手机都能翻页",
        "primary": "html",
    })
    print(f"完成：{doc.page_count} 页")
    print(f"课件目录：{deck_dir}")


if __name__ == "__main__":
    main()
