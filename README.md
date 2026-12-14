# 李凯个人网站

这是 `www.micangai.com` 的静态站点工程，对外是李凯的个人品牌站与 MICANG AI 业务入口。原个人工作台已退出公开导航，只保留 `noindex` 内部页与知识资产页。

> 当前对外域名：`www.micangai.com`。DNS 与 GitHub Pages Custom domain 已切换，HTTPS 证书已签发并开启强制 HTTPS。

## 当前定位

- 李凯 Max LI，浙大系 AI 企业应用实践专家，MICANG AI 创始人。
- 运营主体：杭州下河迷仓文化创意有限公司。
- 网站不是课程售卖页，主线是：先认知，再场景，后验证。
- 对外统一口径：浙江大学 MBA；曾任全国性产业地产集团副总裁；20 年产业地产、园区运营与组织管理；服务企业与产业客户 500+；参与或主导产业及政府相关项目 20+；参与并操盘十亿级主题产业园区项目。
- 不使用“AI 企业培训师”“数字化转型专家”“组织效能提升讲师”“浙江大学工商管理硕士”等旧口径；不写益思芯任职关系。

## 系统结构

```text
content/site-data.json     全站内容单一事实源
content/articles.json      文章库公开数据（截至 2026-12-05 为 55 篇，含 21 篇站内全文、55 张独立配图；之后随归档增长）
src/articles/              /articles/ 文章库与站内文章页
src/podcast/               /podcast/ 播客《凯总聊产城》索引页（站内可播放，音频由喜马拉雅托管）
src/assets/articles/       文章配图（21:9 WebP，按文章 slug 命名；缺图时自动生成品牌封面）
scripts/generate-articles.py  从 MaxNote 公众号归档生成文章库
scripts/import-article-images.py  从 MaxNote 归档导入并统一文章配图
scripts/weekly-articles.sh        每周四同步新归档文章（生成 -> 构建 -> 检查 -> 提交 -> 推送）
  -> scripts/build.mjs
  -> dist 静态网站（src + public + content）
  -> Git 推送
  -> GitHub Pages（www.micangai.com）
```

旧版 Obsidian 内容同步仍保留在 `scripts/sync-content.mjs`。`site.config.json` 的 `contentRoot` 默认留空，脚本会跳过同步，直接使用 `content/site-data.json`，不阻塞构建与发布。只有显式配置外部内容源时才执行旧版同步。

## 常用命令

```bash
npm run articles:generate  # 从 MaxNote 公众号归档生成文章库（会同步首页最新 6 篇）
npm run articles:weekly    # 每周四自动同步：生成、构建、检查、提交并推送
npm run build          # 构建 dist
npm run check          # 校验关键文案、服务、课程、研究框架、文章库与禁用口径
npm run dev            # 本地预览（127.0.0.1:4173）
npm run en:build       # 从中文页生成英文站 src/en/**（映射在 content/en/）
npm run en:scan        # 扫描英文页里的中文残留
npm run publish        # content:sync -> build -> check -> commit -> push
npm run robot          # 启动本地网站后台（4174）
```

## 内容怎么更新

优先编辑 `content/site-data.json`，再改 `src/main.js` 的渲染逻辑与对应页面样式。

文章库不手写 HTML：`scripts/generate-articles.py` 读取 MaxNote 的公众号归档索引与站内原稿，生成 `content/articles.json`、`src/articles/index.html` 和站内文章页；截止 2026-12-05 为 55 篇、21 个站内页，之后随归档增长。原稿里的“发布前核验清单”“朋友圈转发语”“标题备选”“资料说明”“配图说明”和本地图片路径会在生成时清洗，不进入公开页面。文章配图优先由 `scripts/import-article-images.py` 从 MaxNote 归档导入；归档里没有独立配图的新文章，生成器会自动补一张同视觉体系的 21:9 品牌封面，不使用共用栏目图。

