/* Brovex ERP Billing Bar Bridge — Auto-Assigned GST Type + POS-First Default */
(function (window, document) {
  "use strict";

  function mapTaxRegime(raw) {
    var s = String(raw || "").toLowerCase();
    if (s.indexOf("comp") !== -1) return "composition";
    if (s.indexOf("unreg") !== -1 || s.indexOf("non") !== -1 || s.indexOf("without") !== -1) return "unregistered";
    return "regular";
  }

  function initBillingBar() {
    var bar = document.getElementById("brxBillingBar");
    if (!bar || !window.BrovexActions) return;

    var regimeKey = mapTaxRegime(bar.getAttribute("data-tax-regime"));
    var cfg = window.BrovexActions.getBillingConfig(regimeKey);
    var typeLabel = document.getElementById("brxAssignedBillType");
    if (typeLabel) typeLabel.textContent = cfg.label;

    var posBtn = document.getElementById("brxModePosBtn");
    var fullBtn = document.getElementById("brxModeFullBtn");
    var defBtn = document.getElementById("brxSetDefaultBtn");
    var currentMode = window.BrovexActions.getDefaultEntryMode("erp");

    function updateUi(mode, switchTab) {
      currentMode = mode === "full" ? "full" : "pos";
      if (posBtn) posBtn.classList.toggle("active", currentMode === "pos");
      if (fullBtn) fullBtn.classList.toggle("active", currentMode === "full");
      if (defBtn) {
        var saved = window.BrovexActions.getDefaultEntryMode("erp");
        defBtn.classList.toggle("is-default", saved === currentMode);
        defBtn.textContent = saved === currentMode ? "★ Default" : "☆ Set Default";
      }
      if (switchTab && typeof window.showErpTab === "function") {
        var targetName = currentMode === "full" ? "sales" : "pos";
        var targetBtn = document.querySelector(".erp-tab[onclick*=\"'" + targetName + "'\"]");
        window.showErpTab(targetName, targetBtn || null);
      }
    }

    if (posBtn) posBtn.addEventListener("click", function () { updateUi("pos", true); });
    if (fullBtn) fullBtn.addEventListener("click", function () { updateUi("full", true); });
    if (defBtn) {
      defBtn.addEventListener("click", function () {
        window.BrovexActions.setDefaultEntryMode(currentMode, "erp");
        updateUi(currentMode, false);
      });
    }

    updateUi(currentMode, currentMode === "full");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initBillingBar);
  } else {
    initBillingBar();
  }
})(window, document);
