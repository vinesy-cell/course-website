(function () {
  "use strict";

  var app = document.querySelector(".deck-app");
  var stage = document.querySelector("[data-stage]");
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  var counter = document.querySelector("[data-counter]");
  var prevBtn = document.querySelector("[data-prev]");
  var nextBtn = document.querySelector("[data-next]");
  var fullBtn = document.querySelector("[data-full]");
  if (!app || !stage || !slides.length) return;

  var index = 0;
  var scale = 0.5;
  var touchStartX = null;

  var exitBtn = document.createElement("button");
  exitBtn.type = "button";
  exitBtn.className = "deck-exit";
  exitBtn.textContent = "退出全屏";
  app.appendChild(exitBtn);

  var exitTimer = null;
  function revealExit() {
    if (!app.classList.contains("is-fullscreen")) return;
    exitBtn.classList.add("is-visible");
    clearTimeout(exitTimer);
    exitTimer = setTimeout(function () { exitBtn.classList.remove("is-visible"); }, 1800);
  }
  document.addEventListener("mousemove", revealExit);

  function slideColor(slide) {
    if (slide.dataset.bg) return slide.dataset.bg;
    var canvas = slide.querySelector(".canvas");
    return getComputedStyle(canvas).backgroundColor || "#ffffff";
  }

  function applyScale() {
    var padX = app.classList.contains("is-fullscreen") ? 0 : 32;
    var padY = app.classList.contains("is-fullscreen") ? 0 : 22;
    var availW = Math.max(1, stage.clientWidth - padX);
    var availH = Math.max(1, stage.clientHeight - padY);
    scale = Math.min(availW / 1600, availH / 900);
    slides.forEach(function (slide) {
      slide.style.setProperty("--deck-scale", String(scale));
    });
  }

  function show(next) {
    index = Math.max(0, Math.min(slides.length - 1, next));
    slides.forEach(function (slide, i) {
      slide.classList.toggle("is-active", i === index);
    });
    if (counter) counter.textContent = (index + 1) + " / " + slides.length;
    if (prevBtn) prevBtn.disabled = index === 0;
    if (nextBtn) nextBtn.disabled = index === slides.length - 1;
    var color = slideColor(slides[index]);
    app.style.setProperty("--slide-bg", color);
    if (app.classList.contains("is-fullscreen")) {
      stage.style.backgroundColor = "#000";
      stage.style.backgroundImage = "none";
      document.documentElement.style.backgroundColor = "#000";
      document.body.style.backgroundColor = "#000";
    } else {
      stage.style.backgroundColor = "";
      stage.style.backgroundImage = "";
      document.documentElement.style.backgroundColor = "";
      document.body.style.backgroundColor = "";
    }
  }

  function go(delta) {
    show(index + delta);
  }

  function isFullscreen() {
    return document.fullscreenElement === app || document.webkitFullscreenElement === app;
  }

  function syncFullscreenState() {
    var active = isFullscreen();
    app.classList.toggle("is-fullscreen", active);
    if (fullBtn) fullBtn.textContent = active ? "退出全屏" : "全屏";
    if (active) { revealExit(); focusDeck(); }
    else exitBtn.classList.remove("is-visible");
    applyScale();
    show(index);
  }

  function requestFullscreen() {
    var el = app;
    var fn = el.requestFullscreen || el.webkitRequestFullscreen;
    if (!fn) {
      app.classList.add("is-fullscreen");
      applyScale();
      show(index);
      return;
    }
    try {
      var result = fn.call(el);
      if (result && result.catch) result.catch(function () { app.classList.add("is-fullscreen"); applyScale(); show(index); });
    } catch (e) {
      app.classList.add("is-fullscreen");
      applyScale();
      show(index);
    }
  }

  function exitFullscreen() {
    if (isFullscreen()) {
      var fn = document.exitFullscreen || document.webkitExitFullscreen;
      if (fn) fn.call(document);
    } else {
      app.classList.remove("is-fullscreen");
      applyScale();
      show(index);
    }
  }

  function toggleFullscreen() {
    if (isFullscreen() || app.classList.contains("is-fullscreen")) exitFullscreen();
    else requestFullscreen();
  }

  function isTyping(target) {
    if (!target) return false;
    var tag = (target.tagName || "").toLowerCase();
    return tag === "input" || tag === "textarea" || tag === "select" || target.isContentEditable;
  }

  function focusDeck() {
    try { app.focus({ preventScroll: true }); } catch (e) { app.focus(); }
  }

  function onKey(event) {
    if (isTyping(event.target)) return;
    var key = event.key;
    if (key === "ArrowRight" || key === "ArrowDown" || key === "PageDown" || key === " " || key === "Enter" || key === "n" || key === "N") {
      event.preventDefault();
      go(1);
    } else if (key === "ArrowLeft" || key === "ArrowUp" || key === "PageUp" || key === "Backspace" || key === "p" || key === "P") {
      event.preventDefault();
      go(-1);
    } else if (key === "Home") {
      event.preventDefault();
      show(0);
    } else if (key === "End") {
      event.preventDefault();
      show(slides.length - 1);
    } else if (key === "f" || key === "F") {
      event.preventDefault();
      toggleFullscreen();
    } else if (key === "Escape" && app.classList.contains("is-fullscreen") && !isFullscreen()) {
      event.preventDefault();
      exitFullscreen();
    }
  }

  prevBtn && prevBtn.addEventListener("click", function () { go(-1); });
  nextBtn && nextBtn.addEventListener("click", function () { go(1); });
  fullBtn && fullBtn.addEventListener("click", toggleFullscreen);
  exitBtn.addEventListener("click", exitFullscreen);
  document.addEventListener("keydown", onKey);
  document.addEventListener("fullscreenchange", syncFullscreenState);
  document.addEventListener("webkitfullscreenchange", syncFullscreenState);

  stage.addEventListener("touchstart", function (event) {
    revealExit();
    if (event.touches.length !== 1) { touchStartX = null; return; }
    touchStartX = event.touches[0].clientX;
  }, { passive: true });
  stage.addEventListener("touchend", function (event) {
    if (touchStartX == null) return;
    var dx = event.changedTouches[0].clientX - touchStartX;
    touchStartX = null;
    if (Math.abs(dx) < 42) return;
    go(dx < 0 ? 1 : -1);
  }, { passive: true });

  window.addEventListener("resize", function () {
    applyScale();
  });

  applyScale();
  var params = new URLSearchParams(window.location.search);
  var requested = parseInt(params.get("page") || "1", 10);
  if (params.get("export") === "1") app.classList.add("is-export");
  show(Number.isFinite(requested) && requested > 0 ? requested - 1 : 0);
}());
