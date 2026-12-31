import { updateIssueCounters } from "./issue-counter.js";

const LANG = document.documentElement.lang.toLowerCase().startsWith("en") ? "en" : "zh";
const UI = {
  zh: {
    dataError: "无法读取网站内容数据",
    mobileNav: "移动端导航",
    wechatCta: "加微信咨询",
    growingNote: "名单持续更新中。",
    growingNoteStrong: "<strong>名单持续更新中。</strong>",
    serviceAria: "查看与{T}相关的服务",
    resultLabel: "结果",
    caseWord: "案例",
    caseAria: "阅读案例：{T}",
    outputLabel: "交付",
    serviceCta: "聊聊这个方向",
    valueLabel: "阶段价值",
    audienceLabel: "适合",
    thesisKicker: "CORE THESIS · 持续研究",
    readMore: "阅读全文",
    phoneLabel: "电话",
    emailLabel: "邮箱",
    locationLabel: "所在与方式",
    availabilityLabel: "档期",
    wechatQrAlt: "添加李凯微信二维码",
    accountQrAlt: "李凯思考笔记公众号二维码",
    accountFollow: "关注「{T}」",
    footerPhone: "电话 · {T}",
    footerBiz: "商务合作 · {T}",
    formMissing: "请至少填写姓名、联系方式和想解决的问题。",
    formSavedCopied: "信息已保存在本机，邮箱 {E} 已复制。发邮件时把问题附上即可。",
    formSaved: "信息已保存在本机。你可以直接发送邮件到 {E}，或拨打电话联系。",
    defaultTitle: "把 AI 放进真实业务现场",
    loadFailTitle: "网站内容加载失败",
    loadFailAction: "请刷新页面，或直接联系",
  },
  en: {
    dataError: "Could not load the site content.",
    mobileNav: "Mobile navigation",
    wechatCta: "Message on WeChat",
    growingNote: "The list keeps growing.",
    growingNoteStrong: "<strong>The list keeps growing.</strong>",
    serviceAria: "See services related to {T}",
    resultLabel: "Result",
    caseWord: "Case",
    caseAria: "Read the case: {T}",
    outputLabel: "Deliverable",
    serviceCta: "Discuss this line",
    valueLabel: "Value at this stage",
    audienceLabel: "For",
    thesisKicker: "CORE THESIS · ONGOING RESEARCH",
    readMore: "Read the essay",
    phoneLabel: "Phone",
    emailLabel: "Email",
    locationLabel: "Based in",
    availabilityLabel: "Availability",
    wechatQrAlt: "WeChat QR code for Max LI",
    accountQrAlt: "QR code for Max LI's Notebook",
    accountFollow: "Follow “{T}”",
    footerPhone: "Phone · {T}",
    footerBiz: "Business · {T}",
    formMissing: "Please fill in at least your name, contact and the problem.",
    formSavedCopied: "Saved locally. Email {E} copied — attach your problem when you write.",
    formSaved: "Saved locally. You can email {E} or call directly.",
    defaultTitle: "Putting AI into the real work",
    loadFailTitle: "The site content failed to load",
    loadFailAction: "Please refresh, or contact",
  },
}[LANG];
const t = (key, vars = {}) =>
  Object.entries(vars).reduce((out, [k, v]) => out.replaceAll(`{${k}}`, String(v)), UI[key] ?? key);

const escapeHtml = (value = "") =>
  String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");

const iconArrow = '<span class="arrow" aria-hidden="true">→</span>';

const toneClass = (tone = "blue") => `tone-${["green", "orange", "blue"].includes(tone) ? tone : "blue"}`;

async function loadData() {
  const response = await fetch("./site-data.json", { cache: "no-store" });
  if (!response.ok) throw new Error(t("dataError"));
  return response.json();
}

