#!/usr/bin/env python3
"""把一个 PPTX 导入 MICANG AI 课程课件库。

用法示例：
  python3 scripts/import-lecture.py \
    --pptx "/Users/maxlee/Desktop/某堂课.pptx" \
    --slug "ai-real-work" \
    --title "让 AI 进入真实工作" \
    --subtitle "李凯的 AI 应用课 · 讲师课程介绍" \
    --category "讲师课程介绍" \
    --date "2026-12-04" \
    --description "AI 趋势、办公提效、产业运营：六门课，三个入口。"

脚本会：
1. 用 PowerPoint（或 LibreOffice）把 PPTX 导出为 PDF；
2. 把每一页渲染成 1920px 宽的 WebP，并生成 1280px 封面；
3. 读取演讲者备注，生成 slides.json；
4. 更新 library/decks.json。

导入后需要提交并部署网站，网页才会更新。
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LIBRARY = ROOT / "public" / "lectures" / "library"


def applescript_quote(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def export_with_powerpoint(pptx: Path, pdf: Path) -> None:
    script = f'''
with timeout of 300 seconds
  tell application "Microsoft PowerPoint"
    activate
    open POSIX file "{applescript_quote(str(pptx))}"
    set p to active presentation
    save p in POSIX file "{applescript_quote(str(pdf))}" as save as PDF
    close p saving no
  end tell
end timeout
'''
    with tempfile.NamedTemporaryFile("w", suffix=".applescript", delete=False, encoding="utf-8") as handle:
        handle.write(script)
        script_path = handle.name
    try:
        subprocess.run(["osascript", script_path], check=True, timeout=320)
    finally:
        os.unlink(script_path)


def export_with_libreoffice(pptx: Path, pdf: Path) -> None:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError("没有找到 PowerPoint 或 LibreOffice，无法导出 PDF。")
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(pdf.parent), str(pptx)],
        check=True,
        timeout=320,
    )
    generated = pdf.parent / (pptx.stem + ".pdf")
    if generated != pdf:
        generated.replace(pdf)


def export_pdf(pptx: Path, pdf: Path) -> None:
    if shutil.which("osascript") and Path("/Applications/Microsoft PowerPoint.app").exists():
        try:
            export_with_powerpoint(pptx, pdf)
            if pdf.exists() and pdf.stat().st_size > 0:
                return
        except Exception as error:
            print(f"PowerPoint 导出失败，尝试 LibreOffice：{error}")
    export_with_libreoffice(pptx, pdf)


def extract_meta(pptx: Path, titles_override: list[str] | None) -> tuple[list[str], list[str]]:
    from pptx import Presentation

    prs = Presentation(str(pptx))
    titles: list[str] = []
    notes: list[str] = []
    for index, slide in enumerate(prs.slides, 1):
        try:
            note = slide.notes_slide.notes_text_frame.text.strip()
        except Exception:
            note = ""
        notes.append(note)

        if titles_override and index - 1 < len(titles_override):
            titles.append(titles_override[index - 1])
            continue

        # 粗略取“最像标题”的一段：优先上方、字号大的文本。
        candidates: list[tuple[float, str]] = []
        for shape in slide.shapes:
            if not getattr(shape, "has_text_frame", False):
                continue
            text = " ".join(p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip()).strip()
            if not text:
                continue
            top = shape.top or 0
            sizes = [
                (run.font.size.pt if run.font.size else 0)
                for paragraph in shape.text_frame.paragraphs
                for run in paragraph.runs
            ]
            size = max(sizes) if sizes else 0
            # 页码、页脚、小字不参与标题判断。
            if size and size < 18:
                continue
            score = size * 1.0 - (top / 914400) * 2.0
            candidates.append((score, text.replace("\n", " ")[:80]))
        titles.append(max(candidates, key=lambda item: item[0])[1] if candidates else f"第 {index} 页")
    return titles, notes


def render_pdf(pdf: Path, deck_dir: Path, width: int) -> int:
    import fitz
    from PIL import Image

    slides_dir = deck_dir / "slides"
    if slides_dir.exists():
        shutil.rmtree(slides_dir)
    slides_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(pdf))
    count = doc.page_count
    if count == 0:
        raise RuntimeError("PDF 没有页面。")

    for index, page in enumerate(doc, 1):
        zoom = width / page.rect.width
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        temp_png = deck_dir / f".slide-{index:02d}.png"
        pix.save(str(temp_png))
        image = Image.open(temp_png).convert("RGB")
        image.save(slides_dir / f"{index:02d}.webp", "WEBP", quality=88, method=6)
        temp_png.unlink()

    cover_width = min(1280, width)
    zoom = cover_width / doc[0].rect.width
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    temp_cover = deck_dir / ".cover.png"
    pix.save(str(temp_cover))
    Image.open(temp_cover).convert("RGB").save(deck_dir / "cover.webp", "WEBP", quality=88, method=6)
    temp_cover.unlink()
    return count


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
    parser = argparse.ArgumentParser(description="导入一套课程 PPT 到 MICANG AI 课件库")
    parser.add_argument("--pptx", required=True, help="PPTX 文件路径")
    parser.add_argument("--slug", required=True, help="URL 标识，例如 ai-real-work")
    parser.add_argument("--title", required=True, help="课件标题")
    parser.add_argument("--subtitle", default="", help="副标题")
    parser.add_argument("--category", default="课程课件", help="分类标签")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="课件日期 YYYY-MM-DD")
    parser.add_argument("--description", default="", help="一句话说明")
    parser.add_argument("--width", type=int, default=1920, help="幻灯片图片宽度，默认 1920")
    parser.add_argument("--library", type=Path, default=DEFAULT_LIBRARY, help="课件库目录")
    parser.add_argument("--titles-json", type=Path, help="可选：每页标题的 JSON 数组")
    args = parser.parse_args()

    pptx = Path(args.pptx).expanduser().resolve()
    if not pptx.exists():
        raise SystemExit(f"找不到 PPTX：{pptx}")
    if not args.slug.replace("-", "").replace("_", "").isalnum():
        raise SystemExit("slug 只能包含字母、数字、短横线和下划线。")

    library = args.library.resolve()
    deck_dir = library / "decks" / args.slug
    deck_dir.mkdir(parents=True, exist_ok=True)

    titles_override = None
    if args.titles_json:
        titles_override = json.loads(Path(args.titles_json).read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(prefix="micang-lecture-") as temp:
        pdf = Path(temp) / f"{args.slug}.pdf"
        print(f"导出 PDF：{pptx.name}")
        export_pdf(pptx, pdf)
        print(f"渲染幻灯片：{pdf}")
        count = render_pdf(pdf, deck_dir, args.width)

    titles, notes = extract_meta(pptx, titles_override)
    if len(titles) < count:
        titles.extend([f"第 {index} 页" for index in range(len(titles) + 1, count + 1)])
    if len(notes) < count:
        notes.extend([""] * (count - len(notes)))

    (deck_dir / "slides.json").write_text(
        json.dumps({"titles": titles[:count], "notes": notes[:count]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    update_decks(
        library,
        {
            "slug": args.slug,
            "title": args.title,
            "subtitle": args.subtitle,
            "category": args.category,
            "date": args.date,
            "description": args.description,
            "slides": count,
            "cover": f"decks/{args.slug}/cover.webp",
        },
    )

    print(f"完成：{count} 页")
    print(f"课件目录：{deck_dir}")
    print("下一步：提交并推送网站仓库，然后运行同步脚本部署。")


if __name__ == "__main__":
    main()
