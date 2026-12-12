#!/usr/bin/env python3
"""Generate the public article library and local article pages from MaxNote.

The MaxNote vault is local source material. Only cleaned article metadata and
public article bodies are written into the repository; no local paths are
published in content/articles.json or the generated HTML.
"""

from __future__ import annotations

import html
import json
import math
import os
import re
from datetime import date
from pathlib import Path

import yaml

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # Pillow is available in the normal build environment.
    Image = ImageDraw = ImageFont = None

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAXNOTE = (
    Path.home()
    / "Documents"
    / "MAXNOTE"
    / "01_MICANG AI"
    / "09_品牌与内容资源"
    / "02_内容与文章"
    / "01_内容平台"
    / "01_公众号"
)
MAXNOTE = Path(os.environ.get("MAXNOTE_GZH", str(DEFAULT_MAXNOTE)))
ARCHIVE_INDEX = MAXNOTE / "03_已发布归档" / "00_Index.md"
SITE_DATA = ROOT / "content" / "site-data.json"
OUT_JSON = ROOT / "content" / "articles.json"
OUT_DIR = ROOT / "src" / "articles"
SITE_URL = "https://www.micangai.com"
TODAY = date.today().isoformat()

ARTICLE_TITLE_SCRIPT = r"""<script>
(function () {
  if (!window.Intl || !Intl.Segmenter || window.innerWidth > 720) return;
  var nodes = document.querySelectorAll('.article-article h1');
  var segmenter = new Intl.Segmenter('zh', { granularity: 'word' });
  nodes.forEach(function (node) {
    var text = (node.textContent || '').trim();
    if (!text) return;
    var words = [];
    Array.from(segmenter.segment(text)).forEach(function (part) {
      var value = part.segment;
      if (!value) return;
      if (/^[\s，。；：！？、”“‘’（）《》〈〉·—…]+$/.test(value) && words.length) {
        words[words.length - 1] += value;
      } else {
        words.push(value);
      }
    });
    var compact = [];
    words.forEach(function (word) {
      var last = compact.length ? compact[compact.length - 1] : '';
      if ([...word].length === 1 && [...last].length > 0 && [...last].length < 8 && !/[，。！？、；：]$/.test(last)) {
        compact[compact.length - 1] = last + word;
      } else {
        compact.push(word);
      }
    });
    node.textContent = '';
    compact.forEach(function (word, index) {
      var span = document.createElement('span');
      span.className = 'title-seg';
      span.textContent = word;
      node.appendChild(span);
      if (index < compact.length - 1) node.appendChild(document.createElement('wbr'));
    });
  });
})();
</script>"""

CATEGORY_ORDER = ["产业园下半场", "AI进产业", "城市产业笔记", "OPC与学习转型"]
COLUMN_ALIASES = {"AI 进产业": "AI进产业"}


def canonical_column(name: str) -> str:
    return COLUMN_ALIASES.get(name, name)


ARTICLE_IMAGE_DIR = ROOT / "src" / "assets" / "articles"
IMAGE_KEY_OVERRIDES = {
    "招商的底层逻辑：当“政策引力”失效，产业吸引力的新范式": "park-2026-03-30-a",
    "园区的黄昏与黎明：当“房东”逻辑失效，我们拿什么定义未来？": "park-2026-03-30-b",
}
CATEGORY_META = {
    "产业园下半场": {
        "id": "park",
        "index": "01",
        "short": "园区从空间转向经营能力",
        "description": "空间、招商、服务与运营损益表。园区真正要补的，是把企业问题接住、把服务做成产品的能力。",
        "color": "#0b5cab",
    },
    "AI进产业": {
        "id": "ai",
        "index": "02",
        "short": "AI 进入业务现场之后",
        "description": "AI 进入企业真实业务现场后的分工、责任、工具治理与组织能力，不写工具清单，写落地判断。",
        "color": "#e85d00",
    },
    "城市产业笔记": {
        "id": "city",
        "index": "03",
        "short": "城市如何形成长期产业能力",
        "description": "城市招商、产业培育、制度供给与出海。看一座城市怎样把一次试点变成下一轮产业能力。",
        "color": "#1f6fd0",
    },
    "OPC与学习转型": {
        "id": "opc",
        "index": "04",
        "short": "离开平台之后，能力如何被看见",
        "description": "一人公司、职业安全感，以及学习如何从“知道了”变成真正可用的能力。",
        "color": "#003f88",
    },
}

# Short posts, previews, course promos and duplicate reposts are not part of the
# long-form article library. Keep them in MaxNote, but do not publish them as articles.
EXCLUDED_DATES = {
    "2026-05-02",  # hashtag-only OPC post
    "2026-05-03",  # week preview
    "2026-05-05",  # hashtag-only OPC post
    "2026-05-09",  # short post
    "2026-05-10",  # week preview
    "2026-05-19",  # short reader echo
    "2026-05-21",  # course promotion
    "2026-04-02",  # short duplicate of 2026-03-24
}

