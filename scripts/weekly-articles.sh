#!/bin/bash
# 每周四早上把公众号新归档文章同步到站点。
# 只处理 MaxNote 已归档、且有公开链接或站内正文的文章；不猜、不补造。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

LOCK="/tmp/likai-weekly-articles.lock"
if ! mkdir "$LOCK" 2>/dev/null; then
  echo "LOCKED: 已有一个每周文章同步任务在运行。"
  exit 4
fi
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

GEN_LOG="/tmp/likai-weekly-articles-generate.log"
BUILD_LOG="/tmp/likai-weekly-articles-build.log"
CHECK_LOG="/tmp/likai-weekly-articles-check.log"

if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "DIRTY: 工作区有未提交改动，先不自动发布。"
  git status --short
  exit 2
fi

if ! git fetch origin main --quiet; then
  echo "FETCH_FAILED: 无法连接 GitHub，本次不发布。"
  exit 3
fi

if ! git pull --ff-only origin main --quiet; then
  echo "PULL_FAILED: 本地分支与远端不一致，本次不发布。"
  exit 3
fi

python3 scripts/generate-articles.py >"$GEN_LOG" 2>&1
SKIPPED="$(grep '^skip no public link:' "$GEN_LOG" || true)"

if git diff --quiet -- content/articles.json content/site-data.json src/articles src/assets/articles; then
  echo "NO_UPDATE: 没有检测到新的已归档文章。"
  if [ -n "$SKIPPED" ]; then
    echo "NEEDS_LINK: 以下文章已归档，但缺公开链接或站内正文，未发布："
    echo "$SKIPPED"
  fi
  exit 0
fi

if ! npm run build >"$BUILD_LOG" 2>&1; then
  echo "BUILD_FAILED: 构建失败，未发布。"
  tail -30 "$BUILD_LOG"
  exit 5
fi

if ! npm run check >"$CHECK_LOG" 2>&1; then
  echo "CHECK_FAILED: 站点检查失败，未发布。"
  tail -30 "$CHECK_LOG"
  exit 5
fi

git add content/articles.json content/site-data.json content/article-bodies.json public/sitemap.xml src/articles src/assets/articles
if git diff --cached --quiet; then
  echo "NO_UPDATE: 生成后没有可提交的变化。"
  exit 0
fi

COMMIT_MSG="content: weekly article update $(date +%F)"
git commit -m "$COMMIT_MSG" >/tmp/likai-weekly-articles-commit.log 2>&1
if ! git push origin main --quiet; then
  echo "PUSH_FAILED: 已本地提交，但推送 GitHub 失败。"
  git log -1 --oneline
  exit 6
fi

echo "UPDATED: 已同步并发布。"
git log -1 --oneline
if [ -n "$SKIPPED" ]; then
  echo "NEEDS_LINK: 以下文章已归档，但缺公开链接或站内正文，未发布："
  echo "$SKIPPED"
fi
