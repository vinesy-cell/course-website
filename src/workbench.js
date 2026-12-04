const modules = [
  {
    id: "courses",
    number: "01",
    title: "课程与培训",
    label: "COURSES · TRAINING",
    description: "从认知打开，到场景梳理，再到行动工作坊与顾问陪跑。课程是入口，不是终点。",
    type: "公开",
    featured: true,
    items: [
      { title: "六条课程主线", meta: "企业经营 · 产业园区 · 办公效能 · Agent · 趋势 · 政企", href: "../#courses", action: "Explore" },
      { title: "主题分享与企业内训", meta: "60–90 分钟 / 半天 / 全天", href: "../#services", action: "Plan" },
      { title: "行动工作坊与小闭环", meta: "半天 / 1 天 + 30 天验证", href: "../#services", action: "Enter" },
      { title: "30–90 天顾问陪跑", meta: "把有效做法沉淀为团队流程", href: "../#services", action: "Connect" },
    ],
  },
  {
    id: "diagnosis",
    number: "02",
    title: "场景诊断",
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
    number: "03",
    title: "产业研究",
    label: "RESEARCH · FRAMEWORKS",
    description: "把园区、企业、招商和组织问题，整理成可讨论、可验证的研究框架。",
    type: "研究",
    items: [
      { title: "企业外部操作系统", meta: "空间 · 数据 · 服务 · 任务 · 治理", href: "../research/external-operating-system/", action: "Read" },
      { title: "园区运营损益表", meta: "主题 · 客群 · 产品 · 经营结果", href: "../research/operating-pnl/", action: "Read" },
      { title: "产业园区下半场", meta: "从载体供给到产业组织能力", href: "../#research", action: "Brief" },
      { title: "关于李凯", meta: "实践经验、研究边界与合作方式", href: "../about/", action: "Profile" },
    ],
  },
  {
    id: "knowledge",
    number: "04",
    title: "知识产品",
    label: "KNOWLEDGE · BOOKS",
    description: "书稿、手册和课程材料，把产业现场的判断整理成可传播、可训练的内容。",
    type: "内容",
    items: [
      { title: "《AI 赋能产业园下半场》书稿", meta: "持续编写 · 产业园区 AI 落地", href: "../#work", action: "Status" },
      { title: "AI 场景诊断手册", meta: "问题拆解 · 优先级 · 验收口径", href: "../#method", action: "Preview" },
      { title: "课程材料与模板", meta: "提示词 · 工作流 · 行动表", href: "../#courses", action: "Browse" },
    ],
  },
  {
    id: "content",
    number: "05",
    title: "内容资产",
    label: "CONTENT · INSIGHTS",
    description: "公开文章、观点卡片和课堂材料，沉淀为可以被反复调用的资产。",
    type: "内容",
    items: [
      { title: "公众号「李凯思考笔记」", meta: "产业园区下半场 · AI 进产业 · 城市产业", href: "../#insights", action: "Browse" },
      { title: "视频号「凯总聊产城」", meta: "产业、园区与 AI 的短内容", href: "../#insights", action: "View" },
      { title: "近期观点", meta: "从一个小问题开始，把它说清楚", href: "../#insights", action: "Read" },
    ],
  },
  {
    id: "collaboration",
    number: "06",
    title: "协作入口",
    label: "COLLABORATION · CONTACT",
    description: "把网站从展示页变成共同工作的起点。",
    type: "协作",
    items: [
      { title: "发来 3 个真实问题", meta: "先判断问题属于认知、流程、数据还是组织", href: "../#contact", action: "Start" },
      { title: "研究共创", meta: "围绕产业、园区和组织问题持续迭代", href: "../#contact", action: "Talk" },
      { title: "案例录入工作台", meta: "逐条补充项目背景、动作与结果", href: "intake/", action: "Draft" },
      { title: "登录入口原型", meta: "为客户与学员工作区预留入口", href: "login/", action: "Enter" },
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
              <a class="workbench-tile" href="${item.href}">
                <span><strong>${item.title}</strong><small>${item.meta}</small></span>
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
