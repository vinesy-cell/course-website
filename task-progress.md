# 课程网站发布系统进度

---

# 2026-09-04 个人品牌工作台重构

- 任务目标：参考于振源网站的“公开主页 + 工作台 + 多级内容入口”结构，优化李凯思考笔记网站，并保留现有内容同步、构建和发布能力。
- 开始时间：2026-09-04 CST
- 处理范围：`src/index.html`、`src/main.js`、`src/styles.css`、必要的工作台页面与内容数据；不覆盖用户已有未提交修改。
- 当前断点：已定位工程目录 `/Users/maxlee/Documents/01_外部工程/网站`，确认现有项目为静态多页面站点，下一步先完成页面结构和入口设计。
- 设计目标：主页负责品牌定位与转化；工作台负责内容资产索引；工具/研究页作为二级内容；敏感客户资料不使用前端密码门。
- 验证计划：`npm run build`、`npm run check`、`git diff --check`，启动本地 HTTP 预览并验收桌面端与移动端。
- 已完成批次：
  - [x] 主页加入个人工作台入口与页脚导航。
  - [x] 新增工作台首页：主题模块、快速导航、搜索和分类筛选。
  - [x] 新增二级工具页：AI 场景优先级矩阵。
  - [x] 更新 sitemap 与构建检查清单。
  - [x] 本地桌面端预览验收，确认无横向溢出。
- 验证结果：`npm run build`、`npm run check`、`node --check src/main.js`、`node --check src/workbench.js`、`git diff --check` 均通过；本地预览地址为 `http://localhost:4173/`，工作台为 `http://localhost:4173/workbench/`。
- 追加修正：中小屏 header 网格已调整为三列，个人工作台按钮与菜单按钮保持同一行；工作台与场景矩阵路径返回 `200`。
- 当前产物：`src/workbench/index.html`、`src/workbench.js`、`src/workbench.css`、`src/workbench/scene-matrix/index.html`，以及主页入口和 sitemap 更新。
- 下一步断点：如需继续，可补充更多工具页、接入真实账户认证与服务端权限；当前未实现敏感数据登录，避免使用前端假密码保护客户资料。

- 任务目标：基于 `/Users/maxlee/Documents/MAXNOTE/02_项目办公室/04_课程网站` 搭建可发布的网站、内容同步机器人、本地后台和自动部署流程。
- 开始时间：2026-06-08 14:21:56 CST
- 处理范围：
  - 内容源：`/Users/maxlee/Documents/MAXNOTE/02_项目办公室/04_课程网站`
  - 网站工程：`/Users/maxlee/Documents/MAXNOTE/02_项目办公室/04_课程网站/06_网站工程`
  - 输出：静态网站、同步脚本、本地机器人后台、发布脚本、部署说明
- 当前环境：
  - Node.js：可用
  - Git：可用
  - 网站仓库：已初始化 Git 并纳入版本管理
  - 远程仓库：`git@github.com:vinesy-cell/course-website.git`（已推送）
  - GitHub 账号：`vinesy-cell`
  - macOS 常驻机器人：已安装并运行
  - **公网网站：已上线 ✅ https://vinesy-cell.github.io/course-website/**
- 已完成批次：
  - [x] 检查网站仓库、Node、Git 和部署凭据状态。
  - [x] 建立项目目录骨架。
  - [x] 实现内容同步脚本。
  - [x] 实现静态网站构建与前端页面。
  - [x] 实现本地机器人后台。
  - [x] 实现内容变化实时监听器。
  - [x] 实现 macOS 常驻后台服务安装与卸载脚本。
  - [x] 实现发布脚本和 GitHub Pages workflow。
  - [x] 本地构建、预览和浏览器验收。
  - [x] 记录后台操作说明与发布接入方式。
- 验证结果：
  - `npm run content:sync`：通过
  - `npm run build`：通过
  - `npm run check`：通过
  - 后台与本地预览：桌面端、移动端、导航、二维码、中文图片路径均已验收
  - LaunchAgent：`com.maxlee.course-site-robot` 状态为 `running`，端口 `4174` 正在监听
  - 后台网络边界：仅监听本机 `127.0.0.1`
- 失败项：无
- 已解决问题：
  - 初次安装 LaunchAgent 后，其默认 `PATH` 无法找到 `npm`；安装脚本已补充运行环境并重新验证自动同步。
  - [x] 生成 SSH 密钥并创建 GitHub 部署脚本与公网发布说明。
- 已完成的公网发布准备：
  - SSH 密钥已生成：`~/.ssh/id_ed25519_course`（ed25519，2026-06-08）
  - SSH config 已写入 `~/.ssh/config`，指向 GitHub
  - 一键配置脚本：`scripts/setup-github.mjs`，命令：`npm run setup:github <用户名> <仓库名>`
  - 完整发布指南：`docs/发布到公网.md`
