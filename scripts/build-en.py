#!/usr/bin/env python3
"""Build the English site under src/en/ from the Chinese pages plus translation
maps in content/en/. Run `npm run en:build` after editing either side.

The English site mirrors the Chinese information architecture. Long Chinese
text nodes are replaced with the mapped English string; markup, ids, data
attributes and CSS classes are inherited so both sites stay in sync.
"""
from __future__ import annotations

import json
import posixpath
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
MAPS = ROOT / "content" / "en"
EN = SRC / "en"

NAV = [
    ("/en/", "Home", "home"),
    ("/en/about/", "About", "about"),
    ("/en/cases/", "Cases", "cases"),
    ("/en/faq/", "Q&A", "faq"),
    ("/en/articles/", "Articles", "articles"),
    ("/en/podcast/", "Podcast", "podcast"),
]

PAGES = {
    "ai-training": {
        "src": "ai-training/index.html",
        "out": "ai-training/index.html",
        "zh": "/ai-training/",
        "meta": {
            "title": "AI Enterprise Training | In-house AI Training · AI Workshops · Diagnostics · MICANG AI",
            "description": "In-house AI training and AI workshops for companies, industrial parks and government platforms in Hangzhou and the Yangtze River Delta: keynotes, in-house training, scenario diagnostics, AI workshops and park digital transformation advisory, with 30–90 days of embedded follow-up. Led by Max LI, Zhejiang University MBA, 20+ years in industrial real estate, park operations and organisational management, 500+ clients, 50+ sessions.",
            "og_title": "AI enterprise training: in-house AI training and AI workshops",
            "og_description": "From one briefing to a 30-day closed loop: in-house AI training, AI workshops and park digital transformation advisory, four service lines matched to four kinds of blockers.",
            "type": "website",
        },
    },
    "about": {
        "src": "about/index.html",
        "out": "about/index.html",
        "zh": "/about/",
        "meta": {
            "title": "About Max LI | AI enterprise-application practitioner · MICANG AI",
            "description": "Max LI, an AI enterprise-application practitioner from the Zhejiang University community. Zhejiang University MBA, former vice president of Xinxiang Group, 20+ years in industrial real estate, park operations and organisational management.",
            "og_title": "About Max LI | AI enterprise-application practitioner",
            "og_description": "Zhejiang University MBA, former vice president of Xinxiang Group. 20+ years in industrial real estate, park operations and organisational management, now focused on AI inside real industry scenarios.",
            "type": "profile",
        },
    },
    "cases": {
        "src": "cases/index.html",
        "blocks": [
            (r'<h1 id="case-hero-title">[\s\S]*?</h1>',
             '<h1 id="case-hero-title">Eight cases,<br /><span class="nowrap">opened up</span> — where AI entered the work</h1>'),
        ],
        "out": "cases/index.html",
        "zh": "/cases/",
        "meta": {
            "title": "Case studies | Eight real starting points · MICANG AI",
            "description": "Eight cases across a restaurant community, an education product, manufacturing, park operations, state-owned training, a listed company, enterprise services and a university club. Each shows where the process was stuck, what changed and what came out.",
            "og_title": "Eight cases, eight real starting points",
            "og_description": "Where the process was stuck, what changed, and what came out. Documented mechanisms rather than tool lists.",
            "type": "website",
        },
    },
    "research-ext": {
        "src": "research/external-operating-system/index.html",
        "out": "research/external-operating-system/index.html",
        "zh": "/research/external-operating-system/",
        "meta": {
            "title": "Enterprise External Operating System | Research note · MICANG AI",
            "description": "A five-layer framework for industrial parks: space, data, services, tasks and governance, organised into an external capability system that enterprises can call on repeatedly. Maturity L2, tested in real services.",
            "og_title": "Enterprise External Operating System",
            "og_description": "Parks do not lack resources. They lack an interface enterprises can actually call.",
            "type": "article",
        },
    },
    "research-pnl": {
        "src": "research/operating-pnl/index.html",
        "out": "research/operating-pnl/index.html",
        "zh": "/research/operating-pnl/",
        "meta": {
            "title": "Park Operating P&L | Research note · MICANG AI",
            "description": "Three ledgers on one page: where the money comes from, what capability stays, and what enterprises actually got. A framework for a monthly operating meeting in an industrial park.",
            "og_title": "Park Operating P&L",
            "og_description": "Revenue, capability and enterprise results on one page that can carry a monthly meeting.",
            "type": "article",
        },
    },
    "podcast": {
        "src": "podcast/index.html",
        "out": "podcast/index.html",
        "zh": "/podcast/",
        "meta": {
            "title": "Podcast: Kai on Industry and Cities | Max LI",
            "description": "An audio series on the second half of industrial parks, AI entering industry, city industry notes, and OPC and learning. 62 episodes, published in Chinese on Ximalaya.",
            "og_title": "Podcast: Kai on Industry and Cities",
            "og_description": "Industry, cities and AI — the audio companion to Max LI's Notebook.",
            "type": "website",
        },
    },
}