# The 21 articles without a public WeChat URL in the archive have full drafts.
# Keys are (published date, canonical column).
LOCAL_DRAFTS = {
    ("2026-10-21", "产业园下半场"): "03_已发布归档/02_归档包/125_已发布归档_2026-10_单篇_学张江承担_正文与配图/02_下篇_学张江谁来承担还没成功的那些年.md",
    ("2026-08-05", "产业园下半场"): "03_已发布归档/02_归档包/114_已发布归档_2026-08_四大栏目周包_第32周/02 园区留住企业，最难的不是把服务做多，而是持续理解它的下一步.md",
    ("2026-07-22", "产业园下半场"): "03_已发布归档/02_归档包/111_已发布归档_2026-07_四大栏目周包_第30周/02 园区真正要管住的，不是服务动作，而是企业问题有没有闭环.md",
    ("2026-07-15", "产业园下半场"): "03_已发布归档/02_归档包/110_已发布归档_2026-07_四大栏目周包_第29周/02 园区服务可以交给生态伙伴，但企业关系不能一起外包.md",
    ("2026-06-10", "产业园下半场"): "03_已发布归档/02_归档包/101_已发布归档_2026-06_四大栏目周包_第23周/02 产业园区下半场：当企业成长逻辑改变，园区价值必须重新定义.md",
    ("2026-06-03", "产业园下半场"): "03_已发布归档/02_归档包/100_已发布归档_2026-06_四大栏目周包_第22周/02 园区下半场，最该补的不是资源，而是外部能力接口.md",
    ("2026-12-02", "城市产业笔记"): "03_已发布归档/02_归档包/128_已发布归档_2026-12_单篇_十五五底牌_正文与配图/03_十五五第一年城市招商的底牌换了_已发布.md",
    ("2026-12-09", "AI进产业"): "03_已发布归档/02_归档包/129_已发布归档_2026-12_单篇_AI这堂课_正文与配图/2026-12-09_AI这堂课企业越早补越划算_已发布.md",
    ("2026-11-18", "AI进产业"): "03_已发布归档/02_归档包/123_已发布归档_2026-11_单篇_FDE本事留在企业_正文与配图/2026-11-12_FDE做到最后为什么还得把本事留在企业里_待审.md",
    ("2026-11-11", "AI进产业"): "03_已发布归档/02_归档包/122_已发布归档_2026-11_单篇_AI工具退出_正文与配图/2026-10-26_AI工具越做越多公司为什么还要主动关掉一些_待审.md",
    ("2026-07-31", "AI进产业"): "03_已发布归档/02_归档包/112_已发布归档_2026-07_四大栏目周包_第31周/03 企业用AI，最缺的不是更多场景，而是一个对结果负责的人.md",
    ("2026-07-20", "AI进产业"): "03_已发布归档/02_归档包/111_已发布归档_2026-07_四大栏目周包_第30周/01 AI不是替你复盘，而是逼组织把复盘做成系统.md",
    ("2026-07-13", "AI进产业"): "03_已发布归档/02_归档包/110_已发布归档_2026-07_四大栏目周包_第29周/01 AI可以参与判断，但不能成为责任的终点.md",
    ("2026-06-08", "AI进产业"): "03_已发布归档/02_归档包/101_已发布归档_2026-06_四大栏目周包_第23周/01 AI时代，真正稀缺的不是执行力，而是组织力.md",
    ("2026-06-01", "AI进产业"): "03_已发布归档/02_归档包/100_已发布归档_2026-06_四大栏目周包_第22周/01 当 AI 把“做出来”变得容易，创业最稀缺的反而是判断力.md",
    ("2026-11-04", "城市产业笔记"): "03_已发布归档/02_归档包/127_已发布归档_2026-11_单篇_中国企业到越南_正文与配图/公众号文章优化稿-中国企业到越南真正要重建的是什么.md",
    ("2026-10-14", "城市产业笔记"): "03_已发布归档/02_归档包/124_已发布归档_2026-10_单篇_张江后劲_正文与配图/01_上篇_张江的后劲究竟从哪里来.md",
    ("2026-07-27", "城市产业笔记"): "03_已发布归档/02_归档包/112_已发布归档_2026-07_四大栏目周包_第31周/01 城市产业竞争，最容易被忽略的不是政策力度，而是兑现规则和退出机制.md",
    ("2026-07-24", "城市产业笔记"): "03_已发布归档/02_归档包/111_已发布归档_2026-07_四大栏目周包_第30周/03 城市真正要争的，不只是项目落地，而是把每一次试点变成下一轮产业能力.md",
    ("2026-07-17", "城市产业笔记"): "03_已发布归档/02_归档包/110_已发布归档_2026-07_四大栏目周包_第29周/03 产业基金不能替代产业运营：钱投下去以后，谁来把企业接住？.md",
    ("2026-06-12", "城市产业笔记"): "03_已发布归档/02_归档包/101_已发布归档_2026-06_四大栏目周包_第23周/03 产业大脑招商：真正改变的不是找企业，而是城市的判断方式.md",
    ("2026-06-06", "城市产业笔记"): "03_已发布归档/02_归档包/100_已发布归档_2026-06_四大栏目周包_第22周/03 政府做第一客户，关键不是开放场景，而是写清任务书.md",
    ("2026-10-28", "OPC与学习转型"): "03_已发布归档/02_归档包/126_已发布归档_2026-10_单篇_OPC被看见的机会_正文与配图/04 OPC真正难的，不是独立出来，而是重新获得被看见的机会.md",
    ("2026-09-27", "产业园下半场"): "03_已发布归档/02_归档包/121_已发布归档_2026-09_三个人的小工厂单篇_正文与配图/2026-09-27 三个人的小工厂，为什么能接住大厂做不起的订单？园区也该想明白这件事.md",
    ("2026-08-21", "AI进产业"): "03_已发布归档/01_单篇文章/02_AI进产业/2026-08-21 AI回答得很完整，员工为什么还是转头去问老同事？.md",
    ("2026-08-19", "产业园下半场"): "03_已发布归档/01_单篇文章/01_产业园下半场/2026-08-19 园区每次都把事办成了，为什么还是越来越累？.md",
    ("2026-08-17", "城市产业笔记"): "03_已发布归档/01_单篇文章/03_城市产业笔记/2026-08-17 公共平台建好了，企业为什么还要跑去外地？.md",
}

