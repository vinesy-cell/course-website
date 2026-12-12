#!/usr/bin/env python3
"""把「活动与现场」的原图做成 3:4 竖版封面。

公众号后台给的 cover 多为 1:1，直接裁成 21:9 会把画面切掉大半；
这里改成竖版：原图整体保留，四周用同一张图的模糊底补满，
既能占满卡片，也不切内容。

用法：python3 scripts/make-scene-covers.py --src /tmp/scene_src
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "assets" / "articles"
TARGET = (1080, 1440)
QUALITY = 84


def load_source(directory: Path, key: str) -> Path | None:
    for ext in ("jpg", "jpeg", "png", "webp"):
        candidate = directory / f"{key}.{ext}"
        if candidate.exists():
            return candidate
    return None


def render(source: Path) -> Image.Image:
    with Image.open(source) as raw:
        image = raw.convert("RGB")

    # 背景：铺满 3:4 后模糊，避免出现纯色边
    background = Image.new("RGB", TARGET)
    ratio = max(TARGET[0] / image.width, TARGET[1] / image.height)
    scaled = image.resize(
        (max(TARGET[0], round(image.width * ratio)), max(TARGET[1], round(image.height * ratio))),
        Image.Resampling.LANCZOS,
    )
    left = (scaled.width - TARGET[0]) // 2
    top = (scaled.height - TARGET[1]) // 2
    background.paste(scaled.crop((left, top, left + TARGET[0], top + TARGET[1])))
    background = background.filter(ImageFilter.GaussianBlur(26))

    # 前景：原图整张放进竖版，短边贴边
    fit = min(TARGET[0] / image.width, TARGET[1] / image.height)
    foreground = image.resize(
        (round(image.width * fit), round(image.height * fit)),
        Image.Resampling.LANCZOS,
    )
    canvas = background.copy()
    canvas.paste(
        foreground,
        ((TARGET[0] - foreground.width) // 2, (TARGET[1] - foreground.height) // 2),
    )
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True, help="原图目录，文件名以图片键命名")
    args = parser.parse_args()
    src = Path(args.src)

    data = json.loads((ROOT / "content" / "scenes.json").read_text(encoding="utf-8"))
    written = 0
    missing: list[str] = []
    for item in data["items"]:
        key = item["imageKey"] or Path(item["image"]).stem
        source = load_source(src, key)
        if source is None:
            missing.append(key)
            continue
        render(source).save(OUT / f"{key}.webp", "WEBP", quality=QUALITY, method=6)
        written += 1
    print(f"wrote {written} scene covers at {TARGET[0]}x{TARGET[1]}")
    if missing:
        raise SystemExit("missing sources:\n" + "\n".join(missing))


if __name__ == "__main__":
    main()
