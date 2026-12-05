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
- 2026-12-04 第二轮版式改版（参考 chenlingjun.com 的叙事层次）：
  - 首页改为 11 个章节：全幅人物首屏 → 你的卡点 → 工作方法 → 数据 → 机构信任 → 关于 → 四条服务线 → 六条工作线 → 课程地图 → 研究框架 → 近期观点 → FAQ → 联系。
  - 首屏从“右侧相框肖像”改为“人物全幅背景 + 第一人称问候 + 定位句 + 双 CTA + 信任 chips + 锚点胶囊”；新增透明人物 `public/assets/hero-portrait.webp`（1200×1500，约 171KB）。
  - 新增 problems / stats / faq / contact.agenda 内容；服务卡增加“如果 · ……”触发句；桌面服务区改为四列，平板两列、手机一列。
  - 章节头统一居中；关于区改为大肖像 + 右侧引用/自述/资历 chips；联系区改为“先聊 30 分钟”叙事 + 四项议程 + 二维码 + 表单。
  - 移除滚动 reveal 作为内容显示前提，避免锚点跳转或脚本异常时卡片不可见；新增 `public/favicon.svg` 并为所有页面补 favicon。
- 当前状态：`npm run build` 与 `npm run check` 通过；1440px 桌面、390px 移动端已完成截图验收；本轮改动已提交 `3555206` 并推送 `main`；GitHub Pages 已更新，线上首页与 mobile 首屏已验证。
- 已同步：VI 规范文档、VI 手册、Logo 设计 Brief 已从 V1 青绿金更新为 V2 浙大蓝 / 阿里橙 / 飞书绿。
- 已知边界：macOS Chrome headless 最小窗口约 500px，390px 截图会被裁切，移动端验收以 500px 为准；超高整页截图需加 `--virtual-time-budget=6000`。
- 远程整合：`public/workbench` 旧项目台已迁移到 `public/project-workbench`，新站继续占用 `/workbench/`；旧项目台加 `noindex,nofollow`，并从 sitemap 移除、在 robots 中 disallow。

- 2026-12-04 第三轮：服务报价、观点区与域名切换
  - 首页移除“日更观点”卡片带及其数据、渲染和校验；保留 `#insights` 的 6 篇近期文章与公众号/视频号入口。
  - 四条服务线新增公开起步价：主题分享与企业内训 `2 万 / 天起`、AI 场景诊断与闭门研讨 `2 万 / 场起`、行动工作坊与小闭环验证 `5 万起`、30–90 天顾问陪跑 `定制报价`；增加价格说明“按人数、场景复杂度与交付物调整，最终以书面方案为准”。
  - `site.config.json` 与 `content/site-data.json` 的 `publicPrices` 改为 `true`，校验脚本改为检查四条服务线均有价格与价格说明。
  - 全站 canonical、OG、JSON-LD、sitemap、robots、README 与发布文档统一改为 `https://www.micangai.com`；`public/CNAME` 改为 `www.micangai.com`。
  - 阿里云 DNS 已为 `www.micangai.com` 添加 `CNAME -> vinesy-cell.github.io`，解析已生效。
  - 当前阻塞：GitHub Pages 的 Custom domain 仍是 `lkaiopc.com`；Actions 的 `GITHUB_TOKEN` 无仓库管理员权限，调用 Pages 设置接口返回 403。需要仓库管理员在 Settings → Pages 将 Custom domain 改为 `www.micangai.com` 并开启 HTTPS，之后新域名才会签证书并生效。

- 2026-12-04 第四轮：认知课价格锚点
  - 确认“认知课”落在第一张服务线“主题分享与企业内训”，标准交付为 3 小时；价格从 `2 万 / 天起` 改为 `1 万 / 场起`，半天/全天、人数与交付物另计。
  - 第二张“AI 场景诊断与闭门研讨”保持 `2 万 / 场起`，标签由“推荐”改为“第二步”；第一张标签改为“建议从这里开始”，并加橙色描边与浅色底作为默认入口。
  - 第三张标签改为“第三步”，价格保持 `5 万起`；第四张保持 `定制报价`，对应“定制”标签。
  - 服务区导语改为“多数团队先从 1 万的 3 小时认知课开始”；服务 CTA、头部 CTA、移动端 CTA、浮动 CTA 统一改为“预约认知课/预约这堂课”，不再默认引导诊断。
  - 删除 addons 中与第一张服务线重复的“企业 AI 应用内训定制”；新增 FAQ“认知课和场景诊断怎么选”，并把“不接只要求站台”改成允许单独认知课、但明确不承诺落地的表述。
  - 联系区文案从“不用先定预算”改为“可以先按公开的起步价判断量级”，表单改为可预约认知课或留下真实问题。
  - `npm run build` 与 `npm run check` 通过；1440px 桌面与 390px 移动端已截图验收。