function renderNavigation(data) {
  const nav = document.querySelector("[data-nav]");
  const mobile = document.querySelector("[data-mobile-nav]");
  if (!nav || !mobile) return;

  const links = data.navigation
    .map((item) => {
      const className = item.className ? ` class="${escapeHtml(item.className)}"` : "";
      return `<a href="${escapeHtml(item.href)}"${className}>${escapeHtml(item.label)}</a>`;
    })
    .join("");

  nav.innerHTML = links;
  mobile.innerHTML = `
    <nav aria-label="${t("mobileNav")}">${links}</nav>
    <div class="mobile-nav-actions">
      <a class="button button--orange" href="#contact" data-wechat-open>${t("wechatCta")} ${iconArrow}</a>
    </div>
  `;
}

function renderHero(data) {
  const hero = data.hero;
  document.querySelector("[data-hero-eyebrow]").textContent = hero.eyebrow;

  const title = hero.titleLines
    .map((line, index) =>
      index === 1 ? `<span class="hl-orange">${escapeHtml(line)}</span>` : escapeHtml(line),
    )
    .join("<br />");
  document.querySelector("[data-hero-title]").innerHTML = title;
  const positioning = (hero.positioningLines || [hero.positioning || hero.title])
    .map((line) => escapeHtml(line))
    .join("<br />");
  document.querySelector("[data-hero-positioning]").innerHTML = positioning;
  document.querySelector("[data-hero-lead]").textContent = hero.lead;
  document.querySelector("[data-hero-description]").textContent = hero.description;

  const primaryWechat = /微信|wechat/i.test(hero.primaryCta.label) ? " data-wechat-open" : "";
  document.querySelector("[data-hero-actions]").innerHTML = `
    <a class="button button--orange" href="${escapeHtml(hero.primaryCta.href)}"${primaryWechat}>${escapeHtml(hero.primaryCta.label)} ${iconArrow}</a>
    <a class="button button--ghost" href="${escapeHtml(hero.secondaryCta.href)}">${escapeHtml(hero.secondaryCta.label)}</a>
    <a class="button button--ghost hero-film-link" href="./film/"><span class="play-dot" aria-hidden="true">▶</span>看 15 秒品牌片</a>
  `;

  const callNote = document.querySelector("[data-hero-call-note]");
  if (callNote) {
    if (hero.callNote) {
      callNote.textContent = hero.callNote;
      callNote.hidden = false;
    } else {
      callNote.hidden = true;
    }
  }

  document.querySelector("[data-hero-badges]").innerHTML = hero.badges
    .map((badge) => `<li>${escapeHtml(badge)}</li>`)
    .join("");

  const quicknav = document.querySelector("[data-hero-quicknav]");
  if (quicknav) {
    quicknav.innerHTML = (hero.quicknav || [])
      .map(
        (item) => `
          <a href="${escapeHtml(item.href)}">${escapeHtml(item.label)}</a>
        `,
      )
      .join("");
  }
}

function renderProblems(data) {
  const problems = data.problems;
  renderSectionHead("problems", problems);
  document.querySelector("[data-problems-grid]").innerHTML = problems.items
    .map(
      (item) => `
        <article class="problem-card" data-reveal>
          <span class="problem-no" aria-hidden="true">${escapeHtml(item.no)}</span>
          <h3>${escapeHtml(item.title)}</h3>
          <p>${escapeHtml(item.description)}</p>
        </article>
      `,
    )
    .join("");
  const conclusion = document.querySelector("[data-problems-conclusion]");
  conclusion.innerHTML = escapeHtml(problems.conclusion);
}