# 公众号后台发表记录里有、但归档索引“按栏目归档”清单漏列的条目（2026-12-12 补齐）。
# 这些文章不靠索引清单进入文章库，直接在这里登记，避免每次重新生成又漏掉。
SUPPLEMENT_ITEMS = [
    {
        "date": "2026-09-27",
        "column": "产业园下半场",
        "title": "三个人的小工厂，为什么能接住大厂做不起的订单？园区也该想明白这件事",
        "summary": "园区的价值，不在于把所有服务都做进自己体内，而在于能否把分散的专业能力组织成企业随时可调用的一张任务单。",
    },
    {
        "date": "2026-08-21",
        "column": "AI进产业",
        "title": "AI回答得很完整，员工为什么还是转头去问老同事？",
        "summary": "企业知识库的关键不在收录多少文档，而在能否识别哪些答案被业务人员拒绝、为什么被拒绝，并把真实使用反馈变成内容和流程的持续修订。",
    },
    {
        "date": "2026-08-19",
        "column": "产业园下半场",
        "title": "园区每次都把事办成了，为什么还是越来越累？",
        "summary": "园区服务的成熟度，取决于每次出现例外以后，团队能否把新的判断沉淀成下一次更清楚的规则。",
    },
    {
        "date": "2026-08-17",
        "column": "城市产业笔记",
        "title": "公共平台建好了，企业为什么还要跑去外地？",
        "summary": "产业公共平台的价值不在建成那一天，而在企业是否反复用它解决真实任务，并把使用结果变成下一轮能力升级的依据。",
    },
    {
        "date": "2026-08-14",
        "column": "AI进产业",
        "title": "AI进产业，第一步不是找场景，而是把问题分成三种工作",
        "summary": "企业用 AI 不必先做万能助手，而应先把真实业务问题分成可直接回答、需要推动执行和必须专业判断三类，再为每一类安排不同的人机分工。",
    },
    {
        "date": "2026-08-12",
        "column": "产业园下半场",
        "title": "园区服务不能平均用力：先把企业需求分成三种事",
        "summary": "园区服务应把企业问题分成公共能力、市场服务和专业判断，再用不同方式承接，避免把所有需求都揽在自己手里。",
    },
    {
        "date": "2026-08-10",
        "column": "城市产业笔记",
        "title": "城市补产业链，最怕把每个缺口都变成一个招商任务",
        "summary": "产业缺口不等于招商任务，城市真正要判断的是，哪些短板值得补成公共能力，哪些只需要连接外部，哪些暂时不值得投入。",
    },
    {
        "date": "2026-06-15",
        "column": "AI进产业",
        "title": "AI招商智能体真正改变的，不是找企业，而是招商人员的工作边界",
        "summary": "AI 招商智能体真正改变的，不是招商部门找企业的速度，而是把线索发现、资料研判、资源匹配、项目跟进和最终责任重新分工。",
    },
    {
        "date": "2026-06-26",
        "column": "城市产业笔记",
        "title": "城市产业选择，最难的不是押对赛道，而是建立纠错机制",
        "summary": "产业选择真正成熟的标志，不是城市从不选错，而是能够分阶段投入、持续获得证据，并在假设不成立时及时调整和退出。",
    },
    {
        "date": "2026-06-29",
        "column": "AI进产业",
        "title": "企业上AI，最先被照出来的不是技术问题，而是管理问题",
        "summary": "AI 进入企业，真正让人不安的，不是技术不成熟，而是它把原本模糊的工作暴露成了必须说清楚的任务。",
    },
    {
        "date": "2026-07-01",
        "column": "产业园下半场",
        "title": "两个园区资源差不多，为什么一个越做越顺，一个越来越累？",
        "summary": "园区下半场的分水岭，不是谁拥有的资源更多，而是谁的能力有复利——每一次服务都在让下一次服务变得更好。",
    },
    {
        "date": "2026-07-03",
        "column": "城市产业笔记",
        "title": "一个城市最贵的招商成本，不是没引进来的项目，而是来了又走了的企业",
        "summary": "城市产业竞争的下半场，真正的胜负手不是谁抢到了更多项目，而是谁能让落地企业留下来、长起来、把根扎下去。",
    },
    {
        "date": "2026-07-06",
        "column": "AI进产业",
        "title": "AI服务真正要产品化的，不是提示词，而是可交付的任务",
        "summary": "AI 服务真正要产品化的，不是把提示词打包卖给企业，而是把一项具体业务任务做成有输入、有边界、有结果、有复盘的可交付单元。",
    },
    {
        "date": "2026-07-08",
        "column": "产业园下半场",
        "title": "园区服务产品化，最难的不是多做服务，而是说清楚交付边界",
        "summary": "园区服务产品化的关键，不是把服务项目列得更多，而是把每一项服务的对象、范围、标准、责任和价格边界说清楚。",
    },
    {
        "date": "2026-07-10",
        "column": "城市产业笔记",
        "title": "城市开放场景，不能只给机会，还要给企业一张能接住的任务书",
        "summary": "城市开放场景的关键，不是把机会摆出来，而是把公共问题翻译成企业看得懂、接得住、交得出的任务书。",
    },
    {
        "date": "2026-08-02",
        "column": "OPC与学习转型",
        "title": "一个项目为什么能坚持二十二年：真正稀缺的不是热情，而是接力机制",
        "summary": "能坚持二十二年的项目，靠的不是一届届人的热情，而是把使命、组织和接力规则做成可以交给下一届的机制。",
    },
    {
        "date": "2026-08-03",
        "column": "城市产业笔记",
        "title": "企业愿意把下一次扩张放在哪里，就是对城市最真实的投票",
        "summary": "项目落地只能证明城市赢得了一次选择，企业愿意把下一次扩张、研发、订单和团队继续放在本地，才说明这里形成了真正的产业承接力。",
    },
    {
        "date": "2026-08-26",
        "column": "产业园下半场",
        "title": "招商团队拼命把企业招进来，运营团队为什么接不住？",
        "summary": "项目落地后的第一次组织交接，决定园区能否把招商承诺变成企业真正感受到的经营支持。",
    },
    {
        "date": "2026-08-28",
        "column": "AI进产业",
        "title": "企业上了AI，为什么最忙的反而是那些最会用AI的人？",
        "summary": "AI 的真实效率，要在扣除复核、返工、解释和责任确认带来的隐性工作后再计算。",
    },
    {
        "date": "2026-09-06",
        "column": "AI进产业",
        "title": "AI，正在进入真实的企业",
        "summary": "两天企业 AI 发展大会听下来，真正跑通的不是模型能力，而是把散落的信息、琐碎的岗位动作和团队判断，一件件接进业务流程。",
    },
    {
        "date": "2026-09-13",
        "column": "AI进产业",
        "title": "30 天搭好，此后它每天自己出报",
        "summary": "给一家餐饮社群从零搭一条每日情报产线，30 天交付，此后每天 10:30 自己出报，已经有人靠它谈成了生意。",
    },
    {
        "date": "2026-10-04",
        "column": "OPC与学习转型",
        "title": "同样都在学AI，为什么有的团队已经用起来了？",
        "summary": "AI 时代的竞争力不只来自“知道要用”，还来自团队能否迅速找到工作切口、立即开始使用，并把反馈变成下一次行动。",
    },
    {
        "date": "2026-10-07",
        "column": "产业园下半场",
        "title": "空间都租出去了，园区为什么反而没有未来？",
        "summary": "满租解决的是今天的现金流，产业定位决定的是明天的选择权；当园区只追求前者，空间越满，未来越可能被租空。",
    },
    {
        "date": "2026-10-10",
        "column": "OPC与学习转型",
        "title": "当智力成为基础设施，我们该担心什么？",
        "summary": "AI 最容易被讲成技术话题，其实从头到尾都是人的话题：谁来判断、谁来负责、谁的学习能力被放大。",
    },
]

# 公众号实际发布日期与归档日不一致时，以公众号为准。
DATE_OVERRIDES = {
    ("2026-06-06", "城市产业笔记"): "2026-06-05",
}

# 归档里用的是内稿标题，站上改用公众号实际标题。
TITLE_OVERRIDES = {
    ("2026-08-03", "城市产业笔记"): "企业愿意把下一次扩张放在哪里，就是对城市最真实的投票",
}

# 公众号原文链接登记表：键为“发布日期|栏目”。
# 登记了链接的文章一律挂公众号原文；没登记、但归档里有完整原稿的，才做站内全文。
LINKS_FILE = ROOT / "content" / "article-links.json"


def load_link_overrides() -> dict[tuple[str, str], str]:
    if not LINKS_FILE.exists():
        return {}
    data = json.loads(LINKS_FILE.read_text(encoding="utf-8"))
    overrides: dict[tuple[str, str], str] = {}
    for key, url in (data.get("links") or {}).items():
        if not isinstance(url, str) or not url.startswith("http"):
            continue
        date, _, column = key.partition("|")
        overrides[(date.strip(), canonical_column(column.strip()))] = url.strip()
    return overrides


LINK_OVERRIDES = load_link_overrides()


def load_title_link_overrides() -> dict[tuple[str, str, str], str]:
    """同日同栏目的多篇，用“日期|栏目|标题”精确登记。"""
    if not LINKS_FILE.exists():
        return {}
    data = json.loads(LINKS_FILE.read_text(encoding="utf-8"))
    out: dict[tuple[str, str, str], str] = {}
    for key, url in (data.get("links") or {}).items():
        parts = [part.strip() for part in key.split("|")]
        if len(parts) != 3 or not isinstance(url, str) or not url.startswith("http"):
            continue
        out[(parts[0], canonical_column(parts[1]), parts[2])] = url.strip()
    return out


TITLE_LINK_OVERRIDES = load_title_link_overrides()


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=False)


