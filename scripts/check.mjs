import fs from "node:fs";
import path from "node:path";
import { projectRoot } from "./lib/config.mjs";

const required = [
  "dist/index.html",
  "dist/workbench/index.html",
  "dist/workbench/scene-matrix/index.html",
  "dist/workbench/login/index.html",
  "dist/workbench/intake/index.html",
  "dist/workbench.js",
  "dist/workbench.css",
  "dist/styles.css",
  "dist/main.js",
  "dist/issue-counter.js",
  "dist/site-data.json",
  "dist/knowledge.css",
  "dist/about/index.html",
  "dist/faq/index.html",
  "dist/cases/index.html",
  "dist/cases/cases.css",
  "dist/articles/index.html",
  "dist/articles/articles.css",
  "dist/articles.json",
  "dist/scenes.json",
  "dist/scenes/index.html",
  "dist/research/external-operating-system/index.html",
  "dist/research/operating-pnl/index.html",
  "dist/robots.txt",
  "dist/sitemap.xml",
  "dist/assets/portrait.jpg",
  "dist/assets/hero-portrait.webp",
  "dist/assets/portrait-about.jpg",
  "dist/assets/微信二维码_李凯_QR.png",
  "dist/assets/公众号二维码_李凯思考笔记_IMG_9524.JPG",
  "dist/assets/logos/zju-official.png",
  "dist/assets/logos/linping-innovation-alliance.png",
];

const missing = required.filter((file) => !fs.existsSync(path.join(projectRoot, file)));
if (missing.length) {
  console.error("缺少构建文件：");
  missing.forEach((file) => console.error(`- ${file}`));
  process.exit(1);
}

const data = JSON.parse(
  fs.readFileSync(path.join(projectRoot, "dist", "site-data.json"), "utf8"),
);
const serialized = JSON.stringify(data);
const articlesData = JSON.parse(
  fs.readFileSync(path.join(projectRoot, "dist", "articles.json"), "utf8"),
);
const articlePages = (articlesData.items || [])
  .filter((item) => item.local)
  .map((item) => `dist${item.path}index.html`);
const knowledgeFiles = [
  "dist/about/index.html",
  "dist/faq/index.html",
  "dist/cases/index.html",
  "dist/articles/index.html",
  "dist/research/external-operating-system/index.html",
  "dist/research/operating-pnl/index.html",
  ...articlePages,
].map((file) => fs.readFileSync(path.join(projectRoot, file), "utf8"));

if (knowledgeFiles.some((html) => html.includes("内部待审项") || html.includes("publish: false"))) {
  console.error("公开候选页中不应包含内部审阅内容");
  process.exit(1);
}

if (knowledgeFiles.some((html) => !html.includes("application/ld+json") || !html.includes('rel="canonical"'))) {
  console.error("知识页缺少 canonical 或结构化数据");
  process.exit(1);
}

if (data.meta?.sourceRoot || serialized.includes("/Users/")) {
  console.error("公开数据中不应包含本地文件路径");
  process.exit(1);
}

const validInsightHref = (value) =>
  /^https?:\/\//.test(value || "") || /^\.\/articles\/[a-z0-9-]+\/$/.test(value || "");
if ((data.insights?.items || []).some((item) => !validInsightHref(item.href || item.url))) {
  console.error("近期文章中存在无效公开链接");
  process.exit(1);
}
if ((data.insights?.items || []).length !== 6 || (data.insights?.items || []).some((item) => !item.image)) {
  console.error("首页近期文章应有 6 篇且每篇带配图");
  process.exit(1);
}

const forbidden = [
  "AI企业培训师",
  "浙江大学工商管理硕士",
  "益思芯",
  "数字化转型专家",
  "组织效能提升讲师",
];

const found = forbidden.filter((word) => serialized.includes(word));
if (found.length) {
  console.error(`发现禁用或过时口径：${found.join("、")}`);
  process.exit(1);
}

