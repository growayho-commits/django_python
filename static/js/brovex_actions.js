/* Brovex Universal Action Registry & 4-Screen UX Helpers (DRY + SoC + DDD) */
(function (window, document) {
  "use strict";

  const GROUP_ORDER = ["record", "share", "flow", "safety"];

  // Single Central Action Registry — edit here to rename, toggle, or override globally.
  const ACTION_REGISTRY = {
    // Record group
    edit: { label: "Edit", group: "record", enabled: true, statuses: ["draft", "open", "paid", "active", "inactive"] },
    view: { label: "View", group: "record", enabled: true, statuses: ["*"] },
    duplicate: { label: "Duplicate", group: "record", enabled: true, statuses: ["*"] },

    // Share & PDF group (reuses Brovex Unified Document Sender)
    send_email: { label: "Email", group: "share", enabled: true, statuses: ["*"] },
    send_whatsapp: { label: "WhatsApp", group: "share", enabled: true, statuses: ["*"] },
    copy_link: { label: "Copy Link", group: "share", enabled: true, statuses: ["*"] },
    download_pdf: { label: "PDF", group: "share", enabled: true, statuses: ["*"] },
    print_doc: { label: "Print", group: "share", enabled: true, statuses: ["*"] },

    // Status / Flow / Module-specific group
    post_doc: { label: "Post", group: "flow", enabled: true, statuses: ["draft"] },
    pay: { label: "Pay", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    remind: { label: "Remind", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    upi_qr: { label: "UPI QR", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    convert: {
      label: "Convert",
      group: "flow",
      enabled: true,
      statuses: ["draft", "open", "approved", "dispatched"],
      overrides: {
        "pos": "Full Bill",
        "enquiry": "Make Order",
        "quote": "Make Order",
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
    credit_note: { label: "Credit Note", group: "flow", enabled: true, statuses: ["open", "paid", "partial"] },
    debit_note: { label: "Debit Note", group: "flow", enabled: true, statuses: ["open", "paid", "partial"] },
    eway: { label: "e-Way", group: "flow", enabled: true, statuses: ["open", "paid", "dispatched"] },
    irn: { label: "IRN", group: "flow", enabled: true, statuses: ["open", "paid"] },
    recurring: { label: "Recurring", group: "flow", enabled: true, statuses: ["open", "paid"] },
    journal: { label: "Journal", group: "flow", enabled: true, statuses: ["open", "paid", "partial", "void"] },
    approve: { label: "Approve", group: "flow", enabled: true, statuses: ["draft", "pending"] },
    reject: { label: "Reject", group: "flow", enabled: true, statuses: ["pending"] },
    reopen: { label: "Reopen", group: "flow", enabled: true, statuses: ["closed", "cancelled"] },
    print_label: { label: "Label", group: "flow", enabled: true, statuses: ["active", "inactive", "draft"] },
    switch_mode: { label: "POS / Online", group: "flow", enabled: true, statuses: ["active", "inactive", "draft"] },
    quick_stock: { label: "Stock", group: "flow", enabled: true, statuses: ["active", "inactive", "draft"] },

    // Safety & Audit group (Soft Archive ONLY — never hard delete)
    history: { label: "History", group: "safety", enabled: true, statuses: ["*"] },
    attach_file: { label: "Attach", group: "safety", enabled: true, statuses: ["*"] },
    toggle_active: { label: "Enable / Disable", group: "safety", enabled: true, statuses: ["active", "inactive"] },
    void_doc: { label: "Void", group: "safety", enabled: true, statuses: ["open", "paid", "partial"], danger: true },
    archive: { label: "Archive", group: "safety", enabled: true, statuses: ["draft", "active", "inactive", "open", "closed"], danger: true },
    restore: { label: "Restore", group: "safety", enabled: true, statuses: ["archived", "inactive"] },
  };

  // Auto-Assigned GST Billing Type Map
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

  function getBillingConfig(gstStatus) {
    const key = (gstStatus || "unregistered").toLowerCase();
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

  // Filter actions allowed for given status & optional allowList
  function getAvailableActions(options) {
    const status = String((options && options.status) || "open").toLowerCase();
    const docType = (options && options.docType) || "";
    const purpose = (options && options.purpose) || "";
    const allowKeys = (options && options.keys) || Object.keys(ACTION_REGISTRY);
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

  // Smart Next-Step button for inline row action
  function getNextStep(status, docType, purpose) {
    const s = String(status || "").toLowerCase();
    if (s === "draft") return { key: "post_doc", label: resolveLabel("post_doc", docType, purpose) };
    if (s === "open" || s === "overdue" || s === "partial") return { key: "pay", label: resolveLabel("pay", docType, purpose) };
    if (s === "paid") return { key: "print_doc", label: "Receipt" };
    return { key: "edit", label: resolveLabel("edit", docType, purpose) };
  }

  // Shared Menu DOM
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
      const top = Math.min(rect.bottom + 6, window.innerHeight - Math.min(menuEl.offsetHeight || 260, 420) - 8);
      menuEl.style.left = left + "px";
      menuEl.style.top = Math.max(8, top) + "px";
    }
  }

  // Slide-Over Drawer Helpers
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

  // 5-Second Undo Toast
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