function renderStats(data) {
  const stats = data.stats;
  renderSectionHead("stats", stats);
  document.querySelector("[data-stats-grid]").innerHTML = stats.items
    .map(
      (stat, index) => `
        <div class="stat" data-reveal>
          <p class="stat-value"><strong>${escapeHtml(stat.value)}</strong><span>${escapeHtml(stat.unit)}</span></p>
          <p class="stat-label">${escapeHtml(stat.label)}</p>
          <span class="stat-index" aria-hidden="true">0${index + 1}</span>
        </div>
      `,
    )
    .join("");

  const unitsTarget = document.querySelector("[data-stats-units]");
  const units = stats.units;
  if (!unitsTarget || !units) return;

  const credentials = (data.trust?.items || [])
    .map((item) => escapeHtml(item.name))
    .join(" · ");
  const note = escapeHtml(units.note).replace(
    t("growingNote"),
    t("growingNoteStrong"),
  );

  unitsTarget.innerHTML = `
    <div class="stats-units-head">
      <p class="stats-units-label">${escapeHtml(units.label)}</p>
      <p class="stats-units-note">${note}</p>
    </div>
    <ul class="stats-unit-list">
      ${units.items.map((name) => `<li>${escapeHtml(name)}</li>`).join("")}
    </ul>
    ${
      credentials
        ? `<p class="stats-credentials"><span>${escapeHtml(data.trust.label)}</span>${credentials}</p>`
        : ""
    }
  `;
}

function renderFaq(data) {
  renderSectionHead("faq", data.faq);
  document.querySelector("[data-faq-list]").innerHTML = data.faq.items
    .map(
      (item, index) => `
        <details class="faq-item" ${index === 0 ? "open" : ""} data-reveal>
          <summary>${escapeHtml(item.q)}</summary>
          <div class="faq-answer">${escapeHtml(item.a)}</div>
        </details>
      `,
    )
    .join("");
}

function renderSectionHead(prefix, section) {
  document.querySelector(`[data-${prefix}-index]`).textContent = section.index;
  document.querySelector(`[data-${prefix}-label]`).textContent = section.label;
  document.querySelector(`[data-${prefix}-title]`).textContent = section.title;
  const intro = document.querySelector(`[data-${prefix}-intro]`);
  if (intro) {
    if (section.introHtml) intro.innerHTML = section.introHtml;
    else intro.textContent = section.intro;
  }
}

function renderWork(data) {
  renderSectionHead("work", data.work);
  if (data.work.titleLines && data.work.titleLines.length) {
    document.querySelector("[data-work-title]").innerHTML = data.work.titleLines
      .map((line) => `<span class="work-title-line">${escapeHtml(line)}</span>`)
      .join("");
  }
  document.querySelector("[data-work-grid]").innerHTML = data.work.items
    .map(
      (item) => `
        <article class="work-step" data-reveal>
          <div class="work-step-top">
            <span class="work-step-no">${escapeHtml(item.no)}</span>
          </div>
          <p class="work-step-tag">${escapeHtml(item.tag)}</p>
          <h3>${escapeHtml(item.title)}</h3>
          <p class="work-step-desc">${escapeHtml(item.description)}</p>
          <div class="work-step-foot">
            <span>${escapeHtml(item.meta)}</span>
            <a href="#services" aria-label="${t("serviceAria", { T: escapeHtml(item.title) })}">${iconArrow}</a>
          </div>
        </article>
      `,
    )
    .join("");
  const note = data.work.note;
  const noteEl = document.querySelector("[data-work-note]");
  if (noteEl && note) {
    noteEl.innerHTML = `
      <p>${escapeHtml(note.text)}</p>
      <div class="work-note-links">
        ${(note.links || []).map((link) => `<a href="${escapeHtml(link.href)}">${escapeHtml(link.label)} <span aria-hidden="true">→</span></a>`).join("")}
      </div>
    `;
  }
}