def attr(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def norm(value: str) -> str:
    return re.sub(r"[\s“”\"‘’'（）()《》〈〉：:，,。.！!？?、·\-—_/\\]", "", value).lower()


def article_image_key(item: dict) -> str:
    if item["local"]:
        return item["slug"]
    override = IMAGE_KEY_OVERRIDES.get(item["title"])
    if override:
        return override
    return f"{item['categoryId']}-{item['date']}"


def _cover_font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size=size)
    except Exception:
        return ImageFont.load_default()


def _wrap_cover_title(text: str, font, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for char in text:
        candidate = current + char
        if font.getlength(candidate) <= max_width or not current:
            current = candidate
            continue
        lines.append(current)
        current = char
    if current:
        lines.append(current)
    return lines


def make_article_cover(item: dict, key: str) -> bool:
    """Create a branded fallback cover when an article has no archived artwork."""
    if Image is None:
        return False
    width, height = 1680, 720
    image = Image.new("RGB", (width, height), "#001a3a")
    draw = ImageDraw.Draw(image, "RGBA")

    start, end = (0, 26, 58), (0, 63, 136)
    for y in range(height):
        ratio = y / max(height - 1, 1)
        color = tuple(round(start[i] + (end[i] - start[i]) * ratio) for i in range(3))
        draw.line((0, y, width, y), fill=color)

    for x in range(0, width, 56):
        draw.line((x, 0, x, height), fill=(255, 255, 255, 14))
    for y in range(0, height, 56):
        draw.line((0, y, width, y), fill=(255, 255, 255, 14))

    draw.rectangle((0, 0, 10, height), fill="#ff6a00")
    draw.ellipse((width - 360, -220, width + 180, 320), fill=(31, 111, 208, 60))
    draw.ellipse((-260, height - 340, 340, height + 220), fill=(52, 199, 36, 22))

    sans = "/System/Library/Fonts/STHeiti Medium.ttc"
    serif = "/System/Library/Fonts/Supplemental/Songti.ttc"
    font_brand = _cover_font(sans, 30)
    font_label = _cover_font(sans, 18)
    font_meta = _cover_font(sans, 20)
    font_category = _cover_font(sans, 24)

    draw.text((96, 68), "MICANG AI", font=font_brand, fill=(255, 255, 255, 255))
    draw.text((96, 110), "李凯思考笔记", font=font_label, fill=(185, 210, 238, 210))

    category = str(item.get("category") or "")
    cat_width = draw.textlength(category, font=font_category)
    draw.text((width - 96 - cat_width, 76), category, font=font_category, fill=(255, 154, 85, 255))
    draw.line((width - 96 - cat_width, 112, width - 96, 112), fill=(255, 106, 0, 180), width=3)

    title = re.sub(r"\s+", " ", str(item.get("title") or "")).strip()
    title_font = _cover_font(serif, 74)
    lines = _wrap_cover_title(title, title_font, 1460)
    if len(lines) > 3:
        title_font = _cover_font(serif, 62)
        lines = _wrap_cover_title(title, title_font, 1460)
    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = lines[-1].rstrip("，。；：") + "…"

    line_height = int(title_font.size * 1.2)
    block_height = line_height * len(lines)
    y = (height - block_height) // 2 + 10
    for line in lines:
        draw.text((96, y), line, font=title_font, fill=(255, 255, 255, 255))
        y += line_height

    date = str(item.get("date") or "")
    draw.text((96, height - 70), f"{date}  ·  www.micangai.com", font=font_meta, fill=(185, 210, 238, 220))
    draw.line((width - 330, height - 58, width - 96, height - 58), fill=(255, 255, 255, 60), width=1)

    ARTICLE_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    image.save(ARTICLE_IMAGE_DIR / f"{key}.webp", "WEBP", quality=84, method=6)
    return True


def article_image_path(item: dict) -> str:
    key = article_image_key(item)
    path = ARTICLE_IMAGE_DIR / f"{key}.webp"
    if path.exists() or make_article_cover(item, key):
        return f"/assets/articles/{key}.webp"
    return ""


def parse_frontmatter(text: str) -> dict:
    match = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not match:
        return {}
    try:
        return yaml.safe_load(match.group(1)) or {}
    except Exception:
        return {}


def parse_one_line(text: str) -> str:
    match = re.search(r"^##\s*一句话判断\s*\n+(.+?)(?:\n\s*\n|\Z)", text, re.M | re.S)
    if not match:
        return ""
    value = re.sub(r"\s+", " ", match.group(1)).strip()
    return value


def fallback_summary(text: str, limit: int = 150) -> str:
    body = extract_body(text)
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)
    lines = []
    for raw in body.split("\n"):
        line = raw.strip()
        if not line or line.startswith(("#", "|", ">", "```", "![", "*", "- ")):
            continue
        line = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", line)
        line = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).split("/")[-1], line)
        line = re.sub(r"[*_`]", "", line)
        lines.append(line)
        if len(" ".join(lines)) >= limit:
            break
    return clean_summary(" ".join(lines), limit)


def space_cjk_latin(value: str) -> str:
    value = re.sub(r"([A-Za-z0-9])([\u4e00-\u9fff])", r"\1 \2", value or "")
    value = re.sub(r"([\u4e00-\u9fff])([A-Za-z0-9])", r"\1 \2", value)
    return value


def spaced_title(value: str) -> str:
    return re.sub(r"\s+", " ", space_cjk_latin(value)).strip()


def short_title(value: str) -> str:
    return re.split(r"\s*——\s*", value, maxsplit=1)[0].strip()


def clean_summary(value: str, limit: int = 170) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    # Strip podcast / video-channel promo parentheses from archived WeChat intros.
    value = re.sub(r"^[（(][^）)]{0,80}(?:播客|喜马拉雅|博客|视频号)[^）)]{0,80}[）)]\s*", "", value)
    value = re.sub(r"\s*[（(][^）)]{0,80}(?:播客|喜马拉雅|博客|视频号)[^）)]{0,80}[）)]", "", value)
    value = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", value)
    value = re.sub(r"\s+([，。；：！？、])", r"\1", value)
    value = space_cjk_latin(value)
    value = value.replace("“", "「").replace("”", "」")
    if len(value) > limit:
        value = value[: limit - 1].rstrip("，。；：") + "…"
    return value


def extract_body(text: str) -> str:
    match = re.search(r"^##\s*正文\s*$", text, re.M)
    body = text[match.end() :] if match else text
    # 少数归档把 Meta 放在正文开头（如 2026-09-27 三个人的小工厂），
    # 先整段剥掉，否则下面的截断规则会把正文直接切空。
    body = re.sub(r"^##\s*Meta\s*$[\s\S]*?(?=^##\s)", "", body, count=1, flags=re.M)
    body = re.sub(r"^#\s+.*?\n", "", body, count=1)
    body = re.sub(r"^\s*\*\*\s*——[^\n]*\*\*\s*\n+", "", body, count=1)
    body = re.sub(r"^\s*\*\*\s*一句话概括[：:][^\n]*\*\*\s*\n+", "", body, count=1)
    body = re.sub(r"^——[^\n]*\n+", "", body, count=1)
    cut = re.search(
        r"^##\s*(?:发布前核验清单|标题备选|朋友圈转发语|发布排期|编审与来源说明|资料说明|配图说明|Meta|发布信息|一句话判断|原稿与差异|备注|合作入口)\b.*$",
        body,
        re.M,
    )
    if cut:
        body = body[: cut.start()]
    return body.strip()


