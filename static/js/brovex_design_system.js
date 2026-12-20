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
