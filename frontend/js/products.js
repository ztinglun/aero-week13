let latestSearch = 0;
let draftItems = [];

async function loadProducts() {
  const requestId = ++latestSearch;
  const category = document.getElementById("category-select").value;
  const keyword = document.getElementById("keyword-input").value.trim();

  const params = new URLSearchParams();
  params.set("active_only", "true");
  if (category && category !== "全部") {
    params.set("category", category);
  }
  if (keyword) {
    params.set("keyword", keyword);
  }

  const grid = document.getElementById("product-grid");
  grid.textContent = "載入中...";

  try {
    const res = await fetch(`${API_BASE}/api/products?${params.toString()}`);
    const products = await res.json();

    if (requestId !== latestSearch) return;
    if (!products.length) {
      grid.innerHTML = "<p>找不到符合條件的產品。</p>";
      return;
    }

    grid.innerHTML = products
      .map(
        (p) => `
        <div class="product-card">
          ${p.image_url ? `<img src="${escapeHTML(p.image_url)}" alt="${escapeHTML(p.name)}" />` : '<div class="noimage">產品圖片待補</div>'}
          <h3>${escapeHTML(p.name)}</h3>
          <div class="muted">編號：${p.id} ｜ 分類：${escapeHTML(p.category)}</div>
          <p>${escapeHTML(p.specs)}</p>
          <div class="price-text">NT$ ${p.price.toLocaleString()}</div>
          <div style="margin-top:8px; display:flex; gap:6px;">
            <button type="button" onclick="addToDraft('${p.id}', '${escapeHTML(p.name)}', ${p.price})">加入暫存清單</button>
            <a data-route href="/inquiry?product=${encodeURIComponent(p.id)}">
              <button type="button">立即詢價</button>
            </a>
          </div>
        </div>
      `
      )
      .join("");
  } catch (err) {
    grid.innerHTML = `<p style="color:red;">載入產品失敗：${err.message}</p>`;
  }
}

function addToDraft(id, name, price) {
  draftItems.push({ id, name, price });
  renderDraftList();
}

function renderDraftList() {
  const ul = document.getElementById("draft-list");
  if (!draftItems.length) {
    ul.innerHTML = '<li class="muted">尚未加入任何產品</li>';
    return;
  }
  ul.innerHTML = draftItems
    .map((item, idx) => `<li>#${idx + 1} [${item.id}] ${escapeHTML(item.name)} - NT$ ${item.price.toLocaleString()}</li>`)
    .join("");
}

