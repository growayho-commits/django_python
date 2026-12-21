/* Brovex Universal Action Registry & 4-Screen UX Standard (DRY + SoC + DDD) */
(function (window, document) {
  "use strict";

  const GROUP_ORDER = ["record", "share", "flow", "safety"];
  const PRIMARY_LIMIT = 5;

  // 1. SINGLE CENTRAL ACTION REGISTRY (Plain-English, Zero ERP Jargon)
  const ACTION_REGISTRY = {
    // Record Group
    view: { label: "View", group: "record", enabled: true, statuses: ["*"] },
    edit: { label: "Edit", group: "record", enabled: true, statuses: ["*"] },
    duplicate: { label: "Duplicate", group: "record", enabled: true, statuses: ["*"] },

    // Share & PDF Group
    send_email: { label: "Email", group: "share", enabled: true, statuses: ["*"] },
    send_whatsapp: { label: "WhatsApp", group: "share", enabled: true, statuses: ["*"] },
    copy_link: { label: "Copy Link", group: "share", enabled: true, statuses: ["*"] },
    download_pdf: { label: "Download Bill", group: "share", enabled: true, statuses: ["*"] },
    print_doc: { label: "Bill / Invoice", group: "share", enabled: true, statuses: ["*"] },

    // Flow / Status / Service / Module Group
    post_doc: { label: "Post", group: "flow", enabled: true, statuses: ["draft"] },
    pay: { label: "Record Payment", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    remind: { label: "Remind", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    upi_qr: { label: "UPI QR", group: "flow", enabled: true, statuses: ["open", "overdue", "partial"] },
    mark_received: { label: "Mark Received", group: "flow", enabled: true, statuses: ["open", "dispatched", "in_transit", "partial"] },
    accept_pack: { label: "Accept / Pack", group: "flow", enabled: true, statuses: ["placed", "pending", "open"] },
    dispatch_doc: { label: "Dispatch", group: "flow", enabled: true, statuses: ["open", "approved", "accepted", "packed"] },
    track_delivery: { label: "Track Delivery", group: "flow", enabled: true, statuses: ["*"] },
    share_status: { label: "Share Status", group: "share", enabled: true, statuses: ["*"] },
    add_note: { label: "Add Note / Support", group: "flow", enabled: true, statuses: ["*"] },
    escalate_superuser: { label: "Escalate to Superuser", group: "safety", enabled: true, statuses: ["*"] },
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
        "dc:transfer": "Mark Received",
        "dc:returnable": "Mark Returned",
        "dc:sample": "Close Sample",
        "rfq": "Make PO",
        "po": "Make Bill",
      },
    },
    recurring: { label: "Recurring", group: "flow", enabled: true, statuses: ["*"] },
    credit_note: { label: "Refund / Return", group: "flow", enabled: true, statuses: ["delivered", "paid", "closed"] },
    debit_note: { label: "Request Return", group: "flow", enabled: true, statuses: ["delivered", "paid", "closed"] },
    eway: { label: "e-Way", group: "flow", enabled: true, statuses: ["*"] },
    irn: { label: "IRN", group: "flow", enabled: true, statuses: ["*"] },
    journal: { label: "Journal", group: "flow", enabled: true, statuses: ["*"] },
    return_doc: { label: "Return", group: "flow", enabled: true, statuses: ["delivered", "paid", "open", "partial"] },
    sync_offline: { label: "Sync", group: "flow", enabled: true, statuses: ["*"] },
    approve: { label: "Approve", group: "flow", enabled: true, statuses: ["draft", "pending"] },
    reject: { label: "Reject", group: "flow", enabled: true, statuses: ["pending"] },
    reopen: { label: "Reopen", group: "flow", enabled: true, statuses: ["closed", "cancelled"] },
    print_label: { label: "Label", group: "flow", enabled: true, statuses: ["*"] },
    switch_mode: { label: "POS / Online", group: "flow", enabled: true, statuses: ["*"] },
    quick_stock: { label: "Stock", group: "flow", enabled: true, statuses: ["*"] },
    lock_period: { label: "Lock Period", group: "safety", enabled: true, statuses: ["open", "active"] },
    complete_job: { label: "Mark Done", group: "flow", enabled: true, statuses: ["open", "pending", "in_progress", "accepted"] },
    forward_dropship: { label: "Forward", group: "flow", enabled: true, statuses: ["open", "paid", "pending"] },
    issue_material: { label: "Issue Raw", group: "flow", enabled: true, statuses: ["draft", "open", "active"] },
    refund: { label: "Refund", group: "flow", enabled: true, statuses: ["delivered", "open", "approved", "paid"] },
    restock: { label: "Restock", group: "flow", enabled: true, statuses: ["open", "approved", "received"] },

    // Services (professional_network) Actions
    compare_quotes: { label: "Compare Quotes", group: "flow", enabled: true, statuses: ["draft", "open", "pending", "quoted"] },
    book_hire: { label: "Book / Hire", group: "flow", enabled: true, statuses: ["open", "quoted", "pending"] },
    pay_review: { label: "Pay / Review", group: "flow", enabled: true, statuses: ["done", "completed", "delivered"] },
    raise_dispute: { label: "Raise Dispute", group: "safety", enabled: true, statuses: ["*"] },
    send_quote: { label: "Send Quote", group: "flow", enabled: true, statuses: ["open", "pending", "enquiry"] },
    accept_job: { label: "Accept / Job Card", group: "flow", enabled: true, statuses: ["open", "pending", "quoted"] },
    send_sac_bill: { label: "Send SAC Bill", group: "flow", enabled: true, statuses: ["done", "completed", "open", "accepted"] },
    pause_service: { label: "Pause / Unavailable", group: "safety", enabled: true, statuses: ["*"] },
    cancel_doc: { label: "Cancel", group: "safety", enabled: true, statuses: ["draft", "open", "pending"], danger: true },

    // Safety & Audit Group (Soft Archive ONLY — never hard delete)
    history: { label: "History", group: "safety", enabled: true, statuses: ["*"] },
    attach_file: { label: "Attach", group: "safety", enabled: true, statuses: ["*"] },
    toggle_active: { label: "Enable / Disable", group: "safety", enabled: true, statuses: ["active", "inactive"] },
    edit_fees: { label: "Edit Fees", group: "safety", enabled: true, statuses: ["*"] },
    void_doc: { label: "Void", group: "safety", enabled: true, statuses: ["open", "paid", "partial"], danger: true },
    archive: { label: "Archive", group: "safety", enabled: true, statuses: ["*"], danger: true },
    restore: { label: "Restore", group: "safety", enabled: true, statuses: ["archived", "inactive"] },
  };

  // 2. COMPLETE DOCUMENT ACTION PROFILES (All 28 Modules incl. Services)
  const DOC_ACTION_PROFILES = {
    catalogue: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "print_label", "switch_mode", "quick_stock", "history", "toggle_active", "archive", "restore"],
    enquiry: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "remind", "history", "attach_file", "archive"],
    quote: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "remind", "history", "attach_file", "void_doc", "archive"],
    proforma: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "pay", "remind", "history", "attach_file", "void_doc", "archive"],
    sales_order: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "accept_pack", "dispatch_doc", "track_delivery", "convert", "pay", "remind", "history", "attach_file", "void_doc", "archive"],
    dc: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "mark_received", "dispatch_doc", "convert", "eway", "return_doc", "history", "attach_file", "void_doc", "archive"],
    pos: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "convert", "return_doc", "sync_offline", "history", "void_doc", "archive"],
    tax_invoice: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "remind", "upi_qr", "recurring", "credit_note", "debit_note", "eway", "irn", "journal", "history", "attach_file", "void_doc", "archive"],
    bill_of_supply: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "remind", "upi_qr", "recurring", "return_doc", "eway", "journal", "history", "attach_file", "void_doc", "archive"],
    cash_memo: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "pay", "upi_qr", "return_doc", "history", "void_doc", "archive"],
    credit_note: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "journal", "history", "attach_file", "void_doc", "archive"],
    debit_note: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "journal", "history", "attach_file", "void_doc", "archive"],
    purchase: ["view", "edit", "duplicate", "send_email", "send_whatsapp", "copy_link", "download_pdf", "print_doc", "track_delivery", "mark_received", "pay", "debit_note", "journal", "history", "attach_file", "void_doc", "archive"],
    party: ["view", "edit", "send_email", "send_whatsapp", "copy_link", "download_pdf", "history", "toggle_active", "archive"],
    service_request: ["view", "compare_quotes", "book_hire", "complete_job", "pay_review", "raise_dispute", "download_pdf", "cancel_doc"],
    service_enquiry: ["view", "send_quote", "accept_job", "complete_job", "send_sac_bill", "pay", "pause_service", "history"],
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
    approval: ["view", "approve", "reject", "edit_fees", "history"],
  };

  // 3. AUTO-ASSIGNED GST BILLING TYPE MAP
  const BILLING_TYPE_MAP = {
    regular: { docType: "tax_invoice", label: "Tax Invoice", allowed: ["tax_invoice", "bill_of_supply"] },
    composition: { docType: "bill_of_supply", label: "Bill of Supply", allowed: ["bill_of_supply"] },
    unregistered: { docType: "cash_memo", label: "Cash Memo", allowed: ["cash_memo"] },
  };

  // Role & Perspective Dynamic Guards
  const ROLE_HIDDEN_KEYS = {
    member: ["approve", "reject", "edit_fees", "lock_period", "void_doc", "archive", "restore", "post_doc", "journal", "irn", "eway", "recurring", "toggle_active", "quick_stock", "switch_mode", "print_label", "issue_material", "accept_pack", "dispatch_doc"],
    executive_staff: ["edit", "duplicate", "pay", "approve", "reject", "edit_fees", "lock_period", "void_doc", "archive", "restore", "post_doc", "journal", "irn", "eway", "recurring", "credit_note", "debit_note", "toggle_active", "quick_stock", "switch_mode", "print_label", "issue_material", "accept_pack", "dispatch_doc"],
    executive_service_provider: ["approve", "reject", "edit_fees", "lock_period", "void_doc", "restore", "post_doc", "journal", "irn", "quick_stock", "issue_material"],
    seller: ["approve", "reject", "edit_fees", "lock_period"],
    merchant: ["approve", "reject", "edit_fees", "lock_period"],
  };

  function resolvePerspective(options) {
    if (options && options.perspective) return String(options.perspective).toLowerCase();
    const uid = options && options.currentUserId;
    if (!uid) return "";
    if (options.buyerId && String(options.buyerId) === String(uid)) return "purchase";
    if (options.serviceReceiverId && String(options.serviceReceiverId) === String(uid)) return "purchase";
    if (options.sellerId && String(options.sellerId) === String(uid)) return "sales";
    if (options.serviceProviderId && String(options.serviceProviderId) === String(uid)) return "sales";
    return "";
  }

  function resolveLabel(key, docType, purpose, perspective, role) {
    const def = ACTION_REGISTRY[key];
    if (!def) return key;
    if (key === "print_doc" && (perspective === "purchase" || role === "member")) return "Download Bill";
    if (def.overrides) {
      if (docType && purpose && def.overrides[docType + ":" + purpose]) return def.overrides[docType + ":" + purpose];
      if (docType && def.overrides[docType]) return def.overrides[docType];
    }
    return def.label;
  }

  function getProfileKeys(docType, perspective) {
    if (docType === "service" || docType === "services") {
      return perspective === "sales" ? DOC_ACTION_PROFILES.service_enquiry : DOC_ACTION_PROFILES.service_request;
    }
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
    options = options || {};
    const status = String(options.status || "open").toLowerCase();
    const docType = options.docType || "tax_invoice";
    const purpose = options.purpose || "";
    const role = String(options.role || "").toLowerCase();
    const execSub = String(options.executiveSubtype || options.executive_subtype || "").toLowerCase();
    const taxMode = String(options.taxMode || options.gstStatus || "").toLowerCase();
    const perspective = resolvePerspective(options);

    // Executive staff_employee default simplified menu when acting as staff
    if (role === "executive" && execSub === "staff_employee" && !perspective && !options.keys) {
      return ["view", "track_delivery", "share_status", "add_note", "escalate_superuser", "history"].map(function (k) {
        return { key: k, label: resolveLabel(k, docType, purpose, perspective, role), group: ACTION_REGISTRY[k].group, danger: false };
      });
    }

    const effRole = (role === "executive" && execSub === "service_provider")
      ? "executive_service_provider"
      : (role === "executive" && execSub === "staff_employee" ? "executive_staff" : role);
    const roleHidden = (effRole && effRole !== "superuser") ? (ROLE_HIDDEN_KEYS[effRole] || []) : [];
    const allowKeys = options.keys || getProfileKeys(docType, perspective);
    const isNoGst = taxMode.indexOf("unreg") !== -1 || taxMode.indexOf("non") !== -1 || taxMode.indexOf("without") !== -1;

    return allowKeys
      .map(function (key) {
        const def = ACTION_REGISTRY[key];
        if (!def || !def.enabled) return null;
        if (def.statuses.indexOf("*") === -1 && def.statuses.indexOf(status) === -1) return null;
        if (roleHidden.indexOf(key) !== -1) return null;
        // Smart Auto-Hide
        if (isNoGst && (key === "eway" || key === "irn")) return null;
        if (status === "paid" && key === "pay") return null;
        if (perspective === "purchase" && ["credit_note", "irn", "recurring", "upi_qr", "remind", "post_doc", "accept_pack", "dispatch_doc"].indexOf(key) !== -1) return null;
        if (perspective === "sales" && key === "debit_note") return null;
        return {
          key: key,
          label: resolveLabel(key, docType, purpose, perspective, role),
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

  // Shared Menu DOM (Desktop/Tablet Inline Expand More ▾ + drop-up flip | Mobile <=767px Bottom Sheet)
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

  function buildMenuItem(item, onSelect) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "brx-menu-item" + (item.danger ? " danger" : "");
    btn.textContent = item.label;
    btn.setAttribute("data-action-key", item.key);
    btn.addEventListener("click", function () {
      closeMenu();
      if (typeof onSelect === "function") onSelect(item.key, item);
    });
    return btn;
  }

  function positionMenu(triggerBtn) {
    if (!menuEl || window.innerWidth <= 767 || !triggerBtn || !triggerBtn.getBoundingClientRect) return;
    const rect = triggerBtn.getBoundingClientRect();
    const menuW = 228;
    const menuH = Math.min(menuEl.scrollHeight || 280, window.innerHeight * 0.72);
    const left = Math.max(8, Math.min(rect.right - menuW, window.innerWidth - menuW - 8));
    // Auto drop-up flip if not enough room below
    const spaceBelow = window.innerHeight - rect.bottom - 12;
    const top = (spaceBelow < menuH && rect.top > menuH)
      ? Math.max(8, rect.top - menuH - 6)
      : Math.min(rect.bottom + 6, Math.max(8, window.innerHeight - menuH - 8));
    menuEl.style.left = left + "px";
    menuEl.style.top = top + "px";
  }

  function openMenu(triggerBtn, options, onSelect) {
    ensureMenuDom();
    const opts = Object.assign({}, options || {});
    const ds = (document.body && document.body.dataset) || {};
    if (!opts.role && ds.brxRole) opts.role = ds.brxRole;
    if (!opts.executiveSubtype && !opts.executive_subtype && ds.brxExecSub) {
      opts.executiveSubtype = ds.brxExecSub;
    }
    if (!opts.currentUserId && ds.brxUid) opts.currentUserId = ds.brxUid;
    const items = getAvailableActions(opts);
    if (Array.isArray(opts.extraActions) && opts.extraActions.length) {
      opts.extraActions.slice().reverse().forEach(function (ea) {
        if (ea && ea.key && ea.label) {
          items.unshift({ key: ea.key, label: ea.label, group: ea.group || "flow", danger: Boolean(ea.danger) });
        }
      });
    }
    menuEl.innerHTML = "";
    const primaryItems = items.slice(0, PRIMARY_LIMIT);
    const extraItems = items.slice(PRIMARY_LIMIT);

    primaryItems.forEach(function (item) {
      menuEl.appendChild(buildMenuItem(item, onSelect));
    });

    if (extraItems.length > 0) {
      const moreBtn = document.createElement("button");
      moreBtn.type = "button";
      moreBtn.className = "brx-more-toggle";
      moreBtn.innerHTML = '<span>More (' + extraItems.length + ')</span><span class="brx-more-caret">&#9662;</span>';
      const panel = document.createElement("div");
      panel.className = "brx-more-panel";
      let lastGrp = null;
      GROUP_ORDER.forEach(function (grp) {
        const gItems = extraItems.filter(function (i) { return i.group === grp; });
        if (!gItems.length) return;
        if (lastGrp !== null) {
          const sep = document.createElement("div");
          sep.className = "brx-menu-group-sep";
          panel.appendChild(sep);
        }
        gItems.forEach(function (item) {
          panel.appendChild(buildMenuItem(item, onSelect));
        });
        lastGrp = grp;
      });
      moreBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        const isOpen = panel.classList.toggle("open");
        const caret = moreBtn.querySelector(".brx-more-caret");
        if (caret) caret.innerHTML = isOpen ? "&#9652;" : "&#9662;";
        positionMenu(triggerBtn);
      });
      menuEl.appendChild(moreBtn);
      menuEl.appendChild(panel);
    }

    menuBackdrop.classList.add("open");
    menuEl.classList.add("open");
    positionMenu(triggerBtn);
  }

  function escHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function ensureDetailDrawerDom() {
    let bd = document.getElementById("brxDetailDrawerBackdrop");
    let el = document.getElementById("brxDetailDrawer");
    if (!bd) {
      bd = document.createElement("div");
      bd.id = "brxDetailDrawerBackdrop";
      bd.className = "brx-drawer-backdrop";
      bd.addEventListener("click", function () { closeDrawer("brxDetailDrawer"); });
      document.body.appendChild(bd);
    }
    if (!el) {
      el = document.createElement("aside");
      el.id = "brxDetailDrawer";
      el.className = "brx-drawer";
      el.setAttribute("aria-label", "Details");
      document.body.appendChild(el);
    }
    return el;
  }

  function openDetailDrawer(cfg) {
    const c = cfg || {};
    const el = ensureDetailDrawerDom();
    const fields = Array.isArray(c.fields) ? c.fields : [];
    const actions = Array.isArray(c.actions) ? c.actions : [];
    const badgeHtml = c.badge
      ? '<span style="display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;background:#e0e7ff;color:#3730a3;margin-left:8px;">' + escHtml(c.badge) + '</span>'
      : '';
    const rowsHtml = fields.map(function (f) {
      return '<div style="display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid #f1f5f9;font-size:13px;">' +
        '<span style="color:#64748b;font-weight:500;">' + escHtml(f.label) + '</span>' +
        '<span style="color:#0f172a;font-weight:600;text-align:right;word-break:break-word;">' + escHtml(f.value) + '</span>' +
      '</div>';
    }).join("");
    const bodyHtml = c.html ? String(c.html) : (rowsHtml || '<div style="color:#64748b;font-size:13px;padding:12px 0;">No extra details.</div>');
    const footerHtml = actions.length
      ? '<div id="brxDetailDrawerActions" style="padding:12px 16px;border-top:1px solid #e2e8f0;display:flex;flex-wrap:wrap;gap:8px;background:#f8fafc;"></div>'
      : '';

    el.innerHTML =
      '<div class="brx-drawer-head">' +
        '<div style="min-width:0;">' +
          '<div style="font-weight:700;font-size:15px;display:flex;align-items:center;flex-wrap:wrap;">' + escHtml(c.title || "Details") + badgeHtml + '</div>' +
          (c.subtitle ? '<div style="font-size:12px;color:#64748b;margin-top:2px;">' + escHtml(c.subtitle) + '</div>' : '') +
        '</div>' +
        '<button type="button" class="brx-btn" id="brxDetailDrawerClose" aria-label="Close">&times;</button>' +
      '</div>' +
      '<div class="brx-drawer-body">' + bodyHtml + '</div>' +
      footerHtml;

    el.querySelector("#brxDetailDrawerClose").addEventListener("click", function () {
      closeDrawer("brxDetailDrawer");
    });

    if (actions.length) {
      const fWrap = el.querySelector("#brxDetailDrawerActions");
      actions.forEach(function (a) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "brx-btn" + (a.primary ? " brx-btn-primary" : "");
        b.style.flex = "1 1 120px";
        b.textContent = a.label || "Action";
        b.addEventListener("click", function () {
          if (a.closeOnClick) closeDrawer("brxDetailDrawer");
          if (typeof a.onClick === "function") a.onClick();
        });
        fWrap.appendChild(b);
      });
    }

    openDrawer("brxDetailDrawer");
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
    resolvePerspective: resolvePerspective,
    resolveLabel: resolveLabel,
    getBillingConfig: getBillingConfig,
    getDefaultEntryMode: getDefaultEntryMode,
    setDefaultEntryMode: setDefaultEntryMode,
    getAvailableActions: getAvailableActions,
    getNextStep: getNextStep,
    openMenu: openMenu,
    closeMenu: closeMenu,
    openDetailDrawer: openDetailDrawer,
    openDrawer: openDrawer,
    closeDrawer: closeDrawer,
    showUndoToast: showUndoToast,
  };
})(window, document);
