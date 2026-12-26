import fs from "node:fs";
import path from "node:path";
import { projectRoot } from "./lib/config.mjs";

const dist = path.join(projectRoot, "dist");
const EXCLUDE = ["workbench", "project-workbench", "lectures"];
const SITE = "https://micangai.com";

function listHtml(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (EXCLUDE.includes(entry.name)) continue;
      out.push(...listHtml(full));
    } else if (entry.name === "index.html") {
      out.push(full);
    }
  }
  return out;
}

function read(p) { return fs.readFileSync(p, "utf8"); }
function extractMetas(html) {
  const out = {};
  const re = /<meta\b[^>]*>/g;
  let m;
  while ((m = re.exec(html))) {
    const tag = m[0];
    const key = (tag.match(/(?:name|property)="([^"]*)"/) || [])[1];
    const content = (tag.match(/content="([^"]*)"/) || [])[1];
    if (key) out[key] = content || "";
  }
  return out;
}
function matchAll(re, s) { const r = []; let m; while ((m = re.exec(s))) r.push(m[1] ?? m[0]); return r; }

function urlOf(file) {
  let rel = path.relative(dist, file).replace(/index\.html$/, "");
  if (rel === "") return SITE + "/";
  return SITE + "/" + rel.replace(/\/$/, "") + "/";
}

const files = listHtml(dist);
const pages = files.map((file) => {
  const f = file;
  const html = read(f);
  const isEn = f.includes("/en/");
  const title = (html.match(/<title>([^<]*)<\/title>/) || [])[1] || "";
  const metas = extractMetas(html);
  const desc = metas["description"] || "";
  const h1 = matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/g, html).map((t) => t.replace(/<[^>]+>/g, "").trim());
  const canonical = (html.match(/<link[^>]*rel="canonical"[^>]*href="([^"]*)"/i) || [])[1] || "";
  const robots = metas["robots"] || "";
  const ogTitle = metas["og:title"] || "";
  const ogDesc = metas["og:description"] || "";
  const ogImage = metas["og:image"] || "";
  const imgs = matchAll(/<img[^>]*>/g, html);
  const imgNoAlt = imgs.filter((t) => !/\balt=/.test(t));
  const hrefs = matchAll(/href="([^"]+)"/g, html);
  // JSON-LD
  const ldBlocks = matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g, html);
  const types = [];
  const ids = new Set();
  const refs = new Set();
  for (const b of ldBlocks) {
    try {
      const j = JSON.parse(b);
      const walk = (n) => {
        if (!n || typeof n !== "object") return;
        if (n["@type"]) types.push(Array.isArray(n["@type"]) ? n["@type"].join("/") : n["@type"]);
        if (n["@id"]) ids.add(n["@id"]);
        if (n["@id"] && typeof n["@id"] === "string" && n["@id"].startsWith("http")) refs.add(n["@id"]);
        for (const k of Object.keys(n)) {
          if (k === "@id") continue;
          walk(n[k]);
        }
      };
      walk(j);
    } catch { types.push("__parse_error__"); }
  }
  return { file, url: urlOf(f), isEn, title, desc, h1, canonical, robots, ogTitle, ogDesc, ogImage, imgNoAlt, imgs, hrefs, types, ids, refs };
});

const issues = { warn: [], error: [], info: [] };
const push = (sev, msg) => issues[sev].push(msg);

// 长度基准
const len = (s) => [...s].length;
const titleRange = (p) => p.isEn ? [30, 60] : [10, 32];
const descRange = (p) => p.isEn ? [70, 160] : [40, 160];

const titleMap = new Map();
const descMap = new Map();

