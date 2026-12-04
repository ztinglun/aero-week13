function currentView() {
  const path = location.pathname.replace(".html","");
  return path === "/admin" ? "admin" : path === "/inquiry" ? "inquiry" : "catalog";
}
async function route() {
  const view = currentView();
  const locked = view === "admin" && currentUser?.role !== "admin";
  $("feedback").textContent = "";
  $("gate").hidden = !locked;
  for (const name of ["catalog","inquiry","admin"]) $("view-"+name).hidden = locked || name !== view;
  for (const link of document.querySelectorAll("nav a")) {
    const active = link.pathname === (view === "catalog" ? "/" : "/"+view);
    if (active) link.setAttribute("aria-current","page"); else link.removeAttribute("aria-current");
  }
  if (locked) return;
  try {
    if (view === "admin") await Promise.all([loadAdminProducts(),loadAdminInquiries()]);
    else {
      const active = await api("/api/products?active_only=true");
      if (view !== currentView()) return;
      const available = new Map(active.map(p => [p.id,p]));
      draftItems = draftItems.filter(p => available.has(p.id)).map(p => available.get(p.id));
      renderDraftList();
      if (view === "catalog") {
        const select = $("category-select"), previous = select.value;
        select.replaceChildren(new Option("全部","全部"),...Array.from(new Set(active.map(p=>p.category)),c=>new Option(c,c)));
        if ([...select.options].some(o=>o.value===previous)) select.value = previous;
        await loadProducts();
      } else await Promise.all([loadProductOptions(),loadInquiries()]);
    }
  } catch { $("feedback").textContent = "資料讀取失敗，請重新整理。"; }
}
document.addEventListener("click",event=>{
  const link = event.target.closest("a[data-route]");
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
  event.preventDefault();
  history.pushState(null,"",link.href);
  route();
  window.scrollTo(0,0);
});
window.addEventListener("popstate",route);
$("btn-search").onclick = loadProducts;
$("keyword-input").oninput = loadProducts;
$("category-select").onchange = loadProducts;
$("product-select").onchange = updateEstimate;
$("quantity").oninput = updateEstimate;
$("inquiry-form").onsubmit = handleSubmit;
(async () => {
  try { currentUser = await api("/api/auth/me"); }
  finally { renderUserPanel(); await route(); }
})();
