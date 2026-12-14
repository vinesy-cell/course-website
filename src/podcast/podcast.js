(function () {
  "use strict";

  var EN_LABELS = {
    play: "Play",
    pause: "Pause",
    ready: "READY · Tap play",
    nosignal: "NO SIGNAL · No audio yet",
    tuning: "TUNING · Connecting",
    lost: "SIGNAL LOST · Listen on Ximalaya",
    now: "NOW PLAYING · Playing",
    paused: "PAUSED · Paused",
    buffer: "TUNING · Buffering",
    ended: "ENDED · Finished"
  };
  var ZH_LABELS = {
    play: "播放",
    pause: "暂停",
    ready: "READY · 待播放",
    nosignal: "NO SIGNAL · 暂无音频",
    tuning: "TUNING · 正在连接",
    lost: "SIGNAL LOST · 去喜马拉雅听",
    now: "NOW PLAYING · 正在播放",
    paused: "PAUSED · 已暂停",
    buffer: "TUNING · 缓冲中",
    ended: "ENDED · 播放完毕"
  };
  var isEN = document.documentElement.lang === "en";
  function L(key) { return (isEN ? EN_LABELS : ZH_LABELS)[key]; }

  var audio = document.getElementById("pod-audio");
  var player = document.getElementById("pod-player");
  if (!audio || !player) return;

  var statusEl = document.getElementById("player-status");
  var titleEl = document.getElementById("player-title");
  var epEl = document.getElementById("player-ep");
  var consoleEpEl = document.getElementById("console-ep");
  var sourceEl = document.getElementById("player-source");
  var currentEl = document.getElementById("player-current");
  var durationEl = document.getElementById("player-duration");
  var seekEl = document.getElementById("player-seek");
  var toggleEl = document.getElementById("player-toggle");
  var playLabelEl = toggleEl ? toggleEl.querySelector(".pod-play-label") : null;
  var trackButtons = Array.prototype.slice.call(document.querySelectorAll("[data-pod-track]"));
  var mini = document.getElementById("pod-mini");
  var miniTitle = document.getElementById("mini-title");
  var miniEp = document.getElementById("mini-ep");
  var miniToggle = document.getElementById("mini-toggle");
  var miniProgress = document.getElementById("mini-progress");
  var miniOpen = document.getElementById("pod-mini-open");
  var miniClose = document.getElementById("pod-mini-close");

  var current = readTrack(audio);
  var currentId = current.id;
  var refreshing = false;
  var miniDismissed = false;
  var playerVisible = true;

  function readTrack(el) {
    return {
      id: el.dataset.trackId || "",
      ep: el.dataset.ep || "",
      title: el.dataset.title || "",
      duration: Number(el.dataset.duration) || 0,
      src: el.dataset.src || "",
      url: el.dataset.url || ""
    };
  }

  function https(src) {
    return String(src || "").replace(/^http:\/\//i, "https://");
  }

  function formatTime(value) {
    if (!isFinite(value) || value < 0) return "00:00";
    var total = Math.floor(value);
    var minutes = Math.floor(total / 60);
    var seconds = total % 60;
    return String(minutes).padStart(2, "0") + ":" + String(seconds).padStart(2, "0");
  }

  function setStatus(text) {
    if (statusEl) statusEl.textContent = text;
  }

  function setPlaying(playing) {
    player.classList.toggle("is-playing", playing);
    trackButtons.forEach(function (button) {
      if (button.dataset.trackId === currentId) {
        button.classList.toggle("is-playing", playing);
      }
    });
    if (toggleEl) {
      toggleEl.setAttribute("aria-label", playing ? L("pause") : L("play"));
      toggleEl.classList.toggle("is-playing", playing);
    }
    if (playLabelEl) playLabelEl.textContent = playing ? L("pause") : L("play");
    if (miniToggle) {
      miniToggle.textContent = playing ? "Ⅱ" : "▶";
      miniToggle.setAttribute("aria-label", playing ? L("pause") : L("play"));
    }
  }

  function markActive(id) {
    trackButtons.forEach(function (button) {
      var active = button.dataset.trackId === id;
      button.classList.toggle("is-active", active);
      if (!active) button.classList.remove("is-playing");
      if (button.hasAttribute("aria-pressed")) {
        button.setAttribute("aria-pressed", active ? "true" : "false");
      }
    });
  }

  function updateTrack(track) {
    if (titleEl) titleEl.textContent = track.title;
    if (epEl) epEl.textContent = isEN ? "Episode " + track.ep : "第 " + track.ep + " 期";
    if (consoleEpEl) consoleEpEl.textContent = track.ep;
    if (sourceEl && track.url) sourceEl.href = track.url;
    if (durationEl) durationEl.textContent = formatTime(track.duration);
    if (miniTitle) miniTitle.textContent = track.title;
    if (miniEp) miniEp.textContent = track.ep;
    markActive(track.id);
  }

  function setMiniVisible(visible) {
    if (!mini) return;
    mini.hidden = !visible;
    document.body.classList.toggle("pod-has-mini", visible);
  }

  function showMini() {
    if (!mini || miniDismissed || playerVisible) return;
    setMiniVisible(true);
  }

  function setProgress(value) {
    var percent = Math.max(0, Math.min(100, value));
    if (seekEl) {
      seekEl.value = String(Math.round(percent * 10));
      seekEl.style.setProperty("--progress", percent + "%");
    }
    if (miniProgress) miniProgress.style.width = percent + "%";
  }

  function playAudio() {
    var promise = audio.play();
    if (promise && promise.catch) {
      promise.catch(function () {
        setStatus(L("ready"));
        setPlaying(false);
      });
    }
  }

  function loadTrack(track, autoplay) {
    if (!track || !track.src) {
      setStatus(L("nosignal"));
      return;
    }
    current = track;
    currentId = track.id;
    refreshing = false;
    miniDismissed = false;
    audio.pause();
    audio.src = https(track.src);
    audio.load();
    updateTrack(track);
    setStatus(L("tuning"));
    setPlaying(false);
    setProgress(0);
    showMini();
    if (autoplay) playAudio();
  }

  function togglePlayback() {
    var hasSource = Boolean(audio.getAttribute("src"));
    if (!hasSource) {
      loadTrack(current, true);
      return;
    }
    if (audio.paused) playAudio();
    else audio.pause();
  }

  function refreshSource() {
    if (refreshing || !current.id) {
      setStatus(L("lost"));
      setPlaying(false);
      return;
    }
    refreshing = true;
    setStatus(L("tuning"));
    var api = "https://www.ximalaya.com/revision/play/tracks?trackIds=" + encodeURIComponent(current.id);
    fetch(api, { credentials: "omit", mode: "cors" })
      .then(function (response) { return response.json(); })
      .then(function (data) {
        var item = data && data.data && data.data.tracksForAudioPlay && data.data.tracksForAudioPlay[0];
        if (!item || !item.src) throw new Error("no audio source");
        current.src = https(item.src);
        audio.src = current.src;
        audio.load();
        playAudio();
      })
      .catch(function () {
        setStatus(L("lost"));
        setPlaying(false);
      });
  }

  trackButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      var track = readTrack(button);
      var hasSource = Boolean(audio.getAttribute("src"));
      if (track.id === currentId && hasSource) {
        togglePlayback();
        return;
      }
      loadTrack(track, true);
    });
  });

  if (toggleEl) toggleEl.addEventListener("click", togglePlayback);
  if (miniToggle) miniToggle.addEventListener("click", togglePlayback);

  if (miniClose) {
    miniClose.addEventListener("click", function () {
      miniDismissed = true;
      setMiniVisible(false);
    });
  }

  if (miniOpen) {
    miniOpen.addEventListener("click", function () {
      player.scrollIntoView({ behavior: "smooth", block: "center" });
    });
  }

  document.querySelectorAll("[data-skip]").forEach(function (button) {
    button.addEventListener("click", function () {
      if (!isFinite(audio.duration)) return;
      var delta = Number(button.dataset.skip) || 0;
      audio.currentTime = Math.max(0, Math.min(audio.duration - 0.25, audio.currentTime + delta));
    });
  });

  if (seekEl) {
    seekEl.addEventListener("input", function () {
      if (!isFinite(audio.duration) || !audio.duration) return;
      audio.currentTime = (Number(seekEl.value) / 1000) * audio.duration;
    });
  }

  if ("IntersectionObserver" in window && player && mini) {
    var playerObserver = new IntersectionObserver(function (entries) {
      var entry = entries[0];
      playerVisible = Boolean(entry && entry.isIntersecting && entry.intersectionRatio >= 0.35);
      if (playerVisible) {
        setMiniVisible(false);
      } else if (!miniDismissed && audio.getAttribute("src")) {
        setMiniVisible(true);
      }
    }, { threshold: [0, 0.35, 0.6] });
    playerObserver.observe(player);
  }

  audio.addEventListener("loadedmetadata", function () {
    if (isFinite(audio.duration)) {
      if (durationEl) durationEl.textContent = formatTime(audio.duration);
      setProgress((audio.currentTime / audio.duration) * 100);
    }
  });

  audio.addEventListener("timeupdate", function () {
    if (!isFinite(audio.duration) || !audio.duration) return;
    if (currentEl) currentEl.textContent = formatTime(audio.currentTime);
    setProgress((audio.currentTime / audio.duration) * 100);
  });

  audio.addEventListener("play", function () {
    setStatus(L("now"));
    setPlaying(true);
    showMini();
  });

  audio.addEventListener("pause", function () {
    if (!audio.ended) setStatus(L("paused"));
    setPlaying(false);
  });

  audio.addEventListener("waiting", function () {
    setStatus(L("buffer"));
  });

  audio.addEventListener("playing", function () {
    setStatus(L("now"));
  });

  audio.addEventListener("ended", function () {
    setStatus(L("ended"));
    setPlaying(false);
    setProgress(0);
    if (currentEl) currentEl.textContent = "00:00";
  });

  audio.addEventListener("error", function () {
    refreshSource();
  });

  updateTrack(current);
  setProgress(0);
  setPlaying(false);
})();
