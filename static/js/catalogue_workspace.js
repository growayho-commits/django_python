/* Brovex Catalogue Workspace Main JS */

window.onSellOnlineToggle = function(isOnline) {
    const modeInput = document.getElementById('listingModeSelect');
    const hint = document.getElementById('listingModeHint');
    if (modeInput) modeInput.value = isOnline ? 'both' : 'pos_only';
    if (hint) {
        hint.textContent = isOnline
            ? 'Online Marketplace enabled — fill all required details below to submit for approval.'
            : 'Unchecked = POS Only (Minimal fields · Instant Auto-Approved). Tick to expand all online details.';
        hint.className = isOnline
            ? 'text-[11px] text-indigo-700 dark:text-indigo-400 font-semibold'
            : 'text-[11px] text-emerald-700 dark:text-emerald-400 font-semibold';
    }
    if (window.togglePosOnlyForm) window.togglePosOnlyForm(!isOnline);
};
document.addEventListener('DOMContentLoaded', function() {
    if (window.onSellOnlineToggle) window.onSellOnlineToggle(false);
});

window.toggleSmartPlusMenu = function() {
    const m = document.getElementById("smartPlusMenu");
    if (m) m.classList.toggle("hidden");
};
document.addEventListener("click", function(e) {
    const m = document.getElementById("smartPlusMenu");
    if (!m || m.classList.contains("hidden")) return;
    if (!e.target.closest("#smartPlusMenu") && !e.target.closest('button[onclick*="toggleSmartPlusMenu"]')) {
        m.classList.add("hidden");
    }
});
window.focusSmartMode = function(mode) {
    const inp = document.getElementById("smartAddInput");
    if (!inp) return;
    inp.placeholder = mode === "url" ? "Paste https://product-url here..." : "Type or scan 8-14 digit Barcode / GTIN...";
    inp.focus();
};
window.onSmartPhotoSelected = function(fileInp) {
    if (fileInp && fileInp.files && fileInp.files[0]) {
        const badge = document.getElementById("aiStatusBadge");
        if (badge) { badge.classList.remove("hidden"); badge.textContent = "Analyzing photo..."; }
        if (window.runAiCatalogueFill) window.runAiCatalogueFill();
    }
};
window.startSmartVoiceMic = function() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { alert("Speech recognition not supported in this browser; please type instead."); return; }
    const rec = new SR();
    rec.lang = "en-IN";
    rec.onresult = (e) => {
        const txt = e.results[0][0].transcript;
        const inp = document.getElementById("smartAddInput");
        if (inp) inp.value = txt;
        window.smartAddSubmit();
    };
    rec.start();
};
window.smartAddSubmit = function() {
    const inp = document.getElementById("smartAddInput");
    const val = (inp && inp.value || "").trim();
    if (!val) {
        const badge = document.getElementById("aiStatusBadge");
        if (badge) { badge.classList.remove("hidden"); badge.textContent = "Type item, barcode, URL, or tap + for Photo"; }
        return;
    }
    const badge = document.getElementById("aiStatusBadge");
    if (/^https?:\/\//i.test(val)) {
        const u = document.getElementById("extImportUrlInput");
        if (u) u.value = val;
        if (badge) { badge.classList.remove("hidden"); badge.textContent = "Fetching URL..."; }
        if (window.runExternalUrlImport) window.runExternalUrlImport();
        return;
    }
    if (/^\d{8,16}$/.test(val.replace(/[\s-]/g, ""))) {
        const b = document.getElementById("barcodeGtinInput");
        if (b) b.value = val.replace(/[\s-]/g, "");
        if (window.runBarcodeLookup) window.runBarcodeLookup();
        return;
    }
    const v = document.getElementById("voiceCmdInput");
    if (v) v.value = val;
    if (badge) { badge.classList.remove("hidden"); badge.textContent = "Auto-filling from text..."; }
    if (window.runVoiceEntry) window.runVoiceEntry(false);
};

document.addEventListener("DOMContentLoaded", function () {
    const cb = document.getElementById("sellOnlineToggle");
    if (typeof syncHsnRequirement === "function") syncHsnRequirement(!!(cb && cb.checked));
});

function syncHsnRequirement(isOnline) {
    const hsnEl = document.querySelector('input[name="hsn_sac_code"]');
    if (!hsnEl) return;
    hsnEl.required = !!isOnline;
    const catEl = document.getElementById('categorySelect');
    if (catEl) catEl.required = !!isOnline;
    const lbl = hsnEl.closest('div')?.querySelector('label');
    if (lbl) {
        lbl.textContent = isOnline ? '7. HSN / SAC * (Mandatory)' : '7. HSN / SAC (Optional)';
    }
}
document.addEventListener("DOMContentLoaded", function () {
    const cb = document.getElementById("sellOnlineToggle");
    if (!cb) return;
    syncHsnRequirement(cb.checked);
    cb.addEventListener("change", function () {
        syncHsnRequirement(cb.checked);
    });
});

