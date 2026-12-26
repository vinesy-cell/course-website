import fs from "node:fs";
import path from "node:path";
import { ensureDirectory, projectRoot } from "./lib/config.mjs";

const dist = path.join(projectRoot, "dist");
const source = path.join(projectRoot, "src");
const publicDirectory = path.join(projectRoot, "public");
const contentFile = path.join(projectRoot, "content", "site-data.json");
const articlesFile = path.join(projectRoot, "content", "articles.json");
const scenesFile = path.join(projectRoot, "content", "scenes.json");

if (!fs.existsSync(contentFile)) {
  throw new Error("缺少 content/site-data.json，请先运行 npm run content:sync");
}

fs.rmSync(dist, { recursive: true, force: true });
ensureDirectory(dist);
fs.cpSync(source, dist, { recursive: true });
fs.cpSync(publicDirectory, dist, { recursive: true });
fs.copyFileSync(contentFile, path.join(dist, "site-data.json"));
const enDataFile = path.join(projectRoot, "content", "site-data.en.json");
if (fs.existsSync(enDataFile)) {
  ensureDirectory(path.join(dist, "en"));
  fs.copyFileSync(enDataFile, path.join(dist, "en", "site-data.json"));
}

if (fs.existsSync(articlesFile)) {
  fs.copyFileSync(articlesFile, path.join(dist, "articles.json"));
}
if (fs.existsSync(scenesFile)) {
  fs.copyFileSync(scenesFile, path.join(dist, "scenes.json"));
}
fs.writeFileSync(path.join(dist, ".nojekyll"), "", "utf8");

injectIcpLicense();
injectFaqSchema();

console.log(`网站构建完成：${dist}`);

// 备案号只在拿到号之后注入：content/site-data.json 的 footer.icp 留空时，全站不出现任何备案信息。
function injectIcpLicense() {
  const siteData = JSON.parse(fs.readFileSync(contentFile, "utf8"));
  const icp = String((siteData.footer && siteData.footer.icp) || "").trim();
  if (!icp) return;

  const badge = `<span class="footer-icp">ICP备案号：<a data-icp href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">${icp}</a></span>`;
  const police = String((siteData.footer && siteData.footer.police) || "").trim();
  const policeCode = String((siteData.footer && siteData.footer.policeCode) || "").trim();
  const policeBadge = police && policeCode
    ? `<span class="footer-police"><a data-police href="https://beian.mps.gov.cn/#/query/webSearch?code=${policeCode}" target="_blank" rel="noreferrer"><img src="/beian-icon.png" alt="" width="16" height="16">${police}</a></span>`
    : "";
  const badges = policeBadge ? `${badge}\n          ${policeBadge}` : badge;
  const htmlFiles = [];
  const walk = (dir) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(full);
      else if (entry.name.endsWith(".html")) htmlFiles.push(full);
    }
  };
  walk(dist);

  let touched = 0;
  for (const file of htmlFiles) {
    const html = fs.readFileSync(file, "utf8");
    if (html.includes("data-icp") || !html.includes("</footer>")) continue;
    // 主站页脚：备案号并入 footer-meta 备注区，紧跟联系邮箱之后；其余页脚追加为末尾备注项。
    let next = html;
    if (html.includes('data-footer-email')) {
      next = html.replace(
        /(<a class="footer-email" data-footer-email href=""><\/a>)/,
        `$1\n          ${badges}`
      );
    }
    if (next === html) {
      next = html.replace(/(\s*)<\/footer>/g, (match, space) => `${space}${badges}${space}</footer>`);
    }
    if (next !== html) {
      fs.writeFileSync(file, next, "utf8");
      touched += 1;
    }
  }
  console.log(`备案号已注入 ${touched} 个页面：${icp}${police ? ` / ${police}` : ""}`);
}

// 把 FAQ 页可见的问答同步进 FAQPage 结构化数据，方便搜索引擎与 AI 助手抽取问答对。
function injectFaqSchema() {
  const faqFiles = [
    path.join(dist, "faq", "index.html"),
    path.join(dist, "en", "faq", "index.html"),
  ];
  let touched = 0;
  let totalQuestions = 0;
  for (const file of faqFiles) {
    if (!fs.existsSync(file)) continue;
    let html = fs.readFileSync(file, "utf8");
    const blocks = [...html.matchAll(/<details class="qa"[\s\S]*?<\/details>/g)].map((m) => m[0]);
    const questions = blocks.map((block) => {
      const q = (block.match(/<span class="qa-q">([\s\S]*?)<\/span>/) || [])[1] || "";
      const body = (block.match(/<div class="qa-body">([\s\S]*?)<\/div>/) || [])[1] || "";
      const name = q.replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
      const text = body.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
      return { "@type": "Question", name, acceptedAnswer: { "@type": "Answer", text } };
    }).filter((item) => item.name && item.acceptedAnswer.text);

    const ldMatch = html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/);
    if (!ldMatch) continue;
    let ld;
    try {
      ld = JSON.parse(ldMatch[1]);
    } catch {
      continue;
    }
    if (ld["@type"] !== "FAQPage") continue;
    ld.mainEntity = questions;
    totalQuestions += questions.length;
    const script = `<script type="application/ld+json">${JSON.stringify(ld)}</script>`;
    html = html.replace(ldMatch[0], script);
    fs.writeFileSync(file, html, "utf8");
    touched += 1;
  }
  if (touched) console.log(`FAQ 结构化数据已注入 ${touched} 个页面，共 ${totalQuestions} 组问答`);
}
