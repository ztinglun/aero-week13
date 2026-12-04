const API_BASE = "";
const $ = id => document.getElementById(id);
let currentUser = null;
function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
}
async function api(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) throw Error("請求失敗（" + response.status + "）");
  return response.json();
}
function renderUserPanel() {
  const panel = $("user-panel");
  if (currentUser) {
    panel.innerHTML = '<span></span> <button type="button">登出</button>';
    panel.firstChild.textContent = currentUser.display_name;
    panel.querySelector("button").onclick = async () => {
      await api("/api/auth/logout", {method:"POST"});
      currentUser = null;
      renderUserPanel();
      await route();
    };
    return;
  }
  panel.innerHTML = '<form id="login"><input aria-label="帳號" name="username" placeholder="帳號" autocomplete="username" required><input aria-label="密碼" type="password" name="password" placeholder="密碼" autocomplete="current-password" required><button>登入</button></form>';
  $("login").onsubmit = async event => {
    event.preventDefault();
    try {
      currentUser = await api("/api/auth/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(Object.fromEntries(new FormData(event.target)))});
      renderUserPanel();
      await route();
    } catch { $("feedback").textContent = "登入失敗，請確認帳號、密碼與連線。"; }
  };
}
