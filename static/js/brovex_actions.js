/* Brovex Universal Action Registry & 4-Screen UX Standard (DRY + SoC + DDD) */
(function (window, document) {
  "use strict";

  const GROUP_ORDER = ["record", "share", "flow", "safety"];

  // 1. SINGLE CENTRAL ACTION REGISTRY — rename, toggle, or override globally here.
  const ACTION_REGISTRY = {
    // Record Group
    view: { label: "View", group: "record", enabled: true, statuses: ["*"] },
    edit: { label: "Edit", group: "record", enabled: true, statuses: ["*"] },
    duplicate: { label: "Duplicate", group: "record", enabled: true, statuses: ["*"] },

    // Share & PDF Group (reuses Unified Document Sender when available)
    send_email: { label: "Email", group: "share", enabled: true, statuses: ["*"] },
    send_whatsapp: { label: "WhatsApp", group: "share", enabled: true, statuses: ["*"] },
    copy_link: { label: "Copy Link", group: "share", enabled: true, statuses: ["*"] },
    download_pdf: { label: "PDF", group: "share", enabled: true, statuses: ["*"] },
    print_doc: { label: "Print", group: "share", enabled: true, statuses: ["*"] },

    // Status / Flow / GST / Document-Specific Group
    post_doc: { label: "Post", group: "flow", enabled: true, statuses: ["draft"] },
    pay: { label: "Pay", group: "flow", enabled: true, statuses: ["open", "overdue", "partial", "paid"] },
    remind: { label: "Remind", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    upi_qr: { label: "UPI QR", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    convert: {
      label: "Convert",
      group: "flow",
      enabled: true,
      statuses: ["draft", "open", "approved", "dispatched", "paid"],
      overrides: {
        "pos": "Full Bill",
        "enquiry": "Make Order",
        "quote": "Make Invoice",
        "proforma": "Make Invoice",
        "sales_order": "Make Invoice",
        "dc:sale": "Make Invoice",
        "dc:job_work": "Job Return",
        "dc:transfer": "Receive Stock",
        "dc:returnable": "Mark Returned",
        "dc:sample": "Close Sample",
        "rfq": "Make PO",
        "po": "Make Bill",
      },
    },
    recurring: { label: "Recurring", group: "flow", enabled: true, statuses: ["*"] },
    credit_note: { label: "Credit Note", group: "flow", enabled: true, statuses: ["*"] },
    debit_note: { label: "Debit Note", group: "flow", enabled: true, statuses: ["*"] },
    eway: { label: "e-Way", group: "flow", enabled: true, statuses: ["*"] },
    irn: { label: "IRN", group: "flow", enabled: true, statuses: ["*"] },
    journal: { label: "Journal", group: "flow", enabled: true, statuses: ["*"] },
    return_doc: { label: "Return", group: "flow", enabled: true, statuses: ["*"] },
    sync_offline: { label: "Sync", group: "flow", enabled: true, statuses: ["*"] },
    approve: { label: "Approve", group: "flow", enabled: true, statuses: ["draft", "pending"] },
    reject: { label: "Reject", group: "flow", enabled: true, statuses: ["pending"] },
    reopen: { label: "Reopen", group: "flow", enabled: true, statuses: ["closed", "cancelled"] },
    print_label: { label: "Label", group: "flow", enabled: true, statuses: ["*"] },
    switch_mode: { label: "POS / Online", group: "flow", enabled: true, statuses: ["*"] },
    quick_stock: { label: "Stock", group: "flow", enabled: true, statuses: ["*"] },
    lock_period: { label: "Lock Period", group: "safety", enabled: true, statuses: ["open", "active"] },
    complete_job: { label: "Complete", group: "flow", enabled: true, statuses: ["open", "pending", "in_progress"] },
    forward_dropship: { label: "Forward", group: "flow", enabled: true, statuses: ["open", "paid", "pending"] },
    issue_material: { label: "Issue Raw", group: "flow", enabled: true, statuses: ["draft", "open", "active"] },
    refund: { label: "Refund", group: "flow", enabled: true, statuses: ["open", "approved", "paid"] },
    restock: { label: "Restock", group: "flow", enabled: true, statuses: ["open", "approved", "received"] },

    // Safety & Audit Group (Soft Archive ONLY — never hard delete)
    history: { label: "History", group: "safety", enabled: true, statuses: ["*"] },
    attach_file: { label: "Attach", group: "safety", enabled: true, statuses: ["*"] },
    toggle_active: { label: "Enable / Disable", group: "safety", enabled: true, statuses: ["active", "inactive"] },
    void_doc: { label: "Void", group: "safety", enabled: true, statuses: ["open", "paid", "partial"], danger: true },
    archive: { label: "Archive", group: "safety", enabled: true, statuses: ["*"], danger: true },
    restore: { label: "Restore", group: "safety", enabled: true, statuses: ["archived", "inactive"] },
  };

  // 2. COMPLETE DOCUMENT ACTION PROFILES (ALL DISCUSSED MODULES)
  const DOC_ACTION_PROFILES = {
    catalogue: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "print_label", "switch_mode", "quick_stock", "history", "toggle_active", "archive", "restore"],
    enquiry: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "remind", "history", "attach_file", "archive"],
    quote: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "remind", "history", "attach_file", "void_doc", "archive"],
    proforma: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "pay", "remind", "history", "attach_file", "void_doc", "archive"],
    sales_order: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "pay", "remind", "history", "attach_file", "void_doc", "archive"],
    dc: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "eway", "return_doc", "history", "attach_file", "void_doc", "archive"],
    pos: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "return_doc", "sync_offline", "history", "void_doc", "archive"],
    tax_invoice: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "remind", "upi_qr", "recurring", "credit_note", "debit_note", "eway", "irn", "journal", "history", "attach_file", "void_doc", "archive"],
    bill_of_supply: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "remind", "upi_qr", "recurring", "return_doc", "eway", "journal", "history", "attach_file", "void_doc", "archive"],
    cash_memo: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "upi_qr", "return_doc", "history", "void_doc", "archive"],
    credit_note: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "journal", "history", "attach_file", "void_doc", "archive"],
    debit_note: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "journal", "history", "attach_file", "void_doc", "archive"],
    purchase: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "debit_note", "journal", "history", "attach_file", "void_doc", "archive"],
    party: ["view", "edit", "send_email", "send_whatsapp", "copy_link", "download_pdf", "history", "toggle_active", "archive"],
    job_card: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "print_doc", "complete_job", "convert", "history", "attach_file", "archive"],
    dropship: ["view", "edit", "send_email", "send_whatsapp", "copy_link", "print_doc", "forward_dropship", "history", "archive"],
    bom: ["view", "edit", "duplicate", "print_doc", "issue_material", "complete_job", "history", "toggle_active", "archive"],
    return_refund: ["view", "edit", "send_email", "send_whatsapp", "copy_link", "print_doc", "approve", "reject", "restock", "refund", "credit_note", "journal", "history", "attach_file"],
    project: ["view", "edit", "duplicate", "send_email", "copy_link", "complete_job", "history", "attach_file", "archive"],
    timesheet: ["view", "edit", "approve", "reject", "convert", "history", "archive"],
    budget: ["view", "edit", "duplicate", "download_pdf", "history", "archive"],
    price_list: ["view", "edit", "duplicate", "download_pdf", "history", "toggle_active", "archive"],
    vault: ["view", "download_pdf", "copy_link", "attach_file", "history", "archive"],
    account_lock: ["view", "lock_period", "reopen", "history"],
    internal_mail: ["view", "send_email", "copy_link", "archive"],
    approval: ["view", "approve", "reject", "history"],
  };

  // 3. AUTO-ASSIGNED GST BILLING TYPE MAP
  const BILLING_TYPE_MAP = {
    regular: { docType: "tax_invoice", label: "Tax Invoice", allowed: ["tax_invoice", "bill_of_supply"] },
    composition: { docType: "bill_of_supply", label: "Bill of Supply", allowed: ["bill_of_supply"] },
    unregistered: { docType: "cash_memo", label: "Cash Memo", allowed: ["cash_memo"] },
  };

  function resolveLabel(key, docType, purpose) {
    const def = ACTION_REGISTRY[key];
    if (!def) return key;
    if (def.overrides) {
      if (docType && purpose && def.overrides[docType + ":" + purpose]) return def.overrides[docType + ":" + purpose];
      if (docType && def.overrides[docType]) return def.overrides[docType];
    }
    return def.label;
  }

  function getProfileKeys(docType) {
    return DOC_ACTION_PROFILES[docType] || DOC_ACTION_PROFILES.tax_invoice;
  }

  function getBillingConfig(gstStatus) {
    const key = String(gstStatus || "unregistered").toLowerCase();
    return BILLING_TYPE_MAP[key] || BILLING_TYPE_MAP.unregistered;
  }

  function getDefaultEntryMode(scopeKey) {
    try {
      return window.localStorage.getItem("brx_entry_mode_" + (scopeKey || "billing")) || "pos";
    } catch (e) {
      return "pos";
    }
  }

  function setDefaultEntryMode(mode, scopeKey) {
    const val = mode === "full" ? "full" : "pos";
    try {
      window.localStorage.setItem("brx_entry_mode_" + (scopeKey || "billing"), val);
    } catch (e) {}
    showUndoToast("Default saved: " + (val === "pos" ? "POS Quick" : "Full Bill (A4)"));
    return val;
  }

  function getAvailableActions(options) {
    const status = String((options && options.status) || "open").toLowerCase();
    const docType = (options && options.docType) || "tax_invoice";
    const purpose = (options && options.purpose) || "";
    const allowKeys = (options && options.keys) || getProfileKeys(docType);
    return allowKeys
      .map(function (key) {
        const def = ACTION_REGISTRY[key];
        if (!def || !def.enabled) return null;
        if (def.statuses.indexOf("*") === -1 && def.statuses.indexOf(status) === -1) return null;
        return {
          key: key,
          label: resolveLabel(key, docType, purpose),
          group: def.group,
          danger: Boolean(def.danger),
        };
      })
      .filter(Boolean);
  }

  function getNextStep(status, docType, purpose) {
    const s = String(status || "").toLowerCase();
    if (s === "draft") return { key: "post_doc", label: resolveLabel("post_doc", docType, purpose) };
    if (s === "open" || s === "overdue" || s === "partial") return { key: "pay", label: resolveLabel("pay", docType, purpose) };
    if (s === "paid") return { key: "print_doc", label: "Receipt" };
    return { key: "edit", label: resolveLabel("edit", docType, purpose) };
  }

  // Shared Menu DOM (Desktop Dropdown / Mobile Bottom Sheet)
  let menuBackdrop = null;
  let menuEl = null;

  function ensureMenuDom() {
    if (menuEl) return;
    menuBackdrop = document.createElement("div");
    menuBackdrop.className = "brx-menu-backdrop";
    menuBackdrop.addEventListener("click", closeMenu);
    menuEl = document.createElement("div");
    menuEl.className = "brx-action-menu";
    menuEl.setAttribute("role", "menu");
    document.body.appendChild(menuBackdrop);
    document.body.appendChild(menuEl);
  }

  function closeMenu() {
    if (menuBackdrop) menuBackdrop.classList.remove("open");
    if (menuEl) menuEl.classList.remove("open");
  }

  function openMenu(triggerBtn, options, onSelect) {
    ensureMenuDom();
    const items = getAvailableActions(options);
    menuEl.innerHTML = "";
    let lastGroup = null;
    GROUP_ORDER.forEach(function (grp) {
      const grpItems = items.filter(function (i) { return i.group === grp; });
      if (!grpItems.length) return;
      if (lastGroup !== null) {
        const sep = document.createElement("div");
        sep.className = "brx-menu-group-sep";
        menuEl.appendChild(sep);
      }
      grpItems.forEach(function (item) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "brx-menu-item" + (item.danger ? " danger" : "");
        btn.textContent = item.label;
        btn.setAttribute("data-action-key", item.key);
        btn.addEventListener("click", function () {
          closeMenu();
          if (typeof onSelect === "function") onSelect(item.key, item);
        });
        menuEl.appendChild(btn);
      });
      lastGroup = grp;
    });

    const isMobile = window.innerWidth <= 640;
    menuBackdrop.classList.add("open");
    menuEl.classList.add("open");
    if (!isMobile && triggerBtn && triggerBtn.getBoundingClientRect) {
      const rect = triggerBtn.getBoundingClientRect();
      const menuW = 220;
      const left = Math.max(8, Math.min(rect.right - menuW, window.innerWidth - menuW - 8));
      const top = Math.min(rect.bottom + 6, window.innerHeight - Math.min(menuEl.offsetHeight || 320, 460) - 8);
      menuEl.style.left = left + "px";
      menuEl.style.top = Math.max(8, top) + "px";
    }
  }

  function openDrawer(drawerId) {
    const el = document.getElementById(drawerId);
    const bd = document.getElementById(drawerId + "Backdrop");
    if (bd) bd.classList.add("open");
    if (el) el.classList.add("open");
  }

  function closeDrawer(drawerId) {
    const el = document.getElementById(drawerId);
    const bd = document.getElementById(drawerId + "Backdrop");
    if (bd) bd.classList.remove("open");
    if (el) el.classList.remove("open");
  }

  let toastEl = null;
  let toastTimer = null;

  function showUndoToast(message, onUndo, durationMs) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "brx-toast";
      document.body.appendChild(toastEl);
    }
    if (toastTimer) window.clearTimeout(toastTimer);
    toastEl.innerHTML = "";
    const span = document.createElement("span");
    span.textContent = message;
    toastEl.appendChild(span);
    if (typeof onUndo === "function") {
      const undoBtn = document.createElement("button");
      undoBtn.type = "button";
      undoBtn.className = "brx-toast-undo";
      undoBtn.textContent = "Undo";
      undoBtn.addEventListener("click", function () {
        toastEl.classList.remove("open");
        onUndo();
      });
      toastEl.appendChild(undoBtn);
    }
    toastEl.classList.add("open");
    toastTimer = window.setTimeout(function () {
      toastEl.classList.remove("open");
    }, durationMs || 5000);
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      closeMenu();
      document.querySelectorAll(".brx-drawer.open").forEach(function (d) {
        if (d.id) closeDrawer(d.id);
      });
    }
  });

  window.BrovexActions = {
    registry: ACTION_REGISTRY,
    profiles: DOC_ACTION_PROFILES,
    getProfileKeys: getProfileKeys,
    resolveLabel: resolveLabel,
    getBillingConfig: getBillingConfig,
    getDefaultEntryMode: getDefaultEntryMode,
    setDefaultEntryMode: setDefaultEntryMode,
    getAvailableActions: getAvailableActions,
    getNextStep: getNextStep,
    openMenu: openMenu,
    closeMenu: closeMenu,
    openDrawer: openDrawer,
    closeDrawer: closeDrawer,
    showUndoToast: showUndoToast,
  };
})(window, document);