def join_paragraph(lines: list[str]) -> str:
    text = " ".join(part.strip() for part in lines if part.strip())
    text = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)
    text = re.sub(r"\s+([，。；：！？、])", r"\1", text)
    return text.strip()


def inline_md(text: str) -> str:
    text = space_cjk_latin(text)
    text = re.sub(r"\[(\d+)\]", "", text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).split("/")[-1], text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        text,
    )
    return text


def is_table_separator(line: str) -> bool:
    return bool(re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", line)) and "-" in line


def render_table(rows: list[str]) -> str:
    parsed = []
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        parsed.append(cells)
    if len(parsed) < 2 or not is_table_separator(rows[1]):
        return ""
    header = parsed[0]
    body = parsed[2:]
    head_html = "".join(f"<th>{inline_md(cell)}</th>" for cell in header)
    body_html = "".join(
        "<tr>" + "".join(f"<td>{inline_md(cell)}</td>" for cell in row) + "</tr>"
        for row in body
    )
    return f"<table><thead><tr>{head_html}</tr></thead><tbody>{body_html}</tbody></table>"


def markdown_to_html(markdown: str) -> str:
    lines = markdown.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0

    while i < len(lines):
        raw = lines[i].rstrip()
        line = raw.strip()

        if not line:
            i += 1
            continue
        if line.startswith("!["):
            i += 1
            continue
        if re.match(r"^\*[^*].*\*$", line) and len(line) < 180:
            i += 1
            continue
        if line in {"---", "***", "___"}:
            i += 1
            continue
        if line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{esc(chr(10).join(code))}</code></pre>")
            continue

        heading = re.match(r"^(#{2,4})\s+(.+)$", line)
        if heading:
            level = min(3, len(heading.group(1)))
            out.append(f"<h{level}>{inline_md(heading.group(2).strip())}</h{level}>")
            i += 1
            continue

        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            table = render_table(rows)
            if table:
                out.append(table)
            else:
                out.append(f"<p>{inline_md(join_paragraph(rows))}</p>")
            continue

        if re.match(r"^\s*[-*+]\s+", raw):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                item = re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip()
                items.append(f"<li>{inline_md(item)}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        if re.match(r"^\s*\d+\.\s+", raw):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(f"<li>{inline_md(item)}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        if raw.startswith(">"):
            quotes = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quotes.append(re.sub(r"^\s*>\s?", "", lines[i]).strip())
                i += 1
            out.append(f"<blockquote><p>{inline_md(join_paragraph(quotes))}</p></blockquote>")
            continue

        paragraph = [raw]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            s = nxt.strip()
            if not s or s.startswith(("#", "|", "![", "```", ">")) or re.match(r"^\s*[-*+]\s+", nxt) or re.match(r"^\s*\d+\.\s+", nxt):
                break
            paragraph.append(nxt)
            i += 1
        text = join_paragraph(paragraph)
        if text:
            out.append(f"<p>{inline_md(text)}</p>")

    return "\n".join(merge_paragraphs(out))


def merge_paragraphs(blocks: list[str], limit: int = 155) -> list[str]:
    """WeChat drafts separate almost every sentence with a blank line. Reflow
    adjacent plain paragraphs into readable web paragraphs without merging
    across headings, tables, lists or quotes."""
    merged: list[str] = []
    buffer = ""

    def text_length(value: str) -> int:
        return len(re.sub(r"<[^>]+>", "", value))

    for block in blocks:
        is_paragraph = block.startswith("<p>") and block.endswith("</p>") and "<img" not in block
        if not is_paragraph:
            if buffer:
                merged.append(buffer)
                buffer = ""
            merged.append(block)
            continue
        if not buffer:
            buffer = block
            continue
        if text_length(buffer) + text_length(block) <= limit:
            buffer = buffer[:-4] + block[3:]
        else:
            merged.append(buffer)
            buffer = block
    if buffer:
        merged.append(buffer)
    return merged


def estimate_reading(markdown: str) -> int:
    count = len(re.sub(r"\s", "", markdown))
    return max(4, math.ceil(count / 420))


def header_html(prefix: str, current: str = "articles") -> str:
    links = [
        ("index", "首页", f"{prefix}index.html"),
        ("about", "关于李凯", f"{prefix}about/"),
        ("articles", "文章", f"{prefix}articles/"),
        ("cases", "案例库", f"{prefix}cases/"),
        ("external", "企业外部操作系统", f"{prefix}research/external-operating-system/"),
        ("pnl", "园区运营损益表", f"{prefix}research/operating-pnl/"),
    ]
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == current else ""}>{label}</a>'
        for key, label, href in links
    )
    return (
        f'<header class="knowledge-header"><a class="knowledge-brand" href="{prefix}index.html">'
        f'<span><img src="{prefix}assets/brand/micang-mark.png" alt="" width="180" height="170" /></span>'
        f'MICANG AI · 李凯思考笔记</a><nav aria-label="知识页导航">{nav}</nav></header>'
    )


def footer_html(prefix: str) -> str:
    return (
        '<footer class="knowledge-footer"><span>© 2026 MICANG AI · 李凯思考笔记</span>'
        f'<span><a href="{prefix}articles/">文章库</a> · <a href="{prefix}about/">关于李凯</a></span></footer>'
    )


def load_canonical_items() -> list[dict]:
    index_text = ARCHIVE_INDEX.read_text(encoding="utf-8")
    section = index_text.split("## 按栏目归档", 1)[1]
    blocks = re.findall(
        r"^###\s+(产业园下半场|AI\s*进产业|城市产业笔记|OPC与学习转型)\s*\n(.*?)(?=^###\s+|\Z)",
        section,
        re.M | re.S,
    )
    stubs = [p for p in (MAXNOTE / "03_已发布归档" / "01_单篇文章").rglob("*.md")]
    stub_by_norm = {norm(p.stem): p for p in stubs}

    rows: list[dict] = []
    for column, block in blocks:
        links = re.findall(r"^\s*-\s+\[\[(.+?)\]\]", block, re.M)
        for link in links:
            stub = stub_by_norm.get(norm(link))
            if stub is None:
                # A few archive links include a subtitle not present in the stub filename.
                candidates = [p for p in stubs if norm(p.stem) in norm(link) or norm(link) in norm(p.stem)]
                stub = max(candidates, key=lambda p: len(p.stem)) if candidates else None
            if stub is None:
                print(f"skip: no stub for {link}")
                continue
            text = stub.read_text(encoding="utf-8")
            meta = parse_frontmatter(text)
            title = str(meta.get("title") or re.sub(r"^\d{4}-\d{2}-\d{2}\s*", "", stub.stem)).strip()
            published = str(meta.get("published_at") or stub.stem[:10]).strip()
            if published in EXCLUDED_DATES:
                print(f"skip excluded: {published} {title}")
                continue
            url_match = re.search(r"https?://mp\.weixin\.qq\.com/s[^\s\)\"'|]+", text)
            summary = parse_one_line(text) or fallback_summary(text)
            subtitle = str(meta.get("subtitle") or "").strip()
            rows.append(
                {
                    "title": title,
                    "date": published,
                    "column": canonical_column(column),
                    "file": stub,
                    "summary": summary,
                    "subtitle": subtitle,
                    "url": url_match.group(0) if url_match else "",
                }
            )
    known = {(row["date"], row["column"]) for row in rows}
    for extra in SUPPLEMENT_ITEMS:
        key = (extra["date"], extra["column"])
        if key in known:
            continue
        rows.append(
            {
                "title": extra["title"],
                "date": extra["date"],
                "column": extra["column"],
                "file": None,
                "summary": extra.get("summary", ""),
                "subtitle": "",
                "url": "",
            }
        )
        known.add(key)

    for row in rows:
        fixed = DATE_OVERRIDES.get((row["date"], row["column"]))
        if fixed:
            row["date"] = fixed
        renamed = TITLE_OVERRIDES.get((row["date"], row["column"]))
        if renamed:
            row["title"] = renamed
    return rows