for (const p of pages) {
  const rel = path.relative(dist, p.file);
  const [tMin, tMax] = titleRange(p);
  const [dMin, dMax] = descRange(p);

  if (!p.title.trim()) push("error", `${rel}：缺少 title`);
  else if (len(p.title) < tMin || len(p.title) > tMax) push("warn", `${rel}：title 长度 ${len(p.title)}（建议 ${tMin}-${tMax}）：${p.title}`);
  else {
    const key = p.title.trim();
    titleMap.set(key, [...(titleMap.get(key) || []), rel]);
  }

  if (!p.desc.trim()) push("error", `${rel}：缺少 meta description`);
  else if (len(p.desc) < dMin || len(p.desc) > dMax) push("warn", `${rel}：description 长度 ${len(p.desc)}（建议 ${dMin}-${dMax}）`);
  else {
    const key = p.desc.trim();
    descMap.set(key, [...(descMap.get(key) || []), rel]);
  }

  if (p.h1.length !== 1) push("error", `${rel}：H1 数量 ${p.h1.length}（应 1 个）`);

  if (!p.canonical) push("error", `${rel}：缺少 canonical`);
  else if (p.canonical !== p.url) push("error", `${rel}：canonical 不一致 ${p.canonical} ≠ ${p.url}`);

  if (/noindex/i.test(p.robots)) push("error", `${rel}：公开页被标记 noindex`);

  if (!p.ogTitle) push("warn", `${rel}：缺 og:title`);
  if (!p.ogDesc) push("warn", `${rel}：缺 og:description`);
  if (!p.ogImage) push("warn", `${rel}：缺 og:image`);

  if (p.imgNoAlt.length) push("warn", `${rel}：${p.imgNoAlt.length}/${p.imgs.length} 张 img 缺 alt`);

  // 站内死链
  for (const h of p.hrefs) {
    if (!h || h.startsWith("#") || h.startsWith("mailto:") || h.startsWith("tel:") || h.startsWith("http") || h.startsWith("data:") || h.startsWith("javascript:")) continue;
    let target = h.split("#")[0].split("?")[0];
    if (!target) continue;
    let resolved = path.resolve(path.dirname(p.file), target);
    if (target.startsWith("/")) resolved = path.resolve(dist, target.slice(1));
    const exists = fs.existsSync(resolved) && (fs.statSync(resolved).isDirectory() ? fs.existsSync(path.join(resolved, "index.html")) : fs.existsSync(resolved));
    if (!exists) push("error", `${rel}：死链 ${h}`);
  }
}

// 重复 title / desc
for (const [t, list] of titleMap) if (list.length > 1) push("warn", `重复 title（${list.length} 页）：${t}`);
for (const [d, list] of descMap) if (list.length > 1) push("warn", `重复 description（${list.length} 页）`);

// 悬空 @id 引用
const allIds = new Set();
for (const p of pages) for (const id of p.ids) allIds.add(id);
for (const p of pages) {
  const rel = path.relative(dist, p.file);
  for (const r of p.refs) if (!allIds.has(r)) push("warn", `${rel}：JSON-LD 引用悬空 @id ${r}`);
}

// 结构化类型汇总
const typeCount = {};
for (const p of pages) for (const t of p.types) typeCount[t] = (typeCount[t] || 0) + 1;

// sitemap 核对
const sitemap = read(path.join(dist, "sitemap.xml"));
const smUrls = matchAll(/<loc>([^<]+)<\/loc>/g, sitemap);
const missingInSitemap = pages.filter((p) => !smUrls.includes(p.url));
const noLastmod = (sitemap.match(/<lastmod>/g) || []).length;

console.log(`公开页面数：${pages.length}（含英文站）`);
console.log(`sitemap URL 数：${smUrls.length}，lastmod 条数：${noLastmod}`);
console.log("\n=== 结构化数据类型分布 ===");
for (const [t, c] of Object.entries(typeCount).sort((a, b) => b[1] - a[1])) console.log(`  ${t}: ${c}`);

if (missingInSitemap.length) {
  console.log("\n=== 未进 sitemap 的页面 ===");
  missingInSitemap.forEach((p) => console.log("  " + p.url));
}

for (const sev of ["error", "warn"]) {
  const list = issues[sev];
  console.log(`\n=== ${sev === "error" ? "错误" : "警告"}（${list.length}）===`);
  list.slice(0, 80).forEach((m) => console.log("  " + m));
  if (list.length > 80) console.log(`  …另 ${list.length - 80} 条`);
}
console.log(`\n统计：error ${issues.error.length}，warn ${issues.warn.length}`);