def header_html(current: str, zh: str) -> str:
    links = []
    for href, label, key in NAV:
        cur = ' aria-current="page"' if key == current else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    nav = "".join(links)
    return f'''<header class="knowledge-header">
<a class="mc-brand" href="/en/" aria-label="MICANG AI home"><img src="/assets/brand/micang-mark.png" alt="MICANG AI" width="180" height="170" /><span class="mc-brand-copy"><strong>MICANG AI</strong><small>Max LI's Notebook</small></span></a>
<nav aria-label="Knowledge pages">{nav}</nav>
<a class="lang-switch" href="{zh}" hreflang="zh-CN" lang="zh-CN">中文</a>
</header>'''


FOOTER = '''<footer class="knowledge-footer">
<span>© 2026 MICANG AI · Max LI's Notebook</span>
<span>Hangzhou Xiahe Micang Cultural &amp; Creative Co., Ltd.</span>
</footer>'''


def resolve_link(value: str, base: str, zh_path: str) -> str:
    """Turn a relative link on the Chinese page into an English-site link."""
    if not value or re.match(r"(https?:|mailto:|tel:|data:|javascript:|#)", value):
        return value
    if value.startswith(("/en/", "/assets/", "/lectures", "/favicon", "/apple-touch")):
        return value
    raw = value
    suffix = ""
    m = re.match(r"([^?#]*)([?#].*)?$", raw)
    path, tail = m.group(1), m.group(2) or ""
    if not path or path in (".", ".."):
        return raw
    trailing = path.endswith("/")
    joined = posixpath.normpath(posixpath.join(base.rstrip("/"), path))
    if joined.startswith("/assets/") or re.search(r"\.(css|js|png|jpg|jpeg|webp|svg|ico|woff2?)$", joined):
        return joined + tail
    if joined in ("/index.html", "/"):
        return "/en/" + tail
    if joined.startswith("/en"):
        return joined + tail
    if joined.startswith("/lectures"):
        return joined + tail
    if joined.endswith("index.html"):
        return "/en/" + joined[len("/"):-len("index.html")] + tail
    if joined.startswith("/") and not joined.startswith("/en/"):
        return "/en" + joined + tail
    return raw


def apply_map(text: str, mapping: dict[str, str]) -> str:
    for zh in sorted(mapping, key=len, reverse=True):
        en = mapping[zh]
        if zh in text:
            text = text.replace(zh, en)
    return text


def rewrite_links(text: str, base: str, zh_path: str) -> str:
    def sub(m: re.Match[str]) -> str:
        attr, quote, value = m.group(1), m.group(2), m.group(3)
        return f'{attr}={quote}{resolve_link(value, base, zh_path)}{quote}'

    return re.sub(r'(href|src)=("|\')([^"\']+)\2', sub, text)


