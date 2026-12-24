(function () {
  "use strict";

  var list = document.querySelector("[data-deck-list]");
  var count = document.querySelector("[data-deck-count]");
  var search = document.querySelector("[data-deck-search]");
  var yearsBox = document.querySelector("[data-deck-years]");
  if (!list) return;

  var allDecks = [];
  var activeYear = "all";
  var query = "";

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatDate(value) {
    if (!value) return "";
    return String(value).slice(0, 10).replace(/-/g, ".");
  }

  function todayStr() {
    var d = new Date();
    var m = String(d.getMonth() + 1);
    var day = String(d.getDate());
    return d.getFullYear() + "-" + (m.length < 2 ? "0" + m : m) + "-" + (day.length < 2 ? "0" + day : day);
  }

  function deckStatus(deck) {
    var status = deck.status || "";
    if (status === "待开讲" && deck.date && String(deck.date).slice(0, 10) < todayStr()) {
      return "已讲完";
    }
    return status;
  }

  function splitTitle(value) {
    var text = String(value || "");
    var index = text.lastIndexOf(" @ ");
    if (index < 0) return { topic: text, client: "" };
    return {
      topic: text.slice(0, index),
      client: text.slice(index + 3)
    };
  }

  function deckYear(deck) {
    return String(deck.date || "").slice(0, 4) || "未标日期";
  }

  function cardHtml(deck) {
    var parts = splitTitle(deck.title);
    var pages = deck.slides ? deck.slides + " 页" : "网页版";
    var version = deck.version || "1";
    var mainHref = deck.htmlPreview
      ? "./" + escapeHtml(deck.htmlPreview)
      : "./viewer.html?deck=" + encodeURIComponent(deck.slug);
    var subtitle = deck.subtitle
      ? '<p class="deck-sub">' + escapeHtml(deck.subtitle) + "</p>"
      : "";
    var client = parts.client
      ? '<p class="deck-client">@ ' + escapeHtml(parts.client) + "</p>"
      : "";
    var statusText = deckStatus(deck);
    var status = statusText
      ? '<span class="deck-status">' + escapeHtml(statusText) + "</span>"
      : "";
    var dateNote = deck.dateNote
      ? '<p class="deck-note">' + escapeHtml(deck.dateNote) + "</p>"
      : "";
    return [
      '<article class="deck-card" data-year="' + escapeHtml(deckYear(deck)) + '">',
      '  <a class="deck-card-main" href="' + mainHref + '" aria-label="打开课件：' + escapeHtml(deck.title) + '" title="' + escapeHtml(deck.title) + '">',
      '    <div class="deck-cover">',
      '      <img src="./' + escapeHtml(deck.cover + "?v=" + version) + '" alt="' + escapeHtml(deck.title) + ' 封面" loading="lazy" width="1280" height="720">',
      deck.category ? '<span class="deck-category">' + escapeHtml(deck.category) + "</span>" : "",
      "    </div>",
      '    <div class="deck-body">',
      '      <p class="deck-date">' + escapeHtml(formatDate(deck.date)) + status + "</p>",
      '      <h3 title="' + escapeHtml(deck.title) + '">' + escapeHtml(parts.topic) + "</h3>",
      client,
      subtitle,
      dateNote,
      '      <div class="deck-meta">',
      "        <span>" + escapeHtml(pages) + " · HTML 版</span>",
      '        <span class="deck-open">打开课件',
      '          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
      "        </span>",
      "      </div>",
      "    </div>",
      "  </a>",
      "</article>"
    ].join("");
  }

  function updateCount(filtered) {
    if (!count) return;
    var totalSlides = allDecks.reduce(function (sum, deck) {
      return sum + (Number(deck.slides) || 0);
    }, 0);
    count.textContent = filtered === allDecks.length
      ? allDecks.length + " 套 · " + totalSlides + " 页"
      : filtered + " / " + allDecks.length + " 套";
  }

  function render() {
    var q = query.trim().toLowerCase();
    var filtered = allDecks.filter(function (deck) {
      if (activeYear !== "all" && deckYear(deck) !== activeYear) return false;
      if (!q) return true;
      return [deck.title, deck.subtitle, deck.category, deck.description]
        .join(" ")
        .toLowerCase()
        .indexOf(q) >= 0;
    });

    updateCount(filtered.length);

    if (!filtered.length) {
      list.innerHTML = '<div class="library-empty"><strong>没有匹配的课件</strong><span>换个关键词，或者切回「全部」年份。</span></div>';
      return;
    }

    var groups = {};
    filtered.forEach(function (deck) {
      var year = deckYear(deck);
      if (!groups[year]) groups[year] = [];
      groups[year].push(deck);
    });

    list.innerHTML = Object.keys(groups).sort().reverse().map(function (year) {
      return [
        '<section class="year-group">',
        '  <div class="year-head"><h3>' + escapeHtml(year) + '</h3><span>' + groups[year].length + ' 套</span></div>',
        '  <div class="deck-grid">' + groups[year].map(cardHtml).join("") + "</div>",
        "</section>"
      ].join("");
    }).join("");
  }

  function buildYearFilter() {
    if (!yearsBox) return;
    var years = [];
    allDecks.forEach(function (deck) {
      var year = deckYear(deck);
      if (years.indexOf(year) < 0) years.push(year);
    });
    years.sort().reverse();
    yearsBox.innerHTML = [
      '<button type="button" class="year-chip is-active" data-year="all">全部</button>'
    ].concat(years.map(function (year) {
      return '<button type="button" class="year-chip" data-year="' + escapeHtml(year) + '">' + escapeHtml(year) + "</button>";
    })).join("");
    yearsBox.addEventListener("click", function (event) {
      var button = event.target.closest("[data-year]");
      if (!button) return;
      activeYear = button.getAttribute("data-year");
      yearsBox.querySelectorAll(".year-chip").forEach(function (chip) {
        chip.classList.toggle("is-active", chip === button);
      });
      render();
    });
  }

  if (search) {
    search.addEventListener("input", function () {
      query = search.value || "";
      render();
    });
  }

  fetch("./decks.json", { cache: "no-store" })
    .then(function (response) {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    })
    .then(function (data) {
      allDecks = Array.isArray(data.decks) ? data.decks.slice() : [];
      allDecks.sort(function (a, b) {
        return String(b.date || "").localeCompare(String(a.date || ""));
      });
      if (!allDecks.length) {
        list.innerHTML = '<div class="library-error"><strong>课件库还没有内容</strong>把第一套 PPT 交给同步流程，就会出现在这里。</div>';
        if (count) count.textContent = "0 套";
        return;
      }
      buildYearFilter();
      render();
    })
    .catch(function () {
      list.innerHTML = '<div class="library-error"><strong>课件清单读取失败</strong>请刷新页面；如果仍然打不开，可能是密码会话已过期，重新进入课件库即可。</div>';
      if (count) count.textContent = "读取失败";
    });
}());
