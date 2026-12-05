import { formatIssueNumber } from "./issue-counter.js";

const issueLabel = formatIssueNumber();
const modules = [
  {
    id: "courses",
    number: "01",
    title: "课程与培训",
    label: "COURSES · TRAINING",
    description: "从 3 小时认知课，到诊断、工作坊和陪跑。课程是入口，不是终点。",
    type: "公开",
    featured: true,
    items: [
      { title: "六条课程主线", meta: "企业经营 · 产业园区 · 办公效能 · Agent · 趋势 · 政企", href: "../#courses", action: "Explore" },
      { title: "主题分享与企业内训", meta: "3 小时标准场 · 10,000 元/场起", href: "../#services", action: "Plan" },
      { title: "场景诊断与闭门研讨", meta: "90–180 分钟 · 2 万/场起", href: "../#services", action: "Diagnose" },
      { title: "行动工作坊与小闭环", meta: "半天 / 1 天 + 30 天验证 · 5 万起", href: "../#services", action: "Build" },
      { title: "30–90 天顾问陪跑", meta: "按场景定制报价", href: "../#services", action: "Connect" },
      { title: "授课现场与部分案例", meta: "高校 / 园区 / 企业内训", href: "../#teaching", action: "View" },
    ],
  },
  {
    id: "fde",
    number: "02",
    title: "我的 FDE 实践",
    label: "FDE · OWN CASES",
    description: "只列我实际参与、交付或整理过的场景。描述聚焦问题、做法和结果，不确定的部分不写成结果。",
    type: "案例",
    items: [
      { title: "餐饮社群 · 情报日报 / 周报", meta: `试运行至第 ${issueLabel} 期 · 每日 10:30`, desc: "从选题、采集、生成到校对，搭起每日情报与每周复盘的固定流程。", href: "../#contact", action: "Ask" },
      { title: "文字特工队 · 微信小程序", meta: "v1.0.0 内测 · 8 周 56 天朗读训练", desc: "把录音、逐字点亮、理解题和周报串成学习闭环，先验证再迭代。", href: "../#contact", action: "Ask" },
      { title: "某科技企业 · 产业情报与知识手册", meta: "产业情报 · 每日动态 · 术语库", desc: "以产业信息整理为主，展示从采集、术语库到日常判断的方法。", href: "../#contact", action: "Ask" },
      { title: "FDE 方法：前置进入现场", meta: "问题拆解 → 最小方案 → 小闭环 → 能力留存", href: "../#method", action: "Method" },
    ],
  },
  {
    id: "reference",
    number: "03",
    title: "公开案例参考",
    label: "FDE · REFERENCE",
    description: "以下为陈灵军公开页面展示的 FDE 案例，只作为方法参考，不是我的交付记录。点击来源查看原文。",
    type: "参考",
    items: [
      { title: "浙南建材厂 · 微信报单变自动发货单", meta: "分钟级订单处理 · 95%+ 库存准确率", desc: "把微信报单、库存和发货串成自动流程，减少手工转录与错单。", href: "https://chenlingjun.com/", action: "Source", external: true },
      { title: "镍行业上市公司 · 招投标智能助手", meta: "每日抓商机 · 分配销售 · 盯镍价", desc: "自动抓取商机、分配销售、跟踪镍价，并用知识库评估匹配度。", href: "https://chenlingjun.com/", action: "Source", external: true },
      { title: "装修服务商 · 客户洞察报告自动生成", meta: "2–3 天变分钟级 · 带图表与 ROI", desc: "把原本 2–3 天的客户洞察报告压缩到分钟级，附图表与 ROI 测算。", href: "https://chenlingjun.com/", action: "Source", external: true },
      { title: "某科技型上市公司 · AI 搜索答案覆盖率诊断", meta: "50 场景 × 3 模型 · 150 条机会池", desc: "用 150 条机会池诊断答案覆盖缺口，输出 90 天补洞路线图。", href: "https://chenlingjun.com/", action: "Source", external: true },
    ],
  },
  {
    id: "diagnosis",
    number: "04",
    title: "诊断工具",
    label: "DIAGNOSIS · MINIMUM DEMO",
    description: "先用一个真实问题判断方向，再决定是否值得投入系统建设。",
    type: "工具",
    items: [
      { title: "AI 场景优先级矩阵", meta: "价值 × 频次 × 可实施性", href: "scene-matrix/", action: "Open" },
      { title: "企业任务地图", meta: "从部门动作回到真实业务任务", href: "../research/external-operating-system/", action: "Read" },
      { title: "园区运营损益表", meta: "把活动和服务放回经营结构", href: "../research/operating-pnl/", action: "Use" },
      { title: "发来 3 个真实问题", meta: "先诊断，再判断合作方式", href: "../#contact", action: "Start" },
    ],
  },
  {
    id: "research",
    number: "05",
    title: "研究与知识产品",
    label: "RESEARCH · KNOWLEDGE",
    description: "把园区、企业、招商和组织问题，整理成可讨论、可验证的框架；也把课程与项目里的方法沉淀成手册。",
    type: "研究",
    items: [
      { title: "企业外部操作系统", meta: "空间 · 数据 · 服务 · 任务 · 治理", href: "../research/external-operating-system/", action: "Read" },
      { title: "园区运营损益表", meta: "主题 · 客群 · 产品 · 经营结果", href: "../research/operating-pnl/", action: "Read" },
      { title: "产业园区下半场", meta: "从载体供给到产业组织能力", href: "../#research", action: "Brief" },
      { title: "《AI 赋能产业园下半场》书稿", meta: "持续编写 · 产业园区 AI 落地", href: "../#work", action: "Status" },
      { title: "AI 场景诊断手册", meta: "问题拆解 · 优先级 · 验收口径", href: "../#method", action: "Preview" },
    ],
  },
  {
    id: "content",
    number: "06",
    title: "内容与协作",
    label: "CONTENT · CONTACT",
    description: "「李凯思考笔记」是 MICANG AI 旗下的内容品牌；内容不是另一条业务，而是把现场判断公开出来，再把反馈带回项目。",
    type: "内容",
    items: [
      { title: "公众号「李凯思考笔记」", meta: "MICANG AI 旗下 · 最新 6 篇", href: "../#insights", action: "Read" },
      { title: "视频号「凯总聊产城」", meta: "产业、园区与 AI 的短内容", href: "../#insights", action: "View" },
      { title: "近期观点", meta: "AI 进产业 · 城市产业 · 产业园下半场", href: "../#insights", action: "Browse" },
      { title: "预约 3 小时认知课", meta: "10,000 元/场起 · 先建立共同语言", href: "../#contact", action: "Book" },
      { title: "发来一个真实问题", meta: "先判断问题属于认知、流程、数据还是组织", href: "../#contact", action: "Start" },
    ],
  },
];