- 公网发布：已全部完成 ✅（2026-06-08）
  - SSH 公钥已添加到 GitHub 账号 `vinesy-cell`
  - 仓库已创建并推送：`github.com/vinesy-cell/course-website`
  - GitHub Pages Source 已设为 GitHub Actions
  - 首次 Actions 构建成功（build 12s + deploy 9s）
  - 网站已可公开访问
- 公钥内容：`ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIL0tOeNjXjH5jM7HaIgq5Y1bd/vmDZ0EWJ3ojMjLAsOn maxlee-course-site`
- 公网网站：**https://vinesy-cell.github.io/course-website/**
- 后台地址：`http://localhost:4174`
- 本地预览：`http://localhost:4174/preview/`
- 恢复入口：
  - 后台操作：`/Users/maxlee/Documents/MAXNOTE/02_项目办公室/04_课程网站/06_网站工程/docs/后台操作说明.md`
  - 公网发布指南：`/Users/maxlee/Documents/MAXNOTE/02_项目办公室/04_课程网站/06_网站工程/docs/发布到公网.md`
  - Obsidian 说明：`/Users/maxlee/Documents/MAXNOTE/02_项目办公室/04_课程网站/03_生成与发布/04_网站机器人后台操作说明.md`
- 日常发布流程：在 Obsidian 更新内容 → 打开后台 http://localhost:4174 → 点击”发布上线”即可。

---

# 2026-06-29 课程网站视觉与表达优化进度

- 任务目标：重构全站字体逻辑、图片尺寸与裁切规则、区块节奏和信息表达层级。
- 开始时间：2026-06-29 CST
- 处理范围：`src/styles.css`、必要的 `src/main.js` / `src/index.html`、桌面与移动端浏览器验收。
- 已完成批次：
  - [x] 建立进度与恢复断点。
  - [x] 记录当前页面桌面端基线。
  - [x] 建立统一字体与排版层级。
  - [x] 优化首屏、内容图片、讲师海报与二维码比例。
  - [x] 优化区块留白、卡片密度和整体表达。
  - [x] 构建检查及桌面、移动端浏览器验收。
- 失败项：无。
- 跳过项：无。
- 验收结果：
  - `node --check src/main.js`、`npm run build`、`npm run check`、`git diff --check` 均通过。
  - 宽屏首屏采用 64px 宋体观点标题、16-18px 黑体正文和三图主次构图。
  - 手机端标题约 40px，菜单可正常展开，页面无横向溢出。
  - 讲师海报桌面端最大宽度 420px，二维码桌面端 180px、手机端 200px。
  - 首页锚点已为固定导航预留空间，首屏标签不再被遮挡。
- 当前产物：字体体系、三图首屏、图片尺寸规则、锚点与响应式布局均已完成并通过本地验收。
- 发布状态：后台机器人已自动提交并推送主要视觉优化（`5271445`）；最终锚点修正与进度档案恢复随后补充提交。
- 下一步断点：后续根据实际浏览反馈继续微调，不需要重新执行本轮基础重构。

---

# 2026-06-29 首页滚动图与讲师区二次调整

- 任务目标：恢复首页滚动图；仅展示内容源最近 10 张且不重复；柔化实践方法；重构讲师图文关系；修正浙江大学及临平区小创园区联盟标志。
- 开始时间：2026-06-29 CST
- 处理范围：内容同步排序与清理规则、首页图片组件、实践方法样式、讲师区布局和机构标志资源。
- 已完成批次：
  - [x] 核对当前源码、内容数据、贴图数量和现有标志文件。
  - [x] 建立最近 10 张贴图的排序、去重与旧图清理规则。
  - [x] 恢复首屏滚动图带。
  - [x] 调整实践方法为浅色协调区块。
  - [x] 重构讲师海报与文字布局。
  - [x] 核实并接入浙江大学、临平区小创园区联盟标志。
  - [x] 构建并完成桌面、手机端浏览器验收。
- 失败项：无。
- 跳过项：无。
- 验收结果：
  - 当前内容源共 7 张有效贴图，网站展示 7 个唯一来源；未来自动限制为最近 10 张。
  - 实践方法采用浅灰纸张渐变与白色卡片，不再使用深色整屏背景。
  - 讲师海报中屏宽度 520px，手机端全宽，并增加深蓝承托与人物说明。
  - 浙江大学官方 SVG 来自浙江大学官网，转换为 PNG 解决本地服务兼容问题。
  - 临平区小创园区联盟标志来自该联盟官方微信公众号“联盟简介”搜索结果封面。
  - 9 个机构标志全部加载成功，桌面和手机端无横向溢出，浏览器控制台无错误。
- 当前产物：修改已写入本地网站并通过预览验收，尚未主动发布。
- 下一步断点：由用户确认当前预览后，再提交并发布到公网。