def localise_head(head: str, meta: dict, canonical: str, zh: str, mapping: dict | None = None, base: str = "/") -> str:
    head = re.sub(r"<title>[\s\S]*?</title>", f"<title>{meta['title']}</title>", head)
    head = re.sub(r'<meta\s+name="description"[\s\S]*?>', f'<meta name="description" content="{meta["description"]}">', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*"[^>]*>',
                  f'<link rel="canonical" href="{canonical}" />\n    '
                  f'<link rel="alternate" hreflang="zh-CN" href="https://micangai.com{zh}" />\n    '
                  f'<link rel="alternate" hreflang="en" href="{canonical}" />\n    '
                  f'<link rel="alternate" hreflang="x-default" href="https://micangai.com{zh}" />', head)
    head = re.sub(r'<meta property="og:locale" content="zh_CN"\s*/>', '<meta property="og:locale" content="en_US">', head)
    head = re.sub(r'<meta property="og:title"[\s\S]*?>', f'<meta property="og:title" content="{meta["og_title"]}" />', head)
    head = re.sub(r'<meta property="og:description"[\s\S]*?>', f'<meta property="og:description" content="{meta["og_description"]}" />', head)
    head = re.sub(r'<meta property="og:url"[\s\S]*?>', f'<meta property="og:url" content="{canonical}" />', head)
    head = re.sub(r'<meta property="og:type"[\s\S]*?>', f'<meta property="og:type" content="{meta["type"]}" />', head)
    head = head.replace('<html lang="zh-CN">', '<html lang="en">')
    head = head.replace('"name": "李凯",\n        "alternateName": "Max LI"', '"name": "Max LI",\n        "alternateName": "Li Kai"')
    head = head.replace('"name": "李凯"', '"name": "Max LI"')
    head = head.replace('"alternateName": "Max LI"', '"alternateName": "Li Kai"')
    head = head.replace('"url": "https://micangai.com/', '"url": "' + canonical.rsplit("/", 2)[0] + "/")
    if mapping:
        head = apply_map(head, mapping)
    head = rewrite_links(head, base, zh)
    return head


def build_page(key: str, cfg: dict) -> None:
    zh_file = SRC / cfg["src"]
    source = zh_file.read_text(encoding="utf-8")
    map_file = MAPS / f"{key}.json"
    if not map_file.exists():
        print(f"skip {key}: no map yet")
        return
    mapping = json.loads(map_file.read_text(encoding="utf-8"))
    base = "/" + cfg["src"].rsplit("/index.html", 1)[0]

    head, rest = source.split("</head>", 1)
    body_open, body = rest.split(">", 1)
    body = ">" + body

    # header and footer are rebuilt, so their Chinese never reaches the map
    body = apply_map(body, mapping)
    for pattern, repl in cfg.get("blocks", []):
        body = re.sub(pattern, repl, body)
    body = rewrite_links(body, base, cfg["zh"])
    body = re.sub(r'<header class="knowledge-header">[\s\S]*?</header>', header_html(cfg["out"].split("/")[0], cfg["zh"]), body)
    body = re.sub(r'<footer class="knowledge-footer">[\s\S]*?</footer>', FOOTER, body)

    meta = cfg["meta"]
    canonical = f'https://micangai.com/en/{cfg["out"].replace("index.html", "")}'
    head = localise_head(head, meta, canonical, cfg["zh"], mapping, base)

    out_file = EN / cfg["out"]
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(head + "</head>" + body, encoding="utf-8")
    print(f"built {out_file.relative_to(ROOT)}")


FAQ_META = {
    "title": "100 questions, answered | AI in enterprise operations · MICANG AI",
    "description": "One hundred questions on buying, pricing, training, diagnostics, closed-loop pilots, acceptance, compliance, parks and internal adoption — grouped in the order a decision is made.",
    "og_title": "100 questions, answered directly",
    "og_description": "Real questions from training rooms, diagnostics and park projects, grouped by decision order.",
    "type": "website",
}