- 2026-12-04 第五轮：品牌层级、最新观点、FDE 工作台与授课现场
  - 明确品牌层级为 `MICANG AI（主品牌）→ 李凯思考笔记（内容品牌）→ 李凯（个人）`；页头、首屏、页脚、关于页、工作台、研究页与 JSON-LD 统一为 MICANG AI 在前。
  - 首页“观点”从 2026 年 5 月旧文替换为 6 篇最新公众号文章：11-25、11-18、11-11、11-04、10-28、10-21；11-25/11-18/11-11/10-21 使用公众号原文直链，11-04/10-28 因微信外链待回填，暂时跳转「李凯思考笔记」公众号主页，并在观点区标注。
  - 工作台重构为 6 个模块：课程与培训、我的 FDE 实践、公开案例参考、诊断工具、研究与知识产品、内容与协作；移除“项目总览 / 登录入口 / 案例录入”入口与“24+ 可复用资产”表述。
  - 新增 3 个自有 FDE 案例：餐饮社群情报日报/周报、文字特工队小程序、某 DPU 芯片公司产业情报与知识手册；新增 4 个陈灵军公开 FDE 案例，明确标注“不是我的交付记录”，并链接来源。
  - 首页关于区新增“授课现场”三图：临创联盟 2026.11、海宁元安里 2026.09、杭州数字港 2026.06；图片压缩为 1200×800 WebP，文案注明只选可公开画面。
  - `npm run build` 与 `npm run check` 通过；桌面 1440px、移动 390px 已截图验收。

- 2026-12-04 第六轮：授课案例定稿与观点链接校验
  - 将首页“授课现场”改为“部分授课案例”，三张图分别按现场屏幕内容校正文案：临创联盟《从大模型到智能体：全流程落地实战》、海宁元安里《从大模型到智能涌现》、杭州数字港《用 BRTR 造一个「合同审核专家」数字员工》。
  - 工作台“授课现场与部分案例”锚点改为 `#teaching`，不再落在关于区顶部。
  - 观点区移除两条无法直接打开原文的占位链接，改为 6 篇均可验证的公众号原文：11-25、11-18、11-11、10-21、10-04、08-28；说明改为“只选能直接打开公众号原文的 6 篇”。
  - 逐条用移动 UA 验证 6 个原文链接的标题与 `create_time`，全部可访问。
  - `npm run build` 与 `npm run check` 通过；本轮提交并推送后，旧域名 `https://lkaiopc.com/` 已显示新版内容。

- 2026-12-05 第七轮：导航顺序与六图授课区
  - 主导航与首屏 quicknav 统一为“你的卡点 → 我的方法 → 关于我 → 服务与合作 → 课程 → 研究 → 观点”，与页面 04 关于我 → 05 服务与合作的章节顺序一致。
  - 授课区由 3 图扩为 6 图，每行 6 张：临创联盟、海宁元安里、杭州数字港、浙大城市学院、湖州黑客松、浙江大学博士生会；新增 3 张 1200×800 WebP，桌面卡片约 198px 宽，≤1100px 变 3 列、≤640px 变 2 列。
  - 文案改为“照片优先选择不突出学员正脸的画面；涉及客户名称、内部资料与未授权人像的照片不对外展示”。
  - `npm run build` 与 `npm run check` 通过；1440px 与 390px 截图验收通过；已提交 `42601d1` 并推送 `main`，旧域名 `https://lkaiopc.com/` 已显示六图版本。
  - 域名绑定：尝试用仓库 Actions 的 `GITHUB_TOKEN` 调用 Pages 设置接口，仍返回 `Resource not accessible by integration`（403）；`www.micangai.com` 尚未在 GitHub Pages 后台生效，当前 Custom domain 仍为 `lkaiopc.com`。需要仓库管理员授权后，在 Settings → Pages 改为 `www.micangai.com` 并开启 HTTPS。