function renderCases(data) {
  renderSectionHead("cases", data.cases);
  const items = data.cases.items.filter((item) => item.featured).slice(0, 3);
  document.querySelector("[data-cases-grid]").innerHTML = items
    .map(
      (item) => `
        <article class="case-card" data-reveal>
          <div class="case-top">
            <span class="case-no">${escapeHtml(item.no)}</span>
            <span class="chip tone-orange">${escapeHtml(item.tag)}</span>
          </div>
          <p class="case-client">${escapeHtml(item.client)}</p>
          <h3>${item.titleLines ? item.titleLines.map((line) => escapeHtml(line)).join("<br />") : escapeHtml(item.title)}</h3>
          <p class="case-summary">${escapeHtml(item.summary)}</p>
          <p class="case-result"><span>${t("resultLabel")}</span><strong${item.issue ? " data-issue-counter" : ""}>${escapeHtml(item.result)}</strong></p>
          <div class="case-card-foot">
            <span>${t("caseWord")}</span>
            <a href="${escapeHtml(item.href)}" aria-label="${t("caseAria", { T: escapeHtml(item.title) })}">${iconArrow}</a>
          </div>
        </article>
      `,
    )
    .join("");
  updateIssueCounters(document.querySelector("[data-cases-grid]"));
  const link = document.querySelector("[data-cases-link]");
  if (link && data.cases.library) {
    link.href = data.cases.library.href;
    link.innerHTML = `${escapeHtml(data.cases.library.label)} ${iconArrow}`;
  }
}

function renderMethod(data) {
  renderSectionHead("method", data.method);
  document.querySelector("[data-method-steps]").innerHTML = data.method.steps
    .map(
      (step) => `
        <article class="method-step" data-reveal>
          <span class="method-node" aria-hidden="true"></span>
          <span class="method-no">${escapeHtml(step.no)}</span>
          <h3>${escapeHtml(step.title)}</h3>
          <p class="method-format">${escapeHtml(step.format)}</p>
          <p class="method-desc">${escapeHtml(step.description)}</p>
          <p class="method-output"><span>${t("outputLabel")}</span>${escapeHtml(step.output)}</p>
        </article>
      `,
    )
    .join("");
  document.querySelector("[data-method-quote]").innerHTML = `<p>${escapeHtml(data.method.quote)}</p>`;
}

function renderServices(data) {
  renderSectionHead("services", data.services);
  document.querySelector("[data-services-grid]").innerHTML = data.services.items
    .map(
      (item) => `
        <article class="service-card${item.featured ? " service-card--featured" : ""}" data-reveal>
          <p class="service-trigger">${escapeHtml(item.trigger || "")}</p>
          <div class="service-top">
            <span class="service-no">${escapeHtml(item.no)}</span>
            <span class="chip tone-orange">${escapeHtml(item.level)}</span>
            <span class="service-format">${escapeHtml(item.format)}</span>
          </div>
          <h3>${escapeHtml(item.title)}</h3>
          <p class="service-audience">${escapeHtml(item.audience)}</p>
          <p class="service-desc">${escapeHtml(item.description)}</p>
          ${item.detail ? `<p class="service-detail">${escapeHtml(item.detail)}</p>` : ""}
          <p class="service-price">
            <strong>${escapeHtml(item.price)}</strong>${item.priceUnit ? `<span>${escapeHtml(item.priceUnit)}</span>` : ""}
          </p>
          <a class="service-link" href="#contact">${escapeHtml(item.ctaLabel || t("serviceCta"))} ${iconArrow}</a>
        </article>
      `,
    )
    .join("");

  const valueMapRoot = document.querySelector("[data-services-value-map]");
  if (valueMapRoot && data.services.valueMap) {
    const map = data.services.valueMap;
    valueMapRoot.innerHTML = `
      <div class="svm-head">
        <div>
          <p class="svm-kicker">${escapeHtml(map.kicker)}</p>
          <h3 class="svm-title">${escapeHtml(map.title)}</h3>
          <p class="svm-sub">${escapeHtml(map.intro)}</p>
        </div>
        <a class="svm-link" href="${escapeHtml(map.link)}" target="_blank" rel="noopener">${escapeHtml(map.linkLabel)} <span aria-hidden="true">↗</span></a>
      </div>
      <div class="svm-grid">
        ${map.cards.map((card) => `
          <article class="svm-card${card.no === "02" ? " svm-card--core" : ""}${card.no === "07" ? " svm-card--optional" : ""}">
            <div class="svm-card-top">
              <span class="svm-no">${escapeHtml(card.no)}</span>
              <div>
                <h4>${escapeHtml(card.title)}</h4>
                <p class="svm-range">${escapeHtml(card.range)}</p>
              </div>
            </div>
            <p class="svm-text">${escapeHtml(card.text)}</p>
            <p class="svm-value"><span>${t("valueLabel")}</span>${escapeHtml(card.value)}</p>
          </article>
        `).join("")}
      </div>
      <p class="svm-note">${escapeHtml(map.note)}</p>
    `;
  }

  document.querySelector("[data-services-addons]").innerHTML = data.services.addons
    .map(
      (item, index) => `
        <li class="addon-item">
          <span class="addon-no" aria-hidden="true">0${index + 1}</span>
          <div class="addon-body">
            <p class="addon-name">${escapeHtml(item.title)}</p>
            <p class="addon-desc">${escapeHtml(item.desc)}</p>
          </div>
        </li>
      `,
    )
    .join("");

  const callout = data.services.callout;
  document.querySelector("[data-services-callout]").innerHTML = `
    <div>
      <p class="callout-kicker">START HERE</p>
      <h3>${escapeHtml(callout.title)}</h3>
      <p>${escapeHtml(callout.text)}</p>
    </div>
    <a class="button button--light" href="${escapeHtml(callout.cta.href)}">${escapeHtml(callout.cta.label)} ${iconArrow}</a>
  `;
}