const requiredText = [
  ["主标题", data.hero?.title],
  ["首屏简介", data.hero?.lead],
  ["联系电话", data.contact?.phone],
  ["联系邮箱", data.contact?.email],
  ["客户合作路径", data.work?.title],
  ["工作方法", data.method?.title],
  ["服务与合作", data.services?.title],
  ["课程地图", data.courses?.title],
  ["研究框架", data.research?.title],
  ["案例", data.cases?.title],
  ["关于李凯", data.about?.title],
  ["近期文章", data.insights?.title],
  ["联系", data.contact?.title],
];

const blank = requiredText.filter(([, value]) => !String(value || "").trim());
if (blank.length) {
  console.error("关键网站内容不完整：");
  blank.forEach(([name]) => console.error(`- ${name}`));
  process.exit(1);
}

if ((data.services?.items || []).length !== 4) {
  console.error("服务与合作应有 4 种合作方式");
  process.exit(1);
}

if ((data.problems?.items || []).length !== 5) {
  console.error("问题区应有 5 个典型卡点");
  process.exit(1);
}

if ((data.stats?.items || []).length !== 6) {
  console.error("数据区应有 6 项数字");
  process.exit(1);
}

if ((data.faq?.items || []).length < 5) {
  console.error("FAQ 至少应有 5 个问题");
  process.exit(1);
}

if ((data.work?.items || []).length !== 4) {
  console.error("客户合作路径应有 4 个步骤");
  process.exit(1);
}

if ((data.courses?.items || []).length < 6) {
  console.error("课程地图至少应有 6 个方向");
  process.exit(1);
}

if ((data.cases?.items || []).length !== 8) {
  console.error("案例库应有 8 个案例");
  process.exit(1);
}