def build_faq() -> None:
    data = json.loads((MAPS / "faq.json").read_text(encoding="utf-8"))
    source = (SRC / "faq/index.html").read_text(encoding="utf-8")
    head, rest = source.split("</head>", 1)
    body = ">" + rest.split(">", 1)[1]

    body = re.sub(r'<p class="faq-kicker">[\s\S]*?</p>', f'<p class="faq-kicker">{data["kicker"]}</p>', body, count=1)
    body = re.sub(r'<h1>[\s\S]*?</h1>', f'<h1>{data["title"]}</h1>', body, count=1)
    body = re.sub(r'<p class="faq-deck">[\s\S]*?</p>', f'<p class="faq-deck">{data["deck"]}</p>', body, count=1)
    stats = "".join(f'<div><strong>{n}</strong><span>{label}</span></div>' for n, label in data["stats"])
    body = re.sub(r'<div class="faq-stats">[\s\S]*?</div>\s*</section>', f'<div class="faq-stats">{stats}</div>\n</section>', body, count=1)

    nav = "".join(f'<a href="#{g["id"]}">{g["title"]}<em>{len(g["items"])}</em></a>\n' for g in data["groups"])
    body = re.sub(r'<nav class="faq-nav"[\s\S]*?</nav>', f'<nav class="faq-nav" aria-label="Question categories">{nav}</nav>', body, count=1)

    body = body.replace('<span>搜索问题</span>', f'<span>{data["search_label"]}</span>')
    body = re.sub(r'(<input id="faq-search"[^>]*placeholder=")[^"]*(")', lambda m: m.group(1) + data["search_placeholder"] + m.group(2), body)
    body = re.sub(r'(<span id="faq-result">)[^<]*(</span>)', lambda m: m.group(1) + data["result"] + m.group(2), body)
    body = re.sub(r'(<button id="faq-toggle" type="button">)[^<]*(</button>)', lambda m: m.group(1) + data["expand"] + m.group(2), body)
    body = re.sub(r'(<p class="faq-empty" id="faq-empty" hidden>)[^<]*(</p>)', lambda m: m.group(1) + data["empty"] + m.group(2), body)

    groups = data["groups"]
    assert len(groups) == 10, "FAQ groups count changed"
    idx = {"g": 0}

    def sub_h2(m):
        g = groups[idx["g"]]
        idx["g"] += 1
        return f'{m.group(1)}<h2>{g["title"]}</h2>'

    body = re.sub(r'(<div class="fg-head"><span class="fg-num">\d+</span>)<h2>[\s\S]*?</h2>', sub_h2, body)
    assert idx["g"] == 10, f"only replaced {idx['g']} group headings"

    idx = {"g": 0}

    def sub_intro(m):
        g = groups[idx["g"]]
        idx["g"] += 1
        return f'<p class="fg-intro">{g["intro"]}</p>'

    body = re.sub(r'<p class="fg-intro">[\s\S]*?</p>', sub_intro, body)
    assert idx["g"] == 10, f"only replaced {idx['g']} intros"

    items = [it for g in groups for it in g["items"]]
    assert len(items) == 100, "FAQ item count changed"
    idx = {"i": 0, "field": 0}

    def sub_qa(m):
        i = idx["i"]
        if idx["field"] == 0:
            idx["field"] = 1
            return f'<span class="qa-q">{items[i][0]}</span>'
        idx["field"] = 0
        idx["i"] = i + 1
        return f'<div class="qa-body"><p>{items[i][1]}</p></div>'

    body = re.sub(r'<span class="qa-q">[\s\S]*?</span>|<div class="qa-body"><p>[\s\S]*?</p></div>', sub_qa, body)
    assert idx["i"] == 100, f"only replaced {idx['i']} Q&A"

    body = (
        body.replace("visible + ' 问'", "visible + ' shown'")
        .replace("' 个匹配'", "' matches'")
        .replace("'100 个问题'", "'100 questions'")
        .replace("'收起全部'", "'Collapse all'")
        .replace("'展开全部'", "'Expand all'")
    )
    body = body.replace(" 问</span>", " Q</span>")
    body = body.replace("你的问题不在里面？", data["closing_title"])
    body = body.replace("直接带着一个真实业务问题来。先判断值不值得做，再决定要不要上课、做诊断或跑小闭环。", data["closing_text"])
    body = body.replace("带着问题聊一次", data["closing_cta"])
    body = rewrite_links(body, "/faq", "/faq/")
    body = re.sub(r'<header class="knowledge-header">[\s\S]*?</header>', header_html("faq", "/faq/"), body)
    body = re.sub(r'<footer class="knowledge-footer">[\s\S]*?</footer>', FOOTER, body)

    head = localise_head(head, FAQ_META, "https://micangai.com/en/faq/", "/faq/", None, "/faq")
    head = head.replace('"name":"企业 AI 应用问答中心"', '"name":"Enterprise AI Q&A"')
    head = head.replace('"url":"https://micangai.com/faq/"', '"url":"https://micangai.com/en/faq/"')
    head = re.sub(r'"description":"[^"]*"', lambda m: '"description":' + json.dumps(FAQ_META["description"], ensure_ascii=False), head, count=1)
    head = head.replace('"name":"李凯"', '"name":"Max LI"')

    out = EN / "faq/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + "</head>" + body, encoding="utf-8")
    print("built src/en/faq/index.html")



