(function () {
  var formSlot = null, activeFormWrap = null;

  function ensureStyles() {
    if (document.getElementById("brxCatV5Style")) return;
    var st = document.createElement("style");
    st.id = "brxCatV5Style";
    st.textContent = [
      ".brx-cat-form-docked { display: none !important; }",
      "#catListSearchInput { display: none !important; }",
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

  function init() {
    ensureStyles();
    ensureModal();

    // 1. Dock Add Catalogue form into popup modal (listing stays 100% full-width!)
    var form = document.getElementById("mainCreateForm");
    if (form && !activeFormWrap) {
      activeFormWrap = form.closest("div.bg-white, div.rounded-2xl, section") || form;
      if (activeFormWrap && activeFormWrap.querySelector("#wsListView")) activeFormWrap = form;
      activeFormWrap.classList.add("brx-cat-form-docked");
    }

    // 2. Sync V5 search.html with existing filterOwnCatalogues()
    var g = document.getElementById("brxCatGeminiSearch");
    if (g && !g.dataset.brxSyncWired) {
      g.dataset.brxSyncWired = "1";
      g.addEventListener("input", function () {
        if (typeof window.filterOwnCatalogues === "function") window.filterOwnCatalogues(g.value);
      });
    }
    document.addEventListener("brx:search", function (e) {
      if (e.detail && typeof e.detail.query === "string" && typeof window.filterOwnCatalogues === "function") {
        window.filterOwnCatalogues(e.detail.query);
      }
    });

    // 3. Wire + Add Catalogue inside search.html to open Modal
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

    // 4. Immediately reveal page cleanly (zero jump, zero fight with registered_catalogues_zoho.js!)
    document.documentElement.classList.add("brx-ready");
  }

  window.BrovexOpenCatModal = openCatModal;
  window.BrovexCloseCatModal = closeCatModal;

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
