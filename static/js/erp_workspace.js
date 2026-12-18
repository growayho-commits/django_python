/* Brovex erp_workspace JS (extracted verbatim, no Django tags) */

let _posAttachedMember = null;
async function onUnifiedPosInput(val, isEnter) {
  const raw = (val || "").trim();
  const isUrlMember = /\/m\/[A-Za-z0-9\-]+/.test(raw);
  const norm = raw.replace(/[\s\-]/g, "").toUpperCase();
  const isIdLike = /^[A-Z]{2}[0-9A-HJKMNP-TV-Z]{8}$/.test(norm);
  if (isUrlMember || isIdLike) {
    try {
      const res = await fetch(`/api/v1/users/members/api/pos-lookup/?q=${encodeURIComponent(raw)}`);
      const d = await res.json();
      const badge = document.getElementById("posAttachedMemberBadge");
      if (d.ok && badge) {
        _posAttachedMember = d;
        badge.innerHTML = `<i class="fa-solid fa-id-card mr-1"></i> ${d.name} (${d.member_id}) <button type="button" onclick="clearPosMember()" class="ml-1 font-black cursor-pointer">&times;</button>`;
        badge.classList.remove("hidden");
        const inp = document.getElementById("posItemSearch");
        if (inp) inp.value = "";
        return;
      } else if (isEnter && badge) {
        badge.textContent = d.error || "Member not found";
        badge.className = "px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 text-[11px] font-bold";
        badge.classList.remove("hidden");
        return;
      }
    } catch (e) {}
  }
  if (typeof loadItems === "function") loadItems();
}
function clearPosMember() {
  _posAttachedMember = null;
  const badge = document.getElementById("posAttachedMemberBadge");
  if (badge) { badge.classList.add("hidden"); badge.textContent = ""; }
}