function renderCourses(data) {
  renderSectionHead("courses", data.courses);
  document.querySelector("[data-course-grid]").innerHTML = data.courses.items
    .map(
      (course) => `
        <article class="course-card" data-reveal>
          <div class="course-top">
            <span class="course-no">${escapeHtml(course.no)}</span>
            <span class="chip tone-blue">${escapeHtml(course.category)}</span>
          </div>
          <h3>${escapeHtml(course.title)}</h3>
          <p class="course-desc">${escapeHtml(course.description)}</p>
          <p class="course-audience"><span>${t("audienceLabel")}</span>${escapeHtml(course.audience)}</p>
          <ul class="course-outcomes">
            ${course.outcomes.map((outcome) => `<li>${escapeHtml(outcome)}</li>`).join("")}
          </ul>
        </article>
      `,
    )
    .join("");
  document.querySelector("[data-courses-note]").textContent = data.courses.note;
}

function renderResearch(data) {
  renderSectionHead("research", data.research);
  document.querySelector("[data-research-grid]").innerHTML = data.research.items
    .map(
      (item, index) => `
        <article class="research-card ${index === 0 ? "research-card--featured" : ""}" data-reveal>
          <div class="research-top">
            <span class="research-no">${escapeHtml(item.no)}</span>
            <span class="chip ${index === 0 ? "tone-green" : "tone-blue"}">${escapeHtml(item.maturity)}</span>
          </div>
          <h3>${escapeHtml(item.title)}</h3>
          <p class="research-status">${escapeHtml(item.status)}</p>
          <p class="research-desc">${escapeHtml(item.description)}</p>
          <ul class="research-tags">
            ${(item.tags || []).map((tag) => `<li>${escapeHtml(tag)}</li>`).join("")}
          </ul>
          <a class="research-link" href="${escapeHtml(item.href)}">${escapeHtml(item.linkLabel)} ${iconArrow}</a>
        </article>
      `,
    )
    .join("");

  const theme = data.research.theme;
  document.querySelector("[data-research-theme]").innerHTML = `
    <div>
      <p class="theme-kicker">${t("thesisKicker")}</p>
      <h3>${escapeHtml(theme.title)}</h3>
      <p>${escapeHtml(theme.description)}</p>
    </div>
    <ul class="theme-tags">${theme.tags.map((tag) => `<li>${escapeHtml(tag)}</li>`).join("")}</ul>
  `;
  document.querySelector("[data-research-boundary]").textContent = data.research.boundary;
}

