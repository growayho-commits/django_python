/* Brovex Master UI System (V4) — Shared Reusable Workspace Controller */
(function(window, document) {
  'use strict';

  var activePlaceholder = null;
  var activeNode = null;
  var toastTimer = null;

  function ensureShell() {
    if (!document.getElementById('brxMasterToast')) {
      var t = document.createElement('div');
      t.id = 'brxMasterToast';
      document.body.appendChild(t);
    }
    if (!document.getElementById('brxMasterModalBg')) {
      var bg = document.createElement('div');
      bg.id = 'brxMasterModalBg';
      bg.setAttribute('role', 'dialog');
      bg.setAttribute('aria-modal', 'true');
      bg.innerHTML =
        '<div id="brxMasterModalCard">' +
          '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;border-bottom:1px solid #E2E8F0;padding-bottom:10px;">' +
            '<strong id="brxMasterModalTitle" style="font-size:18.75px;color:#0F172A;">Add New</strong>' +
            '<button type="button" id="brxMasterModalClose" style="border:1px solid #CBD5E1;background:#F8FAFC;border-radius:8px;padding:4px 10px;font-size:14.75px;cursor:pointer;">× Close</button>' +
          '</div>' +
          '<div id="brxMasterModalBody"></div>' +
        '</div>';
      document.body.appendChild(bg);
      bg.addEventListener('click', function(e) { if (e.target === bg) closeModal(); });
      document.getElementById('brxMasterModalClose').addEventListener('click', closeModal);
      document.addEventListener('keydown', function(e) { if (e.key === 'Escape') closeModal(); });
    }
  }

  function showToast(msg) {
    ensureShell();
    var el = document.getElementById('brxMasterToast');
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function() { el.classList.remove('show'); }, 3200);
  }

  function closeModal() {
    var bg = document.getElementById('brxMasterModalBg');
    if (!bg || !bg.classList.contains('open')) return;
    bg.classList.remove('open');
    if (activeNode && activePlaceholder && activePlaceholder.parentNode) {
      activePlaceholder.parentNode.insertBefore(activeNode, activePlaceholder);
      activePlaceholder.remove();
    }
    activeNode = null;
    activePlaceholder = null;
  }

  function openModal(node, title, opts) {
    ensureShell();
    if (!node) return;
    closeModal();
    activePlaceholder = document.createComment('brx-master-modal-slot');
    node.parentNode.insertBefore(activePlaceholder, node);
    activeNode = node;
    node.classList.remove('hidden');
    node.style.display = 'block';
    document.getElementById('brxMasterModalTitle').textContent = title || 'Add New';
    var body = document.getElementById('brxMasterModalBody');
    body.innerHTML = '';
    body.appendChild(node);
    document.getElementById('brxMasterModalBg').classList.add('open');

    var form = node.querySelector('form') || (node.tagName === 'FORM' ? node : null);
    if (form && !form.dataset.brxMasterBound) {
      form.dataset.brxMasterBound = '1';
      form.addEventListener('submit', function() {
        setTimeout(function() {
          closeModal();
          showToast((opts && opts.savedMessage) || 'Saved successfully!');
        }, 140);
      });
    }
  }

  window.BrovexMasterUI = Object.assign({
    version: '20261225.2',
    showToast: showToast,
    openModal: openModal,
    closeModal: closeModal
  }, window.BrovexMasterUI || {});

  /* Global DRY Gemini-Style Search enhancer across ALL pages */
  function enhanceAllSearchBars() {
    var inputs = document.querySelectorAll('input[type="search"], input[placeholder*="Search" i], input[placeholder*="Ask," i]');
    inputs.forEach(function(inp) {
      if (inp.dataset.brxDrySearch) return;
      // Skip inputs already inside custom Gemini bars or modals
      if (inp.closest('.brx-lovable-bar, .brx-master-bar, .brx-gemini-bar')) return;
      inp.dataset.brxDrySearch = '1';
      inp.classList.add('brx-dry-search');

      var parent = inp.parentElement;
      if (!parent) return;
      var stylePos = window.getComputedStyle(parent).position;
      if (parent.children.length === 1 && stylePos === 'static') {
        parent.classList.add('brx-dry-search-wrap');
        var clr = document.createElement('button');
        clr.type = 'button';
        clr.className = 'brx-dry-search-clear';
        clr.title = 'Clear';
        clr.textContent = '×';
        clr.addEventListener('click', function() {
          inp.value = '';
          inp.dispatchEvent(new Event('input', { bubbles: true }));
          inp.dispatchEvent(new Event('keyup', { bubbles: true }));
          clr.classList.remove('show');
          inp.focus();
        });
        inp.addEventListener('input', function() {
          clr.classList.toggle('show', inp.value.length > 0);
        });
        parent.appendChild(clr);
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', enhanceAllSearchBars);
  } else {
    enhanceAllSearchBars();
  }
  window.BrovexMasterUI.enhanceAllSearchBars = enhanceAllSearchBars;

})(window, document);

/* BRX_V5_MASTER_JS */
(function () {
  const UI = (window.BrovexMasterUI = window.BrovexMasterUI || {});

  UI.showToast = function (message, durationMs) {
    let el = document.getElementById("brxMasterToast");
    if (!el) {
      el = document.createElement("div");
      el.id = "brxMasterToast";
      el.className = "brx-toast";
      el.setAttribute("role", "status");
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.hidden = false;
    clearTimeout(UI._toastTimer);
    UI._toastTimer = setTimeout(() => { el.hidden = true; }, durationMs || 3000);
  };

  UI.openModal = function (opts) {
    opts = opts || {};
    const modal = document.getElementById("brxMasterModal");
    if (!modal) return;
    const titleEl = document.getElementById("brxMasterModalTitle");
    const subEl = document.getElementById("brxMasterModalSub");
    const bodyEl = document.getElementById("brxMasterModalBody");
    const draftBtn = modal.querySelector("[data-brx-modal-draft]");
    const saveBtn = modal.querySelector("[data-brx-modal-save]");
    if (titleEl) titleEl.textContent = opts.title || "Record";
    if (subEl) {
      subEl.textContent = opts.subtitle || "";
      subEl.hidden = !opts.subtitle;
    }
    if (bodyEl && opts.html !== undefined) bodyEl.innerHTML = opts.html;
    if (draftBtn) {
      draftBtn.hidden = !opts.showDraft;
      draftBtn.onclick = function () {
        if (typeof opts.onDraft === "function") opts.onDraft();
        UI.closeModal();
        UI.showToast(opts.draftToast || "Saved as Draft");
      };
    }
    if (saveBtn) {
      saveBtn.textContent = opts.saveLabel || "Save";
      saveBtn.onclick = function () {
        if (typeof opts.onSave === "function") opts.onSave();
        UI.closeModal();
        UI.showToast(opts.saveToast || "Saved to listing");
      };
    }
    modal.hidden = false;
  };

  UI.closeModal = function () {
    const modal = document.getElementById("brxMasterModal");
    if (modal) modal.hidden = true;
  };

  UI.openScanPopup = function (onScan) {
    UI.openModal({
      title: "Scan Barcode / QR",
      subtitle: "Use camera or USB/Bluetooth scanner. Auto-closes after scan.",
      saveLabel: "Apply Code",
      showDraft: false,
      html: '<input type="text" id="brxScanCodeInput" class="brx-gemini-input" style="width:100%;border:1px solid var(--brx-border);border-radius:10px;padding:12px;" placeholder="Scan or enter barcode / QR..." autofocus>',
      onSave: function () {
        const val = (document.getElementById("brxScanCodeInput") || {}).value || "";
        if (val && typeof onScan === "function") onScan(val.trim());
      },
      saveToast: "Code applied"
    });
    setTimeout(() => {
      const inp = document.getElementById("brxScanCodeInput");
      if (inp) inp.focus();
    }, 40);
  };

  UI.openPrintPopup = function (opts) {
    opts = opts || {};
    UI.openModal({
      title: opts.title || "Print Properties",
      subtitle: "Select layout and print. Auto-closes afterwards.",
      saveLabel: "Print",
      showDraft: false,
      html: '<div style="display:grid;gap:12px;"><label>Paper Size <select id="brxPrintSize" style="width:100%;padding:10px;border:1px solid var(--brx-border);border-radius:10px;background:var(--brx-surface);color:var(--brx-text);"><option value="a4">A4 Standard</option><option value="thermal80">Thermal 80mm</option><option value="a5">A5 Compact</option></select></label></div>',
      onSave: function () { window.print(); },
      saveToast: "Print dialog opened"
    });
  };

  UI.handleGeminiSubmit = function (evt, form) {
    const inp = form.querySelector("[data-brx-search-input]");
    if (inp) {
      document.dispatchEvent(new CustomEvent("brx:search", { detail: { query: inp.value.trim() } }));
    }
    if (!form.getAttribute("action")) {
      evt.preventDefault();
      return false;
    }
    return true;
  };

  UI.initGeminiBars = function () {
    document.querySelectorAll("[data-brx-gemini-bar]").forEach((bar) => {
      if (bar.dataset.brxReady) return;
      bar.dataset.brxReady = "1";
      const toggle = bar.querySelector("[data-brx-plus-toggle]");
      const menu = bar.querySelector("[data-brx-plus-menu]");
      const input = bar.querySelector("[data-brx-search-input]");
      const clearBtn = bar.querySelector("[data-brx-clear-btn]");
      const micBtn = bar.querySelector("[data-brx-mic-btn]");
      const uploadInp = bar.querySelector("[data-brx-upload-input]");

      if (toggle && menu) {
        toggle.addEventListener("click", (e) => {
          e.stopPropagation();
          const open = menu.hidden;
          menu.hidden = !open;
          toggle.setAttribute("aria-expanded", String(open));
        });
      }

      bar.querySelectorAll("[data-brx-action]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const action = btn.dataset.brxAction;
          if (menu) menu.hidden = true;
          if (toggle) toggle.setAttribute("aria-expanded", "false");
          if (action === "search" && input) {
            input.focus();
          } else if (action === "upload" && uploadInp) {
            if (btn.dataset.accept) uploadInp.accept = btn.dataset.accept;
            uploadInp.click();
          } else if (action === "scan") {
            UI.openScanPopup((code) => {
              if (input) {
                input.value = code;
                input.dispatchEvent(new Event("input", { bubbles: true }));
              }
            });
          } else if (action === "add") {
            const addUrl = bar.dataset.addUrl;
            const target = bar.dataset.addTarget;
            if (addUrl) {
              window.location.href = addUrl;
            } else if (target && document.querySelector(target)) {
              document.querySelector(target).click();
            } else {
              document.dispatchEvent(new CustomEvent("brx:add", { detail: { barId: bar.dataset.brxGeminiBar } }));
            }
          }
        });
      });

      if (input && clearBtn) {
        const syncClear = () => { clearBtn.hidden = !input.value; };
        input.addEventListener("input", syncClear);
        clearBtn.addEventListener("click", () => {
          input.value = "";
          syncClear();
          input.focus();
          document.dispatchEvent(new CustomEvent("brx:search", { detail: { query: "" } }));
        });
        syncClear();
      }

      if (micBtn && input) {
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR) {
          micBtn.hidden = true;
        } else {
          micBtn.addEventListener("click", () => {
            const rec = new SR();
            rec.lang = "en-IN";
            micBtn.classList.add("is-listening");
            rec.onresult = (e) => {
              const text = (e.results[0] && e.results[0][0] && e.results[0][0].transcript) || "";
              input.value = text;
              input.dispatchEvent(new Event("input", { bubbles: true }));
            };
            rec.onend = () => micBtn.classList.remove("is-listening");
            rec.onerror = () => micBtn.classList.remove("is-listening");
            rec.start();
          });
        }
      }
    });

    document.addEventListener("click", () => {
      document.querySelectorAll("[data-brx-plus-menu]").forEach((m) => { m.hidden = true; });
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        document.querySelectorAll("[data-brx-plus-menu]").forEach((m) => { m.hidden = true; });
        UI.closeModal();
      } else if (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || "")) {
        const first = document.querySelector("[data-brx-search-input]");
        if (first) { e.preventDefault(); first.focus(); }
      }
    });
    document.querySelectorAll("[data-brx-modal-close]").forEach((btn) => {
      btn.addEventListener("click", () => UI.closeModal());
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", UI.initGeminiBars);
  } else {
    UI.initGeminiBars();
  }
})();

