# 全站改版进度

- 任务目标：把原“课程网站”升级为李凯个人品牌站与 MICANG AI 业务入口，统一到当前对外口径，并按浙大蓝 70% / 阿里橙 20% / 飞书绿 10% 重做全站视觉。
- 更新时间：2026-12-04 Asia/Shanghai
- 处理范围：首页、关于页、研究页、个人工作台、登录/录入页、全站设计令牌、内容数据、校验脚本、站点配置、README。
- 已完成：
  - 扫描 MAXNOTE 下 MICANG AI 对外口径、个人品牌、产品与竞争力、讲座资料、VI 与公众号归档，统一以当前信息为准。
  - 移除“益思芯员工/战略运营”“AI 企业培训师”“数字化转型专家”等旧口径。
  - 首页重构为 9 个章节：首屏、现在做的事、工作方法、服务与合作、课程地图、研究框架、关于、近期观点、联系；顶部另有机构信任条。
  - 关于页重写为 12 项资历、5 条公开边界、合作流程与研究框架说明。
  - 新增 `content/site-data.json` 单一事实源；`scripts/check.mjs` 按新 schema 校验并拦截禁用词。
  - 全站换肤：浙大蓝主色、阿里橙 CTA、飞书绿状态；宋体标题、细网格、编号章节、bento 工作卡、深蓝联系区。
  - 新头像 `public/assets/portrait.jpg`（从旧主视觉裁切，768×960）。
  - 工作台改为 6 个模块，更新全宽深蓝 hero 与一深一白卡片结构。
  - 新增 1200×630 社交分享封面；修复移动端研究表格换行、宽表滑动提示与工作台模块导航换行。
- 当前状态：`npm run build` 与 `npm run check` 通过；桌面与 500px 移动端已完成截图验收；2026-12-04 已推送 `main`，GitHub Actions 构建并部署到 `https://lkaiopc.com/`。线上首页、关于页、两篇研究页、`/workbench/`、`/project-workbench/`、`robots.txt`、`sitemap.xml`、`og-cover.jpg` 均已验证 200。
- 已同步：VI 规范文档、VI 手册、Logo 设计 Brief 已从 V1 青绿金更新为 V2 浙大蓝 / 阿里橙 / 飞书绿。
- 已知边界：macOS Chrome headless 最小窗口约 500px，390px 截图会被裁切，移动端验收以 500px 为准；超高整页截图需加 `--virtual-time-budget=6000`。
- 远程整合：`public/workbench` 旧项目台已迁移到 `public/project-workbench`，新站继续占用 `/workbench/`；旧项目台加 `noindex,nofollow`，并从 sitemap 移除、在 robots 中 disallow。