function renderAbout(data) {
  document.querySelector("[data-about-index]").textContent = data.about.index;
  document.querySelector("[data-about-label]").textContent = data.about.label;
  document.querySelector("[data-about-title]").textContent = data.about.title;
  document.querySelector("[data-about-quote]").textContent = data.about.quote;
  document.querySelector("[data-about-copy]").innerHTML = data.about.paragraphs
    .map((paragraph) => `<p>${escapeHtml(paragraph)}</p>`)
    .join("");
  document.querySelector("[data-about-role]").textContent = data.about.role || "";
  document.querySelector("[data-about-credentials]").innerHTML = data.about.credentials
    .slice(0, 8)
    .map((item) => `<li>${escapeHtml(item)}</li>`)
    .join("");
}

function renderInsights(data) {
  renderSectionHead("insights", data.insights);
  document.querySelector("[data-insight-grid]").innerHTML = data.insights.items
    .slice(0, 6)
    .map(
      (item) => {
        const href = item.href || item.url || "#";
        const isExternal = /^https?:\/\//.test(href);
        return `
        <a class="insight-card" href="${escapeHtml(href)}"${isExternal ? ' target="_blank" rel="noopener"' : ""} data-reveal>
          ${item.image ? `<div class="insight-media"><img src="${escapeHtml(item.image)}" alt="" width="1680" height="720" loading="lazy" decoding="async" /></div>` : ""}
          <div class="insight-body">
          <div class="insight-meta">
            <span class="chip tone-blue">${escapeHtml(item.category)}</span>
            <time>${escapeHtml(item.date)}</time>
          </div>
          <h3>${escapeHtml(item.title)}</h3>
          <p>${escapeHtml(item.excerpt || "")}</p>
          <span class="insight-read">${escapeHtml(item.urlLabel || t("readMore"))} ${iconArrow}</span>
          </div>
        </a>
      `;
      },
    )
    .join("");

  document.querySelector("[data-insight-channels]").innerHTML = data.insights.channels
    .map(
      (channel) => `
        <div class="channel">
          <span>${escapeHtml(channel.name)}</span>
          <strong>${escapeHtml(channel.value)}</strong>
        </div>
      `,
    )
    .join("");

  const totalNode = document.querySelector("[data-insight-total]");
  if (totalNode) {
    totalNode.textContent = String(data.insights.total || data.insights.items.length);
  }
}

