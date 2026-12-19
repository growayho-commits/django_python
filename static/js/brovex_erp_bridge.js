/* Brovex ERP Billing Bar & Universal Row Menu Bridge (DRY + Reuse Existing Hooks) */
(function (window, document) {
  "use strict";

  function mapTaxRegime(raw) {
    var s = String(raw || "").toLowerCase();
    if (s.indexOf("comp") !== -1) return "composition";
    if (s.indexOf("unreg") !== -1 || s.indexOf("non") !== -1 || s.indexOf("without") !== -1) return "unregistered";
    return "regular";
  }

  function mapDcPurpose(raw) {
    var s = String(raw || "").toLowerCase();
    if (s.indexOf("job") !== -1) return "job_work";
    if (s.indexOf("transfer") !== -1 || s.indexOf("branch") !== -1) return "transfer";
    if (s.indexOf("sample") !== -1) return "sample";
    if (s.indexOf("return") !== -1 || s.indexOf("approv") !== -1) return "returnable";
    return "sale";
  }

  function copyLink(url) {
    var full = url && url.indexOf("http") === 0 ? url : window.location.origin + (url || "");
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(full).catch(function () {});
    }
    if (window.BrovexActions) window.BrovexActions.showUndoToast("Link copied");
  }

  function shareDoc(channel, opts) {
    if (typeof window.openDocSenderModal === "function") {
      window.openDocSenderModal({
        doc_type: opts.docTypeLabel || "INVOICE",
        doc_number: opts.docNumber || "",
        party_name: opts.partyName || "",
        amount_display: opts.amountDisplay || "",
        pdf_print_url: opts.printUrl || "",
      });
      if (typeof window.switchDsChannel === "function") {
        window.switchDsChannel(channel);
      }
    }
  }

  window.openPosRowMenu = function (btn, id, billNo, partyName, total) {
    if (!window.BrovexActions) return;
    var printUrl = "/api/v1/finances/erp/pos/" + id + "/print/";
    window.BrovexActions.openMenu(btn, {
      status: "paid",
      docType: "pos",
      keys: ["send_email", "send_whatsapp", "copy_link", "print_doc"],
    }, function (key) {
      if (key === "print_doc") window.open(printUrl, "_blank");
      if (key === "copy_link") copyLink(printUrl);
      if (key === "send_email") shareDoc("email", { docTypeLabel: "POS_RECEIPT", docNumber: billNo, partyName: partyName, amountDisplay: "₹" + total, printUrl: printUrl });
      if (key === "send_whatsapp") shareDoc("whatsapp", { docTypeLabel: "POS_RECEIPT", docNumber: billNo, partyName: partyName, amountDisplay: "₹" + total, printUrl: printUrl });
    });
  };

  window.openSalesRowMenu = function (btn, id, docType, docNo, partyName, total, status, printUrl) {
    if (!window.BrovexActions) return;
    var st = String(status || "open").toLowerCase();
    var keys = ["send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc"];
    if (docType === "QUOTE") keys.push("convert");
    window.BrovexActions.openMenu(btn, {
      status: st,
      docType: docType === "QUOTE" ? "quote" : "sales_order",
      keys: keys,
    }, function (key) {
      if (key === "print_doc" || key === "download_pdf") window.open(printUrl, "_blank");
      if (key === "copy_link") copyLink(printUrl);
      if (key === "convert" && typeof window.convertSalesDoc === "function") window.convertSalesDoc(id, "INVOICE");
      if (key === "send_email") shareDoc("email", { docTypeLabel: docType, docNumber: docNo, partyName: partyName, amountDisplay: "₹" + total, printUrl: printUrl });
      if (key === "send_whatsapp") shareDoc("whatsapp", { docTypeLabel: docType, docNumber: docNo, partyName: partyName, amountDisplay: "₹" + total, printUrl: printUrl });
    });
  };

  window.openDcRowMenu = function (btn, id, dcNo, dcType, partyName, totalVal, status) {
    if (!window.BrovexActions) return;
    var printUrl = "/api/v1/finances/erp/challans/" + id + "/print/";
    var purpose = mapDcPurpose(dcType);
    var st = (status === "OPEN" || status === "PARTIAL") ? "open" : "closed";
    var keys = ["send_email", "send_whatsapp", "copy_link", "print_doc"];
    if (st === "open") keys.push("convert");
    window.BrovexActions.openMenu(btn, {
      status: st,
      docType: "dc",
      purpose: purpose,
      keys: keys,
    }, function (key) {
      if (key === "print_doc") window.open(printUrl, "_blank");
      if (key === "copy_link") copyLink(printUrl);
      if (key === "convert") {
        if (purpose === "returnable" || purpose === "job_work") {
          if (typeof window.markDcReturned === "function") window.markDcReturned(id);
        } else if (typeof window.convertDc === "function") {
          window.convertDc(id, "convert_to_sales_order");
        }
      }
      if (key === "send_email") shareDoc("email", { docTypeLabel: "DELIVERY_CHALLAN", docNumber: dcNo, partyName: partyName, amountDisplay: "₹" + totalVal, printUrl: printUrl });
      if (key === "send_whatsapp") shareDoc("whatsapp", { docTypeLabel: "DELIVERY_CHALLAN", docNumber: dcNo, partyName: partyName, amountDisplay: "₹" + totalVal, printUrl: printUrl });
    });
  };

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
