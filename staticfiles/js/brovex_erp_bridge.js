/* Brovex ERP Bridge — Uses Full DOC_ACTION_PROFILES from brovex_actions.js */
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

  function mapSalesDocProfile(docType) {
    var s = String(docType || "").toUpperCase();
    if (s.indexOf("QUOTE") !== -1) return "quote";
    if (s.indexOf("ORDER") !== -1 || s === "SO") return "sales_order";
    if (s.indexOf("CREDIT") !== -1) return "credit_note";
    if (s.indexOf("BILL") !== -1) return "bill_of_supply";
    return "tax_invoice";
  }

  function copyLink(url) {
    var full = url && url.indexOf("http") === 0 ? url : window.location.origin + (url || "");
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(full).catch(function () {});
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
      if (typeof window.switchDsChannel === "function") window.switchDsChannel(channel);
    } else {
      var full = opts.printUrl && opts.printUrl.indexOf("http") === 0 ? opts.printUrl : window.location.origin + (opts.printUrl || "");
      var text = "Brovex " + (opts.docNumber || "Document") + (opts.amountDisplay ? " (" + opts.amountDisplay + ")" : "") + " - " + full;
      if (channel === "whatsapp") window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank");
      else window.location.href = "mailto:?subject=" + encodeURIComponent("Brovex " + (opts.docNumber || "Document")) + "&body=" + encodeURIComponent(text);
    }
  }

  function getCsrfToken() {
    var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  function updateDocStatus(modelType, docId, action, restoreStatus, cb) {
    fetch("/api/v1/finances/erp/docs/status/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCsrfToken(),
      },
      credentials: "same-origin",
      body: JSON.stringify({
        doc_type: modelType,
        doc_id: docId,
        action: action,
        restore_status: restoreStatus || "",
      }),
    })
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, data: d }; }); })
      .then(function (res) { if (cb) cb(res.ok && res.data.ok, res.data); })
      .catch(function () { if (cb) cb(false, { error: "Network error" }); });
  }

  function escHtml(s) {
    return String(s || "").replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function openHistoryPanel(docNumber) {
    var existing = document.getElementById("brxHistoryDrawer");
    if (existing) existing.remove();
    var wrap = document.createElement("div");
    wrap.id = "brxHistoryDrawer";
    wrap.style.cssText = "position:fixed;inset:0;z-index:9999;background:rgba(15,23,42,.45);display:flex;justify-content:flex-end;";
    wrap.innerHTML =
      '<div style="width:min(420px,100vw);height:100%;background:#fff;color:#0f172a;display:flex;flex-direction:column;box-shadow:-8px 0 30px rgba(0,0,0,.18);">' +
        '<div style="padding:14px 16px;border-bottom:1px solid #e2e8f0;display:flex;align-items:center;justify-content:space-between;">' +
          '<div><div style="font-weight:700;font-size:15px;">History</div><div style="font-size:12px;color:#64748b;">' + escHtml(docNumber || "All Documents") + '</div></div>' +
          '<button type="button" id="brxHistClose" style="border:none;background:#f1f5f9;border-radius:8px;width:32px;height:32px;cursor:pointer;font-size:18px;line-height:1;">&times;</button>' +
        '</div>' +
        '<div id="brxHistBody" style="padding:14px 16px;overflow-y:auto;flex:1;font-size:13px;color:#334155;">Loading...</div>' +
      '</div>';
    document.body.appendChild(wrap);
    wrap.addEventListener("click", function (e) { if (e.target === wrap) wrap.remove(); });
    wrap.querySelector("#brxHistClose").addEventListener("click", function () { wrap.remove(); });

    fetch("/api/v1/finances/erp/docs/share-logs/", { credentials: "same-origin" })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        var body = wrap.querySelector("#brxHistBody");
        if (!body) return;
        var all = (data && data.logs) || [];
        var target = String(docNumber || "").trim().toUpperCase();
        var logs = target ? all.filter(function (x) { return String(x.doc_number || "").trim().toUpperCase() === target; }) : all;
        if (!logs.length) {
          body.innerHTML = '<div style="text-align:center;color:#64748b;padding:28px 12px;">No share history yet' + (docNumber ? ' for <b>' + escHtml(docNumber) + '</b>' : '') + '.</div>';
          return;
        }
        body.innerHTML = logs.map(function (x) {
          var viewed = x.viewed_at ? '<span style="color:#059669;font-weight:600;">Viewed: ' + escHtml(x.viewed_at) + '</span>' : '<span style="color:#94a3b8;">Not opened yet</span>';
          return '<div style="border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;margin-bottom:10px;background:#f8fafc;">' +
            '<div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:4px;">' +
              '<span style="font-weight:700;font-size:12px;color:#0f172a;">' + escHtml(x.channel || "SHARE") + ' &middot; ' + escHtml(x.status || "") + '</span>' +
              '<span style="font-size:11px;color:#64748b;">' + escHtml(x.created_at || "") + '</span>' +
            '</div>' +
            '<div style="font-size:12px;color:#334155;word-break:break-word;">' + escHtml(x.recipients || x.party_name || "") + '</div>' +
            '<div style="font-size:11px;margin-top:4px;">' + viewed + '</div>' +
          '</div>';
        }).join("");
      })
      .catch(function () {
        var body = wrap.querySelector("#brxHistBody");
        if (body) body.innerHTML = '<div style="color:#dc2626;padding:16px;">Could not load history.</div>';
      });
  }

  function handleCommon(key, ctx) {
    if (key === "view" || key === "print_doc" || key === "download_pdf") {
      if (ctx.printUrl) window.open(ctx.printUrl, "_blank");
    } else if (key === "history") {
      openHistoryPanel(ctx.docNumber);
    } else if (key === "copy_link") {
      copyLink(ctx.printUrl);
    } else if (key === "send_email") {
      shareDoc("email", ctx);
    } else if (key === "send_whatsapp") {
      shareDoc("whatsapp", ctx);
    } else if (key === "archive" || key === "void_doc") {
      var act = key === "void_doc" ? "void" : "archive";
      if (ctx.modelType && ctx.docId) {
        updateDocStatus(ctx.modelType, ctx.docId, act, "", function (ok, data) {
          if (!ok) {
            window.BrovexActions.showUndoToast((data && data.error) || "Update failed");
            return;
          }
          var label = (act === "void" ? "Marked Void: " : "Archived: ") + (ctx.docNumber || "");
          window.BrovexActions.showUndoToast(label, function () {
            updateDocStatus(ctx.modelType, ctx.docId, "restore", data.previous_status, function (rok) {
              window.BrovexActions.showUndoToast(rok ? "Restored" : "Restore failed");
            });
          });
        });
      } else {
        window.BrovexActions.showUndoToast("Open Billing to update " + (ctx.docNumber || "record"));
      }
    } else if (key === "edit" || key === "duplicate") {
      if (typeof window.showErpTab === "function") {
        window.showErpTab(ctx.editTab || "sales", null);
        window.BrovexActions.showUndoToast((key === "edit" ? "Edit in " : "Duplicate in ") + (ctx.editTab || "sales").toUpperCase());
      } else if (ctx.erpUrl) {
        window.location.href = ctx.erpUrl;
      }
    } else {
      if (ctx.erpUrl) window.location.href = ctx.erpUrl;
      else window.BrovexActions.showUndoToast("Action ready: " + window.BrovexActions.resolveLabel(key, ctx.profile, ctx.purpose));
    }
  }

  window.openPosRowMenu = function (btn, id, billNo, partyName, total) {
    if (!window.BrovexActions) return;
    var ctx = { modelType: "pos", docId: id, profile: "pos", docTypeLabel: "POS_RECEIPT", docNumber: billNo, partyName: partyName, amountDisplay: "₹" + total, printUrl: "/api/v1/finances/erp/pos/" + id + "/print/", editTab: "pos" };
    window.BrovexActions.openMenu(btn, { status: "paid", docType: "pos" }, function (key) { handleCommon(key, ctx); });
  };

  window.openSalesRowMenu = function (btn, id, docType, docNo, partyName, total, status, printUrl) {
    if (!window.BrovexActions) return;
    var profile = mapSalesDocProfile(docType);
    var ctx = { modelType: "sales", docId: id, profile: profile, docTypeLabel: docType, docNumber: docNo, partyName: partyName, amountDisplay: "₹" + total, printUrl: printUrl, editTab: "sales" };
    window.BrovexActions.openMenu(btn, { status: status || "open", docType: profile }, function (key) {
      if (key === "convert" && typeof window.convertSalesDoc === "function") window.convertSalesDoc(id, "INVOICE");
      else handleCommon(key, ctx);
    });
  };

  window.openDcRowMenu = function (btn, id, dcNo, dcType, partyName, totalVal, status) {
    if (!window.BrovexActions) return;
    var purpose = mapDcPurpose(dcType);
    var st = (status === "OPEN" || status === "PARTIAL") ? "open" : "closed";
    var ctx = { modelType: "dc", docId: id, profile: "dc", purpose: purpose, docTypeLabel: "DELIVERY_CHALLAN", docNumber: dcNo, partyName: partyName, amountDisplay: "₹" + totalVal, printUrl: "/api/v1/finances/erp/challans/" + id + "/print/", editTab: "dc" };
    window.BrovexActions.openMenu(btn, { status: st, docType: "dc", purpose: purpose }, function (key) {
      if (key === "convert") {
        if ((purpose === "returnable" || purpose === "job_work") && typeof window.markDcReturned === "function") window.markDcReturned(id);
        else if (typeof window.convertDc === "function") window.convertDc(id, "convert_to_sales_order");
      } else if (key === "return_doc" && typeof window.markDcReturned === "function") {
        window.markDcReturned(id);
      } else {
        handleCommon(key, ctx);
      }
    });
  };

  window.openGstInvoiceRowMenu = function (btn, docType, printUrl, docNo, amountText, erpUrl) {
    if (!window.BrovexActions) return;
    var ctx = { profile: docType, docTypeLabel: docType.toUpperCase(), docNumber: docNo, amountDisplay: amountText, printUrl: printUrl, erpUrl: erpUrl };
    window.BrovexActions.openMenu(btn, { status: "paid", docType: docType }, function (key) { handleCommon(key, ctx); });
  };

  function initBillingBar() {
    var bar = document.getElementById("brxBillingBar");
    if (!bar || !window.BrovexActions) return;
    var cfg = window.BrovexActions.getBillingConfig(mapTaxRegime(bar.getAttribute("data-tax-regime")));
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
    if (defBtn) defBtn.addEventListener("click", function () { window.BrovexActions.setDefaultEntryMode(currentMode, "erp"); updateUi(currentMode, false); });
    updateUi(currentMode, currentMode === "full");
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initBillingBar);
  else initBillingBar();
})(window, document);