function renderContact(data) {
  const contact = data.contact;
  document.querySelector("[data-contact-index]").textContent = contact.index;
  document.querySelector("[data-contact-label]").textContent = contact.label;
  document.querySelector("[data-contact-title]").textContent = contact.title;
  document.querySelector("[data-contact-text]").textContent = contact.text;

  const contactCall = document.querySelector("[data-contact-call]");
  if (contactCall && contact.call) {
    contactCall.innerHTML = `
      <a class="button button--orange" href="tel:${escapeHtml(contact.phone)}">${escapeHtml(contact.call.label)} · ${escapeHtml(contact.phone)} ${iconArrow}</a>
      <span>${escapeHtml(contact.call.note)}</span>
    `;
  }

  document.querySelector("[data-contact-agenda]").innerHTML = (contact.agenda || [])
    .map(
      (item, index) => `
        <li>
          <span aria-hidden="true">0${index + 1}</span>
          <p>${escapeHtml(item)}</p>
        </li>
      `,
    )
    .join("");

  document.querySelector("[data-contact-methods]").innerHTML = `
    <a class="contact-method" href="tel:${escapeHtml(contact.phone)}">
      <span>${t("phoneLabel")}</span><strong>${escapeHtml(contact.phone)}</strong>
    </a>
    <a class="contact-method" href="mailto:${escapeHtml(contact.email)}">
      <span>${t("emailLabel")}</span><strong>${escapeHtml(contact.email)}</strong>
    </a>
    <div class="contact-method">
      <span>${t("locationLabel")}</span><strong>${escapeHtml(contact.location)}</strong>
    </div>
    <div class="contact-method">
      <span>${t("availabilityLabel")}</span><strong class="availability"><i></i>${escapeHtml(contact.availability)}</strong>
    </div>
  `;

  document.querySelector("[data-contact-qr]").innerHTML = `
    <figure>
      <img src="${escapeHtml(contact.qr.wechat)}" alt="${t("wechatQrAlt")}" loading="lazy" />
      <figcaption>${escapeHtml(contact.wechat)}</figcaption>
    </figure>
    <figure>
      <img src="${escapeHtml(contact.qr.account)}" alt="${t("accountQrAlt")}" loading="lazy" />
      <figcaption>${t("accountFollow", { T: escapeHtml(contact.account) })}</figcaption>
    </figure>
  `;

  document.querySelector("[data-form-note]").textContent = contact.formNote;

  const wechatImg = document.querySelector("[data-wechat-img]");
  if (wechatImg) wechatImg.src = contact.qr.wechat.startsWith("/") ? contact.qr.wechat : `./${contact.qr.wechat}`;
  const wechatPhone = document.querySelector("[data-wechat-phone]");
  if (wechatPhone) wechatPhone.textContent = contact.phone;
}

function setupWechatDialog() {
  const dialog = document.querySelector("[data-wechat-dialog]");
  if (!dialog) return;

  document.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-wechat-open]");
    if (!trigger) return;
    event.preventDefault();
    if (typeof dialog.showModal === "function") {
      dialog.showModal();
      dialog.focus();
    } else {
      window.location.hash = "#contact";
    }
  });

  dialog.addEventListener("click", (event) => {
    const rect = dialog.getBoundingClientRect();
    const outside =
      event.clientX < rect.left ||
      event.clientX > rect.right ||
      event.clientY < rect.top ||
      event.clientY > rect.bottom;
    if (outside) dialog.close();
  });

  const close = dialog.querySelector("[data-wechat-close]");
  if (close) close.addEventListener("click", () => dialog.close());
}

function renderFooter(data) {
  document.querySelector("[data-footer-tagline]").textContent = data.footer.tagline;
  document.querySelector("[data-footer-company]").textContent = data.footer.company;
  document.querySelector("[data-footer-copyright]").textContent = data.footer.copyright;
  document.querySelector("[data-footer-links]").innerHTML = data.footer.links
    .map((link) => `<a href="${escapeHtml(link.href)}">${escapeHtml(link.label)}</a>`)
    .join("");

  const footerPhone = document.querySelector("[data-footer-phone]");
  if (footerPhone && data.contact.phone) {
    footerPhone.href = `tel:${data.contact.phone}`;
    footerPhone.textContent = t("footerPhone", { T: data.contact.phone });
  }

  const footerEmail = document.querySelector("[data-footer-email]");
  if (footerEmail && data.contact.emailBiz) {
    footerEmail.href = `mailto:${data.contact.emailBiz}`;
    footerEmail.textContent = t("footerBiz", { T: data.contact.emailBiz });
  }
}