if ((data.cases?.items || []).some((item) => !/^\.\/cases\/#[a-z0-9-]+$/.test(item.href || ""))) {
  console.error("案例缺少站内锚点");
  process.exit(1);
}

if (knowledgeFiles.some((html) => html.includes("陈灵军") || html.includes("案例来源："))) {
  console.error("案例页不应出现外部来源说明");
  process.exit(1);
}

const casePage = fs.readFileSync(path.join(projectRoot, "dist/cases/index.html"), "utf8");
if ((casePage.match(/class="case-entry"/g) || []).length !== 8) {
  console.error("案例页应有 8 个案例详情");
  process.exit(1);
}
if (casePage.includes("case-disclaimer") || casePage.includes("case-source")) {
  console.error("案例页不应保留来源说明块");
  process.exit(1);
}

const articleItems = articlesData.items || [];
const articleTotal = articleItems.length;
const localArticleCount = articleItems.filter((item) => item.local).length;
const externalArticleCount = articleItems.filter((item) => /^https:\/\//.test(item.external || "")).length;
if (articlesData.meta?.count !== articleTotal || articleTotal < 55) {
  console.error(`文章库数量异常：应有 55 篇以上，实际 ${articleTotal} 篇`);
  process.exit(1);
}
if ((articlesData.categories || []).length !== 4) {
  console.error("文章库应有 4 个栏目");
  process.exit(1);
}
if (articleItems.some((item) => item.category === "活动与现场")) {
  console.error("活动与现场应独立成页，不应混在文章库");
  process.exit(1);
}
for (const category of articlesData.categories || []) {
  const actual = articleItems.filter((item) => item.category === category.name).length;
  if (category.count !== actual) {
    console.error(`栏目数量不正确：${category.name} 标称 ${category.count}，实际 ${actual}`);
    process.exit(1);
  }
}
if (localArticleCount > 0) {
  console.log(`站内全文 ${localArticleCount} 篇，带公众号原文链接 ${externalArticleCount} 篇`);
}
if (externalArticleCount < 1) {
  console.error("公众号原文链接数量异常");
  process.exit(1);
}
for (const item of articleItems) {
  if (!item.title || !item.date || !item.category || !item.summary || !item.path) {
    console.error(`文章元数据不完整：${item.title || "(无标题)"}`);
    process.exit(1);
  }
  if (!item.image || !/^\/assets\/articles\/[a-z0-9-]+\.webp$/.test(item.image)) {
    console.error(`文章缺少配图：${item.title}`);
    process.exit(1);
  }
  if (!fs.existsSync(path.join(projectRoot, "dist", item.image.replace(/^\//, "")))) {
    console.error(`文章配图文件不存在：${item.image}`);
    process.exit(1);
  }
  if (item.local) {
    if (!/^\/articles\/[a-z0-9-]+\/$/.test(item.path) || !/^[a-z]+-\d{4}-\d{2}-\d{2}(?:-[a-z0-9]+)?$/.test(item.slug)) {
      console.error(`站内文章路径不合法：${item.path}`);
      process.exit(1);
    }
  } else if (!/^https:\/\//.test(item.external || "")) {
    console.error(`公众号文章缺少原文链接：${item.title}`);
    process.exit(1);
  }
  if (`${item.title}${item.summary}${item.path}`.includes("/Users/")) {
    console.error("文章库数据泄露本地路径");
    process.exit(1);
  }
}
const articleImageSet = new Set(articleItems.map((item) => item.image));
if (articleImageSet.size !== articleTotal) {
  console.error(`${articleTotal} 篇文章应各自使用不同配图`);
  process.exit(1);
}

// ─── 活动与现场 ───────────────────────────────────────
const scenesData = JSON.parse(
  fs.readFileSync(path.join(projectRoot, "dist", "scenes.json"), "utf8"),
);
const sceneItems = scenesData.items || [];
const sceneTotal = sceneItems.length;
if (scenesData.meta?.count !== sceneTotal || sceneTotal < 20) {
  console.error(`活动与现场数量异常：期望 20 条以上，实际 ${sceneTotal} 条`);
  process.exit(1);
}
if ((scenesData.categories || []).length !== 1 || scenesData.categories[0].count !== sceneTotal) {
  console.error("活动与现场栏目配置不正确");
  process.exit(1);
}
const missingSceneImages = sceneItems.filter(
  (item) => !fs.existsSync(path.join(projectRoot, "dist", item.image.replace(/^\//, ""))),
);
if (missingSceneImages.length) {
  console.error(`活动与现场有 ${missingSceneImages.length} 张配图缺失`);
  process.exit(1);
}
for (const item of sceneItems) {
  if (!item.title || !item.date || !item.image) {
    console.error(`现场记录字段不完整：${item.title || "(无标题)"}`);
    process.exit(1);
  }
  const okImage = item.linkType === "image" && /^\/assets\/articles\/[a-z0-9-]+\.webp$/.test(item.path);
  const okLink = item.linkType !== "image" && /^https:\/\//.test(item.external || "");
  if (!okImage && !okLink) {
    console.error(`现场记录缺少有效去向：${item.title}`);
    process.exit(1);
  }
}
const sceneHub = fs.readFileSync(path.join(projectRoot, "dist", "scenes", "index.html"), "utf8");
if ((sceneHub.match(/class="scene-card"/g) || []).length !== sceneTotal) {
  console.error(`活动与现场页应有 ${sceneTotal} 条记录`);
  process.exit(1);
}
for (const marker of ["活动与现场", "scene-timeline", "活动与现场", "文章库"]) {
  if (!sceneHub.includes(marker)) {
    console.error(`活动与现场页缺少：${marker}`);
    process.exit(1);
  }
}

const articleHub = fs.readFileSync(path.join(projectRoot, "dist", "articles", "index.html"), "utf8");
if ((articleHub.match(/data-index="\d+"/g) || []).length !== articleTotal) {
  console.error(`文章库页面应有 ${articleTotal} 张文章卡`);
  process.exit(1);
}
if ((articleHub.match(/class="article-card-media"/g) || []).length !== articleTotal) {
  console.error(`文章库 ${articleTotal} 张卡片都应有配图`);
  process.exit(1);
}
for (const marker of ['id="article-search"', 'data-filter="park"', 'data-filter="ai"', 'data-filter="city"', 'data-filter="opc"', "产业园下半场", "AI进产业", "城市产业笔记", "OPC与学习转型"]) {
  if (!articleHub.includes(marker)) {
    console.error(`文章库页面缺少：${marker}`);
    process.exit(1);
  }
}
for (const item of articleItems.filter((item) => item.local)) {
  const html = fs.readFileSync(path.join(projectRoot, "dist", item.path.replace(/^\//, ""), "index.html"), "utf8");
  for (const marker of ['<div class="article-body">', '<figure class="article-cover">', 'rel="canonical"', "站内全文按发布前原稿整理", "回到文章库"]) {
    if (!html.includes(marker)) {
      console.error(`文章页缺少必要内容：${item.path} ${marker}`);
      process.exit(1);
    }
  }
  const banned = ["/Users/", "MAXNOTE", "不公开", "朋友圈转发", "标题备选", "发布前核验", "配图说明"];
  const hit = banned.find((word) => html.includes(word));
  if (hit) {
    console.error(`文章页包含内部内容：${item.path} ${hit}`);
    process.exit(1);
  }
}
const sitemap = fs.readFileSync(path.join(projectRoot, "dist", "sitemap.xml"), "utf8");
for (const loc of [
  "https://micangai.com/",
  "https://micangai.com/about/",
  "https://micangai.com/faq/",
  "https://micangai.com/cases/",
  "https://micangai.com/research/external-operating-system/",
  "https://micangai.com/research/operating-pnl/",
  "https://micangai.com/articles/",
  "https://micangai.com/ai-training/",
  "https://micangai.com/podcast/",
  "https://micangai.com/film/",
]) {
  if (!sitemap.includes(`<loc>${loc}</loc>`)) {
    console.error(`站点地图缺少：${loc}`);
    process.exit(1);
  }
}
if ((sitemap.match(/<loc>/g) || []).length !== 20 + localArticleCount) {
  console.error(`站点地图应有 ${20 + localArticleCount} 个公开 URL`);
  process.exit(1);
}
for (const item of (articlesData.items || []).filter((item) => item.local)) {
  if (!sitemap.includes(`https://micangai.com${item.path}`)) {
    console.error(`站点地图缺少文章页：${item.path}`);
    process.exit(1);
  }
}
if ((data.insights?.items || []).length !== 6 || (data.insights.items || []).some((item) => !item.href)) {
  console.error("首页近期文章应为 6 篇且都带链接");
  process.exit(1);
}
if (!(data.navigation || []).some((item) => item.label === "活动与现场" && item.href === "./scenes/")) {
  console.error("主导航缺少活动与现场入口");
  process.exit(1);
}
if (!(data.navigation || []).some((item) => item.label === "文章" && item.href === "./articles/")) {
  console.error("首页导航缺少文章库入口");
  process.exit(1);
}
if (!(data.footer?.links || []).some((item) => item.href === "./articles/")) {
  console.error("页脚缺少文章库入口");
  process.exit(1);
}

if ((data.navigation || []).some((item) => String(item.href || "").includes("workbench")) || (data.footer?.links || []).some((item) => String(item.href || "").includes("workbench"))) {
  console.error("公开导航不应再出现工作台入口");
  process.exit(1);
}

if ((data.research?.items || []).length < 2) {
  console.error("研究框架至少应有 2 个框架");
  process.exit(1);
}

if ((data.about?.credentials || []).length < 8) {
  console.error("关于页资历与认证不完整");
  process.exit(1);
}

if (data.meta?.publicPrices !== true) {
  console.error("当前公开版本应展示服务价格，请把 meta.publicPrices 设为 true");
  process.exit(1);
}

if ((data.services?.items || []).some((item) => !String(item.price || "").trim())) {
  console.error("四条服务线都应标注公开价格");
  process.exit(1);
}

if (!data.meta?.company?.includes("杭州下河迷仓文化创意有限公司")) {
  console.error("缺少公司主体信息");
  process.exit(1);
}

const mainHtml = fs.readFileSync(path.join(projectRoot, "dist", "index.html"), "utf8");
for (const anchor of ["problems", "method", "stats", "about", "services", "work", "cases", "courses", "research", "insights", "faq", "contact"]) {
  if (!mainHtml.includes(`id="${anchor}"`)) {
    console.error(`首页缺少章节锚点：#${anchor}`);
    process.exit(1);
  }
}

console.log("网站检查通过");
console.log(`主标题：${data.hero.title}`);
console.log(`课程方向：${data.courses.items.length}`);
console.log(`合作方式：${data.services.items.length}`);

const enRequired = [
  "dist/en/index.html",
  "dist/en/site-data.json",
  "dist/en/about/index.html",
  "dist/en/cases/index.html",
  "dist/en/faq/index.html",
  "dist/en/articles/index.html",
  "dist/en/podcast/index.html",
  "dist/en/research/external-operating-system/index.html",
  "dist/en/research/operating-pnl/index.html",
];
const enMissing = enRequired.filter((file) => !fs.existsSync(path.join(projectRoot, file)));
if (enMissing.length) {
  console.error("缺少英文站文件：");
  enMissing.forEach((file) => console.error(`- ${file}`));
  process.exit(1);
}

const enData = JSON.parse(
  fs.readFileSync(path.join(projectRoot, "dist", "en", "site-data.json"), "utf8"),
);
const enSerialized = JSON.stringify(enData);
for (const key of ["hero", "services", "cases", "courses", "research", "about", "insights", "contact", "footer", "catalog", "faq"]) {
  if (!enData[key]) {
    console.error(`英文站点数据缺少 ${key}`);
    process.exit(1);
  }
}
if (/一-鿿/.test(enSerialized)) {
  console.error("英文站点数据中仍有中文字符");
  process.exit(1);
}

const enPages = enRequired.filter((file) => file.endsWith("index.html")).map((file) => fs.readFileSync(path.join(projectRoot, file), "utf8"));
const enChinese = enPages.filter((html) => {
  const body = html
    .replace(/<a class="lang-switch"[\s\S]*?<\/a>/g, "")
    .replace(/<script[\s\S]*?<\/script>/g, "")
    .replace(/<!--[\s\S]*?-->/g, "");
  return /\u4e00-\u9fff/.test(body);
});
if (enChinese.length) {
  console.error(`英文页仍有中文碎片：${enChinese.length} 页`);
  process.exit(1);
}
if (enPages.some((html) => !html.includes('<html lang="en">') || !html.includes('hreflang="zh-CN"') || !html.includes('hreflang="en"'))) {
  console.error("英文页语言标记或 hreflang 不正确");
  process.exit(1);
}
const enArticleCount = (fs.readFileSync(path.join(projectRoot, "dist/en/articles/index.html"), "utf8").match(/class="article-card /g) || []).length;
if (enArticleCount !== articleTotal) {
  console.error(`英文文章库数量应与中文一致：${enArticleCount} / ${articleTotal}`);
  process.exit(1);
}

const enSitemap = fs.readFileSync(path.join(projectRoot, "dist", "sitemap.xml"), "utf8");
const enSitemapCount = (enSitemap.match(/https:\/\/micangai\.com\/en\//g) || []).length;
if (enSitemapCount < 8) {
  console.error(`sitemap 缺少英文页：${enSitemapCount} 条`);
  process.exit(1);
}

console.log(`首页深度文章：${data.insights.items.length}`);