function getErpCsrf() {
  const m = document.cookie.match(/csrftoken=([^;]+)/);
  return m ? m[1] : "";
}
async function syncMarketplaceToErp() {
  const r = await fetch("/api/v1/finances/erp/marketplace-sync/", {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-CSRFToken": getErpCsrf()},
    body: "{}"
  });
  const d = await r.json();
  alert(d.ok ? `Synced ${d.catalogs_synced} Catalogs & ${d.orders_synced} Orders!` : "Sync failed");
  location.reload();
}
function toggleErpExtraSuite() {
  const p = document.getElementById("erp-extra-suite-panel");
  p.style.display = p.style.display === "none" ? "block" : "none";
  if (p.style.display === "block") loadExtraTab("accountant");
}
async function postExtra(ep, payload, reloadTab) {
  const r = await fetch(`/api/v1/finances/erp/${ep}/`, {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-CSRFToken": getErpCsrf()},
    body: JSON.stringify(payload)
  });
  const d = await r.json();
  if (!d.ok) { alert(d.error || "Action failed"); return; }
  loadExtraTab(reloadTab);
}
async function loadExtraTab(tab) {
  const box = document.getElementById("erp-extra-suite-body");
  box.innerHTML = "Loading...";
  const r = await fetch(`/api/v1/finances/erp/${tab}/`);
  const d = await r.json();
  if (tab === "accountant") {
    const accRows = (d.accounts || []).map(a => `<tr><td>${a.code}</td><td>${a.name}</td><td>${a.account_type}</td><td>₹${a.opening_balance}</td></tr>`).join("");
    const jRows = (d.journals || []).map(j => `<tr><td>${j.journal_number}</td><td>${j.journal_date}</td><td>${j.notes}</td><td>₹${j.total_debit}</td></tr>`).join("");
    box.innerHTML = `
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
        <div>
          <h6>Chart of Accounts</h6>
          <div style="display:flex;gap:6px;margin-bottom:8px;">
            <input id="coa-code" placeholder="Code" style="width:70px" class="form-control form-control-sm">
            <input id="coa-name" placeholder="Account Name" class="form-control form-control-sm">
            <select id="coa-type" class="form-select form-select-sm" style="width:110px"><option>EXPENSE</option><option>INCOME</option><option>ASSET</option><option>LIABILITY</option><option>EQUITY</option></select>
            <button type="button" class="btn btn-sm btn-primary" onclick="postExtra('accountant',{action:'account',code:document.getElementById('coa-code').value,name:document.getElementById('coa-name').value,account_type:document.getElementById('coa-type').value},'accountant')">Add</button>
          </div>
          <table class="table table-sm table-bordered"><thead><tr><th>Code</th><th>Name</th><th>Type</th><th>Opening</th></tr></thead><tbody>${accRows}</tbody></table>
        </div>
        <div>
          <h6>Manual Journals (Balanced Dr = Cr)</h6>
          <div style="display:flex;gap:6px;margin-bottom:8px;">
            <input id="jrn-note" placeholder="Journal Note" class="form-control form-control-sm">
            <input id="jrn-amt" type="number" placeholder="Amount ₹" style="width:110px" class="form-control form-control-sm">
            <button type="button" class="btn btn-sm btn-success" onclick="postExtra('accountant',{action:'journal',notes:document.getElementById('jrn-note').value,lines_json:[{account:'Cash on Hand',debit:document.getElementById('jrn-amt').value,credit:0},{account:'Sales Revenue',debit:0,credit:document.getElementById('jrn-amt').value}]},'accountant')">Post JRN</button>
          </div>
          <table class="table table-sm table-bordered"><thead><tr><th>#</th><th>Date</th><th>Note</th><th>Amount</th></tr></thead><tbody>${jRows}</tbody></table>
        </div>
      </div>`;
  } else if (tab === "price-lists") {
    const rows = (d.price_lists || []).map(x => `<tr><td>${x.name}</td><td>${x.list_type}</td><td>${x.adjustment_pct}%</td></tr>`).join("");
    box.innerHTML = `
      <div style="display:flex;gap:8px;margin-bottom:10px;">
        <input id="pl-name" placeholder="Price List Name" class="form-control form-control-sm" style="max-width:220px">
        <select id="pl-type" class="form-select form-select-sm" style="max-width:140px"><option value="SALE">SALE</option><option value="PURCHASE">PURCHASE</option></select>
        <input id="pl-pct" type="number" placeholder="Adj %" class="form-control form-control-sm" style="max-width:100px">
        <button type="button" class="btn btn-sm btn-primary" onclick="postExtra('price-lists',{name:document.getElementById('pl-name').value,list_type:document.getElementById('pl-type').value,adjustment_pct:document.getElementById('pl-pct').value||0},'price-lists')">Create Price List</button>
      </div>
      <table class="table table-sm table-bordered"><thead><tr><th>Name</th><th>Type</th><th>Adjustment %</th></tr></thead><tbody>${rows}</tbody></table>`;
  } else if (tab === "inventory-adjustments") {
    const rows = (d.adjustments || []).map(x => `<tr><td>${x.item_name}</td><td>${x.qty_delta}</td><td>${x.reason}</td><td>${x.adjusted_at.slice(0,10)}</td></tr>`).join("");
    box.innerHTML = `
      <div style="display:flex;gap:8px;margin-bottom:10px;">
        <input id="adj-item" type="number" placeholder="Item ID" class="form-control form-control-sm" style="max-width:110px">
        <input id="adj-qty" type="number" placeholder="Qty (+/-)" class="form-control form-control-sm" style="max-width:110px">
        <input id="adj-reason" placeholder="Reason (Damaged/Audit)" class="form-control form-control-sm" style="max-width:220px">
        <button type="button" class="btn btn-sm btn-warning" onclick="postExtra('inventory-adjustments',{item_id:document.getElementById('adj-item').value,qty_delta:document.getElementById('adj-qty').value,reason:document.getElementById('adj-reason').value},'inventory-adjustments')">Adjust Stock</button>
      </div>
      <table class="table table-sm table-bordered"><thead><tr><th>Item</th><th>Qty Delta</th><th>Reason</th><th>Date</th></tr></thead><tbody>${rows}</tbody></table>`;
  } else if (tab === "projects") {
    const rows = (d.projects || []).map(x => `<tr><td>#${x.id} ${x.name}</td><td>₹${x.hourly_rate}/hr</td><td>${x.status}</td><td><button type="button" class="btn btn-xs btn-outline-success" onclick="postExtra('projects',{action:'bill_project',project_id:${x.id}},'projects')">1-Click Bill</button></td></tr>`).join("");
    box.innerHTML = `
      <div style="display:flex;gap:8px;margin-bottom:10px;">
        <input id="prj-name" placeholder="Project Name" class="form-control form-control-sm" style="max-width:220px">
        <input id="prj-rate" type="number" placeholder="Hourly Rate ₹" class="form-control form-control-sm" style="max-width:130px">
        <button type="button" class="btn btn-sm btn-primary" onclick="postExtra('projects',{action:'project',name:document.getElementById('prj-name').value,hourly_rate:document.getElementById('prj-rate').value||500},'projects')">Add Project</button>
      </div>
      <table class="table table-sm table-bordered"><thead><tr><th>Project</th><th>Rate</th><th>Status</th><th>Action</th></tr></thead><tbody>${rows}</tbody></table>`;
  } else if (tab === "documents") {
    const rows = (d.documents || []).map(x => `<tr><td>${x.title}</td><td>${x.category}</td><td>${x.linked_ref}</td><td>${x.file_url}</td></tr>`).join("");
    box.innerHTML = `
      <div style="display:flex;gap:8px;margin-bottom:10px;">
        <input id="doc-title" placeholder="Document Title" class="form-control form-control-sm" style="max-width:200px">
        <input id="doc-ref" placeholder="Ref (INV/DC #)" class="form-control form-control-sm" style="max-width:140px">
        <input id="doc-url" placeholder="File URL / Path" class="form-control form-control-sm" style="max-width:220px">
        <button type="button" class="btn btn-sm btn-primary" onclick="postExtra('documents',{title:document.getElementById('doc-title').value,linked_ref:document.getElementById('doc-ref').value,file_url:document.getElementById('doc-url').value},'documents')">Save Doc</button>
      </div>
      <table class="table table-sm table-bordered"><thead><tr><th>Title</th><th>Category</th><th>Linked Ref</th><th>URL</th></tr></thead><tbody>${rows}</tbody></table>`;
  } else if (tab === "workflows") {
    const rows = (d.workflows || []).map(x => `<tr><td>${x.name}</td><td>${x.trigger_event}</td><td>${x.condition_text}</td><td>${x.action_type}</td></tr>`).join("");
    box.innerHTML = `
      <div style="display:flex;gap:8px;margin-bottom:10px;">
        <input id="wf-name" placeholder="Rule Name" class="form-control form-control-sm" style="max-width:200px">
        <select id="wf-trig" class="form-select form-select-sm" style="max-width:170px"><option>INVOICE_OVERDUE</option><option>LOW_STOCK</option><option>DC_RETURN_DUE</option></select>
        <input id="wf-cond" placeholder="Condition (e.g. Due > 7d)" class="form-control form-control-sm" style="max-width:180px">
        <button type="button" class="btn btn-sm btn-primary" onclick="postExtra('workflows',{name:document.getElementById('wf-name').value,trigger_event:document.getElementById('wf-trig').value,condition_text:document.getElementById('wf-cond').value},'workflows')">Add Rule</button>
      </div>
      <table class="table table-sm table-bordered"><thead><tr><th>Rule</th><th>Trigger</th><th>Condition</th><th>Action</th></tr></thead><tbody>${rows}</tbody></table>`;
  }
}