ZH_LANG = {
    "about/index.html": "/en/about/",
    "cases/index.html": "/en/cases/",
    "faq/index.html": "/en/faq/",
    "podcast/index.html": "/en/podcast/",
    "articles/index.html": "/en/articles/",
    "research/external-operating-system/index.html": "/en/research/external-operating-system/",
    "research/operating-pnl/index.html": "/en/research/operating-pnl/",
}


def patch_zh_lang() -> None:
    """Put an EN switch at the end of each Chinese page header (idempotent)."""
    for rel, href in ZH_LANG.items():
        path = SRC / rel
        text = path.read_text(encoding="utf-8")
        if 'class="lang-switch"' in text:
            continue
        m = re.search(r'<header class="knowledge-header">[\s\S]*?</header>', text)
        if not m:
            print(f"warn: no header in {rel}")
            continue
        head = m.group(0).replace(
            "</header>",
            f'<a class="lang-switch" href="{href}" hreflang="en" lang="en">EN</a></header>',
        )
        text = text[: m.start()] + head + text[m.end():]
        path.write_text(text, encoding="utf-8")
        print(f"lang switch added: {rel}")



def strip_comments() -> None:
    """English pages carry no leftover Chinese HTML comments."""
    for path in EN.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        cleaned = re.sub(r"<!--[\s\S]*?-->", "", text)
        if cleaned != text:
            path.write_text(cleaned, encoding="utf-8")


def scan() -> None:
    bad = 0
    for path in sorted(EN.rglob("*.html")):
        text = path.read_text(encoding="utf-8")
        body = re.sub(r'<a class="lang-switch"[\s\S]*?</a>', "", text)
        body = re.sub(r"<script[\s\S]*?</script>", "", body)
        body = re.sub(r"<!--[\s\S]*?-->", "", body)
        hits = [m.group(0).strip() for m in re.finditer(r"[^<>]*[\u4e00-\u9fff]+[^<>]*", body)]
        if hits:
            bad += 1
            print(f"!! {path.relative_to(ROOT)}: {len(hits)} Chinese fragments")
            for h in hits[:6]:
                print("   ", h[:100])
    print("scan clean" if not bad else f"scan found {bad} files with Chinese")
    return bad




ARTICLES_META = {
    "title": "Article library: 86 published essays | Max LI's Notebook",
    "description": "Eighty-six published essays from Max LI's Notebook, organised into four long-running columns: the second half of industrial parks, AI entering industry, city industry notes, and OPC and learning.",
    "og_title": "Article library: 86 published essays",
    "og_description": "Four long-running columns, newest first. Every card opens the original essay on WeChat.",
    "type": "website",
}

