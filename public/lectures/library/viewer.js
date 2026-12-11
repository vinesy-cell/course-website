(function () {
  "use strict";

  var stage = document.getElementById("viewer-stage");
  var image = document.getElementById("slide-image");
  var caption = document.getElementById("slide-caption");
  var counter = document.getElementById("counter");
  var slideTitle = document.getElementById("slide-title");
  var progress = document.getElementById("progress-bar");
  var prevButton = document.getElementById("prev-slide");
  var nextButton = document.getElementById("next-slide");
  var loading = document.getElementById("viewer-loading");
  var gridButton = document.getElementById("grid-toggle");
  var gridDrawer = document.getElementById("grid-drawer");
  var gridClose = document.getElementById("grid-close");
  var thumbGrid = document.getElementById("thumb-grid");
  var notesButton = document.getElementById("notes-toggle");
  var notesDrawer = document.getElementById("notes-drawer");
  var notesClose = document.getElementById("notes-close");
  var notesTitle = document.getElementById("notes-title");
  var notesIndex = document.getElementById("notes-index");
  var notesText = document.getElementById("notes-text");
  var fullscreenButton = document.getElementById("fullscreen-toggle");
  var presentExit = document.getElementById("present-exit");
  var presentHint = document.getElementById("present-hint");
  var presentTimer = null;
  var deckCategory = document.querySelector("[data-deck-category]");
  var deckTitle = document.querySelector("[data-deck-title]");

  var state = {
    deck: null,
    index: 0,
    titles: [],
    notes: [],
    total: 0,
    thumbsBuilt: false
  };

  function pad(value) {
    return String(value).padStart(2, "0");
  }

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function slideUrl(index) {
    var version = encodeURIComponent(state.deck.version || state.deck.updated || "1");
    return "./decks/" + encodeURIComponent(state.deck.slug) + "/slides/" + pad(index + 1) + ".webp?v=" + version;
  }

  function titleFor(index) {
    return state.titles[index] || "第 " + (index + 1) + " 页";
  }

  function noteFor(index) {
    return state.notes[index] || "";
  }

  function setHash(index) {
    var next = "#" + (index + 1);
    if (window.location.hash !== next) {
      window.history.replaceState(null, "", next);
    }
  }

  function preload(index) {
    if (index < 0 || index >= state.total) return;
    var img = new Image();
    img.src = slideUrl(index);
  }

  function renderThumbs() {
    if (state.thumbsBuilt) return;
    state.thumbsBuilt = true;
    var html = [];
    for (var index = 0; index < state.total; index += 1) {
      html.push(
        '<button class="thumb" type="button" data-index="' + index + '" aria-label="跳到第 ' + (index + 1) + ' 页">' +
          '<img src="' + escapeHtml(slideUrl(index)) + '" alt="" loading="lazy" width="1920" height="1082">' +
          "<span>" + pad(index + 1) + "</span>" +
          "<b>" + escapeHtml(titleFor(index)) + "</b>" +
        "</button>"
      );
    }
    thumbGrid.innerHTML = html.join("");
    thumbGrid.addEventListener("click", function (event) {
      var button = event.target.closest("[data-index]");
      if (!button) return;
      go(Number(button.getAttribute("data-index")));
      closeGrid();
    });
  }

  function updateThumbActive() {
    var thumbs = thumbGrid.querySelectorAll(".thumb");
    for (var index = 0; index < thumbs.length; index += 1) {
      thumbs[index].classList.toggle("is-active", index === state.index);
    }
  }

  function renderNotes() {
    notesTitle.textContent = "第 " + (state.index + 1) + " 页讲稿";
    notesIndex.textContent = pad(state.index + 1) + " / " + pad(state.total);
    var note = noteFor(state.index);
    notesText.textContent = note || "这一页没有写讲稿。";
    notesText.classList.toggle("notes-empty", !note);
  }

  function render() {
    var index = state.index;
    var title = titleFor(index);
    var url = slideUrl(index);
    var sameImage = image.getAttribute("src") === url;

    if (!sameImage) {
      image.classList.remove("is-loaded");
      image.src = url;
    } else {
      image.classList.add("is-loaded");
      loading.classList.add("is-hidden");
    }
    image.alt = "第 " + (index + 1) + " 页：" + title;
    caption.textContent = title;
    counter.textContent = pad(index + 1) + " / " + pad(state.total);
    slideTitle.textContent = title;
    progress.style.width = ((index + 1) / state.total * 100).toFixed(2) + "%";
    prevButton.disabled = index === 0;
    nextButton.disabled = index === state.total - 1;
    document.title = title + " · " + state.deck.title + " · MICANG AI";

    if (image.complete && image.naturalWidth) {
      image.classList.add("is-loaded");
      loading.classList.add("is-hidden");
      sampleSlideColor(image);
    }

    if (gridDrawer && !gridDrawer.hidden) updateThumbActive();
    if (notesDrawer && !notesDrawer.hidden) renderNotes();
    setHash(index);
    preload(index + 1);
    preload(index - 1);
  }

  function go(index) {
    if (!state.total) return;
    state.index = Math.max(0, Math.min(state.total - 1, index));
    render();
  }

  function next() { go(state.index + 1); }
  function prev() { go(state.index - 1); }

  function openGrid() {
    renderThumbs();
    updateThumbActive();
    gridDrawer.hidden = false;
    gridClose.focus();
  }

  function closeGrid() {
    gridDrawer.hidden = true;
    gridButton.focus();
  }

  function openNotes() {
    renderNotes();
    notesDrawer.hidden = false;
    notesClose.focus();
  }

  function closeNotes() {
    notesDrawer.hidden = true;
    notesButton.focus();
  }

  function toggleGrid() {
    if (gridDrawer.hidden) openGrid();
    else closeGrid();
  }

  function toggleNotes() {
    if (notesDrawer.hidden) openNotes();
    else closeNotes();
  }

  function isPresenting() {
    return document.body.classList.contains("is-presenting");
  }

  function showPresentUI() {
    if (!isPresenting()) return;
    document.body.classList.add("show-ui");
    if (presentHint) presentHint.classList.add("is-visible");
    if (presentTimer) clearTimeout(presentTimer);
    presentTimer = setTimeout(function () {
      document.body.classList.remove("show-ui");
      if (presentHint) presentHint.classList.remove("is-visible");
      presentTimer = null;
    }, 2600);
  }

  function setPresenting(on) {
    var active = !!on;
    document.body.classList.toggle("is-presenting", active);
    document.documentElement.classList.toggle("is-presenting", active);
    if (active) {
      if (!gridDrawer.hidden) gridDrawer.hidden = true;
      if (!notesDrawer.hidden) notesDrawer.hidden = true;
      if (image.complete && image.naturalWidth) sampleSlideColor(image);
      showPresentUI();
    } else {
      document.body.classList.remove("show-ui");
      if (presentHint) presentHint.classList.remove("is-visible");
      if (presentTimer) {
        clearTimeout(presentTimer);
        presentTimer = null;
      }
    }
    if (fullscreenButton) {
      fullscreenButton.setAttribute("aria-label", active ? "退出全屏放映" : "全屏放映");
    }
  }

  function sampleSlideColor(img) {
    if (!img || !img.complete || !img.naturalWidth) return;
    try {
      var w = 48;
      var h = 27;
      var canvas = document.createElement("canvas");
      canvas.width = w;
      canvas.height = h;
      var ctx = canvas.getContext("2d", { willReadFrequently: true });
      ctx.drawImage(img, 0, 0, w, h);
      var pixels = ctx.getImageData(0, 0, w, h).data;
      var buckets = {};

      function addPixel(x, y) {
        var offset = (y * w + x) * 4;
        var r = pixels[offset];
        var g = pixels[offset + 1];
        var b = pixels[offset + 2];
        var key = (r >> 4) + "," + (g >> 4) + "," + (b >> 4);
        var bucket = buckets[key];
        if (!bucket) {
          bucket = buckets[key] = { count: 0, r: 0, g: 0, b: 0 };
        }
        bucket.count += 1;
        bucket.r += r;
        bucket.g += g;
        bucket.b += b;
      }

      for (var x = 0; x < w; x += 1) {
        addPixel(x, 0);
        addPixel(x, h - 1);
      }
      for (var y = 1; y < h - 1; y += 1) {
        addPixel(0, y);
        addPixel(w - 1, y);
      }

      var best = null;
      Object.keys(buckets).forEach(function (key) {
        var bucket = buckets[key];
        if (!best || bucket.count > best.count) best = bucket;
      });
      if (!best || !best.count) return;
      var color = "rgb(" + Math.round(best.r / best.count) + ", " +
        Math.round(best.g / best.count) + ", " + Math.round(best.b / best.count) + ")";
      document.documentElement.style.setProperty("--present-bg", color);
    } catch (error) {
      /* Canvas 不可用时保留默认深蓝，不影响放映 */
    }
  }

  function exitPresentation() {
    var active = document.fullscreenElement || document.webkitFullscreenElement;
    if (active) {
      var exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (exit) {
        try {
          var result = exit.call(document);
          if (result && result.catch) result.catch(function () {});
        } catch (error) { /* ignore */ }
      }
    }
    setPresenting(false);
  }

  function toggleFullscreen() {
    if (isPresenting()) {
      exitPresentation();
      return;
    }
    setPresenting(true);
    var root = document.documentElement;
    var request = root.requestFullscreen || root.webkitRequestFullscreen;
    if (request) {
      try {
        var result = request.call(root);
        if (result && result.catch) result.catch(function () {});
      } catch (error) { /* CSS 放映模式 */ }
    }
  }

  function syncFullscreen() {
    var active = !!(document.fullscreenElement || document.webkitFullscreenElement);
    if (active && !isPresenting()) setPresenting(true);
    else if (!active && isPresenting()) setPresenting(false);
  }

  function showError(message) {
    loading.classList.remove("is-hidden");
    loading.innerHTML = '<div class="viewer-error"><strong>课件没有打开</strong>' + escapeHtml(message) + "</div>";
  }

  image.addEventListener("load", function () {
    image.classList.add("is-loaded");
    loading.classList.add("is-hidden");
    sampleSlideColor(image);
  });

  image.addEventListener("error", function () {
    loading.classList.add("is-hidden");
    image.classList.remove("is-loaded");
    caption.textContent = "这一页加载失败，请翻页或刷新";
  });

  prevButton.addEventListener("click", prev);
  nextButton.addEventListener("click", next);
  gridButton.addEventListener("click", toggleGrid);
  gridClose.addEventListener("click", closeGrid);
  notesButton.addEventListener("click", toggleNotes);
  notesClose.addEventListener("click", closeNotes);
  fullscreenButton.addEventListener("click", toggleFullscreen);
  if (presentExit) presentExit.addEventListener("click", exitPresentation);
  document.addEventListener("fullscreenchange", syncFullscreen);
  document.addEventListener("webkitfullscreenchange", syncFullscreen);
  document.addEventListener("mousemove", showPresentUI, { passive: true });
  document.addEventListener("touchstart", showPresentUI, { passive: true });

  stage.addEventListener("click", function (event) {
    if (event.target.closest("button")) return;
    if (event.target !== image) return;
    var rect = image.getBoundingClientRect();
    var ratio = (event.clientX - rect.left) / rect.width;
    if (ratio > 0.68) next();
    else if (ratio < 0.32) prev();
  });

  var touchStartX = 0;
  var touchStartY = 0;
  stage.addEventListener("touchstart", function (event) {
    if (event.touches.length !== 1) return;
    touchStartX = event.touches[0].clientX;
    touchStartY = event.touches[0].clientY;
  }, { passive: true });

  stage.addEventListener("touchend", function (event) {
    if (event.changedTouches.length !== 1) return;
    var dx = event.changedTouches[0].clientX - touchStartX;
    var dy = event.changedTouches[0].clientY - touchStartY;
    if (Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(dy) * 1.25) {
      if (dx < 0) next();
      else prev();
    }
  }, { passive: true });

  document.addEventListener("keydown", function (event) {
    if (event.target && /^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName)) return;
    if (event.key === "ArrowRight" || event.key === "PageDown" || event.key === " ") {
      event.preventDefault();
      next();
    } else if (event.key === "ArrowLeft" || event.key === "PageUp") {
      event.preventDefault();
      prev();
    } else if (event.key === "Home") {
      event.preventDefault();
      go(0);
    } else if (event.key === "End") {
      event.preventDefault();
      go(state.total - 1);
    } else if (event.key === "f" || event.key === "F") {
      event.preventDefault();
      toggleFullscreen();
    } else if (event.key === "g" || event.key === "G") {
      event.preventDefault();
      toggleGrid();
    } else if (event.key === "Escape") {
      if (!gridDrawer.hidden) closeGrid();
      else if (!notesDrawer.hidden) closeNotes();
      else if (isPresenting()) {
        event.preventDefault();
        exitPresentation();
      }
    }
  });

  window.addEventListener("hashchange", function () {
    var value = Number(window.location.hash.replace("#", ""));
    if (Number.isFinite(value) && value >= 1 && value <= state.total) {
      go(value - 1);
    }
  });

  function init() {
    var params = new URLSearchParams(window.location.search);
    var requested = params.get("deck");

    fetch("./decks.json", { cache: "no-store" })
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (data) {
        var decks = Array.isArray(data.decks) ? data.decks : [];
        if (!decks.length) throw new Error("课件库还没有内容。");
        state.deck = decks.find(function (deck) { return deck.slug === requested; }) || decks[0];
        state.total = Number(state.deck.slides) || 0;
        if (!state.total) throw new Error("这套课件没有配置页数。");

        deckCategory.textContent = state.deck.category || "COURSE DECK";
        deckTitle.textContent = state.deck.title;
        document.title = state.deck.title + " · MICANG AI";

        return fetch("./decks/" + encodeURIComponent(state.deck.slug) + "/slides.json", { cache: "no-store" })
          .then(function (response) { return response.ok ? response.json() : null; })
          .catch(function () { return null; });
      })
      .then(function (meta) {
        if (meta) {
          state.titles = Array.isArray(meta.titles) ? meta.titles : [];
          state.notes = Array.isArray(meta.notes) ? meta.notes : [];
        }

        var fromQuery = Number(params.get("slide"));
        var fromHash = Number(window.location.hash.replace("#", ""));
        var initial = 0;
        if (fromQuery >= 1 && fromQuery <= state.total) initial = fromQuery - 1;
        else if (fromHash >= 1 && fromHash <= state.total) initial = fromHash - 1;
        state.index = initial;

        render();
        renderThumbs();
      })
      .catch(function (error) {
        deckTitle.textContent = "课件未找到";
        deckCategory.textContent = "ERROR";
        showError(error && error.message ? error.message : "请返回课件库重试。");
        prevButton.disabled = true;
        nextButton.disabled = true;
      });
  }

  init();
}());
