(function () {
  var formSlot = null, activeFormWrap = null;

  function ensureStyles() {
    if (document.getElementById("brxCatV5Style")) return;
    var st = document.createElement("style");
    st.id = "brxCatV5Style";
    st.textContent = [
      ".brx-cat-hide { display: none !important; }",
      ".brx-cat-form-docked { display: none !important; }",
      "#catListSearchInput { display: none !important; }",
      "#brxCatTopZone { display: flex; flex-direction: column; gap: 10px; width: 100%; margin: 0 0 12px 0; }",
      "#brxCatSearchZone { width: 100%; margin: 0 0 14px 0; }",
      "#brxCatTopZone .brx-cat-filter-strip { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; width: 100%; }",
      "#brxCatTopZone .brx-cat-filter-strip button { padding: 8px 14px !important; border-radius: 12px !important; border: 1px solid var(--brx-border, #E2E8F0) !important; background: var(--brx-surface, #FFFFFF) !important; color: var(--brx-text, #1E293B) !important; font-size: 13.75px !important; font-weight: 600 !important; cursor: pointer; }",
      "#brxCatTopZone .brx-cat-filter-strip button:hover { background: var(--brx-hover, #F1F5F9) !important; border-color: var(--brx-accent, #2563EB) !important; }",
      "#brxCatModalBg { position: fixed; inset: 0; z-index: 1250; background: rgba(15, 23, 42, 0.55); display: none; align-items: center; justify-content: center; padding: 16px; }",
      "#brxCatModalBg.is-open { display: flex; }",
      "#brxCatModalCard { width: min(980px, 100%); max-height: 90vh; display: flex; flex-direction: column; background: var(--brx-surface, #FFFFFF); color: var(--brx-text, #1E293B); border: 1px solid var(--brx-border, #E2E8F0); border-radius: 16px; box-shadow: 0 20px 50px rgba(15, 23, 42, 0.28); overflow: hidden; }",
      "#brxCatModalHdr { display: flex; align-items: center; justify-content: space-between; padding: 14px 20px; border-bottom: 1px solid var(--brx-border, #E2E8F0); background: var(--brx-surface-2, #F8FAFC); }",
      "#brxCatModalTitle { margin: 0; font-size: 18.75px; font-weight: 700; color: var(--brx-text, #1E293B); }",
      "#brxCatModalClose { width: 34px; height: 34px; border: 0; border-radius: 999px; background: transparent; color: var(--brx-muted, #64748B); font-size: 22px; cursor: pointer; }",
      "#brxCatModalBody { padding: 18px 20px; overflow-y: auto; flex: 1; }"
    ].join("\n");
    document.head.appendChild(st);
  }

  function ensureModal() {
    var bg = document.getElementById("brxCatModalBg");
    if (bg) return bg;
    bg = document.createElement("div");
    bg.id = "brxCatModalBg";
    bg.setAttribute("role", "dialog");
    bg.setAttribute("aria-modal", "true");
    bg.innerHTML =
      '<div id="brxCatModalCard">' +
        '<div id="brxCatModalHdr">' +
          '<h3 id="brxCatModalTitle">Add Catalogue</h3>' +
          '<button type="button" id="brxCatModalClose" aria-label="Close">&times;</button>' +
        '</div>' +
        '<div id="brxCatModalBody"></div>' +
      '</div>';
    document.body.appendChild(bg);
    bg.querySelector("#brxCatModalClose").addEventListener("click", closeCatModal);
    bg.addEventListener("click", function (e) { if (e.target === bg) closeCatModal(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeCatModal(); });
    return bg;
  }

  function openCatModal(title) {
    var form = document.getElementById("mainCreateForm");
    if (!form) return;
    var bg = ensureModal();
    var body = bg.querySelector("#brxCatModalBody");
    var t = bg.querySelector("#brxCatModalTitle");
    if (!activeFormWrap) {
      activeFormWrap = form.closest("div.bg-white, div.rounded-2xl, section") || form;
      if (activeFormWrap && activeFormWrap.querySelector("#wsListView")) activeFormWrap = form;
    }
    if (!formSlot && activeFormWrap.parentNode) {
      formSlot = document.createComment("brx-cat-form-slot");
      activeFormWrap.parentNode.insertBefore(formSlot, activeFormWrap);
    }
    activeFormWrap.classList.remove("brx-cat-form-docked", "hidden");
    body.appendChild(activeFormWrap);
    if (t) t.textContent = title || "Add Catalogue";
    bg.classList.add("is-open");
  }

  function closeCatModal() {
    var bg = document.getElementById("brxCatModalBg");
    if (bg) bg.classList.remove("is-open");
    if (activeFormWrap && formSlot && formSlot.parentNode) {
      activeFormWrap.classList.add("brx-cat-form-docked");
      formSlot.parentNode.insertBefore(activeFormWrap, formSlot.nextSibling);
    }
  }

  function hideRowEditText() {
    document.querySelectorAll("#wsListView table td button, #wsListView table td a").forEach(function (el) {
      var t = (el.textContent || "").trim().toLowerCase();
      if (t === "edit" && !el.closest('[role="menu"], .brx-action-menu')) {
        el.classList.add("brx-cat-hide");
      }
    });
  }

  function arrangeMasterOrder() {
    var lv = document.getElementById("wsListView");
    var card = lv && lv.parentNode;
    var searchHost = document.querySelector('[data-brx-gemini-bar="brxCatGeminiSearch"]');
    if (!card || !searchHost) return;

    var topZone = document.getElementById("brxCatTopZone");
    if (!topZone) {
      topZone = document.createElement("div");
      topZone.id = "brxCatTopZone";
    }

    // Grab WHAT'S NEXT? bar (no table inside)
    document.querySelectorAll("div").forEach(function (d) {
      if (topZone.contains(d) || d.querySelector("table") || d.querySelector("#wsListView")) return;
      var t = (d.textContent || "").replace(/\s+/g, " ").trim();
      if (t.indexOf("WHAT'S NEXT?") === 0 && t.length < 220) {
        topZone.appendChild(d);
      }
    });

    // Grab native single filter strip (All (24) ... Out/Low Stock (1))
    document.querySelectorAll("button").forEach(function (b) {
      if (topZone.contains(b)) return;
      var t = (b.textContent || "").replace(/\s+/g, " ").trim();
      if (/^All\s*\(\d+\)$/i.test(t) && b.parentElement && !b.parentElement.querySelector("table")) {
        b.parentElement.classList.add("brx-cat-filter-strip");
        topZone.appendChild(b.parentElement);
      }
    });

    var searchZone = document.getElementById("brxCatSearchZone");
    if (!searchZone) {
      searchZone = document.createElement("div");
      searchZone.id = "brxCatSearchZone";
    }
    searchZone.appendChild(searchHost);

    // Enforce STRICT master.html order at the top of the card:
    //   1st = #brxCatTopZone  (WHAT'S NEXT? + Filter Cards)
    //   2nd = #brxCatSearchZone (ONLY ONE search.html Gemini Bar)
    //   3rd = Registered Catalogues (24) + List/Grid + Full-Width Table
    card.insertBefore(searchZone, card.firstChild);
    if (topZone.children.length > 0) {
      card.insertBefore(topZone, searchZone);
    }
  }

  function syncSearch(q) {
    if (typeof window.filterOwnCatalogues === "function") window.filterOwnCatalogues(q);
    var catInp = document.getElementById("catListSearchInput");
    if (catInp && catInp.value !== q) {
      catInp.value = q;
      catInp.dispatchEvent(new Event("input", { bubbles: true }));
    }
  }

  function init() {
    ensureStyles();
    ensureModal();

    var form = document.getElementById("mainCreateForm");
    if (form && !activeFormWrap) {
      activeFormWrap = form.closest("div.bg-white, div.rounded-2xl, section") || form;
      if (activeFormWrap && activeFormWrap.querySelector("#wsListView")) activeFormWrap = form;
      activeFormWrap.classList.add("brx-cat-form-docked");
    }

    var lv = document.getElementById("wsListView");
    if (lv) lv.classList.remove("hidden", "brx-cat-hide");

    // Sync V5 search.html with #catListSearchInput & filterOwnCatalogues
    var g = document.getElementById("brxCatGeminiSearch");
    if (g && !g.dataset.brxSyncWired) {
      g.dataset.brxSyncWired = "1";
      g.addEventListener("input", function () { syncSearch(g.value); });
    }
    document.addEventListener("brx:search", function (e) {
      if (e.detail && typeof e.detail.query === "string") syncSearch(e.detail.query);
    });

    // Wire + Add Catalogue inside search.html to open Modal
    var searchHost = document.querySelector('[data-brx-gemini-bar="brxCatGeminiSearch"]');
    if (searchHost) {
      var addBtn = searchHost.querySelector('[data-brx-action="add"]');
      if (addBtn && !addBtn.dataset.brxV5Wired) {
        addBtn.dataset.brxV5Wired = "1";
        addBtn.addEventListener("click", function (ev) {
          ev.stopImmediatePropagation();
          var menu = searchHost.querySelector("[data-brx-plus-menu]");
          if (menu) menu.hidden = true;
          openCatModal("Add Catalogue");
        }, true);
      }
    }

    arrangeMasterOrder();
    hideRowEditText();
    // Re-run once after dynamic catalogue_workspace.js finishes injecting WHAT'S NEXT / pills / row Edit buttons
    setTimeout(function () { arrangeMasterOrder(); hideRowEditText(); }, 300);
    setTimeout(function () { arrangeMasterOrder(); hideRowEditText(); }, 900);
  }

  window.BrovexOpenCatModal = openCatModal;
  window.BrovexCloseCatModal = closeCatModal;

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();

/* BRX_V5_FILTER_FIX */
(function () {
  var currentFilter = "all";

  function getFilterKeyFromEl(el) {
    if (!el) return null;
    var t = (el.textContent || "").replace(/\s+/g, " ").trim().toLowerCase();
    if (!t || t.length > 40) return null;
    if (t.indexOf("pos + online") !== -1) return "online";
    if (t.indexOf("pos only") !== -1) return "pos";
    if (t.indexOf("needs price") !== -1) return "price";
    if (t.indexOf("out/low stock") !== -1 || t.indexOf("out of stock") !== -1 || t.indexOf("low stock") !== -1) return "stock";
    if (/^all\s*\(\d+\)$/.test(t) || t === "all") return "all";
    return null;
  }

  function rowMatches(tr, key) {
    var txt = (tr.textContent || "").replace(/\s+/g, " ").toLowerCase();
    if (key === "all") return true;
    if (key === "online") return txt.indexOf("pos + online") !== -1;
    if (key === "pos") return txt.indexOf("pos only") !== -1;
    if (key === "price") return txt.indexOf("needs price") !== -1 || /₹\s*0(\.0+)?\b/.test(txt);
    if (key === "stock") {
      if (txt.indexOf("out of stock") !== -1 || txt.indexOf("low stock") !== -1) return true;
      var tds = tr.querySelectorAll("td");
      // Stock column is index 2 (or 3 if checkbox column exists)
      for (var i = 2; i <= 3 && i < tds.length; i++) {
        var c = (tds[i].textContent || "").trim();
        if (/^\d+$/.test(c) && parseInt(c, 10) <= 5) return true;
      }
      return false;
    }
    return true;
  }

  function applyFilters() {
    var q = ((document.getElementById("brxCatGeminiSearch") || {}).value || "").trim().toLowerCase();
    var rows = document.querySelectorAll("#wsListView table tbody tr");
    rows.forEach(function (tr) {
      if (tr.id && tr.id.indexOf("catThreadRow-") === 0) return;
      if (tr.querySelectorAll("td").length < 3) return;
      var hay = ((tr.getAttribute("data-search") || "") + " " + (tr.textContent || "")).toLowerCase();
      var ok = (!q || hay.indexOf(q) !== -1) && rowMatches(tr, currentFilter);
      if (ok) {
        tr.classList.remove("hidden", "brx-cat-hide");
        tr.style.setProperty("display", "", "important");
      } else {
        tr.style.setProperty("display", "none", "important");
      }
    });
  }

  function paintActive(activeKey) {
    document.querySelectorAll("button, a").forEach(function (el) {
      if (el.closest("#wsListView table") || el.closest("#brxCatModalCard") || el.closest("[data-brx-gemini-bar]")) return;
      var k = getFilterKeyFromEl(el);
      if (!k) return;
      var on = (k === activeKey);
      el.classList.toggle("is-active", on);
      el.style.setProperty("border-color", on ? "var(--brx-accent, #2563EB)" : "", "important");
      el.style.setProperty("background", on ? "var(--brx-accent-soft, #EFF6FF)" : "", "important");
      el.style.setProperty("color", on ? "var(--brx-accent, #2563EB)" : "", "important");
    });
  }

  // Single capture-phase delegator: catches EVERY click on any of the 5 filter buttons regardless of when it rendered
  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest("button, a");
    if (!btn) return;
    if (btn.closest("#wsListView table") || btn.closest("#brxCatModalCard") || btn.closest("[data-brx-gemini-bar]")) return;
    var k = getFilterKeyFromEl(btn);
    if (!k) return;
    ev.preventDefault();
    ev.stopImmediatePropagation();
    currentFilter = k;
    paintActive(k);
    applyFilters();
  }, true);

  function wireSearch() {
    var g = document.getElementById("brxCatGeminiSearch");
    if (g && !g.dataset.brxV5Flt) {
      g.dataset.brxV5Flt = "1";
      g.addEventListener("input", applyFilters);
    }
    paintActive(currentFilter);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", wireSearch);
  else wireSearch();
  setTimeout(wireSearch, 400);
})();
/* BRX_V5_REVEAL */
(function () {
  function revealNow() { document.documentElement.classList.add("brx-ready"); }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { setTimeout(revealNow, 40); });
  } else {
    setTimeout(revealNow, 40);
  }
})();