function setupInteractions() {
  const header = document.querySelector("[data-header]");
  const toggle = document.querySelector(".nav-toggle");
  const mobileNav = document.querySelector("[data-mobile-nav]");
  const floating = document.querySelector("[data-floating-cta]");

  const closeMobile = () => {
    if (!toggle || !mobileNav) return;
    mobileNav.hidden = true;
    toggle.setAttribute("aria-expanded", "false");
    document.body.classList.remove("nav-open");
  };

  if (toggle && mobileNav) {
    toggle.addEventListener("click", () => {
      const open = mobileNav.hidden;
      mobileNav.hidden = !open;
      toggle.setAttribute("aria-expanded", String(open));
      document.body.classList.toggle("nav-open", open);
    });
    mobileNav.addEventListener("click", (event) => {
      if (event.target.closest("a")) closeMobile();
    });
    window.addEventListener("resize", () => {
      if (window.innerWidth > 900) closeMobile();
    });
  }

  const onScroll = () => {
    const y = window.scrollY;
    if (header) header.classList.toggle("is-scrolled", y > 24);
    if (floating) {
      const contact = document.querySelector("#contact");
      const nearContact = contact ? contact.getBoundingClientRect().top < window.innerHeight * 0.8 : false;
      floating.classList.toggle("is-visible", y > 720 && !nearContact);
      floating.setAttribute("aria-hidden", String(!(y > 720 && !nearContact)));
    }
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // 当前章节导航高亮
  const navLinks = [...document.querySelectorAll(".site-nav a")];
  const sections = navLinks
    .map((link) => {
      const href = link.getAttribute("href");
      const hash = href === "./articles/" ? "#insights" : href;
      if (!hash || !hash.startsWith("#")) return null;
      const target = document.querySelector(hash);
      return target ? { link, target } : null;
    })
    .filter(Boolean);
  if ("IntersectionObserver" in window && sections.length) {
    const sectionObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          navLinks.forEach((link) => link.classList.remove("is-active"));
          const active = sections.find((item) => item.target === entry.target);
          if (active) active.link.classList.add("is-active");
        });
      },
      { rootMargin: "-30% 0px -60% 0px", threshold: 0 },
    );
    sections.forEach((item) => sectionObserver.observe(item.target));
  }

  // 内容默认可见：滚动动画只作为增强，不作为显示前提
  // 咨询表单：本地保存 + 复制邮箱
  const form = document.querySelector("[data-contact-form]");
  if (form) {
    const status = document.querySelector("[data-form-status]");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const data = Object.fromEntries(new FormData(form).entries());
      if (!data.name?.trim() || !data.contact?.trim() || !data.problem?.trim()) {
        status.textContent = t("formMissing");
        status.className = "form-status is-error";
        return;
      }
      const draft = { ...data, savedAt: new Date().toISOString() };
      try {
        localStorage.setItem("lk-consult-draft-v2", JSON.stringify(draft));
      } catch {
        // 隐私模式下 localStorage 可能不可用
      }
      const email = document.querySelector("[data-contact-methods] a[href^='mailto:']")?.getAttribute("href")?.replace("mailto:", "") || "";
      let copied = false;
      if (email && navigator.clipboard?.writeText) {
        try {
          await navigator.clipboard.writeText(email);
          copied = true;
        } catch {
          copied = false;
        }
      }
      status.textContent = copied
        ? t("formSavedCopied", { E: email })
        : t("formSaved", { E: email });
      status.className = "form-status is-success";
    });
  }

  // 年份
  document.querySelectorAll("[data-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });
}

async function main() {
  const data = await loadData();
  document.title = data.meta.title || `${data.meta.siteName} | ${t("defaultTitle")}`;
  renderNavigation(data);
  renderHero(data);
  renderProblems(data);
  renderMethod(data);
  renderStats(data);
  renderAbout(data);
  renderServices(data);
  renderWork(data);
  renderCases(data);
  renderCourses(data);
  renderResearch(data);
  renderInsights(data);
  renderFaq(data);
  renderContact(data);
  renderFooter(data);
  setupInteractions();
  setupWechatDialog();
}

main().catch((error) => {
  console.error(error);
  document.body.innerHTML = `<main class="load-error"><h1>${t("loadFailTitle")}</h1><p>${escapeHtml(error.message)}</p><p>${t("loadFailAction")} 13605809100。</p></main>`;
});
