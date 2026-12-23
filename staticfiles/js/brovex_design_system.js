/* Brovex Design System V7.0 — Mobile Bottom Sheet Backdrop (master.html only) */
(function () {
  if (window.__brxSheetInit) return;
  window.__brxSheetInit = true;

  var isMobile = function () { return window.innerWidth <= 767; };
  var backdrop = document.getElementById("brxSheetBackdrop");
  if (!backdrop) {
    backdrop = document.createElement("div");
    backdrop.id = "brxSheetBackdrop";
    document.body.appendChild(backdrop);
  }

  function closeOpenMenus() {
    document.querySelectorAll(".brx-master-shell .brx-row-menu .dropdown-menu.show").forEach(function (menu) {
      menu.classList.remove("show");
      var btn = menu.parentElement && menu.parentElement.querySelector('[data-bs-toggle="dropdown"], [aria-expanded="true"]');
      if (btn) btn.setAttribute("aria-expanded", "false");
    });
    backdrop.classList.remove("is-open");
  }

  function syncBackdrop() {
    if (!isMobile()) {
      backdrop.classList.remove("is-open");
      return;
    }
    var anyOpen = !!document.querySelector(".brx-master-shell .brx-row-menu .dropdown-menu.show");
    backdrop.classList.toggle("is-open", anyOpen);
  }

  backdrop.addEventListener("click", closeOpenMenus);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeOpenMenus();
  });
  window.addEventListener("resize", syncBackdrop);

  // Sync for both Bootstrap dropdowns and native class toggles
  var observer = new MutationObserver(syncBackdrop);
  document.addEventListener("DOMContentLoaded", function () {
    var root = document.querySelector(".brx-master-shell");
    if (root) {
      observer.observe(root, { subtree: true, attributes: true, attributeFilter: ["class"] });
    }
  });
  document.addEventListener("shown.bs.dropdown", syncBackdrop);
  document.addEventListener("hidden.bs.dropdown", syncBackdrop);
})();

/* BRX_MOBILE_CARDS_INIT_START */
(function () {
  function tagMasterTables() {
    document.querySelectorAll(".brx-master-shell table").forEach(function (tbl) {
      if (tbl.classList.contains("brx-keep-table")) return;
      var headers = Array.prototype.map.call(tbl.querySelectorAll("thead th"), function (th) {
        return (th.textContent || "").replace(/[▲▼]/g, "").trim();
      });
      if (headers.length < 3) return;
      var hasMenu = !!tbl.querySelector(".brx-row-menu");
      tbl.classList.add("brx-mobile-cards");
      var wrap = tbl.closest(".table-responsive");
      if (wrap) wrap.classList.add("brx-card-table-wrap");
      tbl.querySelectorAll("tbody tr").forEach(function (tr) {
        var tds = tr.querySelectorAll("td");
        if (tds.length < 2) return;
        tds.forEach(function (td, idx) {
          if (headers[idx] && !td.getAttribute("data-label")) {
            td.setAttribute("data-label", headers[idx]);
          }
          if (hasMenu && td.querySelector(".brx-row-menu")) {
            td.classList.add("brx-card-action-cell");
          }
        });
      });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", tagMasterTables);
  } else {
    tagMasterTables();
  }
})();
/* BRX_MOBILE_CARDS_INIT_END */