- 2026-12-05 第八轮：下河迷仓品牌标志全站接入
  - 品牌资产来源：`/Users/maxlee/Downloads/MICANG AI/MICANG AI公司标识/`；选用 `蓝色折叠风格科技标志.png` 中的蓝色几何标，不使用整张展板，也不使用带“豆包AI生成”水印的概念稿。
  - 用 PIL 按内容边界裁出标志图形（原图 bbox 约 x657–1015、y207–544，留边 `647,197,1025,555`），经 MediaKit 去背景后裁掉透明边，再缩为 180×170 透明 PNG，落到 `public/assets/brand/micang-mark.png`（约 30KB）。
  - 替换位置：首页页头与页脚、关于页头部、两个研究页头部、工作台首页/案例录入/场景工具/登录页头部；统一为白底方块内放蓝色标志，页脚由白描边白字母改为白底蓝标。
  - 首页 `.brand-mark img` 宽 30px；知识页 `.knowledge-brand span img` 宽 27px；工作台 `.workbench-logo span img` 宽 26px；标志图 `alt=""`，由链接 aria-label 承担语义。
  - 新增 64×64 `public/favicon.png`：深蓝底、白色圆角方块、蓝色标志、右下角橙色小方块；全站 favicon 引用从 `/favicon.svg` 改为 `/favicon.png`。
  - `npm run build` 与 `npm run check` 通过；1440px 页头/页脚/关于页/工作台与 390px 移动页头截图验收通过。
  - 已提交 `0f3aa4b site: apply Xiahe Micang brand mark across pages` 并推送 `main`；GitHub Actions 部署成功，`https://lkaiopc.com/`、`/assets/brand/micang-mark.png`、`/favicon.png`、`/about/`、`/workbench/` 均返回 200。
  - 域名绑定状态未变：`www.micangai.com` 仍需在 GitHub Pages 后台把 Custom domain 从 `lkaiopc.com` 改为 `www.micangai.com` 并开启 HTTPS；当前线上验收使用旧域名。

- 2026-12-05 第九轮：线上域名回退与分享图标补齐
  - 按当前对外口径，把全站 canonical、`og:url`、`og:image`、Twitter image、JSON-LD `@id/url`、`public/sitemap.xml`、`public/robots.txt` 与 `public/CNAME` 从 `www.micangai.com` 统一回 `lkaiopc.com`；`www.micangai.com` 保留为计划迁移域名，GitHub Pages 后台切换前不对外使用。
  - `public/CNAME` 改为 `lkaiopc.com`，与当前 GitHub Pages 的 Custom domain 一致，避免 CNAME 文件与后台设置打架。
  - 重做 `public/assets/og-cover.jpg`（1200×630）：把左上角旧“LK”方块换成新的蓝色几何标 + 白底 + 橙色角标，社交分享不再出现旧标志。
  - 新增 `public/apple-touch-icon.png`（180×180），全站补 `<link rel="apple-touch-icon">`；保留各页 `theme-color`，去掉重复标签。
  - `npm run build` 与 `npm run check` 通过；本地 1440/1024/768/390px 截图检查通过。
  - 已提交 `1ea1f59 site: align public domain and brand icons` 并推送 `main`；GitHub Actions 部署成功，`https://lkaiopc.com/`、`/apple-touch-icon.png`、`/assets/og-cover.jpg`、`/sitemap.xml`、`/robots.txt` 均返回 200，线上 canonical 为 `https://lkaiopc.com/`。
  - 迁移待办：`www.micangai.com` 的 DNS 已指向 `vinesy-cell.github.io`，但 GitHub Pages 的 Custom domain 仍是 `lkaiopc.com`；切换后再把上述域名引用统一改回 `www.micangai.com` 并重新生成分享图。

- 2026-12-05 第十轮：全站内容矛盾清理
  - 修正“培训定位”自相矛盾：关于页原写“不是做一次性的工具培训”，但服务区明确提供 3 小时认知课；改为“不是把培训做成一次性交付”，并补充“可以从认知课、诊断或具体场景直接开始，流程不是硬性前置”。
  - 修正“诊断必须先上课”的矛盾：服务 02 原写“上完认知课，带着具体问题来”，FAQ 又写“诊断不要求先上课”；改为“不必先上认知课”，标签由“第二步/第三步”改为“可直接约/先验证”，行动提示改为“可以先约”。
  - 修正机构背书的矛盾：信任条原写“长期服务政府、产业园区、开发平台与企业客户”，与下方“学习、认证、授课或服务过”不一致；改为“部分学习、认证、授课与服务经历”。
  - 修正品牌语义：首页与关于页 JSON-LD 的 `brand` 从“李凯思考笔记”改为“MICANG AI”；`site.config.json` 的 `siteName` 同步为 MICANG AI，`siteTitle` 与首页主标题统一；首屏快捷导航补齐“课程”，与主导航 7 项一致。
  - 统一渠道名称：观点区公众号值从“MICANG AI · 李凯思考笔记”改为实际账号名“李凯思考笔记”。
  - 工作台一致性：六个模块统一为“课程与培训、我的 FDE 实践、公开案例参考、诊断工具、研究与知识产品、内容与协作”；“某 DPU 芯片公司”改为“某科技企业 · 产业情报与知识手册”，标注“匿名实践”，统计改为 `06 主题模块 / 04 实践条目 / 04 公开参考案例`，避免与“DPU 只是外部职业机会”的定位冲突。
  - FAQ 首条从“课程只负责建立共同语言”改为“认知课负责建立共同语言和第一版场景清单”，与课程交付物一致；陪跑入口从“已经做过培训”改为“已经做过培训或工作坊”，与受众描述一致。
  - `public/sitemap.xml` 的 `lastmod` 更新为 `2026-12-05`。
  - `npm run build` 与 `npm run check` 通过；线上关键文案检查通过。
  - 已提交 `d3897aa content: remove contradictions in service and brand copy` 与 `0a68972 content: align coaching entry wording`，推送 `main` 并部署成功。