def add_newest_from_site(rows: list[dict]) -> None:
    data = json.loads(SITE_DATA.read_text(encoding="utf-8"))
    known = {norm(row["title"]) for row in rows}
    for item in data.get("insights", {}).get("items", []):
        title = str(item.get("title") or "").strip()
        published = str(item.get("date") or "").strip()
        url = str(item.get("href") or item.get("url") or "").strip()
        if not title or not url or published <= "2026-11-22" or norm(title) in known:
            continue
        rows.append(
            {
                "title": title,
                "date": published,
                "column": canonical_column(str(item.get("category") or "AI进产业").replace("AI 进产业", "AI进产业")),
                "file": None,
                "summary": str(item.get("excerpt") or "").strip(),
                "url": url,
            }
        )
        known.add(norm(title))


def build_items(rows: list[dict] | None = None) -> list[dict]:
    rows = rows if rows is not None else load_canonical_items()
    add_newest_from_site(rows)
    rows.sort(key=lambda row: (row["date"], CATEGORY_ORDER.index(row["column"])), reverse=True)

    items = []
    for row in rows:
        column = row["column"]
        if column not in CATEGORY_META:
            continue
        meta = CATEGORY_META[column]
        key = (row["date"], column)
        draft_rel = LOCAL_DRAFTS.get(key)
        local = False
        body_md = ""
        body_html = ""
        reading = None
        if draft_rel:
            draft = MAXNOTE / draft_rel
            if draft.exists():
                body_md = extract_body(draft.read_text(encoding="utf-8"))
                body_html = markdown_to_html(body_md)
                if len(re.sub(r"<[^>]+>", "", body_html)) > 700:
                    local = True
                    reading = estimate_reading(body_md)
                else:
                    print(f"skip short draft: {draft}")
            else:
                print(f"missing draft: {draft}")

        override = LINK_OVERRIDES.get((row["date"], column))
        for (odate, ocolumn, otitle), olink in TITLE_LINK_OVERRIDES.items():
            if odate == row["date"] and ocolumn == column and row["title"].startswith(otitle):
                override = olink
        if override:
            local = False
            reading = None

        url = override or row.get("url", "")
        if local:
            slug = f"{meta['id']}-{row['date']}"
            path = f"/articles/{slug}/"
        else:
            slug = ""
            path = url
            if not url:
                print(f"skip no public link: {row['date']} {row['title']}")
                continue

        summary = clean_summary(row.get("summary") or "")
        if not summary and body_md:
            summary = clean_summary(re.sub(r"[#>*`\[\]]", "", body_md), 150)

        display_title = spaced_title(row["title"])
        title_parts = re.split(r"\s*——\s*", display_title, maxsplit=1)
        card_title = title_parts[0].strip()
        subtitle = str(row.get("subtitle") or "").strip() or (title_parts[1].strip() if len(title_parts) > 1 else "")
        items.append(
            {
                "title": display_title,
                "cardTitle": card_title,
                "subtitle": subtitle,
                "date": row["date"],
                "category": column,
                "categoryId": meta["id"],
                "summary": summary,
                "path": path,
                "external": url,
                "local": local,
                "slug": slug,
                "reading": reading,
                "bodyHtml": body_html,
                "bodyText": body_md,
            }
        )
    for item in items:
        item["image"] = article_image_path(item)
    return items


def article_json(item: dict) -> dict:
    return {
        "title": item["title"],
        "cardTitle": item.get("cardTitle", item["title"]),
        "subtitle": item.get("subtitle", ""),
        "date": item["date"],
        "category": item["category"],
        "categoryId": item["categoryId"],
        "summary": item["summary"],
        "path": item["path"],
        "external": item["external"],
        "local": item["local"],
        "slug": item["slug"],
        "reading": item["reading"],
        "image": item.get("image", ""),
    }


def card_html(item: dict, index: int) -> str:
    meta = CATEGORY_META[item["category"]]
    is_local = item["local"]
    href = f'./{item["slug"]}/' if is_local else item["external"]
    target = "" if is_local else ' target="_blank" rel="noopener"'
    kind = "local" if is_local else "external"
    search = " ".join([item["title"], item["summary"], item["category"], item["date"], meta["short"]])
    read_label = f"约 {item['reading']} 分钟" if is_local else "公众号文章"
    open_label = "站内阅读" if is_local else "公众号原文"
    arrow = "→" if is_local else "↗"
    media = ""
    if item.get("image"):
        media = (
            f'<div class="article-card-media"><img src="{attr(item["image"])}" alt="" '
            'width="1680" height="720" loading="lazy" decoding="async" /></div>'
        )
    return f'''<a class="article-card article-card--{kind}" href="{attr(href)}"{target} data-category="{attr(item["categoryId"])}" data-search="{attr(search.lower())}" data-index="{index}">
  {media}
  <div class="article-card-body">
  <div class="article-card-top"><span class="article-chip" style="--cat:{meta["color"]}">{esc(item["category"])}</span><time datetime="{attr(item["date"])}">{esc(item["date"])}</time></div>
  <h2>{esc(item.get("cardTitle", item["title"]))}</h2>
  <p>{esc(item["summary"])}</p>
  <div class="article-card-foot"><span>{read_label}</span><span class="article-open">{open_label} <span aria-hidden="true">{arrow}</span></span></div>
  </div>
</a>'''


