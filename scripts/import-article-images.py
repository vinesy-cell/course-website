#!/usr/bin/env python3
"""Normalize archived article artwork into the site's article image folder.

Source artwork lives in the MaxNote archive and is never exposed by the public
site. The script writes one 21:9 WebP per article to src/assets/articles/.
The output filename is the article's public image key.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
MAXNOTE = (
    Path.home()
    / "Documents"
    / "MAXNOTE"
    / "01_MICANG AI"
    / "09_品牌与内容资源"
    / "02_内容与文章"
    / "01_内容平台"
    / "01_公众号"
    / "03_已发布归档"
    / "02_归档包"
)
OUT = ROOT / "src" / "assets" / "articles"
GENERATED = Path("/tmp/article-covers")
TARGET = (1680, 720)
QUALITY = 84

# 已人工定稿、不希望被归档配图覆盖的封面（键为文章图片 slug）。
KEEP = {
    "opc-2026-03-25",
    "park-2026-05-20-2",
    "park-2026-06-18",
    "city-2026-06-19",
    "ai-2026-06-23",
    "park-2026-06-24",
    "opc-2026-07-29",
    "park-2026-08-26-2",
    "ai-2026-12-09",
    "scene-2026-12-24",
    "scene-2026-12-12",
    "scene-2026-11-30",
    "scene-2026-11-28",
    "scene-2026-11-21",
    "scene-2026-11-20",
    "scene-2026-11-09",
    "scene-2026-11-04",
    "scene-2026-10-21",
    "scene-2026-10-17",
    "scene-2026-10-01",
    "scene-2026-09-10",
    "scene-2026-08-30",
    "scene-2026-08-26",
    "scene-2026-08-24",
    "scene-2026-08-23",
    "scene-2026-08-22",
    "scene-2026-08-21",
    "scene-2026-08-20",
    "scene-2026-08-19",
    "scene-2026-08-17-3",
    "scene-2026-08-17-2",
    "scene-2026-08-17-1",
    "scene-2026-08-16",
    "scene-2026-08-15",
    "scene-2026-08-14",
    "scene-2026-08-12-1",
    "scene-2026-08-12-2",
    "scene-2026-08-11",
    "scene-2026-08-10",
    "scene-2026-08-09",
    "scene-2026-08-08",
    "scene-2026-08-07",
    "scene-2026-08-06",
    "scene-2026-08-05",
    "scene-2026-08-03-1",
    "scene-2026-08-03-2",
    "scene-2026-08-02-1",
    "scene-2026-08-02-2",
    "scene-2026-08-01",
    "scene-2026-07-31",
    "scene-2026-07-29-3",
    "scene-2026-07-29-1",
    "scene-2026-07-29-2",
    "scene-2026-07-27-2",
    "scene-2026-07-27-3",
    "scene-2026-07-27-1",
    "scene-2026-07-26-2",
    "scene-2026-07-26-1",
    "scene-2026-07-25",
    "scene-2026-07-24-1",
    "scene-2026-07-24-2",
    "scene-2026-07-22-2",
    "scene-2026-07-22-1",
    "scene-2026-07-20-2",
    "scene-2026-07-20-1",
    "scene-2026-07-19",
    "scene-2026-07-18",
    "scene-2026-07-17",
    "scene-2026-07-16",
    "scene-2026-07-14",
    "scene-2026-07-13-1",
    "scene-2026-07-13-2",
    "scene-2026-07-12-1",
    "scene-2026-07-12-2",
    "scene-2026-07-11",
    "scene-2026-07-10-1",
    "scene-2026-07-10-2",
    "scene-2026-07-10-3",
    "scene-2026-07-08-4",
    "scene-2026-07-08-1",
    "scene-2026-07-08-3",
    "scene-2026-07-08-2",
    "scene-2026-07-07",
    "scene-2026-07-06-2",
    "scene-2026-07-06-1",
    "scene-2026-07-05",
    "scene-2026-07-04",
    "scene-2026-07-03",
    "scene-2026-07-02",
    "scene-2026-07-01-2",
    "scene-2026-07-01-1",
    "scene-2026-06-30",
    "scene-2026-06-29-1",
    "scene-2026-06-29-2",
    "scene-2026-06-28",
    "scene-2026-06-26-2",
    "scene-2026-06-26-1",
    "scene-2026-06-24-2",
    "scene-2026-06-24-1",
    "scene-2026-06-24-3",
    "scene-2026-06-23-2",
    "scene-2026-06-23-3",
    "scene-2026-06-23-1",
    "scene-2026-06-22",
    "scene-2026-06-21-1",
    "scene-2026-06-21-3",
    "scene-2026-06-21-2",
    "scene-2026-06-19-2",
    "scene-2026-06-19-3",
    "scene-2026-06-19-1",
    "scene-2026-06-18-1",
    "scene-2026-06-18-2",
    "scene-2026-06-17-2",
    "scene-2026-06-17-1",
    "scene-2026-06-17-3",
    "scene-2026-06-16",
    "scene-2026-06-15",
    "scene-2026-06-14",
    "scene-2026-06-13",
    "scene-2026-06-12",
    "scene-2026-06-11",
    "scene-2026-06-10",
    "scene-2026-06-08-2",
    "scene-2026-06-08-4",
    "scene-2026-06-08-3",
    "scene-2026-06-08-1",
    "scene-2026-06-07-1",
    "scene-2026-06-07-2",
    "scene-2026-06-06",
    "scene-2026-06-05-2",
    "scene-2026-06-05-1",
    "scene-2026-06-04",
    "scene-2026-06-02",
    "scene-2026-06-01-2",
    "scene-2026-06-01-1",
    "scene-2026-06-01-3",
    "scene-2026-05-31",
    "scene-2026-05-30",
    "scene-2026-05-26",
    "scene-2026-05-24",
    "scene-2026-05-21",
    "scene-2026-05-20",
    "scene-2026-05-17",
    "scene-2026-05-11",
    "scene-2026-05-10-2",
    "scene-2026-05-10-1",
    "scene-2026-05-09",
    "scene-2026-05-05",
    "scene-2026-05-04",
    "scene-2026-05-03",
    "scene-2026-05-02",
    "scene-2026-04-30",
    "scene-2026-04-25",
    "scene-2026-04-23",
    "scene-2026-04-18",
    "scene-2026-04-16",
    "scene-2026-04-15",
    "scene-2026-04-08",
    "scene-2026-04-01",
    "scene-2026-03-29-1",
    "scene-2026-03-29-2",
    "scene-2026-03-25",
    "ai-2026-06-15",
    "ai-2026-06-29",
    "ai-2026-07-06",
    "ai-2026-08-28",
    "ai-2026-09-06",
    "ai-2026-09-13",
    "city-2026-06-26",
    "city-2026-07-03",
    "city-2026-07-10",
    "city-2026-08-03",
    "opc-2026-08-02",
    "opc-2026-10-04",
    "opc-2026-10-10",
    "park-2026-07-01",
    "park-2026-07-08",
    "park-2026-08-26",
    "park-2026-10-07",
}

# Existing article artwork in the MaxNote archive. Keyed by (published date,
# category id). The two 2026-03-30 park essays are handled by title below.
SOURCES = {
    ("2026-11-18", "ai"): "123_已发布归档_2026-11_单篇_FDE本事留在企业_正文与配图/2026-11-12_FDE做到最后为什么还得把本事留在企业里_配图/01-main-visual.png",
    ("2026-11-11", "ai"): "122_已发布归档_2026-11_单篇_AI工具退出_正文与配图/2026-10-26_AI工具去留_四节配图/02-Pexels-团队评估实拍.jpg",
    ("2026-11-04", "city"): "127_已发布归档_2026-11_单篇_中国企业到越南_正文与配图/配图-个人观察版/01_胡志明街景.jpg",
    ("2026-10-28", "opc"): "126_已发布归档_2026-10_单篇_OPC被看见的机会_正文与配图/93_配图_04_OPC机会入口/01-main-visual.png",
    ("2026-10-21", "park"): "125_已发布归档_2026-10_单篇_学张江承担_正文与配图/91_配图_02_长期培育/01-main-visual.png",
    ("2026-10-14", "city"): "124_已发布归档_2026-10_单篇_张江后劲_正文与配图/90_配图_01_张江后劲/01-main-visual.png",
    ("2026-08-07", "ai"): "114_已发布归档_2026-08_四大栏目周包_第32周/92_配图_03_AI客户经营/01-main-visual.png",
    ("2026-08-05", "park"): "114_已发布归档_2026-08_四大栏目周包_第32周/91_配图_02_园区企业成长地图/01-main-visual.png",
    ("2026-08-03", "city"): "114_已发布归档_2026-08_四大栏目周包_第32周/90_配图_01_城市企业再次选择/01-main-visual.png",
    ("2026-07-31", "ai"): "112_已发布归档_2026-07_四大栏目周包_第31周/92_配图_03_AI场景负责人/01-main-visual.png",
    ("2026-07-29", "park"): "112_已发布归档_2026-07_四大栏目周包_第31周/91_配图_02_园区问题升级/01-main-visual.png",
    ("2026-07-27", "city"): "112_已发布归档_2026-07_四大栏目周包_第31周/90_配图_01_城市制度确定性/01-main-visual.png",
    ("2026-07-24", "city"): "111_已发布归档_2026-07_四大栏目周包_第30周/92_配图_03_城市产业学习/01-main-visual.png",
    ("2026-07-22", "park"): "111_已发布归档_2026-07_四大栏目周包_第30周/91_配图_02_园区问题闭环/01-main-visual.png",
    ("2026-07-20", "ai"): "111_已发布归档_2026-07_四大栏目周包_第30周/90_配图_01_AI复盘系统/01-main-visual.png",
    ("2026-07-17", "city"): "110_已发布归档_2026-07_四大栏目周包_第29周/92_配图_03_产业基金投后承接/01-main-visual.png",
    ("2026-07-15", "park"): "110_已发布归档_2026-07_四大栏目周包_第29周/91_配图_02_园区服务生态/01-main-visual.png",
    ("2026-07-13", "ai"): "110_已发布归档_2026-07_四大栏目周包_第29周/90_配图_01_AI责任回路/01-main-visual.png",
    ("2026-06-12", "city"): "101_已发布归档_2026-06_四大栏目周包_第23周/90_配图_03_产业大脑招商/01-main-visual.png",
    ("2026-06-10", "park"): "101_已发布归档_2026-06_四大栏目周包_第23周/90_配图_02_园区外部操作系统/01-main-visual.png",
    ("2026-06-08", "ai"): "101_已发布归档_2026-06_四大栏目周包_第23周/90_配图_01_AI组织力/01-main-visual.png",
    ("2026-06-06", "city"): "100_已发布归档_2026-06_四大栏目周包_第22周/92_配图_03_政府第一客户任务书/01-opening-city-task-brief.png",
    ("2026-06-03", "park"): "100_已发布归档_2026-06_四大栏目周包_第22周/91_配图_02_园区外部能力接口/01-opening-park-capability-interface.png",
    ("2026-06-01", "ai"): "100_已发布归档_2026-06_四大栏目周包_第22周/90_配图_01_Claude创业判断力/01-opening-ai-startup-judgment.png",
    ("2026-05-29", "opc"): "97_已发布归档_2026-05_四大栏目周包/92_配图_03_中年学习交付系统/01-opening-learning-without-use.png",
    ("2026-05-27", "city"): "97_已发布归档_2026-05_四大栏目周包/91_配图_02_城市招商同质化/01-opening-same-city-ppt.png",
    ("2026-05-25", "park"): "97_已发布归档_2026-05_四大栏目周包/90_配图_01_企业不爱听园区介绍/01-opening-park-introduction-to-business-question.png",
    ("2026-05-22", "ai"): "96_已发布归档_2026-05_AI与园区操作系统/92_配图_03_企业上AI/01-main-visual.png",
    ("2026-05-20", "park"): "96_已发布归档_2026-05_AI与园区操作系统/91_配图_02_未来园区外部操作系统/01-main-visual.png",
    ("2026-05-18", "city"): "96_已发布归档_2026-05_AI与园区操作系统/90_配图_01_城市抢AI/01-main-visual.png",
    ("2026-05-15", "park"): "95_已发布归档_2026-05_产业园下半场的能力重构/91_配图_06_园区公司开始用AI_明快版_20260514/01-正文标题-园区AI运营判断系统-明快版.png",
    ("2026-05-13", "park"): "95_已发布归档_2026-05_产业园下半场的能力重构/90_配图_05_未来园区服务/01-main-visual.png",
    ("2026-08-10", "city"): "115_已发布归档_2026-08_四大栏目周包_第33周/90_配图_01_城市产业缺口判断/01-main-visual.png",
    ("2026-08-12", "park"): "115_已发布归档_2026-08_四大栏目周包_第33周/91_配图_02_园区需求分流/01-main-visual.png",
    ("2026-08-14", "ai"): "115_已发布归档_2026-08_四大栏目周包_第33周/92_配图_03_AI问题分流/01-main-visual.png",
    ("2026-08-17", "city"): "116_已发布归档_2026-08_四大栏目周包_第34周/90_配图_01_城市公共平台真实使用/01-main-visual.png",
    ("2026-08-19", "park"): "116_已发布归档_2026-08_四大栏目周包_第34周/91_配图_02_园区例外处理/01-main-visual.png",
    ("2026-08-21", "ai"): "116_已发布归档_2026-08_四大栏目周包_第34周/92_配图_03_AI知识库答案反馈/01-main-visual.png",
    ("2026-09-27", "park"): "121_已发布归档_2026-09_三个人的小工厂单篇_正文与配图/01-main-small-factory-network.png",
    ("2026-12-02", "city"): "128_已发布归档_2026-12_单篇_十五五底牌_正文与配图/91_配图/01-封面-政务中心.jpg",
}

TITLE_KEYS = {
    "招商的底层逻辑：当“政策引力”失效，产业吸引力的新范式": "park-2026-03-30-a",
    "园区的黄昏与黎明：当“房东”逻辑失效，我们拿什么定义未来？": "park-2026-03-30-b",
}


def image_key(item: dict) -> str:
    if item["local"]:
        return item["slug"]
    return TITLE_KEYS.get(item["title"], f"{item['categoryId']}-{item['date']}")


def normalize(source: Path, target: Path) -> None:
    try:
        with Image.open(source) as raw:
            image = ImageOps.exif_transpose(raw).convert("RGB")
            image = ImageOps.fit(image, TARGET, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    except OSError:
        # Files stored in iCloud Desktop & Documents can be dataless. Ask
        # NSFileCoordinator to materialize the original before retrying.
        subprocess.run(
            ["swift", str(ROOT / "scripts" / "materialize-file.swift"), str(source)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        with Image.open(source) as raw:
            image = ImageOps.exif_transpose(raw).convert("RGB")
            image = ImageOps.fit(image, TARGET, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, "WEBP", quality=QUALITY, method=6)


def main() -> None:
    data = json.loads((ROOT / "content" / "articles.json").read_text(encoding="utf-8"))
    missing: list[str] = []
    for item in data["items"]:
        key = image_key(item)
        # 手工定稿的封面不参与自动导入，避免每次重跑把定稿换掉。
        if key in KEEP and (OUT / f"{key}.webp").exists():
            print(f"{key} keep manual cover")
            continue
        source = MAXNOTE / SOURCES[(item["date"], item["categoryId"])] if (item["date"], item["categoryId"]) in SOURCES else None
        if source is None:
            generated = GENERATED / f"{key}.png"
            source = generated if generated.exists() else None
        if source is None or not source.exists():
            missing.append(f"{key} | {item['title']}")
            continue
        normalize(source, OUT / f"{key}.webp")
        print(f"{key} <- {source}")
    if missing:
        raise SystemExit("missing article images:\n" + "\n".join(missing))
    print(f"wrote {len(data['items'])} article images to {OUT}")


if __name__ == "__main__":
    main()
