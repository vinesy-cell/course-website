(function () {
  "use strict";

  var grid = document.querySelector("[data-deck-grid]");
  var count = document.querySelector("[data-deck-count]");
  if (!grid) return;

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
    return String(value).slice(0, 7).replace("-", ".");
  }

  function cardHtml(deck) {
    var meta = deck.slides ? deck.slides + " 页" : "网页版";
    var version = deck.version || "1";
    var htmlLink = deck.htmlPreview
      ? '<a class="deck-html-link" href="./' + escapeHtml(deck.htmlPreview) + '">' +
        escapeHtml(deck.htmlPreviewLabel || 'HTML 版预览') +
        '<span>' + escapeHtml(deck.htmlPreviewNote || '文字可改 · 先看保真度') + '</span><b>→</b></a>'
      : "";
    var mainHref = deck.primary === 'html' && deck.htmlPreview
      ? './' + escapeHtml(deck.htmlPreview)
      : './viewer.html?deck=' + encodeURIComponent(deck.slug);
    return [
      '<article class="deck-card">',
      '  <a class="deck-card-main" href="' + mainHref + '">',
      '    <div class="deck-cover">',
      '      <img src="./' + escapeHtml(deck.cover + "?v=" + version) + '" alt="' + escapeHtml(deck.title) + ' 封面" loading="lazy" width="1280" height="720">',
      deck.category ? '<span class="deck-category">' + escapeHtml(deck.category) + "</span>" : "",
      "    </div>",
      '    <div class="deck-body">',
      '      <p class="deck-date">' + escapeHtml(formatDate(deck.date)) + "</p>",
      "      <h3>" + escapeHtml(deck.title) + "</h3>",
      deck.subtitle ? '<p class="deck-sub">' + escapeHtml(deck.subtitle) + "</p>" : "",
      '      <div class="deck-meta">',
      "        <span>" + escapeHtml(meta) + " · 网页版</span>",
      '        <span class="deck-open">打开课件',
      '          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
      "        </span>",
      "      </div>",
      "    </div>",
      "  </a>",
      htmlLink,
      "</article>"
    ].join("");
  }

  fetch("./decks.json", { cache: "no-store" })
    .then(function (response) {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    })
    .then(function (data) {
      var decks = Array.isArray(data.decks) ? data.decks : [];
      if (!decks.length) {
        grid.innerHTML = '<div class="library-error"><strong>课件库还没有内容</strong>把第一套 PPT 交给同步流程，就会出现在这里。</div>';
        if (count) count.textContent = "0 套";
        return;
      }
      grid.innerHTML = decks.map(cardHtml).join("");
      if (count) {
        var totalSlides = decks.reduce(function (sum, deck) {
          return sum + (Number(deck.slides) || 0);
        }, 0);
        count.textContent = decks.length + " 套 · " + totalSlides + " 页";
      }
    })
    .catch(function () {
      grid.innerHTML = '<div class="library-error"><strong>课件清单读取失败</strong>请刷新页面；如果仍然打不开，可能是密码会话已过期，重新进入课件库即可。</div>';
      if (count) count.textContent = "读取失败";
    });
}());
