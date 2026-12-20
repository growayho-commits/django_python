(function () {
  var formSlot = null;
  var activeFormWrap = null;

  function ensureStyles() {
    if (document.getElementById("brxCatV5Style")) return;
    var st = document.createElement("style");
    st.id = "brxCatV5Style";
    st.textContent = [
      ".brx-cat-hide { display: none !important; }",
      ".brx-cat-form-docked { display: none !important; }",
      "#brxCatTopArea { display: flex; flex-direction: column; gap: 10px; margin-bottom: 12px; width: 100%; }",
      "#brxCatTopArea .brx-cat-whatsnext { width: 100%; border-radius: 12px; }",
      "#brxCatTopArea .brx-cat-filter-strip { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; width: 100%; }",
      "#brxCatTopArea .brx-cat-filter-strip button { padding: 8px 14px !important; border-radius: 12px !important; border: 1px solid var(--brx-border, #E2E8F0) !important; background: var(--brx-surface, #FFFFFF) !important; color: var(--brx-text, #1E293B) !important; font-size: 13.75px !important; font-weight: 600 !important; cursor: pointer; }",
      "#brxCatTopArea .brx-cat-filter-strip button:hover { background: var(--brx-hover, #F1F5F9) !important; border-color: var(--brx-accent, #2563EB) !important; }",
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

  function safeHideOnly(el) {
    if (!el || el.id === "wsListView" || el.tagName === "TABLE") return;
    if (el.querySelector && (el.querySelector("table") || el.querySelector("#wsListView") || el.querySelector("#brxCatGeminiSearch"))) return;
    el.classList.add("brx-cat-hide");
  }

  function init() {
    ensureStyles();
    ensureModal();

    // 1. Dock Add Catalogue form into popup (listing shows immediately 100% full-width)
    var form = document.getElementById("mainCreateForm");
    if (form && !activeFormWrap) {
      activeFormWrap = form.closest("div.bg-white, div.rounded-2xl, section") || form;
      if (activeFormWrap && activeFormWrap.querySelector("#wsListView")) activeFormWrap = form;
      activeFormWrap.classList.add("brx-cat-form-docked");
    }

    // 2. Always keep #wsListView visible
    var lv = document.getElementById("wsListView");
    if (lv) lv.classList.remove("hidden", "brx-cat-hide");

    // 3. Remove any older duplicate smart card strip
    var oldStrip = document.getElementById("brxCatSmartCards");
    if (oldStrip) oldStrip.remove();

    // 4. Create single TOP area above search.html containing:
    //    (a) WHAT'S NEXT? + Check Duplicates / GS1 Queue
    //    (b) Single native filter strip (All 24 / POS + Online 21 / POS Only 3 / Needs Price 1 / Out/Low Stock 1)
    var searchHost = document.querySelector('[data-brx-gemini-bar="brxCatGeminiSearch"]');
    if (searchHost && !document.getElementById("brxCatTopArea")) {
      var topArea = document.createElement("div");
      topArea.id = "brxCatTopArea";

      // Find WHAT'S NEXT? bar (closest small div containing that text, no table)
      var whatsNextEl = null;
      document.querySelectorAll("div").forEach(function (d) {
        if (whatsNextEl) return;
        if (d.querySelector("table") || d.querySelector("#wsListView")) return;
        var t = (d.textContent || "").replace(/\s+/g, " ").trim();
        if (t.indexOf("WHAT'S NEXT?") !== -1 && t.length < 220) whatsNextEl = d;
      });
      if (whatsNextEl) {
        whatsNextEl.classList.add("brx-cat-whatsnext");
        topArea.appendChild(whatsNextEl);
      }

      // Find the SINGLE native filter button row (All (24) ... Out/Low Stock (1))
      var filterRow = null;
      document.querySelectorAll("button").forEach(function (b) {
        if (filterRow) return;
        var t = (b.textContent || "").replace(/\s+/g, " ").trim();
        if (/^All\s*\(\d+\)$/i.test(t) && b.parentElement && !b.parentElement.querySelector("table")) {
          filterRow = b.parentElement;
        }
      });
      if (filterRow) {
        filterRow.classList.add("brx-cat-filter-strip");
        topArea.appendChild(filterRow);
      }

      if (topArea.children.length > 0) {
        var anchor = searchHost.parentNode;
        anchor.parentNode.insertBefore(topArea, anchor);
      }
    }

    // 5. Hide ONLY duplicate old search input (never any container with a table!)
    document.querySelectorAll('#lvPosSearchInput, input[placeholder*="Search your catalogues" i]').forEach(function (inp) {
      if (inp.id === "brxCatGeminiSearch" || inp.closest("[data-brx-gemini-bar]")) return;
      safeHideOnly(inp);
    });

    // 6. Hide redundant inline "Edit" text button next to ⋮ in table rows
    document.querySelectorAll("#wsListView table td button, #wsListView table td a").forEach(function (el) {
      var t = (el.textContent || "").trim().toLowerCase();
      if (t === "edit" && !el.closest('[role="menu"], .brx-action-menu')) {
        safeHideOnly(el);
      }
    });

    // 7. Wire + Add Catalogue inside search.html to open Modal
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
  }

  window.BrovexOpenCatModal = openCatModal;
  window.BrovexCloseCatModal = closeCatModal;

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
