/* Brovex Shared Reference Library UI (+ Use in My Shop)
 * Separate SoC module — calls /shared-reference-search/ and /shared-reference-clone/.
 * Never exposes another seller's price, SKU, or stock.
 */
(function () {
  if (window.__brxSharedRefInit) return;
  window.__brxSharedRefInit = true;

  const SEARCH_URL = "/api/v1/catalogs/core_catalogs/shared-reference-search/";
  const CLONE_URL = "/api/v1/catalogs/core_catalogs/shared-reference-clone/";
  let addedAny = false;
  let searchTimer = null;

  function getCsrf() {
    const inp = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (inp && inp.value) return inp.value;
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
  }

  function ensureModal() {
    let overlay = document.getElementById("brxSharedRefModal");
    if (overlay) return overlay;

    overlay = document.createElement("div");
    overlay.id = "brxSharedRefModal";
    overlay.style.cssText =
      "display:none;position:fixed;inset:0;z-index:9999;background:rgba(15,23,42,0.58);" +
      "align-items:center;justify-content:center;padding:12px;backdrop-filter:blur(2px);";

    overlay.innerHTML =
      '<div style="width:min(820px,96vw);max-height:88vh;display:flex;flex-direction:column;background:#fff;border-radius:18px;border:1px solid #a7f3d0;box-shadow:0 24px 60px rgba(15,23,42,0.32);overflow:hidden;">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;padding:12px 16px;background:linear-gradient(90deg,#065f46,#059669);color:#fff;">' +
          '<div style="font-weight:800;font-size:15px;">Brovex Shared Reference Library &middot; 1-Click Clone</div>' +
          '<button type="button" id="brxRefCloseBtn" style="background:rgba(255,255,255,0.2);border:none;color:#fff;font-weight:800;font-size:16px;padding:2px 10px;border-radius:8px;cursor:pointer;">&times;</button>' +
        '</div>' +
        '<div style="padding:10px 14px;border-bottom:1px solid #e2e8f0;display:flex;gap:8px;align-items:center;background:#f8fafc;">' +
          '<input id="brxRefSearchInp" type="text" placeholder="Search by Product Name, Brand, GS1 Barcode, or HSN..." ' +
            'style="flex:1;padding:8px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:13.5px;color:#0f172a;background:#fff;outline:none;">' +
          '<button type="button" id="brxRefSearchBtn" style="padding:8px 14px;border:none;border-radius:10px;background:#059669;color:#fff;font-weight:800;font-size:13px;cursor:pointer;white-space:nowrap;">Search</button>' +
        '</div>' +
        '<div id="brxRefStatus" style="padding:6px 14px;font-size:12px;color:#475569;background:#fff;border-bottom:1px solid #f1f5f9;">Enter a name/barcode or browse approved GS1 reference items.</div>' +
        '<div id="brxRefResults" style="flex:1;overflow-y:auto;padding:10px 14px;display:flex;flex-direction:column;gap:8px;background:#f8fafc;"></div>' +
      '</div>';

    document.body.appendChild(overlay);

    const closeModal = function () {
      overlay.style.display = "none";
      if (addedAny) {
        addedAny = false;
        window.location.reload();
      }
    };

    overlay.addEventListener("click", function (e) {
      if (e.target === overlay) closeModal();
    });
    document.getElementById("brxRefCloseBtn").onclick = closeModal;

    const inp = document.getElementById("brxRefSearchInp");
    document.getElementById("brxRefSearchBtn").onclick = function () { runSearch(inp.value.trim()); };
    inp.addEventListener("input", function () {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(function () { runSearch(inp.value.trim()); }, 280);
    });
    inp.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { e.preventDefault(); runSearch(inp.value.trim()); }
    });

    return overlay;
  }

  function renderResults(items) {
    const box = document.getElementById("brxRefResults");
    if (!items || !items.length) {
      box.innerHTML =
        '<div style="padding:26px 16px;text-align:center;color:#64748b;font-size:13px;">' +
          'No approved GS1 reference items found yet. Try <strong>Worldwide</strong> search to import new verified products first.' +
        '</div>';
      return;
    }

    box.innerHTML = items.map(function (it) {
      const badge = it.source_tier === "BROVEX_SUPERUSER_MASTER"
        ? '<span style="padding:2px 7px;border-radius:9999px;background:#eef2ff;color:#312e81;font-size:10.5px;font-weight:800;">Brovex Master</span>'
        : '<span style="padding:2px 7px;border-radius:9999px;background:#ecfdf5;color:#065f46;font-size:10.5px;font-weight:800;">Shared GS1</span>';
      const thumb = it.image_url
        ? '<img src="' + esc(it.image_url) + '" alt="" style="width:46px;height:46px;object-fit:contain;border-radius:8px;border:1px solid #e2e8f0;background:#fff;flex-shrink:0;">'
        : '<div style="width:46px;height:46px;border-radius:8px;border:1px solid #e2e8f0;background:#e2e8f0;display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;color:#64748b;flex-shrink:0;">GS1</div>';

      const actionHtml = it.already_in_shop
        ? '<span style="padding:6px 10px;border-radius:8px;background:#f1f5f9;color:#64748b;font-size:11.5px;font-weight:800;white-space:nowrap;">&#10003; In My Shop</span>'
        : '<button type="button" class="brx-ref-open-clone" data-ref-id="' + it.id + '" style="padding:6px 12px;border:none;border-radius:8px;background:#059669;color:#fff;font-size:12px;font-weight:800;cursor:pointer;white-space:nowrap;">+ Use in My Shop</button>';

      return (
        '<div class="brx-ref-row" data-row-id="' + it.id + '" style="background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:10px;">' +
          '<div style="display:flex;align-items:center;gap:10px;">' +
            thumb +
            '<div style="flex:1;min-width:0;">' +
              '<div style="font-weight:800;font-size:13.5px;color:#0f172a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(it.name) + '</div>' +
              '<div style="font-size:11.5px;color:#475569;display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:2px;">' +
                (it.brand_name ? '<span><strong>' + esc(it.brand_name) + '</strong></span>' : '') +
                '<span style="font-family:monospace;color:#334155;">' + esc(it.barcode_gtin) + '</span>' +
                (it.hsn_sac_code ? '<span>HSN: ' + esc(it.hsn_sac_code) + '</span>' : '') +
                '<span>GST: ' + esc(it.gst_percentage) + '%</span>' +
                badge +
              '</div>' +
            '</div>' +
            '<div class="brx-ref-act">' + actionHtml + '</div>' +
          '</div>' +
          '<div class="brx-ref-clone-form" style="display:none;margin-top:8px;padding-top:8px;border-top:1px dashed #cbd5e1;flex-wrap:wrap;gap:8px;align-items:center;">' +
            '<input type="number" step="0.01" min="0" placeholder="Selling Price (Rs)" class="brx-cf-price" style="width:140px;padding:6px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;color:#0f172a;">' +
            '<input type="number" step="0.01" min="0" placeholder="MRP (optional)" class="brx-cf-mrp" style="width:130px;padding:6px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;color:#0f172a;">' +
            '<select class="brx-cf-mode" style="padding:6px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;color:#0f172a;background:#fff;">' +
              '<option value="both" selected>POS + Online</option>' +
              '<option value="pos_only">POS Only (Instant)</option>' +
            '</select>' +
            '<button type="button" class="brx-cf-save" data-ref-id="' + it.id + '" style="padding:6px 14px;border:none;border-radius:8px;background:#1e3a8a;color:#fff;font-size:12px;font-weight:800;cursor:pointer;">Save to My Shop</button>' +
            '<span class="brx-cf-msg" style="font-size:11.5px;color:#dc2626;font-weight:700;"></span>' +
          '</div>' +
        '</div>'
      );
    }).join("");

    box.querySelectorAll(".brx-ref-open-clone").forEach(function (btn) {
      btn.onclick = function () {
        const row = btn.closest(".brx-ref-row");
        const form = row.querySelector(".brx-ref-clone-form");
        const open = form.style.display === "flex";
        form.style.display = open ? "none" : "flex";
        if (!open) form.querySelector(".brx-cf-price").focus();
      };
    });

    box.querySelectorAll(".brx-cf-save").forEach(function (saveBtn) {
      saveBtn.onclick = function () {
        const row = saveBtn.closest(".brx-ref-row");
        const price = row.querySelector(".brx-cf-price").value.trim();
        const mrp = row.querySelector(".brx-cf-mrp").value.trim();
        const mode = row.querySelector(".brx-cf-mode").value;
        const msg = row.querySelector(".brx-cf-msg");
        if (mode !== "pos_only" && (!price || Number(price) <= 0)) {
          msg.style.color = "#dc2626";
          msg.textContent = "Enter Selling Price > 0 (or pick POS Only).";
          return;
        }
        saveBtn.disabled = true;
        saveBtn.textContent = "Saving...";
        msg.textContent = "";

        fetch(CLONE_URL, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrf(),
          },
          body: JSON.stringify({
            ref_id: Number(saveBtn.getAttribute("data-ref-id")),
            selling_price: price || "0.00",
            mrp_price: mrp || null,
            listing_mode: mode,
          }),
        })
          .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
          .then(function (res) {
            if (!res.ok || !res.d.ok) {
              saveBtn.disabled = false;
              saveBtn.textContent = "Save to My Shop";
              msg.style.color = "#dc2626";
              msg.textContent = res.d.error || "Could not add item.";
              return;
            }
            addedAny = true;
            row.querySelector(".brx-ref-clone-form").style.display = "none";
            row.querySelector(".brx-ref-act").innerHTML =
              '<span style="padding:6px 10px;border-radius:8px;background:#dcfce7;color:#166534;font-size:11.5px;font-weight:800;white-space:nowrap;">&#10003; Added</span>';
          })
          .catch(function () {
            saveBtn.disabled = false;
            saveBtn.textContent = "Save to My Shop";
            msg.style.color = "#dc2626";
            msg.textContent = "Network error. Please retry.";
          });
      };
    });
  }

  function runSearch(q) {
    const status = document.getElementById("brxRefStatus");
    status.textContent = "Searching Brovex Shared Reference...";
    fetch(SEARCH_URL + "?q=" + encodeURIComponent(q || "") + "&limit=25")
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (!data.ok) {
          status.textContent = data.error || "Search failed.";
          return;
        }
        status.textContent = "Showing " + data.count + " verified GS1 reference item(s) — prices remain private.";
        renderResults(data.results || []);
      })
      .catch(function () {
        status.textContent = "Network error while searching Shared Reference.";
      });
  }

  function injectButton() {
    if (document.getElementById("brxSharedRefTriggerBtn")) return;
    const anchor = document.getElementById("wwSearchTriggerBtn");
    if (!anchor || !anchor.parentNode) return;
    const btn = document.createElement("button");
    btn.id = "brxSharedRefTriggerBtn";
    btn.type = "button";
    btn.innerHTML = "+ Brovex Library";
    btn.title = "1-click clone from approved Brovex GS1 Shared Reference Library";
    btn.style.cssText =
      "padding:6px 12px;border-radius:9999px;border:1px solid #059669;background:#ecfdf5;color:#065f46;" +
      "font-weight:800;font-size:12.5px;cursor:pointer;white-space:nowrap;flex-shrink:0;margin-left:6px;";
    btn.onclick = function () {
      const ov = ensureModal();
      ov.style.display = "flex";
      const inp = document.getElementById("brxRefSearchInp");
      setTimeout(function () { inp.focus(); }, 60);
      runSearch(inp.value.trim());
    };
    anchor.parentNode.insertBefore(btn, anchor.nextSibling);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { setTimeout(injectButton, 250); });
  } else {
    setTimeout(injectButton, 250);
  }
  setTimeout(injectButton, 1200);
})();
