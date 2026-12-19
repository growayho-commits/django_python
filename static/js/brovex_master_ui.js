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

  window.BrovexMasterUI = {
    version: '20261219.1',
    showToast: showToast,
    openModal: openModal,
    closeModal: closeModal
  };
})(window, document);