ART_CATS = [
    ("park", "01", "The Second Half of Parks", "35",
     "Space, promotion, services and the operating P&amp;L. What a park really needs is the ability to catch a company&#8217;s problem and turn service into a product.", "#0b5cab"),
    ("ai", "02", "AI Enters Industry", "26",
     "Division of labour, accountability, tool governance and organisational capability once AI reaches real business. Not tool lists &#8212; deployment judgments.", "#e85d00"),
    ("city", "03", "City Industry Notes", "18",
     "City promotion, industry cultivation, institutional supply and going abroad. How a city turns one pilot into the next round of capability.", "#1f6fd0"),
    ("opc", "04", "OPC and Learning", "7",
     "One-person companies, career security, and how learning moves from &#8220;I know it&#8221; to a capability that actually works.", "#003f88"),
]
ART_CAT_NAME = {cid: name for cid, _, name, _, _, _ in ART_CATS}

ART_JS = """<script>
(function () {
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
  function apply() {
    var q = (search.value || '').trim().toLowerCase();
    var visible = 0;
    cards.forEach(function (card) {
      var categoryOk = active === 'all' || card.dataset.category === active;
      var queryOk = !q || (card.dataset.search || '').indexOf(q) !== -1;
      var show = categoryOk && queryOk;
      card.hidden = !show;
      if (show) visible += 1;
    });
    count.textContent = 'Showing ' + visible + (visible === 1 ? ' article' : ' articles');
    empty.hidden = visible !== 0;
    buttons.forEach(function (button) {
      var on = button.dataset.filter === active;
      button.classList.toggle('is-active', on);
      button.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }
  buttons.forEach(function (button) {
    button.addEventListener('click', function () {
      active = button.dataset.filter;
      apply();
      if (button.classList.contains('articles-cat')) {
        document.getElementById('library').scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });
  search.addEventListener('input', apply);
  apply();
})();
</script>"""