(function () {
    const inp = document.getElementById("smartAddInput");
    const box = document.getElementById("smartSuggestBox");
    if (!inp || !box) return;
    let timer = null;

    function esc(str) {
        return String(str || "").replace(/[&<>"']/g, s => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
    }

    window.selectExistingCatalogue = function (id, title) {
        box.classList.add("hidden");
        const panel = document.getElementById("onboardClonePanel");
        if (panel) {
            panel.classList.remove("hidden");
            const sel = panel.querySelector('select[name="source_catalogue_id"]');
            if (sel && id) {
                let opt = Array.from(sel.options).find(o => String(o.value) === String(id));
                if (!opt) {
                    opt = document.createElement("option");
                    opt.value = String(id);
                    opt.textContent = title || ("Catalogue #" + id);
                    sel.appendChild(opt);
                }
                sel.value = String(id);
            }
            panel.scrollIntoView({ behavior: "smooth", block: "center" });
        }
    };

    inp.addEventListener("input", function () {
        const q = (inp.value || "").trim();
        clearTimeout(timer);
        if (q.length < 2 || q.startsWith("http") || /^\d{8,14}$/.test(q)) {
            box.classList.add("hidden");
            box.innerHTML = "";
            return;
        }
        timer = setTimeout(async () => {
            try {
                const res = await fetch(`/api/v1/catalogs/core_catalogs/api/marketplace-autocomplete/?q=${encodeURIComponent(q)}`);
                const data = await res.json();
                const items = (data.suggestions || []).filter(x => x.kind === "Catalogue");
                let html = "";
                if (items.length) {
                    html += `<div class="px-3 py-1.5 text-[11px] font-bold text-slate-500 dark:text-slate-400 bg-slate-50 dark:bg-slate-800/70">Already in Brovex — tap to Map Existing</div>`;
                    items.forEach(item => {
                        html += `<button type="button" onclick="selectExistingCatalogue(${item.id || 'null'}, '${esc(item.title).replace(/'/g, "\\'")}')" class="w-full text-left px-3 py-2 hover:bg-emerald-50 dark:hover:bg-slate-800 flex items-center justify-between gap-2 border-t border-slate-100 dark:border-slate-800 cursor-pointer">
                            <div class="min-w-0">
                                <div class="font-bold text-slate-900 dark:text-white truncate">${esc(item.title)}</div>
                                <div class="text-[11px] text-slate-500 truncate">${esc(item.sub || "Catalogue")}</div>
                            </div>
                            <span class="shrink-0 px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-300 text-[10px] font-bold">Map</span>
                        </button>`;
                    });
                }
                html += `<button type="button" onclick="document.getElementById('smartSuggestBox').classList.add('hidden'); smartAddSubmit();" class="w-full text-left px-3 py-2 hover:bg-indigo-50 dark:hover:bg-slate-800 text-indigo-700 dark:text-indigo-400 font-bold border-t border-slate-100 dark:border-slate-800 cursor-pointer">+ Add "${esc(q)}" as new item</button>`;
                box.innerHTML = html;
                box.classList.remove("hidden");
            } catch (e) {
                box.classList.add("hidden");
            }
        }, 220);
    });

    document.addEventListener("click", function (e) {
        if (!box.contains(e.target) && e.target !== inp) {
            box.classList.add("hidden");
        }
    });
    inp.addEventListener("keydown", function (e) {
        if (e.key === "Escape") box.classList.add("hidden");
    });
})();

function toggleDeliveryLocField() {
    const sel = document.getElementById("deliveryScopeSelect");
    const wrap = document.getElementById("deliveryLocationsWrap");
    if (!sel || !wrap) return;
    const hide = sel.value === "all_india";
    wrap.style.opacity = hide ? "0.45" : "1";
    const inp = document.getElementById("deliveryLocationsInput");
    if (inp) inp.placeholder = hide ? "Not needed for All Over India" : "e.g. 641001, 641002 or Coimbatore";
}

function loadCatalogueForEdit(btn) {
    const d = btn.dataset;
    const setV = (sel, val) => { const el = document.querySelector(sel); if (el) el.value = val ?? ""; };
    setV('#editCatalogueIdInput', d.id);
    setV('input[name="name"]', d.name);
    setV('input[name="base_price"]', d.price);
    setV('input[name="mrp_price"]', d.mrp);
    setV('select[name="gst_percentage"]', d.gst);
    setV('input[name="initial_stock"]', d.stock);
    setV('input[name="barcode_gtin"]', d.barcode);
    setV('input[name="hsn_sac_code"]', d.hsn);
    setV('select[name="category"]', d.cat);
    setV('input[name="brand_name"]', d.brand);
    setV('input[name="weight_grams"]', d.weight);
    setV('input[name="unit"]', d.unit);
    setV('input[name="min_order_quantity"]', d.moq);
    setV('textarea[name="description"]', d.desc);
    setV('select[name="delivery_scope"]', d.scope || "all_india");
    setV('input[name="delivery_locations_text"]', d.locs);
    toggleDeliveryLocField();

    const isOnline = (d.mode && d.mode !== "pos_only");
    const cb = document.getElementById("sellOnlineToggle");
    if (cb) {
        cb.checked = isOnline;
        cb.dispatchEvent(new Event("change"));
    }
    const subBtn = document.getElementById("mainSubmitBtn");
    if (subBtn) subBtn.textContent = "Update Catalogue";
    const cancelBtn = document.getElementById("cancelEditBtn");
    if (cancelBtn) cancelBtn.classList.remove("hidden");
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function cancelInlineEdit() {
    const idInp = document.getElementById("editCatalogueIdInput");
    if (idInp) idInp.value = "";
    const form = idInp ? idInp.closest("form") : null;
    if (form) form.reset();
    const cb = document.getElementById("sellOnlineToggle");
    if (cb) { cb.checked = false; cb.dispatchEvent(new Event("change")); }
    toggleDeliveryLocField();
    const subBtn = document.getElementById("mainSubmitBtn");
    if (subBtn) subBtn.textContent = "Save POS Item (Instant Approved)";
    const cancelBtn = document.getElementById("cancelEditBtn");
    if (cancelBtn) cancelBtn.classList.add("hidden");
}

document.addEventListener("DOMContentLoaded", toggleDeliveryLocField);

function addVariantRow() {
    const c = document.getElementById("variantsContainer");
    if (!c) return;
    const row = document.createElement("div");
    row.className = "grid grid-cols-3 gap-2";
    row.innerHTML = `<input type="text" name="variant_name[]" placeholder="e.g. 1 Kg Pack / XL" class="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs">
        <input type="number" step="0.01" name="variant_price_adj[]" placeholder="+/- Price (0)" class="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs">
        <input type="number" min="0" name="variant_stock[]" placeholder="Stock" class="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs">`;
    c.appendChild(row);
}

(function () {
    const sInp = document.getElementById("categorySearchInput");
    const hInp = document.getElementById("categorySelect");
    const box = document.getElementById("categorySuggestBox");
    if (!sInp || !hInp || !box) return;
    let t = null;
    sInp.addEventListener("input", function () {
        const q = (sInp.value || "").trim();
        clearTimeout(t);
        if (q.length < 2) { box.classList.add("hidden"); box.innerHTML = ""; return; }
        t = setTimeout(async () => {
            try {
                const res = await fetch(`/api/v1/catalogs/core_catalogs/categories-search/?q=${encodeURIComponent(q)}`);
                const data = await res.json();
                const items = data.results || [];
                if (!items.length) {
                    box.innerHTML = `<div class="px-3 py-2 text-slate-400">No matching category</div>`;
                } else {
                    box.innerHTML = items.map(it => {
                        const label = String(it.name || it.label || "").replace(/[&<>"']/g, s => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
                        return `<button type="button" data-id="${it.id}" data-label="${label}" class="w-full text-left px-3 py-1.5 hover:bg-indigo-50 dark:hover:bg-slate-800 border-b border-slate-100 dark:border-slate-800 cursor-pointer">${label}</button>`;
                    }).join("");
                    box.querySelectorAll("button[data-id]").forEach(b => {
                        b.addEventListener("click", () => {
                            hInp.value = b.dataset.id;
                            sInp.value = b.dataset.label;
                            box.classList.add("hidden");
                        });
                    });
                }
                box.classList.remove("hidden");
            } catch (e) { box.classList.add("hidden"); }
        }, 200);
    });
    document.addEventListener("click", e => {
        if (!box.contains(e.target) && e.target !== sInp) box.classList.add("hidden");
    });
})();

function estNimbusPostFee(weightGrams) {
    const w = Math.max(50, Number(weightGrams || 500));
    if (w <= 500) return 45;
    if (w <= 1000) return 65;
    if (w <= 2000) return 95;
    return 95 + Math.ceil((w - 2000) / 1000) * 30;
}

function recalcSellerPayout() {
    const price = Math.max(0, Number(document.querySelector('input[name="base_price"]')?.value || 0));
    const mrp = Math.max(0, Number(document.querySelector('input[name="mrp_price"]')?.value || 0));
    const weight = Number(document.querySelector('input[name="weight_grams"]')?.value || 500);
    const tMode = document.getElementById("transportModeSelect")?.value || "brovex_nimbuspost_free";
    const payMode = document.getElementById("previewPayMode")?.value || "upi";
    const noGst = !!document.getElementById("previewWithoutGst")?.checked;

    const comm = price * 0.05; // Default 5% Brovex commission (Superuser can override at approval)
    const gw = payMode === "razorpay" ? price * 0.02 : 0;
    const ship = (tMode === "brovex_nimbuspost_free") ? estNimbusPostFee(weight) : 0;
    const feeGst = (comm + gw + ship) * 0.18;
    const tcsTds = noGst ? (price * 0.001) : (price * 0.006); // TCS 0.5% = 0 for Without-GST
    const net = Math.max(0, price - comm - gw - ship - feeGst - tcsTds);

    const fmt = v => "\u20B9" + v.toFixed(2);
    const setT = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
    setT("pvOnlinePrice", fmt(price));
    setT("pvComm", "-" + fmt(comm));
    setT("pvGw", "-" + fmt(gw));
    setT("pvShip", tMode === "brovex_nimbuspost_extra" ? "Cust. Pays" : "-" + fmt(ship));
    setT("pvFeeGst", "-" + fmt(feeGst));
    setT("pvTcs", "-" + fmt(tcsTds));
    setT("pvNetPayout", fmt(net));

    const gstNote = document.getElementById("pvGstNote");
    if (gstNote) {
        gstNote.textContent = noGst ? "(Non-claimable)" : "(ITC Claimable)";
        gstNote.className = noGst ? "text-[10px] text-amber-600 font-bold" : "text-[10px] text-emerald-600 font-bold";
    }
    const warn = document.getElementById("pvMrpWarn");
    if (warn) {
        warn.classList.toggle("hidden", !(mrp > 0 && price > mrp));
    }
}

document.addEventListener("DOMContentLoaded", function () {
    ['input[name="base_price"]', 'input[name="mrp_price"]', 'input[name="weight_grams"]'].forEach(sel => {
        const el = document.querySelector(sel);
        if (el) el.addEventListener("input", recalcSellerPayout);
    });
    const cb = document.getElementById("sellOnlineToggle");
    const syncScopeReq = () => {
        const ds = document.getElementById("deliveryScopeSelect");
        if (ds) ds.required = !!(cb && cb.checked);
    };
    if (cb) { cb.addEventListener("change", syncScopeReq); syncScopeReq(); }
    recalcSellerPayout();
});

let _wsBarcodeQr = null;
function openWsBarcodeScanner() {
    const modal = document.getElementById("wsBarcodeScanModal");
    const msg = document.getElementById("wsBarcodeScanMsg");
    if (!modal) return;
    modal.classList.remove("hidden");
    if (typeof Html5Qrcode === "undefined") {
        if (msg) msg.textContent = "Camera library loading — or use USB scanner / type barcode.";
        return;
    }
    try {
        _wsBarcodeQr = new Html5Qrcode("wsBarcodeReader");
        _wsBarcodeQr.start(
            { facingMode: "environment" },
            { fps: 10, qrbox: { width: 200, height: 120 } },
            (decoded) => {
                const inp = document.getElementById("barcodeGtinInput");
                if (inp) inp.value = (decoded || "").trim();
                closeWsBarcodeScanner();
                if (window.runBarcodeLookup) runBarcodeLookup();
            },
            () => {}
        ).catch(() => {
            if (msg) msg.textContent = "Camera permission denied or unavailable.";
        });
    } catch (e) {
        if (msg) msg.textContent = "Could not start camera scanner.";
    }
}
function closeWsBarcodeScanner() {
    const modal = document.getElementById("wsBarcodeScanModal");
    if (_wsBarcodeQr) {
        _wsBarcodeQr.stop().then(() => { _wsBarcodeQr.clear(); _wsBarcodeQr = null; }).catch(() => { _wsBarcodeQr = null; });
    }
    if (modal) modal.classList.add("hidden");
}

function toggleMktCustomerPreview() {
    const card = document.getElementById("mktCustomerPreviewCard");
    if (!card) return;
    card.classList.toggle("hidden");
    if (!card.classList.contains("hidden")) updateMktCustomerPreview();
}
function updateMktCustomerPreview() {
    const name = document.querySelector('input[name="name"]')?.value?.trim() || "Product Name";
    const brand = document.querySelector('input[name="brand_name"]')?.value?.trim() || "Verified Brand";
    const price = Number(document.querySelector('input[name="base_price"]')?.value || 0);
    const mrp = Number(document.querySelector('input[name="mrp_price"]')?.value || 0);
    const tVal = document.getElementById("transportModeSelect")?.value || "seller_free";
    const scopeSel = document.getElementById("deliveryScopeSelect");
    const scopeTxt = scopeSel ? scopeSel.options[scopeSel.selectedIndex]?.text.split("(")[0].trim() : "All Over India";
    const setT = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
    setT("mcpName", name);
    setT("mcpBrand", brand);
    setT("mcpPrice", "\u20B9" + price.toFixed(2));
    setT("mcpScope", scopeTxt);
    setT("mcpDelivery", tVal === "customer_pickup" ? "Store Pickup" : (tVal === "brovex_nimbuspost_extra" ? "+ Delivery Extra" : "Free Delivery"));
    const mrpEl = document.getElementById("mcpMrp");
    const offEl = document.getElementById("mcpOff");
    if (mrp > price && price > 0) {
        if (mrpEl) mrpEl.textContent = "\u20B9" + mrp.toFixed(2);
        if (offEl) { offEl.textContent = Math.round(((mrp - price) / mrp) * 100) + "% OFF"; offEl.classList.remove("hidden"); }
    } else {
        if (mrpEl) mrpEl.textContent = "";
        if (offEl) offEl.classList.add("hidden");
    }
}
const _origLoadEdit = window.loadCatalogueForEdit;
if (typeof _origLoadEdit === "function") {
    window.loadCatalogueForEdit = function (btn) {
        _origLoadEdit(btn);
        const d = btn.dataset || {};
        const cInp = document.getElementById("categorySearchInput");
        if (cInp) cInp.value = d.catName || "";
        const tSel = document.getElementById("transportModeSelect");
        if (tSel && d.transport) tSel.value = d.transport;
        if (typeof recalcSellerPayout === "function") recalcSellerPayout();
        updateMktCustomerPreview();
    };
}
document.addEventListener("DOMContentLoaded", function () {
    const cb = document.getElementById("sellOnlineToggle");
    const syncCatLabel = () => {
        const isOn = !!(cb && cb.checked);
        const catEl = document.getElementById("categorySelect");
        if (catEl) catEl.required = isOn;
        const lbl = document.getElementById("posCategoryRow")?.querySelector("label");
        if (lbl) lbl.textContent = isOn ? "9. Category * (Mandatory for Marketplace)" : "9. Category (Optional for POS)";
    };
    if (cb) { cb.addEventListener("change", syncCatLabel); syncCatLabel(); }
    ['input[name="name"]', 'input[name="brand_name"]', 'input[name="base_price"]', 'input[name="mrp_price"]'].forEach(sel => {
        const el = document.querySelector(sel);
        if (el) el.addEventListener("input", updateMktCustomerPreview);
    });
});

(function() {
  function initAdvCatalogTable() {
    const tables = document.querySelectorAll("table");
    let target = null;
    for (const t of tables) {
      if ((t.textContent || "").includes("Catalogue & Barcode")) { target = t; break; }
    }
    if (!target || target.dataset.advReady === "1") return;
    target.dataset.advReady = "1";

    const theadRow = target.querySelector("thead tr");
    const tbody = target.querySelector("tbody");
    if (!theadRow || !tbody) return;

    // 1. Create sticky Royal Action Bar right above table
    const bar = document.createElement("div");
    bar.id = "advBulkBar";
    bar.innerHTML =
      '<div style="display:flex;align-items:center;gap:10px;font-weight:800;font-size:14px;">' +
        '<span id="advSelCount">0 selected</span>' +
      '</div>' +
      '<div id="advBarBtns" style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;"></div>';
    target.parentNode.insertBefore(bar, target);

    // 2. Add Select-All checkbox column to thead
    const thChk = document.createElement("th");
    thChk.className = "adv-chk-cell";
    const selectAll = document.createElement("input");
    selectAll.type = "checkbox";
    selectAll.title = "Select all visible catalogues";
    thChk.appendChild(selectAll);
    theadRow.insertBefore(thChk, theadRow.firstChild);

    // Helper: close all open menus
    function closeAllMenus() {
      document.querySelectorAll(".adv-menu.is-open").forEach(m => m.classList.remove("is-open"));
    }

    // Helper: trigger real source action element by label match
    function findAction(srcCell, labelPrefix) {
      const els = srcCell.querySelectorAll("a, button");
      for (const el of els) {
        const txt = (el.textContent || "").trim().toLowerCase();
        if (txt.startsWith(labelPrefix.toLowerCase())) return el;
      }
      return null;
    }

    const rows = Array.from(tbody.querySelectorAll("tr")).filter(r => r.querySelectorAll("td").length >= 4);

    // 3. Transform each row
    rows.forEach((tr) => {
      const chkTd = document.createElement("td");
      chkTd.className = "adv-chk-cell";
      const chk = document.createElement("input");
      chk.type = "checkbox";
      chk.className = "adv-row-chk";
      chk.addEventListener("change", () => {
        tr.classList.toggle("adv-row-selected", chk.checked);
        refreshBar();
      });
      chkTd.appendChild(chk);
      tr.insertBefore(chkTd, tr.firstChild);

      const tds = tr.querySelectorAll("td");
      const actTd = tds[tds.length - 1];
      const srcWrap = document.createElement("div");
      srcWrap.className = "adv-src-actions";
      while (actTd.firstChild) srcWrap.appendChild(actTd.firstChild);
      actTd.appendChild(srcWrap);

      const allActions = Array.from(srcWrap.querySelectorAll("a, button")).filter(el => (el.textContent || "").trim());
      const quickEditEl = findAction(srcWrap, "Quick Edit") || allActions[0];

      const ui = document.createElement("div");
      ui.className = "adv-act-wrap";

      // Primary button: Edit
      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "adv-btn-edit";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closeAllMenus();
        if (quickEditEl) quickEditEl.click();
      });
      ui.appendChild(editBtn);

      // More menu button: ⋮
      const moreBtn = document.createElement("button");
      moreBtn.type = "button";
      moreBtn.className = "adv-btn-more";
      moreBtn.title = "More actions";
      moreBtn.innerHTML = "&#8942;";

      const menu = document.createElement("div");
      menu.className = "adv-menu";
      allActions.forEach((orig) => {
        const lbl = (orig.textContent || "").trim();
        if (orig === quickEditEl) return;
        const mi = document.createElement("button");
        mi.type = "button";
        mi.textContent = lbl;
        mi.addEventListener("click", (e) => {
          e.stopPropagation();
          closeAllMenus();
          orig.click();
        });
        menu.appendChild(mi);
      });

      moreBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closeAllMenus();
        if (window.BrovexActions) {
          const itemTitle = (tr.querySelector("td:nth-child(2)")?.textContent || "Product").trim().split("\n")[0].trim();
          const portalMenu = document.querySelector(".brx-action-menu");
          const portalBd = document.querySelector(".brx-menu-backdrop");
          window.BrovexActions.openMenu(moreBtn, {
            status: "active",
            docType: "catalogue",
            keys: ["view", "send_email", "send_whatsapp", "copy_link"]
          }, (key) => {
            const url = window.location.href;
            const msg = "Brovex Catalogue Item: " + itemTitle + " - " + url;
            if (key === "view" && window.BrovexActions.openDetailDrawer) {
              const cells = Array.from(tr.querySelectorAll("td"));
              const fields = [
                { label: "Product", value: itemTitle },
                { label: "Details", value: (cells[2]?.textContent || "-").trim().replace(/\s+/g, " ") },
                { label: "Price / Stock", value: (cells[3]?.textContent || "-").trim().replace(/\s+/g, " ") }
              ];
              window.BrovexActions.openDetailDrawer({
                title: itemTitle,
                badge: "CATALOGUE",
                subtitle: "Product Overview",
                fields: fields,
                actions: [
                  { label: "Email", onClick: () => { window.location.href = "mailto:?subject=" + encodeURIComponent("Brovex: " + itemTitle) + "&body=" + encodeURIComponent(msg); } },
                  { label: "WhatsApp", primary: true, onClick: () => { window.open("https://wa.me/?text=" + encodeURIComponent(msg), "_blank"); } },
                  { label: "Copy Link", onClick: () => { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).catch(() => {}); window.BrovexActions.showUndoToast("Link copied"); } }
                ]
              });
            } else if (key === "copy_link") {
              if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).catch(() => {});
              window.BrovexActions.showUndoToast("Link copied");
            } else if (key === "send_email") {
              window.location.href = "mailto:?subject=" + encodeURIComponent("Brovex: " + itemTitle) + "&body=" + encodeURIComponent(msg);
            } else if (key === "send_whatsapp") {
              window.open("https://wa.me/?text=" + encodeURIComponent(msg), "_blank");
            }
          });
          // Prepend all existing row actions above Share items (100% Rule #1 safe)
          const pMenu = document.querySelector(".brx-action-menu");
          if (pMenu) {
            const sep = document.createElement("div");
            sep.className = "brx-menu-group-sep";
            const frag = document.createDocumentFragment();
            let hasOrig = false;
            allActions.forEach((orig) => {
              const lbl = (orig.textContent || "").trim();
              if (!lbl || orig === quickEditEl) return;
              hasOrig = true;
              const mi = document.createElement("button");
              mi.type = "button";
              mi.className = "brx-menu-item";
              mi.textContent = lbl;
              mi.addEventListener("click", (ev) => {
                ev.stopPropagation();
                window.BrovexActions.closeMenu();
                orig.click();
              });
              frag.appendChild(mi);
            });
            if (hasOrig) {
              frag.appendChild(sep);
              pMenu.insertBefore(frag, pMenu.firstChild);
            }
          }
        } else {
          const wasOpen = menu.classList.contains("is-open");
          if (!wasOpen) menu.classList.add("is-open");
        }
      });

      ui.appendChild(moreBtn);
      ui.appendChild(menu);
      actTd.appendChild(ui);
    });

    // 4. Refresh sticky Action Bar based on selected checkboxes
    function refreshBar() {
      const selected = rows.filter(r => {
        const c = r.querySelector(".adv-row-chk");
        return c && c.checked;
      });
      const countEl = document.getElementById("advSelCount");
      const btnsEl = document.getElementById("advBarBtns");
      if (!selected.length) {
        bar.classList.remove("is-open");
        selectAll.checked = false;
        return;
      }
      bar.classList.add("is-open");
      countEl.textContent = selected.length + (selected.length === 1 ? " catalogue selected" : " catalogues selected");
      btnsEl.innerHTML = "";

      if (selected.length === 1) {
        const src = selected[0].querySelector(".adv-src-actions");
        if (src) {
          Array.from(src.querySelectorAll("a, button")).forEach((orig, idx) => {
            const lbl = (orig.textContent || "").trim();
            if (!lbl) return;
            const b = document.createElement("button");
            b.type = "button";
            b.className = "adv-bar-btn" + (idx === 0 ? " adv-gold" : "");
            b.textContent = lbl;
            b.addEventListener("click", () => orig.click());
            btnsEl.appendChild(b);
          });
        }
      }

      // Export selected rows to CSV
      const expBtn = document.createElement("button");
      expBtn.type = "button";
      expBtn.className = "adv-bar-btn adv-gold";
      expBtn.textContent = "Export CSV";
      expBtn.addEventListener("click", () => {
        const lines = [["Catalogue", "Price & GST", "Stock", "Mode / Status"].join(",")];
        selected.forEach(r => {
          const cells = r.querySelectorAll("td");
          const vals = [1, 2, 3, 4].map(i => '"' + ((cells[i] && cells[i].innerText) || "").replace(/\s+/g, " ").replace(/"/g, '""').trim() + '"');
          lines.push(vals.join(","));
        });
        const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "brovex_catalogues_selected.csv";
        a.click();
      });
      btnsEl.appendChild(expBtn);

      // Clear selection
      const clrBtn = document.createElement("button");
      clrBtn.type = "button";
      clrBtn.className = "adv-bar-btn";
      clrBtn.textContent = "Clear";
      clrBtn.addEventListener("click", () => {
        rows.forEach(r => {
          const c = r.querySelector(".adv-row-chk");
          if (c) c.checked = false;
          r.classList.remove("adv-row-selected");
        });
        refreshBar();
      });
      btnsEl.appendChild(clrBtn);
    }

    selectAll.addEventListener("change", () => {
      rows.forEach(r => {
        if (r.offsetParent === null) return; // visible rows only
        const c = r.querySelector(".adv-row-chk");
        if (c) c.checked = selectAll.checked;
        r.classList.toggle("adv-row-selected", selectAll.checked);
      });
      refreshBar();
    });

    document.addEventListener("click", closeAllMenus);
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeAllMenus(); });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAdvCatalogTable);
  } else {
    initAdvCatalogTable();
  }
})();