- 首页：`src/index.html` + `src/main.js` + `src/styles.css`
- 文章库：`content/articles.json` + `src/articles/`；源稿更新后运行 `npm run articles:generate`
- 关于页：`src/about/index.html` + `src/knowledge.css`
- 播客页：`src/podcast/` + `src/knowledge.css`；节目托管在喜马拉雅，站内播放器直接拉取音频，单集列表更新时改 `src/podcast/index.html` 并同步 `scripts/generate-articles.py` 的 sitemap 列表。当前站内嵌入全部 62 期，按月份折叠归档；音频仍由喜马拉雅托管。`podcast.js` 在音频地址失效时，会调用 `revision/play/tracks` 接口换源。
- 案例库：`src/cases/` + `src/cases/cases.css`
- 研究页：`src/research/`
- 工作台（内部保留，不对外链接）：`src/workbench/` + `src/workbench.css` + `src/workbench.js`
- 站点配置：`site.config.json`；价格是否公开由 `content/site-data.json` 的 `meta.publicPrices` 控制。

## 课程课件库

- 入口：`/lectures/`。主站受 ICP 保护关闭时，这个入口仍可通过 ECS IP 访问；`/lectures/library/` 由 Nginx Basic Auth 保护。
- 课件命名统一为「课程主题 @ 客户/场合」，日期单独放 `date`；列表按年份分组、按讲课日期倒序，卡片只显示主题，`@ 客户/场合` 单列一行，避免同名封面混淆。
- 新增一套课件：

```bash
python3 scripts/import-lecture.py \
  --pptx "/path/to/课件.pptx" \
  --slug "course-slug" \
  --title "课程标题" \
  --subtitle "副标题" \
  --category "课程分类" \
  --date "2026-12-11" \
  --description "一句话说明"
```

脚本用 PowerPoint（或 LibreOffice）导出 PDF，渲染成 WebP 幻灯片和封面，读取演讲者备注，并更新 `public/lectures/library/decks.json`。完成后提交、推送，再运行同步脚本部署。

- 字体：这套课件原稿使用 `Noto Sans SC`、`Noto Serif SC`、`Inter`，封面标题使用方正公文小标宋。导出前需在机器上安装前三套字体，否则 PowerPoint 会替换成微软雅黑/Calibri，网页里的字就会和原稿不一致。方正小标宋是商业字体，目前封面暂用 `Noto Serif SC Bold` 代替；拿到字体文件后可换成原字体重新导出。
- 全屏：放映器进入全屏后会隐藏工具栏、页码和箭头，只保留幻灯片；画面比例和屏幕不一致时，留边颜色取幻灯片边缘主色，不再出现黑色背景。
- 更新课件图片后，把 `decks.json` 里的 `version` 改一下，列表封面和放映器会带新版本号，避免浏览器继续用旧图。

- 访问密码保存在服务器 `/etc/nginx/.htpasswd-micangai`，不在仓库里。
- 正式域名 `lkaiopc.com` 由 GitHub Pages 托管，不能使用 Nginx Basic Auth；`public/lectures/library/auth.js` 在浏览器端提供统一入口密码，覆盖课件库、放映器和每套 HTML 课件。密码与 IP 站一致，页面只保存 PBKDF2 校验值，不出现明文。
- 这层前端门禁能挡住正常入口和直接打开的课件链接，但不能阻止有人抓取静态 HTML/图片资源；需要防止资源被抓取时，应走 IP 站或独立的受保护域名。修改入口密码时，同时更新 Nginx 的 `.htpasswd-micangai` 和 `auth.js` 里的 `SALT`/`EXPECTED`。

### PDF 版课件

如果手上只有 PDF，用 `scripts/import-pdf-lecture.py` 直接生成 HTML 版：

```bash
python3 scripts/import-pdf-lecture.py \
  --pdf "/path/to/课件.pdf" \
  --slug "course-slug" \
  --title "课程标题 @ 客户/场合" \
  --subtitle "副标题" \
  --category "课程分类" \
  --date "2026-11-19" \
  --version "20261212-slug" \
  --description "一句话说明"
```

