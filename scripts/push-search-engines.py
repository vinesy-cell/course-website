#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把站内 sitemap 里的 URL 主动推送给搜索引擎。

- 百度：官方链接提交 API（.env 里 BAIDU_SITE / BAIDU_PUSH_TOKEN / BAIDU_PUSH_URL）。
- Bing / IndexNow：预留；需在 .env 配 BING_INDEXNOW_KEY，并在站点放同名 key 文件、
  到 Bing Webmaster 后台验证后才会推送。

增量逻辑：默认只推上次成功推送之后新进入 sitemap 的 URL；记录写在 .push-state/。
用法：
  python3 scripts/push-search-engines.py            # 增量推送，有 key 的引擎
  python3 scripts/push-search-engines.py --all     # 全量推送
  python3 scripts/push-search-engines.py --dry-run  # 只打印，不实际请求
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
SITEMAP = ROOT / "public" / "sitemap.xml"
STATE_DIR = ROOT / ".push-state"
BAIDU_STATE = STATE_DIR / "baidu-pushed.txt"


def load_env() -> dict:
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def load_sitemap_urls() -> list[str]:
    xml = SITEMAP.read_text(encoding="utf-8")
    return re.findall(r"<loc>([^<]+)</loc>", xml)


def load_state(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {u.strip() for u in path.read_text(encoding="utf-8").splitlines() if u.strip()}


def save_state(path: Path, urls: set[str]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(sorted(urls)) + "\n", encoding="utf-8")


def http_post(url: str, body: str, content_type: str, timeout: int = 20) -> tuple[int, str]:
    req = urllib.request.Request(url, data=body.encode("utf-8"), method="POST")
    req.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return 0, f"REQUEST_ERROR: {e}"


def push_baidu(env: dict, urls: list[str], dry_run: bool) -> dict:
    site = env.get("BAIDU_SITE", "")
    token = env.get("BAIDU_PUSH_TOKEN", "")
    base = env.get("BAIDU_PUSH_URL", "")
    if not site or not token or not base:
        return {"ok": False, "reason": "缺少 BAIDU_SITE / BAIDU_PUSH_TOKEN / BAIDU_PUSH_URL"}
    # 百度接口的 site 参数只认裸域（micangai.com），带 scheme 会报 site init fail。
    host = urllib.parse.urlparse(site).netloc or site
    if not urls:
        return {"ok": True, "pushed": 0, "reason": "无新增 URL"}

    query = urllib.parse.urlencode({"site": host, "token": token})
    endpoint = f"{base}?{query}"
    body = "\n".join(urls)

    if dry_run:
        return {"ok": True, "pushed": len(urls), "dry_run": True, "endpoint": endpoint}

    status, text = http_post(endpoint, body, "text/plain")
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return {"ok": False, "status": status, "response": text}

    if "error" in payload:
        if payload.get("message") == "over quota":
            return {"ok": True, "quota": True, "pushed": 0, "reason": "今日推送配额已满，已留待次日增量补推"}
        return {"ok": False, "status": status, "response": payload}

    return {
        "ok": True,
        "pushed": payload.get("success", 0),
        "remain": payload.get("remain"),
        "status": status,
    }


def push_bing_indexnow(env: dict, urls: list[str], dry_run: bool) -> dict:
    key = env.get("BING_INDEXNOW_KEY", "")
    host = env.get("BAIDU_SITE", "").replace("https://", "").replace("http://", "")
    if not key:
        return {"ok": True, "skipped": True, "reason": "未配置 BING_INDEXNOW_KEY，跳过 Bing/IndexNow"}
    if not urls:
        return {"ok": True, "pushed": 0, "reason": "无新增 URL"}

    endpoint = "https://api.indexnow.org/indexnow"
    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"https://{host}/{key}.txt",
        "urlList": urls,
    }
    body = json.dumps(payload, ensure_ascii=False)

    if dry_run:
        return {"ok": True, "pushed": len(urls), "dry_run": True, "endpoint": endpoint}

    status, text = http_post(endpoint, body, "application/json")
    if status in (200, 202):
        return {"ok": True, "pushed": len(urls), "status": status}
    return {"ok": False, "status": status, "response": text}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="全量推送，忽略增量记录")
    ap.add_argument("--dry-run", action="store_true", help="只打印，不实际请求")
    ap.add_argument("--engine", choices=["baidu", "bing", "all"], default="all")
    args = ap.parse_args()

    env = load_env()
    urls = load_sitemap_urls()
    if not urls:
        print("sitemap 为空，未推送。")
        return 1

    state = load_state(BAIDU_STATE)
    if args.all:
        todo = urls
    else:
        todo = [u for u in urls if u not in state]

    print(f"sitemap 共 {len(urls)} 条；本次待推 {len(todo)} 条。")
    if not todo:
        print("没有新增 URL，无需推送。")
        return 0

    report = {}
    if args.engine in ("baidu", "all"):
        report["baidu"] = push_baidu(env, todo, args.dry_run)
    if args.engine in ("bing", "all"):
        report["bing"] = push_bing_indexnow(env, todo, args.dry_run)

    for engine, res in report.items():
        if res.get("skipped"):
            print(f"[{engine}] 跳过：{res.get('reason')}")
            continue
        if res.get("quota"):
            print(f"[{engine}] 配额已满：{res.get('reason')}")
            continue
        if res.get("ok"):
            pushed = res.get("pushed", 0)
            extra = f"，剩余配额 {res['remain']}" if res.get("remain") is not None else ""
            tag = "（dry-run）" if res.get("dry_run") else ""
            print(f"[{engine}] 成功推送 {pushed} 条{extra}{tag}。")
            if not args.dry_run and engine == "baidu":
                state.update(todo)
                save_state(BAIDU_STATE, state)
        else:
            print(f"[{engine}] 推送失败：{json.dumps(res, ensure_ascii=False)}")

    failed = [r for r in report.values() if not r.get("ok") and not r.get("skipped")]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