function calcVolWeight() {
  const l = parseFloat(document.getElementById("pkgLenCm")?.value || 0) || 0;
  const w = parseFloat(document.getElementById("pkgWidCm")?.value || 0) || 0;
  const h = parseFloat(document.getElementById("pkgHgtCm")?.value || 0) || 0;
  const vol = (l * w * h) / 5000.0;
  const el = document.getElementById("volWeightBadge");
  if (el) el.textContent = "Vol. Wt: " + vol.toFixed(2) + " kg";
}
function syncQuickActiveUI() {
  const chk = document.querySelector('input[name="is_active"]');
  const btn = document.getElementById("quickActiveStatusBtn");
  if (!btn) return;
  const isAct = chk ? chk.checked : true;
  if (isAct) {
    btn.innerHTML = "Status: Active &#10003;";
    btn.className = "px-3.5 py-2 rounded-xl border-2 border-emerald-500 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 font-extrabold text-xs cursor-pointer transition";
  } else {
    btn.innerHTML = "Status: Inactive &#9208;";
    btn.className = "px-3.5 py-2 rounded-xl border-2 border-amber-500 bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 font-extrabold text-xs cursor-pointer transition";
  }
}
function toggleQuickActiveStatus() {
  const chk = document.querySelector('input[name="is_active"]');
  if (chk) { chk.checked = !chk.checked; }
  syncQuickActiveUI();
}
document.addEventListener("DOMContentLoaded", function() {
  calcVolWeight();
  syncQuickActiveUI();
  const chk = document.querySelector('input[name="is_active"]');
  if (chk) chk.addEventListener("change", syncQuickActiveUI);
  if (sessionStorage.getItem("brovex_add_next") === "1") {
    sessionStorage.removeItem("brovex_add_next");
    const nameEl = document.querySelector('input[name="name"]');
    if (nameEl) { nameEl.focus(); nameEl.scrollIntoView({ behavior: "smooth", block: "center" }); }
  }
});

