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
  "dist/site-data.json",
  "dist/knowledge.css",
  "dist/about/index.html",
  "dist/cases/index.html",
  "dist/cases/cases.css",
  "dist/research/external-operating-system/index.html",
  "dist/research/operating-pnl/index.html",
  "dist/robots.txt",
  "dist/sitemap.xml",
  "dist/assets/portrait.jpg",
  "dist/assets/hero-portrait.webp",
  "dist/assets/portrait-about.jpg",
  "dist/assets/微信二维码_李凯_IMG_9523.JPG",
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
const knowledgeFiles = [
  "dist/about/index.html",
  "dist/cases/index.html",
  "dist/research/external-operating-system/index.html",
  "dist/research/operating-pnl/index.html",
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

if ((data.insights?.items || []).some((item) => !/^https?:\/\//.test(item.url || ""))) {
  console.error("近期观点中存在无效公开链接");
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
  ["现在做的事", data.work?.title],
  ["工作方法", data.method?.title],
  ["服务与合作", data.services?.title],
  ["课程地图", data.courses?.title],
  ["研究框架", data.research?.title],
  ["公开案例", data.cases?.title],
  ["关于李凯", data.about?.title],
  ["近期观点", data.insights?.title],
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

if ((data.stats?.items || []).length !== 4) {
  console.error("数据区应有 4 项数字");
  process.exit(1);
}

if ((data.faq?.items || []).length < 5) {
  console.error("FAQ 至少应有 5 个问题");
  process.exit(1);
}

if ((data.work?.items || []).length !== 6) {
  console.error("现在做的事应有 6 个方向");
  process.exit(1);
}

if ((data.courses?.items || []).length < 6) {
  console.error("课程地图至少应有 6 个方向");
  process.exit(1);
}

if ((data.cases?.items || []).length !== 6) {
  console.error("公开案例库应有 6 个案例");
  process.exit(1);
}

if ((data.cases?.items || []).some((item) => !/^\.\/cases\/#[a-z0-9-]+$/.test(item.href || "") || !/^https:\/\//.test(item.source || ""))) {
  console.error("公开案例缺少站内锚点或原文链接");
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

if (!String(data.services?.priceNote || "").trim()) {
  console.error("缺少服务价格说明");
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
console.log(`观点文章：${data.insights.items.length}`);