脚本会保留每页背景图和照片，把 PDF 文字层擦除后按原坐标重排成 HTML/SVG 文字，文字可选中、复制；字号 18pt 以上映射宋体，其余用黑体。PDF 里没有文字层的整页信息图（例如人物介绍页）会保留为整页图片兜底，需在页数和说明里如实体现。

### HTML 版课件

- 转换脚本：`scripts/build_html_deck.py`，把 PPTX 里的文本框、图片、线条和渐变遮罩转成 1600×900 的 HTML 画布；文字仍是文字，图片单独导出为 WebP，字体用 `Noto Sans SC` / `Noto Serif SC` / `Inter` 自托管 WOFF2。
- 当前样例：`public/lectures/library/decks/ai-real-work/html-preview/`，9 页里 8 页是 HTML 文本，第 2 页讲师介绍是整页图片兜底。入口在课件库卡片的「HTML 版（9 页）」。
- 生成命令：

```bash
python3 scripts/build_html_deck.py \
  --pptx "/path/to/课件.pptx" \
  --slides 1,2,3,4,5,6,7,8,9 \
  --fallback-slides 2 \
  --fallback-source public/lectures/library/decks/<slug>/slides \
  --out public/lectures/library/decks/<slug>/html-preview \
  --title "课程标题 · 全 9 页 HTML 版"
```

- 目前只支持普通文本框、图片、线条、矩形和渐变；SmartArt、图表、动画、嵌入视频需要单独降级或重做。固定 16:9 画布在手机上会等比缩小，阅读舒适度需要另做响应式版本。
- 页码、页脚、全屏工具栏由 `html_deck.css` / `html_deck.js` 控制；全屏时只保留幻灯片，退出按钮会在鼠标移动时短暂出现。
- 部署 tar 包后要补一次权限，否则 Nginx 会 403：`find /var/www/micangai/current -type d -exec chmod 755 {} +; find /var/www/micangai/current -type f -exec chmod 644 {} +`。

## 视觉规范

- 浙大蓝 70%：`#003F88`，深色大面积 `#002A56` / `#001A3A`
- 阿里橙 20%：`#FF6A00`，用于 CTA、关键数字、序号、强调线
- 飞书绿 10%：`#34C724`，用于状态点、勾选、可预约标签
- 纸色 `#F7FAFE`，墨色 `#081C2F`，正文灰 `#5C6F82`
- 标题宋体，正文苹方，标签等宽字体

## 默认公开边界

- 公开四条服务线的起步价，最终以书面方案为准。
- 不公开未授权客户名称、项目数据和效果数字。
- 案例库统一按 8 个案例整理，用“原来卡在哪—改了什么—结果”呈现；不展开客户名称、内部数据和未授权细节。
- 研究框架标注成熟度，不包装成已规模验证的平台。
- 未核实数字不上网站。

## 英文站

英文站不另写一套页面，而是用 `scripts/build-en.py` 以中文页为模板生成到 `src/en/**`，再随 `npm run build` 复制到 `dist/en/`。

- 页面级翻译在 `content/en/*.json`：整段中文文本 → 英文，按最长匹配替换；标记、id、data 属性与 CSS 类保持与中文页一致。
- 文章库的 85 篇标题与摘要在 `content/en/articles.json`，按 `content/articles.json` 的 items 顺序一一对应；卡片仍指向微信公众号原文。
- 首页数据是 `content/site-data.en.json`，构建时复制为 `dist/en/site-data.json`，供 `main.js` 的 `fetch("./site-data.json")` 读取。
- 页头语言开关：中文页 `EN` → 对应 `/en/...`，英文页 `中文` → 对应中文页；`localise_head()` 同时写 canonical 与 zh-CN / en / x-default 三行 hreflang。
- 改完中文源页后，先 `npm run en:build`，再 `npm run build && npm run check`；`check.mjs` 会校验英文页齐全、无中文碎片、文章数与中文一致、sitemap 含 `/en/` 条目。