(function() {
  function validateGs1(raw) {
    const code = (raw || "").replace(/[\s-]+/g, "").trim();
    if (!code) return { ok: true, msg: "" };
    if (!/^\d+$/.test(code)) return { ok: false, msg: "✗ Digits only — genuine manufacturer barcode required" };
    if (![8, 12, 13, 14].includes(code.length)) {
      return { ok: false, msg: "✗ Use GS1 standard: 8, 12, 13, or 14 digits" };
    }
    const digits = code.split("").map(Number);
    const check = digits[digits.length - 1];
    let sum = 0;
    for (let i = digits.length - 2, pos = 0; i >= 0; i--, pos++) {
      sum += digits[i] * (pos % 2 === 0 ? 3 : 1);
    }
    const expected = (10 - (sum % 10)) % 10;
    if (check !== expected) {
      return { ok: false, msg: "✗ Invalid GS1 check digit (expected " + expected + ")" };
    }
    let fmt = "GTIN-" + code.length;
    if (code.length === 8) fmt = "EAN-8";
    else if (code.length === 12) fmt = "UPC-A";
    else if (code.length === 13) fmt = code.startsWith("978") || code.startsWith("979") ? "ISBN-13" : (code.startsWith("890") ? "EAN-13 (India)" : "EAN-13");
    return { ok: true, msg: "✓ Valid " + fmt + " (GS1)" };
  }

  document.addEventListener("DOMContentLoaded", function() {
    const inp = document.getElementById("barcodeGtinInput");
    if (!inp) return;
    let hint = document.getElementById("gs1LiveHint");
    if (!hint) {
      hint = document.createElement("span");
      hint.id = "gs1LiveHint";
      hint.style.cssText = "display:block;font-size:12px;font-weight:700;margin-top:3px;";
      inp.closest("div")?.parentNode?.appendChild(hint) || inp.parentNode.appendChild(hint);
    }
    function refresh() {
      const res = validateGs1(inp.value);
      hint.textContent = res.msg;
      if (!inp.value.trim()) {
        inp.setCustomValidity("");
        hint.style.color = "";
      } else if (res.ok) {
        inp.setCustomValidity("");
        hint.style.color = "#059669";
      } else {
        inp.setCustomValidity(res.msg);
        hint.style.color = "#e11d48";
      }
    }
    inp.addEventListener("input", refresh);
    inp.addEventListener("blur", refresh);
    refresh();
  });
})();