def hub_html(items: list[dict], categories: list[dict]) -> str:
    total = len(items)
    local_count = sum(1 for item in items if item["local"])
    external_count = total - local_count
    counts = {cat["id"]: sum(1 for item in items if item["categoryId"] == cat["id"]) for cat in categories}
    cat_cards = "".join(
        f'''<button class="articles-cat" type="button" data-filter="{cat["id"]}" style="--cat:{cat["color"]}">
  <span class="articles-cat-index">{cat["index"]}</span>
  <span class="articles-cat-count">{counts[cat["id"]]} 篇</span>
  <strong>{esc(cat["name"])}</strong>
  <small>{esc(cat["description"])}</small>
</button>'''
        for cat in categories
    )
    filters = "".join(
        f'<button class="articles-filter{" is-active" if cat["id"] == "all" else ""}" type="button" data-filter="{cat["id"]}">{esc(cat["name"])} <span>{counts.get(cat["id"], total)}</span></button>'
        for cat in [{"id": "all", "name": "全部"}] + categories
    )
    cards = "\n".join(card_html(item, i) for i, item in enumerate(items))
    items_ld = [
        {
            "@type": "Article",
            "name": item["title"],
            "url": f"{SITE_URL}{item['path']}" if item["local"] else item["external"],
            "datePublished": item["date"],
            "articleSection": item["category"],
        }
        for item in items
    ]
    description = f"李凯思考笔记的 {total} 篇公开文章，按产业园下半场、AI进产业、城市产业笔记、OPC与学习转型四栏整理。"
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{attr(description)}"><meta name="robots" content="index,follow,max-image-preview:large">
<title>文章库｜{total} 篇公开文章 · 李凯思考笔记</title><link rel="canonical" href="{SITE_URL}/articles/"><meta property="og:type" content="website">
<meta property="og:locale" content="zh_CN"><meta property="og:site_name" content="MICANG AI"><meta property="og:title" content="文章库｜{total} 篇公开文章">
<meta property="og:description" content="{attr(description)}"><meta property="og:url" content="{SITE_URL}/articles/"><meta property="og:image" content="{SITE_URL}/assets/og-cover.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE_URL}/assets/og-cover.jpg">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "文章库", "description": description, "url": f"{SITE_URL}/articles/", "isPartOf": {"@id": f"{SITE_URL}/#website"}, "mainEntity": {"@type": "ItemList", "numberOfItems": total, "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": item} for i, item in enumerate(items_ld)]}}, ensure_ascii=False)}</script><link rel="icon" href="/favicon.png" type="image/png" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" /><meta name="theme-color" content="#002a56" />
<link rel="stylesheet" href="../knowledge.css"><link rel="stylesheet" href="./articles.css"></head>
<body class="articles-page">
{header_html("../")}
<main class="articles-main">
<section class="articles-hero"><div class="articles-hero-inner"><div><p class="articles-kicker">李凯思考笔记 · 文章库</p><h1>把问题写深，<br><span>把判断留下来。</span></h1><p class="articles-deck">这里收录「李凯思考笔记」已经公开发表的文章。按四条长期主线整理，不追热点堆量；每篇都直接跳到公众号原文，读到的是最初发布的样子。</p><div class="articles-stats"><div><strong>{total}</strong><span>篇公开文章</span></div><div><strong>04</strong><span>个长期栏目</span></div><div><strong>{external_count}</strong><span>篇公众号原文</span></div></div></div><div class="articles-hero-mark"><strong>04</strong><span>条线，<br>持续写。</span></div></div></section>
<section class="articles-categories" aria-label="文章栏目">{cat_cards}</section>
<section class="articles-library" id="library"><div class="articles-toolbar"><div class="articles-filters" role="group" aria-label="按栏目筛选">{filters}</div><label class="articles-search"><span class="sr-only">搜索文章</span><input id="article-search" type="search" placeholder="搜标题、摘要或栏目" autocomplete="off" /></label></div><div class="articles-list-head"><p class="articles-count" aria-live="polite">显示 {total} 篇</p><p>按发布时间倒序 · 全部跳转公众号原文</p></div><div class="articles-grid">{cards}</div><p class="articles-empty" hidden>没有找到匹配的文章，换一个关键词试试。</p></section>
<section class="articles-note"><p><strong>阅读说明</strong>所有文章首发于公众号「李凯思考笔记」。站内只做索引，正文以公众号发布版为准。</p><a href="../index.html#contact">带着一个真实问题来聊 <span aria-hidden="true">→</span></a></section>
</main>
{footer_html("../")}
<script>
(function () {{
  var cards = Array.prototype.slice.call(document.querySelectorAll('.article-card'));
  var buttons = Array.prototype.slice.call(document.querySelectorAll('[data-filter]'));
  var search = document.getElementById('article-search');
  var count = document.querySelector('.articles-count');
  var empty = document.querySelector('.articles-empty');
  var active = 'all';
  var params = new URLSearchParams(location.search);
  var hash = (location.hash || '').replace('#', '');
  if (params.get('category')) active = params.get('category');
  else if (hash && hash !== 'library') active = hash;
  function apply() {{
    var q = (search.value || '').trim().toLowerCase();
    var visible = 0;
    cards.forEach(function (card) {{
      var categoryOk = active === 'all' || card.dataset.category === active;
      var queryOk = !q || (card.dataset.search || '').indexOf(q) !== -1;
      var show = categoryOk && queryOk;
      card.hidden = !show;
      if (show) visible += 1;
    }});
    count.textContent = '显示 ' + visible + ' 篇';
    empty.hidden = visible !== 0;
    buttons.forEach(function (button) {{
      var on = button.dataset.filter === active;
      button.classList.toggle('is-active', on);
      button.setAttribute('aria-pressed', on ? 'true' : 'false');
    }});
  }}
  buttons.forEach(function (button) {{
    button.addEventListener('click', function () {{
      active = button.dataset.filter;
      apply();
      if (button.classList.contains('articles-cat')) {{
        document.getElementById('library').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      }}
    }});
  }});
  search.addEventListener('input', apply);
  apply();
}})();
</script>
</body></html>'''


def article_html(item: dict, items: list[dict], categories: list[dict]) -> str:
    meta = CATEGORY_META[item["category"]]
    cat = next(cat for cat in categories if cat["id"] == item["categoryId"])
    idx = items.index(item)
    newer = items[idx - 1] if idx > 0 else None
    older = items[idx + 1] if idx + 1 < len(items) else None
    canonical = f"{SITE_URL}{item['path']}"
    description = clean_summary(item["summary"], 150)
    image_url = f"{SITE_URL}{item['image']}" if item.get("image") else f"{SITE_URL}/assets/og-cover.jpg"
    title = f"{item['title']}｜{item['category']} · 李凯思考笔记"
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": item["title"],
        "description": description,
        "datePublished": item["date"],
        "dateModified": item["date"],
        "articleSection": item["category"],
        "image": [image_url],
        "author": {"@type": "Person", "name": "李凯", "url": f"{SITE_URL}/about/"},
        "publisher": {"@type": "Organization", "name": "MICANG AI", "url": SITE_URL},
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "isPartOf": {"@id": f"{SITE_URL}/#website"},
    }
    category_links = "".join(
        f'<li><a href="../#{cat_item["id"]}">{esc(cat_item["name"])}<span>{sum(1 for x in items if x["categoryId"] == cat_item["id"])}</span></a></li>'
        for cat_item in categories
    )
    adjacent = []
    if newer:
        href = f'../{newer["slug"]}/' if newer["local"] else newer["external"]
        adjacent.append(f'<a class="article-adjacent" href="{attr(href)}"{" target=\"_blank\" rel=\"noopener\"" if not newer["local"] else ""}><span>上一篇 · {esc(newer["date"])}</span><strong>{esc(newer.get("cardTitle", newer["title"]))}</strong></a>')
    if older:
        href = f'../{older["slug"]}/' if older["local"] else older["external"]
        adjacent.append(f'<a class="article-adjacent" href="{attr(href)}"{" target=\"_blank\" rel=\"noopener\"" if not older["local"] else ""}><span>下一篇 · {esc(older["date"])}</span><strong>{esc(older.get("cardTitle", older["title"]))}</strong></a>')
    source_note = (
        f'<a href="{attr(item["external"])}" target="_blank" rel="noopener">查看公众号原文 <span aria-hidden="true">↗</span></a>'
        if item["external"]
        else "<span>站内完整存档</span>"
    )
    subtitle_html = esc(item.get("subtitle", ""))
    if len(item.get("subtitle", "")) > 26 and "，" in subtitle_html:
        subtitle_html = subtitle_html.replace("，", "，<br>", 1)
    cover_html = (
        f'<figure class="article-cover"><img src="{attr(item["image"])}" alt="" width="1680" height="720" decoding="async" /></figure>'
        if item.get("image")
        else ""
    )
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{attr(description)}"><meta name="robots" content="index,follow,max-image-preview:large">
<title>{esc(title)}</title><link rel="canonical" href="{canonical}"><meta property="og:type" content="article">
<meta property="og:locale" content="zh_CN"><meta property="og:site_name" content="MICANG AI"><meta property="og:title" content="{attr(item["title"])}"><meta property="og:description" content="{attr(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{attr(image_url)}"><meta property="og:image:width" content="1680"><meta property="og:image:height" content="720"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{attr(image_url)}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><link rel="icon" href="/favicon.png" type="image/png" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" /><meta name="theme-color" content="#002a56" />
<link rel="stylesheet" href="../../knowledge.css"><link rel="stylesheet" href="../articles.css"></head>
<body class="article-page">
{header_html("../../")}
<main class="knowledge-layout article-layout"><article class="knowledge-article article-article"><p class="article-kicker"><span>{esc(item["category"])} · {esc(item["date"])}</span><span>约 {item["reading"]} 分钟</span></p><h1>{esc(item.get("cardTitle", item["title"]))}</h1>{f'<p class="article-subtitle">—— {subtitle_html}</p>' if item.get("subtitle") else ''}<p class="article-deck">{esc(item["summary"])}</p><p class="article-byline">李凯 · 李凯思考笔记</p>{cover_html}<div class="article-body">{item["bodyHtml"]}</div><div class="article-end"><div class="article-source"><p>首发于公众号「李凯思考笔记」 · {esc(item["date"])}</p>{source_note}</div><p class="article-note">站内只做索引，正文以公众号发布版为准。</p></div><nav class="article-adjacent-nav" aria-label="文章翻页">{"".join(adjacent)}</nav><p class="article-back"><a href="../">← 回到文章库</a></p></article><aside class="knowledge-aside article-aside"><p class="aside-label">{cat["index"]} · {esc(item["category"])}</p><strong>{esc(cat["short"])}</strong><p>{esc(cat["description"])}</p><ul class="aside-links"><li><a href="../">全部文章<span>{len(items)}</span></a></li>{category_links}</ul><div class="aside-contact"><p>公众号</p><span>李凯思考笔记</span></div><a href="../../index.html#contact">带着真实问题沟通</a></aside></main>
{footer_html("../../")}
{ARTICLE_TITLE_SCRIPT}
</body></html>'''