const filters = ["全部", ...new Set(modules.map((module) => module.type))];
const moduleRoot = document.querySelector("[data-modules]");
const quicknavRoot = document.querySelector("[data-quicknav]");
const filtersRoot = document.querySelector("[data-filters]");
const searchInput = document.querySelector("[data-search]");
let activeFilter = "全部";

function renderQuicknav() {
  quicknavRoot.innerHTML = modules
    .map((module) => `<a href="#${module.id}"><span>${module.number}</span>${module.title}</a>`)
    .join("");
}

function renderFilters() {
  filtersRoot.innerHTML = filters
    .map((filter) => `<button type="button" class="${filter === activeFilter ? "is-active" : ""}" data-filter="${filter}">${filter}</button>`)
    .join("");
  filtersRoot.querySelectorAll("[data-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      activeFilter = button.dataset.filter;
      renderFilters();
      renderModules();
    });
  });
}

function renderModules() {
  const query = searchInput.value.trim().toLowerCase();
  const visible = modules.filter((module) => {
    const matchesFilter = activeFilter === "全部" || module.type === activeFilter;
    const haystack = [module.title, module.label, module.description, ...module.items.flatMap((item) => [item.title, item.meta])]
      .join(" ")
      .toLowerCase();
    return matchesFilter && (!query || haystack.includes(query));
  });

  moduleRoot.innerHTML = visible.length
    ? visible
        .map(
          (module) => `
        <section class="workbench-module ${module.featured ? "is-featured" : ""}" id="${module.id}">
          <div class="module-heading">
            <span class="module-number">${module.number}</span>
            <div><p>${module.label}</p><h2>${module.title}</h2></div>
            <span class="module-count">${String(module.items.length).padStart(2, "0")}</span>
          </div>
          <p class="module-description">${module.description}</p>
          <div class="module-items">
            ${module.items
              .map(
                (item) => `
              <a class="workbench-tile" href="${item.href}"${item.external ? ' target="_blank" rel="noopener"' : ""}>
                <span><strong>${item.title}</strong><small>${item.meta}</small>${item.desc ? `<small class="workbench-tile-desc">${item.desc}</small>` : ""}</span>
                <em>${item.action} <span aria-hidden="true">→</span></em>
              </a>
            `,
              )
              .join("")}
          </div>
        </section>
      `,
        )
        .join("")
    : `<p class="workbench-empty">没有找到匹配内容。换一个关键词试试。</p>`;
}

searchInput.addEventListener("input", renderModules);
renderQuicknav();
renderFilters();
renderModules();