function startVoiceMic() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { alert("Voice Mic supported in Chrome/Edge"); return; }
  const rec = new SR();
  rec.lang = "ta-IN";
  rec.onresult = e => { document.getElementById("ai-voice-input").value = e.results[0][0].transcript; };
  rec.start();
}
async function submitAiBookkeeping(autoSave) {
  const txt = document.getElementById("ai-voice-input").value;
  const r = await fetch("/api/v1/finances/erp/ai-bookkeeping/", {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-CSRFToken": getErpCsrf()},
    body: JSON.stringify({text: txt, auto_save: autoSave})
  });
  const d = await r.json();
  document.getElementById("world-no1-output").innerHTML = d.ok
    ? `Parsed: <b>${d.parsed.entry_kind}</b> | Party: <b>${d.parsed.party_guess}</b> | ₹${d.parsed.amount} (${d.parsed.payment_mode}) ${d.parsed.saved ? "✅ Saved!" : ""}`
    : "Parse error";
}
async function loadAiCfoAndShield() {
  const r = await fetch("/api/v1/finances/erp/ai-cfo/?boost=10");
  const d = await r.json();
  if (!d.ok) return;
  const c = d.cfo_forecast;
  document.getElementById("world-no1-output").innerHTML =
    `📈 <b>AI CFO 30d/60d/90d Net:</b> 30d ₹${c.horizon_30d.net} | 60d ₹${c.horizon_60d.net} | 90d ₹${c.horizon_90d.net}<br>` +
    `📦 <b>Dead-Stock Alerts:</b> ${(d.dead_stock || []).length} items | 🔐 <b>MCA 11(g) Hash Shield:</b> ${d.audit_shield.mca_rule_11g_status} (${d.audit_shield.records_hashed} docs)`;
}
async function loadItcRadarTrust() {
  const r = await fetch("/api/v1/finances/erp/itc-radar-trust/");
  const d = await r.json();
  if (!d.ok) return;
  const topTrust = (d.party_trust || []).slice(0, 5).map(p => `${p.name}: Score ${p.trust_score}/100 ${p.upi_link ? `<a href="${p.upi_link}" style="color:#38bdf8">[UPI Pay]</a>` : ""}`).join(" | ");
  document.getElementById("world-no1-output").innerHTML =
    `🚨 GSTR-2B Unmatched Bills: <b>${d.radar.gstr2b_risk_count}</b> | ⏱️ MSME 45-Day Sec 43B(h) Risk: <b>${d.radar.msme_43bh_count}</b><br>🏆 Trust Scores: ${topTrust || "No parties yet"}`;
}
document.addEventListener("keydown", e => {
  if (e.altKey && e.key.toLowerCase() === "r") { e.preventDefault(); loadItcRadarTrust(); }
});