def build_articles() -> None:
    import html as htmllib

    zh_items = json.loads((ROOT / "content" / "articles.json").read_text(encoding="utf-8"))["items"]
    en_items = json.loads((MAPS / "articles.json").read_text(encoding="utf-8"))
    assert len(en_items) == len(zh_items) == 86, (len(en_items), len(zh_items))

    cat_buttons = "".join(
        f'<button class="articles-cat" type="button" data-filter="{cid}" style="--cat:{color}">\n'
        f'  <span class="articles-cat-index">{index}</span>\n'
        f'  <span class="articles-cat-count">{count} essays</span>\n'
        f'  <strong>{name}</strong>\n'
        f'  <small>{desc}</small>\n'
        f'</button>'
        for cid, index, name, count, desc, color in ART_CATS
    )
    filters = '<button class="articles-filter is-active" type="button" data-filter="all">All <span>86</span></button>' + "".join(
        f'<button class="articles-filter" type="button" data-filter="{cid}">{name} <span>{count}</span></button>'
        for cid, _, name, count, _, _ in ART_CATS
    )

    cards = []
    ld_items = []
    for i, (zh, en) in enumerate(zip(zh_items, en_items)):
        cid = zh["categoryId"]
        color = next(c[5] for c in ART_CATS if c[0] == cid)
        cat = ART_CAT_NAME[cid]
        title = htmllib.escape(en["title"])
        summary = htmllib.escape(en["summary"])
        url = htmllib.escape(zh["path"], quote=True)
        image = htmllib.escape(zh["image"], quote=True)
        search = htmllib.escape(" ".join([en["title"], en["summary"], cat, zh["date"]]).lower(), quote=True)
        cards.append(
            f'<a class="article-card article-card--external" href="{url}" target="_blank" rel="noopener" '
            f'data-category="{cid}" data-search="{search}" data-index="{i}">\n'
            f'  <div class="article-card-media"><img src="{image}" alt="" width="1680" height="720" loading="lazy" decoding="async" /></div>\n'
            f'  <div class="article-card-body">\n'
            f'  <div class="article-card-top"><span class="article-chip" style="--cat:{color}">{cat}</span><time datetime="{zh["date"]}">{zh["date"]}</time></div>\n'
            f'  <h2>{title}</h2>\n'
            f'  <p>{summary}</p>\n'
            f'  <div class="article-card-foot"><span>WeChat essay</span><span class="article-open">Read on WeChat <span aria-hidden="true">\u2197</span></span></div>\n'
            f'  </div>\n'
            f'</a>'
        )
        ld_items.append({
            "@type": "ListItem",
            "position": i + 1,
            "item": {
                "@type": "Article",
                "name": en["title"],
                "url": zh["path"],
                "datePublished": zh["date"],
                "articleSection": cat,
            },
        })

    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Article library",
        "description": ARTICLES_META["description"],
        "url": "https://micangai.com/en/articles/",
        "inLanguage": "en",
        "isPartOf": {"@id": "https://micangai.com/#website"},
        "mainEntity": {"@type": "ItemList", "numberOfItems": 86, "itemListElement": ld_items},
    }

    body = f'''<body>
{header_html("articles", "/articles/")}
<main class="articles-main">
<section class="articles-hero"><div class="articles-hero-inner"><div><p class="articles-kicker">Max LI's Notebook &#183; Article library</p><h1>Write the problem deep,<br /><span>keep the judgment.</span></h1><p class="articles-deck">Long essays already published in &#8220;Max LI's Notebook&#8221;, kept in four long-running columns instead of chasing volume. Every card opens the original on WeChat &#8212; this page is an index, not a reprint.</p><div class="articles-stats"><div><strong>86</strong><span>published essays</span></div><div><strong>04</strong><span>long-running columns</span></div><div><strong>86</strong><span>WeChat originals</span></div></div></div><div class="articles-hero-mark"><strong>04</strong><span>threads,<br />still writing.</span></div></div></section>
<section class="articles-categories" aria-label="Article columns">{cat_buttons}</section>
<section class="articles-library" id="library"><div class="articles-toolbar"><div class="articles-filters" role="group" aria-label="Filter by column">{filters}</div><label class="articles-search"><span class="sr-only">Search articles</span><input id="article-search" type="search" placeholder="Search titles, summaries or columns" autocomplete="off" /></label></div><div class="articles-list-head"><p class="articles-count" aria-live="polite">Showing 86 articles</p><p>Newest first &#183; every card opens the original on WeChat</p></div><div class="articles-grid">{"".join(cards)}</div><p class="articles-empty" hidden>No matching articles. Try another keyword.</p></section>
<section class="articles-note"><p><strong>Reading note</strong>Every essay first appeared on the WeChat account &#8220;Max LI's Notebook&#8221;. This site only indexes them; the published version is authoritative.</p><a href="/en/#contact">Bring a real question and talk <span aria-hidden="true">\u2192</span></a></section>
</main>
{FOOTER}
{ART_JS}
</body>
</html>'''

    head = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{ARTICLES_META["description"]}">
