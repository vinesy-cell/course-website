# 李凯个人网站与工作台

这是 `lkaiopc.com` 的静态站点工程，对外是李凯的个人品牌站与 MICANG AI 业务入口，对内保留个人工作台与知识资产页。

> 计划迁移域名：`www.micangai.com`。DNS 已就绪，但 GitHub Pages 的 Custom domain 仍是 `lkaiopc.com`，切换前对外只使用 `lkaiopc.com`。

## 当前定位

- 李凯 Max LI，浙大系 AI 企业应用实践专家，MICANG AI 创始人。
- 运营主体：杭州下河迷仓文化创意有限公司。
- 网站不是课程售卖页，主线是：先认知，再场景，后验证。
- 对外统一口径：浙江大学 MBA；曾任全国性产业地产集团副总裁；20 年产业地产、园区运营与组织管理；服务企业与产业客户 500+；参与或主导产业及政府相关项目 20+；参与并操盘十亿级主题产业园区项目。
- 不使用“AI 企业培训师”“数字化转型专家”“组织效能提升讲师”“浙江大学工商管理硕士”等旧口径；不写益思芯任职关系。

## 系统结构

```text
content/site-data.json     全站内容单一事实源
  -> scripts/build.mjs
  -> dist 静态网站（src + public + content）
  -> Git 推送
  -> GitHub Pages（lkaiopc.com）
```

旧版 Obsidian 内容同步仍保留在 `scripts/sync-content.mjs`。`site.config.json` 的 `contentRoot` 默认留空，脚本会跳过同步，直接使用 `content/site-data.json`，不阻塞构建与发布。只有显式配置外部内容源时才执行旧版同步。

## 常用命令

```bash
npm run build          # 构建 dist
npm run check          # 校验关键文案、服务、课程、研究框架、禁用口径
npm run dev            # 本地预览（127.0.0.1:4173）
npm run publish        # content:sync -> build -> check -> commit -> push
npm run robot          # 启动本地网站后台（4174）
```

## 内容怎么更新

优先编辑 `content/site-data.json`，再改 `src/main.js` 的渲染逻辑与对应页面样式。

- 首页：`src/index.html` + `src/main.js` + `src/styles.css`
- 关于页：`src/about/index.html` + `src/knowledge.css`
- 研究页：`src/research/`
- 工作台：`src/workbench/` + `src/workbench.css` + `src/workbench.js`
- 站点配置：`site.config.json`（价格默认不公开）

## 视觉规范

- 浙大蓝 70%：`#003F88`，深色大面积 `#002A56` / `#001A3A`
- 阿里橙 20%：`#FF6A00`，用于 CTA、关键数字、序号、强调线
- 飞书绿 10%：`#34C724`，用于状态点、勾选、可预约标签
- 纸色 `#F7FAFE`，墨色 `#081C2F`，正文灰 `#5C6F82`
- 标题宋体，正文苹方，标签等宽字体

## 默认公开边界

- 不公开数字价格。
- 不公开未授权客户名称、项目数据和效果数字。
- 研究框架标注成熟度，不包装成已规模验证的平台。
- 未核实数字不上网站。
