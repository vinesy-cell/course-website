/*
 * 课程课件库访问门禁（仅用于没有服务器权限的静态托管）。
 *
 * 说明：正式站点 micangai.com 跑在 ECS 上，/lectures/library/ 由 Nginx Basic Auth
 * 保护，已是唯一一道密码；此处再弹一次会让访客连输两遍，因此在正式域名上直接跳过。
 * 只有 GitHub Pages 之类无法做服务器校验的环境，才用这层浏览器端门禁兜底。
 */
(function () {
  "use strict";

  var host = window.location.hostname.toLowerCase();
  var serverProtected = host === "micangai.com" ||
    host === "www.micangai.com" ||
    host === "8.136.37.33";
  if (serverProtected) return;

  var gated = host === "lkaiopc.com" ||
    host === "www.lkaiopc.com" ||
    host.slice(-10) === ".github.io";
  if (!gated) return;

  var SESSION_KEY = "micang_library_auth_v1";
  var SALT = "L0WQFsR1xYyc2BJ6xA+SKQ==";
  var EXPECTED = "lop/qsbSwLa7moZQbS6WEEUQRiV6SPDnUnPD1jdJs8o=";
  var ITERATIONS = 150000;

  try {
    if (sessionStorage.getItem(SESSION_KEY) === "1") return;
  } catch (error) {
    // 隐私模式下 sessionStorage 可能不可用；仍然允许本次输入密码进入。
  }

  var root = document.documentElement;
  root.classList.add("library-locked");

  var style = document.createElement("style");
  style.textContent = [
    "html.library-locked body > *:not(#library-auth) { visibility: hidden !important; }",
    "html.library-locked { background: #07121f; }",
    "#library-auth { position: fixed; inset: 0; z-index: 9999; display: grid; place-items: center; padding: 24px; background: radial-gradient(ellipse at 50% 25%, #10304f 0%, #07121f 62%, #040a11 100%); color: #eaf3fb; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }",
    "#library-auth .auth-card { width: min(430px, 100%); padding: 34px 32px 30px; border: 1px solid rgba(255,255,255,.14); border-radius: 8px; background: rgba(7, 20, 34, .92); box-shadow: 0 28px 80px rgba(0,0,0,.48); }",
    "#library-auth .auth-kicker { margin: 0 0 20px; color: #e86a17; font-size: 11px; font-weight: 700; letter-spacing: .14em; }",
    "#library-auth h1 { margin: 0; color: #fff; font-family: 'Noto Serif SC', 'Songti SC', serif; font-size: 32px; font-weight: 700; letter-spacing: .04em; }",
    "#library-auth .auth-sub { margin: 10px 0 24px; color: #a9bdd0; font-size: 13px; line-height: 1.7; }",
    "#library-auth form { display: grid; gap: 12px; }",
    "#library-auth label { color: #c6d7e6; font-size: 12px; }",
    "#library-auth input { width: 100%; box-sizing: border-box; padding: 12px 13px; border: 1px solid rgba(255,255,255,.2); border-radius: 5px; background: rgba(255,255,255,.06); color: #fff; font: inherit; font-size: 16px; outline: none; }",
    "#library-auth input:focus { border-color: #e86a17; box-shadow: 0 0 0 3px rgba(232,106,23,.14); }",
    "#library-auth button { padding: 12px 14px; border: 0; border-radius: 5px; background: #e86a17; color: #fff; font: inherit; font-weight: 600; cursor: pointer; }",
    "#library-auth button:disabled { opacity: .58; cursor: wait; }",
    "#library-auth .auth-error { min-height: 19px; margin: 0; color: #ff9b8c; font-size: 12px; }",
    "#library-auth .auth-foot { margin: 18px 0 0; padding-top: 16px; border-top: 1px solid rgba(255,255,255,.1); color: #71879b; font-size: 11px; line-height: 1.6; }",
  ].join("");
  document.head.appendChild(style);

  function base64ToBytes(value) {
    var binary = atob(value);
    var bytes = new Uint8Array(binary.length);
    for (var i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }

  async function verify(password) {
    if (!window.crypto || !window.crypto.subtle) {
      throw new Error("当前浏览器不支持安全密码校验，请用 https 打开。");
    }
    var encoder = new TextEncoder();
    var material = await crypto.subtle.importKey(
      "raw",
      encoder.encode(password),
      "PBKDF2",
      false,
      ["deriveBits"],
    );
    var bits = await crypto.subtle.deriveBits(
      { name: "PBKDF2", salt: base64ToBytes(SALT), iterations: ITERATIONS, hash: "SHA-256" },
      material,
      256,
    );
    var actual = new Uint8Array(bits);
    var expected = base64ToBytes(EXPECTED);
    if (actual.length !== expected.length) return false;
    var difference = 0;
    for (var i = 0; i < actual.length; i += 1) difference |= actual[i] ^ expected[i];
    return difference === 0;
  }

  function mount() {
    var overlay = document.createElement("section");
    overlay.id = "library-auth";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-labelledby", "library-auth-title");
    overlay.innerHTML = [
      '<div class="auth-card">',
      '<p class="auth-kicker">MICANG AI / COURSE DECK LIBRARY</p>',
      '<h1 id="library-auth-title">课程课件库</h1>',
      '<p class="auth-sub">内部资料，请输入访问密码。</p>',
      '<form autocomplete="off">',
      '<label for="library-password">访问密码</label>',
      '<input id="library-password" type="password" required autofocus>',
      '<p class="auth-error" role="alert"></p>',
      '<button type="submit">进入课件库</button>',
      '</form>',
      '<p class="auth-foot">密码由 MICANG AI 统一维护。登录后本次浏览会话内不用重复输入。</p>',
      '</div>',
    ].join("");
    document.body.appendChild(overlay);

    var form = overlay.querySelector("form");
    var input = overlay.querySelector("input");
    var error = overlay.querySelector(".auth-error");
    var button = overlay.querySelector("button");

    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      error.textContent = "";
      button.disabled = true;
      try {
        var ok = await verify(input.value);
        if (!ok) throw new Error("密码不正确，请重试。");
        try { sessionStorage.setItem(SESSION_KEY, "1"); } catch (ignore) {}
        root.classList.remove("library-locked");
        document.body.style.overflow = "";
        overlay.remove();
      } catch (err) {
        error.textContent = err && err.message ? err.message : "密码校验失败，请重试。";
        input.select();
      } finally {
        button.disabled = false;
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
}());
