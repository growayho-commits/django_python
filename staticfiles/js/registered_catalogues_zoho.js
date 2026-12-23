/* Brovex Registered Catalogues — Zoho Books–Grade Polish Layer (SoC Module)
 * Adds non-destructively (zero change to existing Edit / More / Bulk / Search / Grid):
 *   1. Indian Rupee comma formatting (₹3,25,000.00) with tabular-nums
 *   2. Row health pills ("Needs Price", "Out of Stock", "Low Stock")
 *   3. Smart "WHAT'S NEXT?" action strip (clickable filters + Hygiene Queue link)
 *   4. Quick Filter Chips (All, POS + Online, POS Only, Needs Price, Low/Out Stock)
 *   5. Quick Sort Dropdown (Default, Price ↑↓, Stock ↑↓, Name A–Z)
 */
(function () {
  if (window.__brxZohoCatListInit) return;
  window.__brxZohoCatListInit = true;

  function formatINR(num) {
    return "₹" + Number(num).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }

  function findCatalogueTable() {
    const headings = Array.from(document.querySelectorAll("h1, h2, h3, h4"));
    const targetH = headings.find(function (h) {
      return /Registered Catalogues/i.test(h.textContent || "");
    });
    if (!targetH) return null;
    // Walk up briefly to locate the surrounding container and its table
    let box = targetH.parentElement;
    for (let i = 0; i < 6 && box; i++) {
      const tbl = box.querySelector("table");
      if (tbl && tbl.querySelector("tbody tr")) return { heading: targetH, table: tbl };
      box = box.parentElement;
    }
    return null;
  }

  function init() {
    const found = findCatalogueTable();
    if (!found) return;
    const tbl = found.table;
    const tbody = tbl.querySelector("tbody");
    if (!tbody || tbody.dataset.brxZohoDone === "1") return;
    tbody.dataset.brxZohoDone = "1";

    // Only real data rows (exclude expandable thread rows)
    const rows = Array.from(tbody.querySelectorAll("tr")).filter(function (tr) {
      return !String(tr.id || "").startsWith("catThreadRow") && tr.querySelectorAll("td").length >= 5;
    });
    if (!rows.length) return;

    let countOnline = 0;
    let countPosOnly = 0;
    let countZeroPrice = 0;
    let countLowStock = 0;

    const rowMeta = rows.map(function (tr, idx) {
      const tds = tr.querySelectorAll("td");
      // Detect columns safely (checkbox col may be index 0)
      const nameTd = tds[1] || tds[0];
      const priceTd = tds[2];
      const stockTd = tds[3];
      const statusTd = tds[4];

      const nameText = (nameTd.textContent || "").trim().toLowerCase();
      const statusText = (statusTd.textContent || "").toLowerCase();
      const isOnline = statusText.includes("online");
      const isPosOnly = statusText.includes("pos only");

      // Parse price & format to en-IN
      let priceVal = 0;
      const priceRaw = (priceTd.textContent || "").replace(/,/g, "");
      const pm = priceRaw.match(/₹\s*([0-9]+(?:\.[0-9]+)?)/);
      if (pm) {
        priceVal = parseFloat(pm[1]) || 0;
        const formatted = formatINR(priceVal);
        // Replace only text node inside price element so GST line stays intact
        const walker = document.createTreeWalker(priceTd, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
          if (/₹\s*[0-9]+(?:\.[0-9]+)?/.test(node.nodeValue || "")) {
            node.nodeValue = node.nodeValue.replace(/₹\s*[0-9,]+(?:\.[0-9]+)?/, formatted);
            break;
          }
        }
      }
      priceTd.style.fontVariantNumeric = "tabular-nums";

      // Parse stock number
      const sm = (stockTd.textContent || "").trim().match(/(-?\d+)/);
      const stockVal = sm ? parseInt(sm[1], 10) : 0;
      stockTd.style.fontVariantNumeric = "tabular-nums";

      // Row health pills
      const isZeroPrice = priceVal <= 0;
      const isOutOfStock = stockVal <= 0;
      const isLowStock = stockVal > 0 && stockVal <= 5;

      if (isZeroPrice) {
        const pill = document.createElement("div");
        pill.style.cssText =
          "display:inline-block;margin-top:3px;padding:1px 7px;border-radius:9999px;" +
          "background:#fef3c7;color:#92400e;font-size:10.5px;font-weight:800;";
        pill.textContent = "Needs Price";
        priceTd.appendChild(pill);
      }
      if (isOutOfStock || isLowStock) {
        const spill = document.createElement("div");
        spill.style.cssText =
          "display:inline-block;margin-top:3px;padding:1px 7px;border-radius:9999px;font-size:10.5px;font-weight:800;" +
          (isOutOfStock
            ? "background:#fee2e2;color:#991b1b;"
            : "background:#fef3c7;color:#92400e;");
        spill.textContent = isOutOfStock ? "Out of Stock" : "Low Stock";
        stockTd.appendChild(spill);
      }

      if (isOnline) countOnline++;
      if (isPosOnly) countPosOnly++;
      if (isZeroPrice) countZeroPrice++;
      if (isOutOfStock || isLowStock) countLowStock++;

      // Pair with optional expandable thread row right after it
      const nextEl = tr.nextElementSibling;
      const threadRow = nextEl && String(nextEl.id || "").startsWith("catThreadRow") ? nextEl : null;

      return {
        tr: tr,
        threadRow: threadRow,
        origIdx: idx,
        name: nameText,
        price: priceVal,
        stock: stockVal,
        isOnline: isOnline,
        isPosOnly: isPosOnly,
        isZeroPrice: isZeroPrice,
        isLowOrOut: isOutOfStock || isLowStock,
      };
    });

    // Build clean Zoho Books–style Toolbar (What's Next + Filter Chips + Sort)
    const wrap = document.createElement("div");
    wrap.id = "brxZohoToolbar";
    wrap.style.cssText = "display:flex;flex-direction:column;gap:8px;margin:8px 0 10px 0;";

    // 1. Smart "WHAT'S NEXT?" Strip (shown only when actionable items exist)
    if (countZeroPrice > 0 || countLowStock > 0) {
      const strip = document.createElement("div");
      strip.style.cssText =
        "display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;" +
        "padding:8px 12px;border-radius:10px;border:1px solid #fde68a;background:#fffbeb;color:#78350f;font-size:12px;";
      const parts = [];
      if (countZeroPrice > 0) {
        parts.push('<button type="button" data-quick-filter="zero_price" style="background:none;border:none;padding:0;color:#b45309;font-weight:800;text-decoration:underline;cursor:pointer;">' +
          countZeroPrice + ' item(s) need price (₹0.00)</button>');
      }
      if (countLowStock > 0) {
        parts.push('<button type="button" data-quick-filter="low_stock" style="background:none;border:none;padding:0;color:#b91c1c;font-weight:800;text-decoration:underline;cursor:pointer;">' +
          countLowStock + ' item(s) out/low stock</button>');
      }
      strip.innerHTML =
        '<div><strong style="letter-spacing:0.03em;margin-right:8px;">WHAT\'S NEXT?</strong>' + parts.join(" &nbsp;&middot;&nbsp; ") + '</div>' +
        '<a href="/api/v1/catalogs/core_catalogs/hygiene/" style="padding:3px 10px;border-radius:8px;background:#1e3a8a;color:#fff;font-weight:800;font-size:11px;text-decoration:none;white-space:nowrap;">Check Duplicates / GS1 Queue</a>';
      wrap.appendChild(strip);
    }

    // 2. Quick Filter Chips + Sort Dropdown
    const bar = document.createElement("div");
    bar.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;";

    const chips = document.createElement("div");
    chips.style.cssText = "display:flex;flex-wrap:wrap;gap:6px;align-items:center;";

    const defs = [
      { key: "all", label: "All (" + rows.length + ")" },
      { key: "online", label: "POS + Online (" + countOnline + ")" },
      { key: "pos_only", label: "POS Only (" + countPosOnly + ")" },
      { key: "zero_price", label: "Needs Price (" + countZeroPrice + ")" },
      { key: "low_stock", label: "Out/Low Stock (" + countLowStock + ")" },
    ];

    let activeFilter = "all";
    function styleChips() {
      chips.querySelectorAll("button").forEach(function (b) {
        const active = b.dataset.filter === activeFilter;
        b.style.cssText =
          "padding:4px 10px;border-radius:9999px;font-size:11.5px;font-weight:800;cursor:pointer;white-space:nowrap;" +
          (active
            ? "background:#1e3a8a;color:#fff;border:1px solid #1e3a8a;"
            : "background:#f1f5f9;color:#334155;border:1px solid #cbd5e1;");
      });
    }

    function applyFilter() {
      rowMeta.forEach(function (m) {
        let show = true;
        if (activeFilter === "online") show = m.isOnline;
        else if (activeFilter === "pos_only") show = m.isPosOnly;
        else if (activeFilter === "zero_price") show = m.isZeroPrice;
        else if (activeFilter === "low_stock") show = m.isLowOrOut;
        m.tr.style.display = show ? "" : "none";
        if (!show && m.threadRow) m.threadRow.style.display = "none";
      });
      styleChips();
    }

    defs.forEach(function (d) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.dataset.filter = d.key;
      btn.textContent = d.label;
      btn.onclick = function () {
        activeFilter = d.key;
        applyFilter();
      };
      chips.appendChild(btn);
    });

    wrap.querySelectorAll("[data-quick-filter]").forEach(function (el) {
      el.onclick = function () {
        activeFilter = el.getAttribute("data-quick-filter");
        applyFilter();
      };
    });

    const sortSel = document.createElement("select");
    sortSel.setAttribute("aria-label", "Sort catalogues");
    sortSel.style.cssText =
      "padding:4px 10px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;" +
      "color:#0f172a;font-size:12px;font-weight:700;cursor:pointer;";
    sortSel.innerHTML =
      '<option value="default">Sort: Default</option>' +
      '<option value="price_asc">Price: Low &rarr; High</option>' +
      '<option value="price_desc">Price: High &rarr; Low</option>' +
      '<option value="stock_asc">Stock: Low &rarr; High</option>' +
      '<option value="name_asc">Name: A &rarr; Z</option>';

    sortSel.onchange = function () {
      const mode = sortSel.value;
      const sorted = rowMeta.slice().sort(function (a, b) {
        if (mode === "price_asc") return a.price - b.price;
        if (mode === "price_desc") return b.price - a.price;
        if (mode === "stock_asc") return a.stock - b.stock;
        if (mode === "name_asc") return a.name.localeCompare(b.name);
        return a.origIdx - b.origIdx;
      });
      sorted.forEach(function (m) {
        tbody.appendChild(m.tr);
        if (m.threadRow) tbody.appendChild(m.threadRow);
      });
    };

    bar.appendChild(chips);
    bar.appendChild(sortSel);
    wrap.appendChild(bar);
    styleChips();

    // Place cleanly right before the table's scroll wrapper
    const tableWrap = tbl.parentElement;
    if (tableWrap && tableWrap.parentElement) {
      const _topSlot = document.getElementById("brxMasterTopSlot");
    if (_topSlot) { _topSlot.innerHTML = ""; _topSlot.appendChild(wrap); }
    else { tableWrap.parentElement.insertBefore(wrap, tableWrap); }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { setTimeout(init, 200); });
  } else {
    setTimeout(init, 200);
  }
})();

/* Gemini-style Smart Entry Bar Toggle: empty -> Mic | typing -> Up-Arrow */
(function brxGeminiBarToggle() {
  function bind() {
    const inp = document.getElementById("smartAddInput");
    const sub = document.getElementById("smartSubmitBtn");
    if (!inp || !sub || inp.dataset.brxGemBound === "1") return;
    inp.dataset.brxGemBound = "1";
    const mic = sub.previousElementSibling;
    function sync() {
      const hasText = (inp.value || "").trim().length > 0;
      sub.style.display = hasText ? "flex" : "none";
      if (mic && mic.tagName === "BUTTON") {
        mic.style.display = "flex";
      }
    }
    inp.addEventListener("input", sync);
    inp.addEventListener("change", sync);
    inp.addEventListener("keyup", sync);
    inp.form && inp.form.addEventListener("reset", function () { setTimeout(sync, 20); });
    const origClear = sub.onclick;
    sub.addEventListener("click", function () { setTimeout(sync, 120); });
    sync();
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
  setTimeout(bind, 300);
})();