- 2026-12-05 第十一轮：首屏、服务、课程与关于页表达优化
  - 首屏不再把“30 天小闭环”写成所有合作的默认结果：改为“可以从 3 小时认知课开始；要跑结果，就用 30 天小闭环验证”，把认知入口与落地验证分开，避免和 1 万/场的 3 小时课冲突。
  - 工作范围标题改为“一条内容线”而不是“加一条内容线”；导语改成从认知课到诊断、小闭环、陪跑的具体路径，去掉“不是六块分散业务”的防御式表达；内容品牌说明改为“内容线服务的是同一条业务链路”。
  - 工作方法补上 FDE 的中文解释（前置交付工程师），压缩成“先到现场，理解流程和关键矛盾，设计最小方案，跑小闭环，按结果迭代”；引言从“销售平台”改为“不先卖一套大而全的平台”。
  - 服务区明确“问题已经明确，也可以直接约诊断、工作坊或陪跑”，不再写成必须先上认知课；行动工作坊描述从“不止产出一张图”改为“不止停在方案页”。
  - 课程区去掉“跃升”“倍速提效”等夸张词，六个方向统一改成具体对象、动作和交付；课程卡说明按 3 列卡片宽度重写，避免“组织协/同”“掌/握”“任务/表”这类词被拆行。
  - 关于页引言改为“AI 的价值不在工具清单里，而在具体任务有没有被重新组织”；个人简介补上“帮客户选场景，要落地时用 30 天小闭环”的边界；删除“智能翻译器”“行动链路”等术语，改为“翻译成一条能推进的行动链”。
  - 问题区第 4 条从“内容一直在产，线索和结果对不上”改为“工具买了不少，进流程的没几个”，与 AI 落地主题一致；数据区导语改为“项目研判、招商运营、政企协同和组织管理”的具体现场。
  - 观点区导语收敛到实际六篇文章的主题：AI 进产业、产业园下半场和组织变化；FAQ 新增“这和普通的 AI 培训有什么区别”，把“从真实问题开始、按需选择交付形式”的区别讲清楚。
  - `.section-intro` 与居中区块简介行宽从 500/700px 调到 840px，解决工作方法、课程区一句话被拆成孤字或半个词的问题；390px 移动端无横向溢出。
  - `npm run build` 与 `npm run check` 通过；本地 1440px、390px 与线上 `https://lkaiopc.com/` 已截图验收。
  - 已提交 `f017ffb content: sharpen homepage and course copy` 与 `03f42e1 content: tighten course card copy`，推送 `main` 并部署成功。

- 2026-12-05 第十二轮：首屏构图与“浙大系”定位统一
  - 首屏人物从贴住视口右边缘收回到 1240px 内容容器：桌面端 `right` 与容器右边界对齐，宽度 `min(56%, 860px)`，右侧加 10% 渐隐，避免原图右臂硬切边；移动端构图未改。1920/1440/1024/390px 截图验收，整体视觉重心回到页面中线。提交 `daa9769 style: center hero portrait within content width`。
  - 首屏身份句从“AI 企业应用实践专家”改为“浙大系 AI 企业应用实践专家”，先在首页落地；随后按要求全站统一：首页与关于页的 meta description、OG/Twitter 文案、JSON-LD `jobTitle`、图片 alt、`noscript` 标题，以及关于页的角色行、资历标签和 QUICK FACTS，全部改为“浙大系 AI 企业应用实践专家”。提交 `0cc44a2`、`2f0842a`。
  - 重绘 `public/assets/og-cover.jpg` 底部身份行，保留原封面版式与网格，只把“AI 企业应用实践专家 · 浙江大学 MBA”替换为“浙大系 AI 企业应用实践专家 · 浙江大学 MBA”；仍为 1200×630。
  - 关于页角色行拆成“浙大系 AI 企业应用实践专家 / MICANG AI 创始人 / 李凯思考笔记主理人”三行，避免 1024px 下把“李凯思考笔记主理人”拆成“思考笔/记主理人”；`.profile-role` 加 `word-break: keep-all`，保持中文词组完整。
  - `npm run build` 与 `npm run check` 通过；本地 1920/1440/1024/390px 首页与关于页截图检查通过；线上 `https://lkaiopc.com/`、`/about/` 文案与分享图已核验。