<meta name="robots" content="index,follow,max-image-preview:large">
<title>{ARTICLES_META["title"]}</title>
<link rel="canonical" href="https://micangai.com/en/articles/" />
<link rel="alternate" hreflang="zh-CN" href="https://micangai.com/articles/" />
<link rel="alternate" hreflang="en" href="https://micangai.com/en/articles/" />
<link rel="alternate" hreflang="x-default" href="https://micangai.com/articles/" />
<meta property="og:type" content="website" />
<meta property="og:locale" content="en_US" />
<meta property="og:site_name" content="MICANG AI" />
<meta property="og:title" content="{ARTICLES_META["og_title"]}" />
<meta property="og:description" content="{ARTICLES_META["og_description"]}" />
<meta property="og:url" content="https://micangai.com/en/articles/" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml" /><link rel="icon" href="/favicon.png?v=2" type="image/png" sizes="64x64" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2" />
<link rel="stylesheet" href="../../knowledge.css" />
<link rel="stylesheet" href="/assets/brand/brand.css" />
<link rel="stylesheet" href="../../articles/articles.css" />
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
'''

    out = EN / "articles/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + "</head>" + body, encoding="utf-8")
    print("built src/en/articles/index.html")


PODCAST_META = {
    "title": "Podcast: Kai on Industry and Cities | Max LI's Notebook",
    "description": "Kai on Industry and Cities is the audio series of Max LI's Notebook: the second half of industrial parks, AI entering industry, city industry notes, and OPC and learning. 62 episodes, updated on Ximalaya, playable in-site.",
    "og_title": "Podcast: Kai on Industry and Cities",
    "og_description": "Industry, cities and AI — heard on the move. 62 episodes, playable in-site.",
    "type": "website",
}


def build_podcast_player() -> None:
    data = json.loads((MAPS / "podcast-player.json").read_text(encoding="utf-8"))
    source = (SRC / "podcast/index.html").read_text(encoding="utf-8")
    head, rest = source.split("</head>", 1)
    body = ">" + rest.split(">", 1)[1]

    for zh, en in data["titles"]:
        body = body.replace(zh, en)
    ui = data["ui"]
    for zh in sorted(ui, key=len, reverse=True):
        if zh in ("meta_title", "meta_description", "h1"):
            continue
        body = body.replace(zh, ui[zh])
    for zh, en in data["months"].items():
        body = body.replace(zh, en)
    body = body.replace("</h1>>", "</h1>")
    body = body.replace("</b> 期</span>", "</b></span>")

    body = re.sub(r'h1>产业、城市和 AI，<br /><span>在路上听完。</span><\/h1', "h1>" + ui["h1"] + "</h1>", body)
    body = re.sub(r"第 (\d+) 期", r"Episode \1", body)
    body = re.sub(r"(\d+) 期", r"\1 episodes", body)
    body = re.sub(r'aria-label="在喜马拉雅收听[^"<]*"', 'aria-label="Listen on Ximalaya"', body)

    body = rewrite_links(body, "/podcast", "/podcast/")
    body = re.sub(r'<header class="knowledge-header">[\s\S]*?</header>', header_html("podcast", "/podcast/"), body)
    body = re.sub(r'<footer class="knowledge-footer">[\s\S]*?</footer>', FOOTER, body)
    body = body.replace('<html lang="zh-CN">', '<html lang="en">')

    ld = {
        "@context": "https://schema.org",
        "@type": "PodcastSeries",
        "name": "Kai on Industry and Cities",
        "alternateName": "Max LI's Notebook · Kai on Industry and Cities",
        "description": "An audio series on industry, cities and AI, part of Max LI's Notebook: the second half of industrial parks, AI entering industry, city industry notes, and OPC and learning.",
        "url": "https://micangai.com/en/podcast/",
        "inLanguage": "en",
        "numberOfEpisodes": 62,
        "author": {"@type": "Person", "@id": "https://micangai.com/#li-kai", "name": "Max LI"},
        "partOfSeries": {"@type": "CreativeWorkSeries", "name": "Max LI's Notebook"},
        "sameAs": ["https://www.ximalaya.com/album/119665578"],
        "isPartOf": {"@id": "https://micangai.com/#website"},
    }
    head = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>',
                  '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", head, count=1)
    head = localise_head(head, PODCAST_META, "https://micangai.com/en/podcast/", "/podcast/", None, "/podcast")
    head = head.replace('<html lang="zh-CN">', '<html lang="en">')

    out = EN / "podcast/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + "</head>" + body, encoding="utf-8")
    print("built src/en/podcast/index.html")


if __name__ == "__main__":
    for key, cfg in PAGES.items():
        if key == "podcast":
            continue
        build_page(key, cfg)
    patch_zh_lang()
    build_faq()
    build_articles()
    build_podcast_player()
    strip_comments()
    if "--scan" in sys.argv:
        sys.exit(1 if scan() else 0)