def sync_home_insights(items: list[dict]) -> None:
    data = json.loads(SITE_DATA.read_text(encoding="utf-8"))
    insights = data.get("insights")
    if not isinstance(insights, dict):
        return
    latest = sorted(items, key=lambda item: item["date"], reverse=True)[:6]
    home_items = []
    for item in latest:
        home_items.append(
            {
                "title": item["cardTitle"],
                "href": f"./articles/{item['slug']}/" if item["local"] else item["external"],
                "category": item["category"],
                "date": item["date"],
                "excerpt": item["summary"],
                "urlLabel": "站内阅读" if item["local"] else "公众号原文",
                "image": item.get("image", ""),
            }
        )
    insights["label"] = "近期文章"
    insights["items"] = home_items
    insights["total"] = len(items)
    insights["note"] = f"从 {len(items)} 篇公开文章里选最新 6 篇；完整目录已按四个栏目整理，其中 {sum(1 for item in items if item['local'])} 篇可站内阅读。"
    SITE_DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    rows = load_canonical_items()
    add_newest_from_site(rows)
    if not rows:
        raise SystemExit("no articles found")
    items = build_items(rows)
    items.sort(key=lambda item: (item["date"], CATEGORY_ORDER.index(item["category"])), reverse=True)

    categories = []
    for name in CATEGORY_ORDER:
        meta = CATEGORY_META[name]
        categories.append(
            {
                "name": name,
                "id": meta["id"],
                "index": meta["index"],
                "short": meta["short"],
                "description": meta["description"],
                "color": meta["color"],
                "count": sum(1 for item in items if item["category"] == name),
            }
        )

    local_count = sum(1 for item in items if item["local"])
    OUT_JSON.write_text(
        json.dumps(
            {
                "meta": {
                    "title": "文章库",
                    "description": f"李凯思考笔记的 {len(items)} 篇公开文章，按四个栏目整理。",
                    "updated": TODAY,
                    "count": len(items),
                    "localCount": local_count,
                    "externalCount": len(items) - local_count,
                },
                "categories": categories,
                "items": [article_json(item) for item in items],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "index.html").write_text(hub_html(items, categories), encoding="utf-8")
    local_items = [item for item in items if item["local"]]
    for item in local_items:
        page_dir = OUT_DIR / item["slug"]
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(article_html(item, items, categories), encoding="utf-8")

    sync_home_insights(items)

    sitemap_urls = [
        (f"{SITE_URL}/", "daily", "1.0"),
        (f"{SITE_URL}/about/", "monthly", "0.8"),
        (f"{SITE_URL}/faq/", "weekly", "0.9"),
        (f"{SITE_URL}/cases/", "monthly", "0.8"),
        (f"{SITE_URL}/research/external-operating-system/", "monthly", "0.8"),
        (f"{SITE_URL}/research/operating-pnl/", "monthly", "0.8"),
        (f"{SITE_URL}/articles/", "daily", "0.9"),
        (f"{SITE_URL}/podcast/", "weekly", "0.8"),
    ]
    sitemap_urls += [(f"{SITE_URL}{item['path']}", "monthly", "0.7") for item in local_items]
    sitemap_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, changefreq, priority in sitemap_urls:
        sitemap_lines += [
            "  <url>",
            f"    <loc>{loc}</loc>",
            f"    <lastmod>{TODAY}</lastmod>",
            f"    <changefreq>{changefreq}</changefreq>",
            f"    <priority>{priority}</priority>",
            "  </url>",
        ]
    sitemap_lines.append("</urlset>")
    (ROOT / "public" / "sitemap.xml").write_text("\n".join(sitemap_lines) + "\n", encoding="utf-8")

    print(f"generated {len(items)} cards, {len(local_items)} local article pages")
    print(f"local: {', '.join(item['slug'] for item in local_items)}")


if __name__ == "__main__":
    main()