(function() {
  function syncMktBodyClass() {
    const t = document.getElementById("sellOnlineToggle");
    document.body.classList.toggle("brovex-mkt-open", !!(t && t.checked));
  }
  document.addEventListener("DOMContentLoaded", function() {
    syncMktBodyClass();
    const t = document.getElementById("sellOnlineToggle");
    if (t) t.addEventListener("change", syncMktBodyClass);
  });
})();

(function() {
  function getCsrf() {
    const m = document.cookie.match(/csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : (document.querySelector('input[name="csrfmiddlewaretoken"]')?.value || "");
  }

  function openWwModal(initialQuery) {
    let modal = document.getElementById("wwSearchModal");
    if (!modal) {
      modal = document.createElement("div");
      modal.id = "wwSearchModal";
      modal.style.cssText = "position:fixed;inset:0;z-index:1200;background:rgba(15,23,42,0.58);display:flex;align-items:flex-start;justify-content:center;padding:4vh 12px 16px;";
      modal.innerHTML =
        '<div style="width:min(820px,96vw);max-height:88vh;display:flex;flex-direction:column;background:#fff;border-radius:18px;border:1px solid #c7d2fe;box-shadow:0 24px 60px rgba(15,23,42,0.32);overflow:hidden;">' +
          '<div style="display:flex;align-items:center;justify-content:space-between;padding:13px 18px;background:linear-gradient(90deg,#312e81,#4338ca);color:#fff;">' +
            '<div style="font-weight:800;font-size:15.5px;">&#127760; Worldwide GS1 Product Search &amp; Bulk Import</div>' +
            '<button type="button" id="wwCloseBtn" style="background:rgba(255,255,255,0.2);border:none;color:#fff;font-weight:800;font-size:16px;padding:2px 10px;border-radius:8px;cursor:pointer;">&times;</button>' +
          '</div>' +
          '<div style="display:flex;gap:8px;padding:11px 16px;border-bottom:1px solid #e2e8f0;background:#f8faff;">' +
            '<input id="wwQueryInp" type="text" placeholder="Search e.g. Britannia Good Day, Maggi, Tata Salt, Colgate..." style="flex:1;padding:8px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:14.5px;font-weight:600;color:#0f172a;">' +
            '<button type="button" id="wwGoBtn" style="padding:8px 16px;border-radius:10px;border:none;background:#4338ca;color:#fff;font-weight:800;font-size:14px;cursor:pointer;">Search</button>' +
          '</div>' +
          '<div id="wwResultsBox" style="padding:10px 16px;overflow-y:auto;flex:1;min-height:150px;font-size:13.5px;color:#334155;">Type a product name and click Search to find verified GS1 manufacturer barcode products.</div>' +
        '</div>';
      document.body.appendChild(modal);
      document.getElementById("wwCloseBtn").onclick = () => { modal.remove(); if (window.__wwAddedAny) window.location.reload(); };
      modal.onclick = (e) => { if (e.target === modal) { modal.remove(); if (window.__wwAddedAny) window.location.reload(); } };
      document.getElementById("wwGoBtn").onclick = runWwSearch;
      document.getElementById("wwQueryInp").onkeydown = (e) => { if (e.key === "Enter") { e.preventDefault(); runWwSearch(); } };
    }
    const inp = document.getElementById("wwQueryInp");
    if (initialQuery) inp.value = initialQuery;
    inp.focus();
    if (inp.value.trim().length >= 2) runWwSearch();
  }

  async function runWwSearch() {
    const q = (document.getElementById("wwQueryInp")?.value || "").trim();
    const box = document.getElementById("wwResultsBox");
    if (q.length < 2) { box.textContent = "Please enter at least 2 characters."; return; }
    box.innerHTML = '<div style="padding:20px;text-align:center;font-weight:700;color:#4338ca;">Searching India &amp; Global GS1 registries...</div>';
    try {
      const resp = await fetch("/api/v1/catalogs/core_catalogs/worldwide-search/?q=" + encodeURIComponent(q));
      const data = await resp.json();
      const list = data.results || [];
      if (!list.length) {
        box.innerHTML = '<div style="padding:20px;text-align:center;color:#64748b;">No verified GS1 barcode matches found. Try another keyword.</div>';
        return;
      }

      const bar = document.createElement("div");
      bar.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;position:sticky;top:0;background:#fff;padding:6px 0 8px 0;z-index:2;border-bottom:1px solid #e2e8f0;";
      bar.innerHTML =
        '<label style="display:inline-flex;align-items:center;gap:6px;font-weight:800;color:#312e81;font-size:13px;cursor:pointer;">' +
          '<input id="wwSelectAll" type="checkbox" style="width:16px;height:16px;accent-color:#4338ca;"> Select All (' + list.length + ')' +
        '</label>' +
        '<div style="display:flex;align-items:center;gap:6px;">' +
          '<input id="wwSubFilter" type="text" placeholder="Filter flavor / weight..." style="padding:4px 9px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;width:165px;">' +
          '<button type="button" id="wwBulkImportBtn" disabled style="padding:5px 12px;border-radius:8px;border:none;background:#4338ca;color:#fff;font-weight:800;font-size:12.5px;cursor:pointer;opacity:0.5;">Import Selected (0)</button>' +
        '</div>';

      box.innerHTML = "";
      box.appendChild(bar);
      const subList = document.createElement("div");
      box.appendChild(subList);

      const selectedMap = new Map();
      function updateBulkBtn() {
        const b = document.getElementById("wwBulkImportBtn");
        if (!b) return;
        b.textContent = "Import Selected (" + selectedMap.size + ")";
        b.disabled = selectedMap.size === 0;
        b.style.opacity = selectedMap.size === 0 ? "0.5" : "1";
      }

      list.forEach((item, idx) => {
        const row = document.createElement("div");
        row.style.cssText = "display:flex;align-items:center;gap:10px;padding:9px;border:1px solid #e2e8f0;border-radius:12px;margin-bottom:7px;background:#fff;";
        const chk = document.createElement("input");
        chk.type = "checkbox";
        chk.className = "ww-item-chk";
        chk.dataset.idx = String(idx);
        chk.style.cssText = "width:17px;height:17px;accent-color:#4338ca;cursor:pointer;flex-shrink:0;";
        chk.onchange = () => {
          if (chk.checked) selectedMap.set(item.barcode_gtin, item);
          else selectedMap.delete(item.barcode_gtin);
          updateBulkBtn();
        };
        row.appendChild(chk);

        const img = document.createElement("div");
        img.innerHTML = item.thumb_url
          ? '<img src="' + item.thumb_url + '" style="width:44px;height:44px;object-fit:contain;border-radius:8px;border:1px solid #e2e8f0;background:#f8fafc;">'
          : '<div style="width:44px;height:44px;border-radius:8px;background:#eef2ff;display:flex;align-items:center;justify-content:center;font-weight:800;color:#4338ca;font-size:11px;">GS1</div>';
        row.appendChild(img);

        const info = document.createElement("div");
        info.style.cssText = "flex:1;min-width:0;";
        info.innerHTML =
          '<div style="font-weight:800;color:#1e1b4b;font-size:13.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">' + (item.name || "") + '</div>' +
          '<div style="font-size:12px;color:#475569;margin-top:2px;">' +
            '<b>' + (item.brand || "Standard") + '</b>' + (item.quantity ? ' · ' + item.quantity : '') +
            ' · <span style="font-family:monospace;color:#059669;font-weight:700;">' + item.barcode_gtin + '</span> (' + item.format + (item.country ? ' · ' + item.country : '') + ')' +
          '</div>';
        row.appendChild(info);

        const actWrap = document.createElement("div");
        actWrap.style.cssText = "display:flex;align-items:center;gap:5px;flex-shrink:0;";

        const infoLink = document.createElement("a");
        infoLink.href = "https://in.openfoodfacts.org/product/" + encodeURIComponent(item.barcode_gtin);
        infoLink.target = "_blank";
        infoLink.rel = "noopener noreferrer";
        infoLink.textContent = "Info ↗";
        infoLink.title = "View full attributes, ingredients & nutrition";
        infoLink.style.cssText = "padding:5px 9px;border-radius:8px;border:1px solid #c7d2fe;background:#eef2ff;color:#312e81;font-weight:800;font-size:12px;text-decoration:none;white-space:nowrap;";
        actWrap.appendChild(infoLink);

        const addBtn = document.createElement("button");
        addBtn.type = "button";
        addBtn.textContent = "+ Add";
        addBtn.title = "1-click add directly to your catalogues";
        addBtn.style.cssText = "padding:5px 11px;border-radius:8px;border:none;background:#4338ca;color:#fff;font-weight:800;font-size:12.5px;cursor:pointer;white-space:nowrap;";
        addBtn.onclick = async () => {
          addBtn.disabled = true;
          addBtn.textContent = "...";
          try {
            const r = await fetch("/api/v1/catalogs/core_catalogs/worldwide-bulk-import/", {
              method: "POST",
              headers: { "Content-Type": "application/json", "X-CSRFToken": getCsrf() },
              body: JSON.stringify({ items: [item] }),
            });
            const res = await r.json();
            if (res.ok) {
              window.__wwAddedAny = true;
              addBtn.textContent = res.created > 0 ? "✓ Added" : "✓ Exists";
              addBtn.style.background = "#059669";
            } else {
              addBtn.disabled = false;
              addBtn.textContent = "+ Add";
              alert(res.error || "Could not add.");
            }
          } catch (e) {
            addBtn.disabled = false;
            addBtn.textContent = "+ Add";
          }
        };
        actWrap.appendChild(addBtn);

        const useBtn = document.createElement("button");
        useBtn.type = "button";
        useBtn.textContent = "Use";
        useBtn.title = "Fill into form to set price/stock now";
        useBtn.style.cssText = "padding:5px 10px;border-radius:8px;border:1px solid #059669;background:#ecfdf5;color:#065f46;font-weight:800;font-size:12px;cursor:pointer;white-space:nowrap;";
        useBtn.onclick = () => fillFormFromWw(item);
        actWrap.appendChild(useBtn);

        row.appendChild(actWrap);
        subList.appendChild(row);
      });

      document.getElementById("wwSubFilter").oninput = function() {
        const ft = this.value.trim().toLowerCase();
        Array.from(subList.children).forEach(r => {
          r.style.display = (!ft || r.innerText.toLowerCase().includes(ft)) ? "flex" : "none";
        });
      };

      document.getElementById("wwSelectAll").onchange = function() {
        const checked = this.checked;
        Array.from(subList.children).forEach((r, i) => {
          if (r.style.display === "none") return;
          const c = r.querySelector(".ww-item-chk");
          if (c) {
            c.checked = checked;
            const it = list[i];
            if (checked) selectedMap.set(it.barcode_gtin, it);
            else selectedMap.delete(it.barcode_gtin);
          }
        });
        updateBulkBtn();
      };

      document.getElementById("wwBulkImportBtn").onclick = async function() {
        const items = Array.from(selectedMap.values());
        if (!items.length) return;
        this.disabled = true;
        this.textContent = "Importing...";
        try {
          const r = await fetch("/api/v1/catalogs/core_catalogs/worldwide-bulk-import/", {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-CSRFToken": getCsrf() },
            body: JSON.stringify({ items }),
          });
          const res = await r.json();
          if (res.ok) {
            alert(res.message || "Imported successfully!");
            window.location.reload();
          } else {
            alert(res.error || "Import failed.");
            updateBulkBtn();
          }
        } catch (err) {
          alert("Network error during bulk import.");
          updateBulkBtn();
        }
      };
    } catch (e) {
      box.innerHTML = '<div style="padding:20px;text-align:center;color:#e11d48;">Search failed. Please try again.</div>';
    }
  }

  function fillFormFromWw(item) {
    const setVal = (sel, val) => { const el = document.querySelector(sel); if (el && val) { el.value = val; el.dispatchEvent(new Event("input", { bubbles: true })); } };
    setVal('input[name="name"]', item.name);
    setVal('#barcodeGtinInput', item.barcode_gtin);
    setVal('input[name="brand_name"]', item.brand);
    if (item.description) setVal('textarea[name="description"]', item.description);
    if (item.image_url) {
      const urlsEl = document.querySelector('textarea[name="media_urls"]');
      if (urlsEl) { urlsEl.value = item.image_url; urlsEl.dispatchEvent(new Event("input", { bubbles: true })); }
    }
    const m = (item.quantity || "").match(/([0-9.]+)\s*(kg|g|gm|ml|l)/i);
    if (m) {
      let wt = parseFloat(m[1]);
      const u = m[2].toLowerCase();
      if (u === "kg" || u === "l") wt = Math.round(wt * 1000);
      setVal('input[name="weight_grams"]', String(Math.round(wt)));
    }
    document.getElementById("wwSearchModal")?.remove();
    const priceEl = document.querySelector('input[name="base_price"]');
    if (priceEl) { priceEl.focus(); priceEl.scrollIntoView({ behavior: "smooth", block: "center" }); }
  }

  document.addEventListener("DOMContentLoaded", function() {
    if (document.getElementById("wwSearchTriggerBtn")) return;
    const smartInp = document.getElementById("smartAddInput");
    const anchor = smartInp ? smartInp.closest("div") : document.querySelector('input[name="name"]')?.parentNode;
    if (!anchor) return;
    const btn = document.createElement("button");
    btn.id = "wwSearchTriggerBtn";
    btn.type = "button";
    btn.innerHTML = "&#127760; Worldwide";
    btn.title = "Search & bulk-import worldwide verified GS1 barcode products";
    btn.style.cssText = "padding:6px 12px;border-radius:9999px;border:1px solid #6366f1;background:#eef2ff;color:#312e81;font-weight:800;font-size:12.5px;cursor:pointer;white-space:nowrap;flex-shrink:0;margin-left:6px;";
    btn.onclick = () => openWwModal(smartInp ? smartInp.value.trim() : "");
    anchor.appendChild(btn);
  });
})();
