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
      "#brxCatSmartCards { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px; }",
      ".brx-cat-card { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; padding: 12px 16px; background: var(--brx-surface, #FFFFFF); color: var(--brx-text, #1E293B); border: 1px solid var(--brx-border, #E2E8F0); border-radius: 14px; cursor: pointer; text-align: left; }",
      ".brx-cat-card:hover { background: var(--brx-hover, #F1F5F9); }",
      ".brx-cat-card.is-active { border-color: var(--brx-accent, #2563EB); background: var(--brx-accent-soft, #EFF6FF); }",
      ".brx-cat-card-lbl { font-size: 12.75px; color: var(--brx-muted, #64748B); font-weight: 500; }",
      ".brx-cat-card-val { font-size: 21.75px; font-weight: 700; color: var(--brx-text, #1E293B); line-height: 1.2; }",
      "#brxCatModalBg { position: fixed; inset: 0; z-index: 1250; background: rgba(15, 23, 42, 0.55); display: none; align-items: center; justify-content: center; padding: 16px; }",
      "#brxCatModalBg.is-open { display: flex; }",
      "#brxCatModalCard { width: min(980px, 100%); max-height: 90vh; display: flex; flex-direction: column; background: var(--brx-surface, #FFFFFF); color: var(--brx-text, #1E293B); border: 1px solid var(--brx-border, #E2E8F0); border-radius: 16px; box-shadow: 0 20px 50px rgba(15, 23, 42, 0.28); overflow: hidden; }",
      "#brxCatModalHdr { display: flex; align-items: center; justify-content: space-between; padding: 14px 20px; border-bottom: 1px solid var(--brx-border, #E2E8F0); background: var(--brx-surface-2, #F8FAFC); }",
      "#brxCatModalTitle { margin: 0; font-size: 18.75px; font-weight: 700; color: var(--brx-text, #1E293B); }",
      "#brxCatModalClose { width: 34px; height: 34px; border: 0; border-radius: 999px; background: transparent; color: var(--brx-muted, #64748B); font-size: 22px; cursor: pointer; }",
      "#brxCatModalBody { padding: 18px 20px; overflow-y: auto; flex: 1; }",
      "@media (max-width: 767px) { #brxCatSmartCards { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; } .brx-cat-card-lbl { font-size: 13.25px; } .brx-cat-card-val { font-size: 22.25px; } }"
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

  function safeHideElementOnly(el) {
    if (!el || el.id === "wsListView" || el.tagName === "TABLE") return;
    if (el.querySelector && (el.querySelector("table") || el.querySelector("#wsListView") || el.querySelector("#brxCatGeminiSearch"))) return;
    el.classList.add("brx-cat-hide");
  }

  function init() {
    ensureStyles();
    ensureModal();

    // 1. Dock Add Catalogue form into popup (listing shows immediately 100% full-width!)
    var form = document.getElementById("mainCreateForm");
    if (form && !activeFormWrap) {
      activeFormWrap = form.closest("div.bg-white, div.rounded-2xl, section") || form;
      if (activeFormWrap && activeFormWrap.querySelector("#wsListView")) activeFormWrap = form;
      activeFormWrap.classList.add("brx-cat-form-docked");
    }

    // 2. Keep #wsListView and table 100% visible
    var lv = document.getElementById("wsListView");
    if (lv) lv.classList.remove("hidden", "brx-cat-hide");

    // 3. Hide ONLY duplicate old search input (never hide any container with a table!)
    document.querySelectorAll('#lvPosSearchInput, input[placeholder*="Search your catalogues" i]').forEach(function (inp) {
      if (inp.id === "brxCatGeminiSearch" || inp.closest("[data-brx-gemini-bar]")) return;
      safeHideElementOnly(inp);
    });

    // 4. Hide ONLY duplicate old filter buttons (All (24), POS + Online (21), POS Only (3), Needs Price (1), Out/Low Stock (1))
    document.querySelectorAll("button").forEach(function (btn) {
      if (btn.closest("#brxCatSmartCards") || btn.closest("#brxCatModalCard")) return;
      var txt = (btn.textContent || "").replace(/\s+/g, " ").trim();
      if (/^(All|POS \+ Online|POS Only|Needs Price|Out\/Low Stock)\s*\(\d+\)$/i.test(txt)) {
        safeHideElementOnly(btn);
      }
    });

    // 5. Hide redundant inline "Edit" text button next to ⋮ in table rows
    document.querySelectorAll("#wsListView table td button, #wsListView table td a").forEach(function (el) {
      var t = (el.textContent || "").trim().toLowerCase();
      if (t === "edit" && !el.closest('[role="menu"], .brx-action-menu')) {
        safeHideElementOnly(el);
      }
    });

    // 6. Smart 4-Card Strip with EXACT unique row count (never doubled!)
    var mainTable = document.querySelector("#wsListView table");
    var rows = mainTable ? Array.from(mainTable.querySelectorAll("tbody tr")).filter(function (r) {
      return r.querySelectorAll("td").length >= 3;
    }) : [];

    var searchHost = document.querySelector('[data-brx-gemini-bar="brxCatGeminiSearch"]');
    var oldStrip = document.getElementById("brxCatSmartCards");
    if (oldStrip) oldStrip.remove();

    if (searchHost && rows.length > 0) {
      var online = 0, posOnly = 0, attn = 0;
      rows.forEach(function (r) {
        var rtxt = (r.textContent || "").toLowerCase();
        if (rtxt.indexOf("pos + online") !== -1) online++;
        else if (rtxt.indexOf("pos only") !== -1) posOnly++;
        if (rtxt.indexOf("needs price") !== -1 || rtxt.indexOf("out of stock") !== -1 || rtxt.indexOf("low stock") !== -1) attn++;
      });
      var strip = document.createElement("div");
      strip.id = "brxCatSmartCards";
      strip.innerHTML = [
        ["all", "All Catalogues", rows.length],
        ["online", "POS + Online", online],
        ["pos", "POS Only", posOnly],
        ["attn", "Needs Price / Stock", attn]
      ].map(function (c, i) {
        return '<button type="button" class="brx-cat-card' + (i === 0 ? " is-active" : "") + '" data-cat-card="' + c[0] + '">' +
          '<span class="brx-cat-card-lbl">' + c[1] + '</span>' +
          '<span class="brx-cat-card-val">' + c[2] + '</span></button>';
      }).join("");
      var target = searchHost.parentNode;
      target.parentNode.insertBefore(strip, target);

      strip.addEventListener("click", function (e) {
        var btn = e.target.closest(".brx-cat-card");
        if (!btn) return;
        strip.querySelectorAll(".brx-cat-card").forEach(function (b) { b.classList.remove("is-active"); });
        btn.classList.add("is-active");
        var k = btn.getAttribute("data-cat-card");
        rows.forEach(function (r) {
          var rtxt = (r.textContent || "").toLowerCase();
          var show = (k === "all") ||
            (k === "online" && rtxt.indexOf("pos + online") !== -1) ||
            (k === "pos" && rtxt.indexOf("pos only") !== -1) ||
            (k === "attn" && (rtxt.indexOf("needs price") !== -1 || rtxt.indexOf("out of stock") !== -1 || rtxt.indexOf("low stock") !== -1));
          r.style.display = show ? "" : "none";
        });
      });
    }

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