/* BRX_V5_1_GEMINI_BEHAVIOR */
(function () {
  const UI = (window.BrovexMasterUI = window.BrovexMasterUI || {});

  UI.openUrlPopup = function (onUrl) {
    if (typeof UI.openModal !== "function") return;
    UI.openModal({
      title: "Add URL Link",
      subtitle: "Paste a product, document, or reference link. Auto-closes after applying.",
      saveLabel: "Apply Link",
      showDraft: false,
      html: '<input type="url" id="brxUrlLinkInput" class="brx-gemini-input" style="width:100%;border:1px solid var(--brx-border);border-radius:10px;padding:12px;" placeholder="https://..." autofocus>',
      onSave: function () {
        const val = ((document.getElementById("brxUrlLinkInput") || {}).value || "").trim();
        if (val) {
          if (typeof onUrl === "function") onUrl(val);
          document.dispatchEvent(new CustomEvent("brx:url", { detail: { url: val } }));
        }
      },
      saveToast: "URL link applied"
    });
    setTimeout(function () {
      const inp = document.getElementById("brxUrlLinkInput");
      if (inp) inp.focus();
    }, 40);
  };

  function enhanceGeminiState() {
    document.querySelectorAll("[data-brx-gemini-bar]").forEach(function (bar) {
      if (bar.dataset.brxV51Ready) return;
      bar.dataset.brxV51Ready = "1";
      const input = bar.querySelector("[data-brx-search-input]");
      const sendBtn = bar.querySelector("[data-brx-send-btn]");
      const clearBtn = bar.querySelector("[data-brx-clear-btn]");
      const menu = bar.querySelector("[data-brx-plus-menu]");
      const toggle = bar.querySelector("[data-brx-plus-toggle]");

      function syncButtons() {
        const hasText = !!(input && input.value && input.value.trim().length > 0);
        // Gemini rule: empty = Mic only; typed/spoken = Mic + Send appear
        if (sendBtn) sendBtn.hidden = !hasText;
        if (clearBtn) clearBtn.hidden = !hasText;
      }

      if (input) {
        input.addEventListener("input", syncButtons);
        input.addEventListener("keyup", syncButtons);
        input.addEventListener("change", syncButtons);
        syncButtons();
      }
      if (clearBtn) {
        clearBtn.addEventListener("click", function () {
          setTimeout(syncButtons, 0);
        });
      }

      bar.querySelectorAll('[data-brx-action="url"]').forEach(function (btn) {
        btn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          if (menu) menu.hidden = true;
          if (toggle) toggle.setAttribute("aria-expanded", "false");
          UI.openUrlPopup(function (url) {
            if (input) {
              input.value = url;
              input.dispatchEvent(new Event("input", { bubbles: true }));
              syncButtons();
            }
          });
        });
      });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", enhanceGeminiState);
  else enhanceGeminiState();
})();


/* BROVEX V2 GLOBAL PREVIEW & DEDUPE */
(function() {
  function getActiveModalForm() {
    const body = document.getElementById("brxMasterModalBody") || document.querySelector(".brx-modal-body");
    return body ? body.querySelector("form") : null;
  }

  function escHtml(v) {
    return String(v ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  }

  function labelForField(el, form) {
    if (el.id) {
      const l = form.querySelector(`label[for="${CSS.escape(el.id)}"]`);
      if (l && l.textContent.trim()) return l.textContent.trim();
    }
    const wrap = el.closest("div");
    const l2 = wrap ? wrap.querySelector("label") : null;
    if (l2 && l2.textContent.trim()) return l2.textContent.trim();
    return (el.name || el.placeholder || "Field").replace(/_/g, " ");
  }

  function openGlobalPreview() {
    const form = getActiveModalForm();
    const overlay = document.getElementById("brxGlobalPreviewOverlay");
    const body = document.getElementById("brxPrevBody");
    const titleEl = document.getElementById("brxMasterModalTitle");
    if (!overlay || !body || !form) return;

    document.getElementById("brxPrevTitle").textContent = (titleEl ? titleEl.textContent : "Document") + " — Preview";
    document.getElementById("brxPrevTime").textContent = new Date().toLocaleString("en-IN");

    const fields = [];
    form.querySelectorAll("input, select, textarea").forEach(el => {
      if (el.type === "hidden" || el.type === "password" || el.type === "submit" || el.type === "button" || el.type === "reset") return;
      if (el.closest("table")) return;
      let val = "";
      if (el.type === "checkbox") val = el.checked ? "Yes" : "No";
      else if (el.tagName === "SELECT") val = el.options[el.selectedIndex] ? el.options[el.selectedIndex].text : el.value;
      else if (el.type === "file") val = el.files && el.files.length ? el.files[0].name : "—";
      else val = (el.value || "").trim();
      if (!val && el.type !== "checkbox") return;
      fields.push({ label: labelForField(el, form), val });
    });

    let html = '<div class="brx-v2-preview-grid">' + fields.map(f =>
      `<div class="brx-v2-preview-item"><div class="brx-v2-preview-label">${escHtml(f.label)}</div><div class="brx-v2-preview-val">${escHtml(f.val)}</div></div>`
    ).join("") + "</div>";

    // Include any line-item table inside the form
    form.querySelectorAll("table").forEach(tbl => {
      const rows = Array.from(tbl.querySelectorAll("tbody tr")).map(tr => {
        const cells = Array.from(tr.querySelectorAll("td")).slice(0, -1).map(td => {
          const inp = td.querySelector("input, select");
          if (inp) return inp.tagName === "SELECT" && inp.options[inp.selectedIndex] ? inp.options[inp.selectedIndex].text : inp.value;
          return td.textContent.trim();
        });
        return cells.some(Boolean) ? "<tr>" + cells.map(c => `<td style="border:1px solid #cbd5e1;padding:6px 8px;">${escHtml(c)}</td>`).join("") + "</tr>" : "";
      }).filter(Boolean);
      if (rows.length) {
        const head = Array.from(tbl.querySelectorAll("thead th")).slice(0, -1).map(th => `<th style="border:1px solid #cbd5e1;padding:6px 8px;background:#f1f5f9;text-align:left;">${escHtml(th.textContent.trim())}</th>`).join("");
        html += `<table style="width:100%;border-collapse:collapse;margin-top:16px;font-size:12px;"><thead><tr>${head}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
      }
    });

    body.innerHTML = html || '<p style="color:#64748b;padding:16px 0;">No details entered yet.</p>';
    overlay.hidden = false;
  }

  document.addEventListener("click", function(e) {
    if (e.target.closest("[data-brx-modal-preview]")) {
      e.preventDefault();
      openGlobalPreview();
      return;
    }
    if (e.target.closest("#brxPrevBackBtn")) {
      document.getElementById("brxGlobalPreviewOverlay").hidden = true;
      return;
    }
    if (e.target.closest("#brxPrevPrintBtn")) {
      document.body.classList.add("brx-v2-printing");
      window.print();
      setTimeout(() => document.body.classList.remove("brx-v2-printing"), 400);
      return;
    }
    if (e.target.closest("#brxPrevConfirmBtn")) {
      document.getElementById("brxGlobalPreviewOverlay").hidden = true;
      const saveBtn = document.querySelector("[data-brx-modal-save], #brxMasterModalSave");
      if (saveBtn) saveBtn.click();
      else {
        const form = getActiveModalForm();
        if (form) form.requestSubmit ? form.requestSubmit() : form.submit();
      }
    }
  });
})();
