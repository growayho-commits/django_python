/* Brovex 4-Stage Cascading Location Picker (v20261231.9)
   - State / Multi-State: State dropdown -> multi-add chips
   - District / Multi-District: State -> District dropdown -> multi-add chips
   - Taluk: State -> District -> Taluk (live geo) dropdown -> multi-add chips
   - Pincode: Direct 6-digit Verify/Search AND State -> District -> Taluk -> Pincode cascade -> multi-add chips */
(function(){
  if (window.BrovexLocationPicker && window.BrovexLocationPicker.version === "20261231.9") return;

  let INDIA_CACHE = null;
  let INDIA_PROMISE = null;
  const PIN_CACHE = {};
  const QUERY_CACHE = {};
  const CUSTOM_LABELS_KEY = "brx_pin_custom_labels";

  function loadCustomLabels(){
    try { return JSON.parse(localStorage.getItem(CUSTOM_LABELS_KEY) || "{}") || {}; }
    catch(e){ return {}; }
  }
  function saveCustomLabel(pin, label){
    if (!pin || !label) return;
    const map = loadCustomLabels();
    map[String(pin)] = String(label).trim();
    try { localStorage.setItem(CUSTOM_LABELS_KEY, JSON.stringify(map)); } catch(e){}
  }

  function injectStyles(){
    if (document.getElementById("brx-loc-picker-css")) return;
    const st = document.createElement("style");
    st.id = "brx-loc-picker-css";
    st.textContent = `
      .brx-lp-wrap{margin-top:6px;display:flex;flex-direction:column;gap:6px}
      .brx-lp-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
      .brx-lp-sel,.brx-lp-in{padding:6px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;background:#fff;color:#0f172a;min-height:36px}
      .brx-lp-btn{padding:6px 12px;border:none;border-radius:8px;font-size:12px;font-weight:700;background:#1d4ed8;color:#fff;cursor:pointer;min-height:36px}
      .brx-lp-btn-add{background:#15803d}
      .brx-lp-btn:disabled{opacity:.55;cursor:not-allowed}
      .brx-lp-chips{display:flex;flex-wrap:wrap;gap:6px}
      .brx-lp-chip{display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:999px;background:#eff6ff;border:1px solid #bfdbfe;color:#1e40af;font-size:12px;font-weight:600}
      .brx-lp-chip button{border:none;background:transparent;color:#1e40af;font-size:15px;line-height:1;cursor:pointer;padding:0 2px}
      .brx-lp-msg{font-size:12px;font-weight:600;color:#475569}
      .brx-lp-ok{color:#15803d}
      .brx-lp-warn{color:#b45309}
      .brx-lp-err{color:#b91c1c}
      .brx-lp-subrow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px;border:1px solid #bfdbfe;background:#f8fafc;border-radius:10px}
      .brx-lp-or{font-size:11px;font-weight:700;color:#64748b;text-transform:uppercase;padding:0 2px}
    `;
    document.head.appendChild(st);
  }

  function loadIndiaData(){
    if (INDIA_CACHE) return Promise.resolve(INDIA_CACHE);
    if (INDIA_PROMISE) return INDIA_PROMISE;
    INDIA_PROMISE = fetch("/static/data/india_states_districts.json", {cache:"force-cache"})
      .then(r => r.json())
      .then(d => { INDIA_CACHE = d || {}; return INDIA_CACHE; })
      .catch(() => { INDIA_CACHE = {}; return INDIA_CACHE; });
    return INDIA_PROMISE;
  }

  function cleanTaluk(po){
    const raw = (po.Block && po.Block !== "NA") ? po.Block : ((po.Taluk && po.Taluk !== "NA") ? po.Taluk : "");
    return String(raw || "").trim();
  }

  function normalizePostOffices(list){
    return (list || []).map(po => ({
      name: String(po.Name || "").trim(),
      taluk: cleanTaluk(po),
      district: String(po.District || "").trim(),
      state: String(po.State || "").trim(),
      pincode: String(po.Pincode || "").trim(),
      delivery: po.DeliveryStatus === "Delivery"
    })).filter(x => x.name || x.district || x.state);
  }

  async function lookupPincode(pin){
    const clean = String(pin || "").replace(/\D/g, "").slice(0, 6);
    if (clean.length !== 6) return { ok:false, error:"Enter valid 6-digit pincode" };
    if (PIN_CACHE[clean]) return PIN_CACHE[clean];
    try {
      const resp = await fetch("https://api.postalpincode.in/pincode/" + clean);
      const data = await resp.json();
      const first = Array.isArray(data) && data[0];
      if (first && first.Status === "Success" && Array.isArray(first.PostOffice) && first.PostOffice.length > 0) {
        const offices = normalizePostOffices(first.PostOffice);
        const po = offices.find(x => x.delivery) || offices[0];
        const fullParts = [];
        [po.name, po.taluk, po.district, po.state].forEach(p => {
          if (p && !fullParts.some(x => x.toLowerCase() === p.toLowerCase())) fullParts.push(p);
        });
        const res = {
          ok: true, pincode: clean, name: po.name, taluk: po.taluk,
          district: po.district, state: po.state, offices: offices, display: fullParts.join(", ")
        };
        PIN_CACHE[clean] = res;
        return res;
      }
      return { ok:false, error:"No matching location found" };
    } catch (e) {
      return { ok:false, offline:true, pincode:clean, offices:[], error:"API offline — add manually" };
    }
  }

  async function searchGeo(query){
    const q = String(query || "").trim();
    if (!q) return { ok:false, error:"Type a pincode or place name" };
    if (/^\d{6}$/.test(q)) return lookupPincode(q);
    const key = q.toLowerCase();
    if (QUERY_CACHE[key]) return QUERY_CACHE[key];
    try {
      const resp = await fetch("https://api.postalpincode.in/postoffice/" + encodeURIComponent(q));
      const data = await resp.json();
      const first = Array.isArray(data) && data[0];
      if (first && first.Status === "Success" && Array.isArray(first.PostOffice) && first.PostOffice.length > 0) {
        const offices = normalizePostOffices(first.PostOffice);
        const po = offices.find(x => x.delivery) || offices[0];
        const res = {
          ok: true, query: q, name: po.name, taluk: po.taluk,
          district: po.district, state: po.state, pincode: po.pincode,
          offices: offices, display: [po.name, po.taluk, po.district, po.state].filter(Boolean).join(", ")
        };
        QUERY_CACHE[key] = res;
        return res;
      }
      return { ok:false, error:"No matching location found for '" + q + "'" };
    } catch (e) {
      return { ok:false, offline:true, query:q, offices:[], error:"API offline — add manually" };
    }
  }

  function parseList(raw){
    let s = String(raw || "").trim();
    if (s.startsWith("[") && s.endsWith("]")) {
      s = s.slice(1, -1).split(",").map(x => x.trim().replace(/^['"]|['"]$/g, "")).filter(Boolean).join(", ");
    }
    return s.split(",").map(x => x.trim()).filter(Boolean);
  }

  function escHtml(s){
    return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }

  function filterByStateDistrict(offices, state, dist){
    const sL = (state || "").toLowerCase();
    const dL = (dist || "").toLowerCase();
    const exact = (offices || []).filter(o =>
      (!sL || o.state.toLowerCase() === sL) &&
      (!dL || o.district.toLowerCase() === dL || o.district.toLowerCase().includes(dL.slice(0, 5)))
    );
    return exact.length > 0 ? exact : (offices || []);
  }

  function extractTaluks(offices){
    const set = new Set();
    for (const o of (offices || [])) {
      const t = o.taluk || o.name;
      if (t) set.add(t);
    }
    return [...set].sort((a, b) => a.localeCompare(b));
  }

  function buildPinOptions(offices){
    const seen = new Set(), out = [];
    for (const o of (offices || [])) {
      if (!o.pincode) continue;
      const nm = o.name || o.taluk || o.district;
      const val = o.pincode + "||" + nm;
      const lbl = o.pincode + " — " + [o.name, o.taluk].filter(Boolean).join(", ");
      const k = val.toLowerCase();
      if (!seen.has(k)) { seen.add(k); out.push({ val, lbl }); }
    }
    return out.sort((a, b) => a.lbl.localeCompare(b.lbl));
  }

  function initOfficePincodeAutofill(pinEl, cityEl){
    if (!pinEl || !cityEl || pinEl.dataset.brxPinBound === "20261231.9") return;
    pinEl.dataset.brxPinBound = "20261231.9";
    const hint = document.createElement("small");
    hint.className = "brx-lp-msg";
    hint.style.display = "block";
    hint.style.marginTop = "3px";
    pinEl.insertAdjacentElement("afterend", hint);

    let lastPin = "";
    pinEl.addEventListener("input", async function(){
      const clean = (pinEl.value || "").replace(/\D/g, "").slice(0, 6);
      if (clean.length !== 6) { hint.textContent = ""; return; }
      if (clean === lastPin) return;
      lastPin = clean;
      hint.className = "brx-lp-msg";
      hint.textContent = "Checking pincode...";
      const res = await lookupPincode(clean);
      if (res.ok) {
        if (!cityEl.value.trim() && (res.name || res.district)) cityEl.value = res.name || res.district;
        hint.className = "brx-lp-msg brx-lp-ok";
        hint.textContent = "✓ " + res.display;
      } else {
        hint.className = "brx-lp-msg brx-lp-warn";
        hint.textContent = res.error || "Pincode not found";
      }
    });
  }

  function init(opts){
    injectStyles();
    const scopeSel = document.getElementById(opts.scopeId);
    const locInput = document.getElementById(opts.locId);
    const statusEl = opts.statusId ? document.getElementById(opts.statusId) : null;
    if (!scopeSel || !locInput) return;

    const officePinEl = opts.officePinName ? document.querySelector('input[name="' + opts.officePinName + '"]') : null;
    const officeCityEl = opts.officeCityName ? document.querySelector('input[name="' + opts.officeCityName + '"]') : null;
    if (officePinEl && officeCityEl) initOfficePincodeAutofill(officePinEl, officeCityEl);

    locInput.value = parseList(locInput.value).join(", ");

    const wrap = document.createElement("div");
    wrap.className = "brx-lp-wrap";
    const row = document.createElement("div");
    row.className = "brx-lp-row";
    const subrow = document.createElement("div");
    subrow.className = "brx-lp-subrow";
    subrow.style.display = "none";
    const chips = document.createElement("div");
    chips.className = "brx-lp-chips";
    const msg = document.createElement("div");
    msg.className = "brx-lp-msg";

    wrap.appendChild(row);
    wrap.appendChild(subrow);
    wrap.appendChild(chips);
    wrap.appendChild(msg);
    if (statusEl) statusEl.insertAdjacentElement("beforebegin", wrap);
    else locInput.insertAdjacentElement("afterend", wrap);

    function getValues(){ return parseList(locInput.value); }
    function setValues(arr){
      const uniq = [], seen = new Set();
      for (const v of arr) {
        const t = String(v || "").trim(), k = t.toLowerCase();
        if (t && !seen.has(k)) { seen.add(k); uniq.push(t); }
      }
      locInput.value = uniq.join(", ");
      renderChips();
      if (typeof opts.onUpdate === "function") opts.onUpdate();
    }
    function addValue(v){ if (v) setValues(getValues().concat([v])); }

    function getPinDisplayName(pin){
      const custom = loadCustomLabels();
      if (custom[pin]) return custom[pin];
      const cached = PIN_CACHE[pin];
      return (cached && cached.ok && cached.name) ? cached.name : "";
    }

    function renderChips(){
      const vals = getValues();
      chips.innerHTML = vals.map((v, idx) => {
        const pname = /^\d{6}$/.test(v) ? getPinDisplayName(v) : "";
        const label = pname ? (v + " (" + pname + ")") : v;
        return '<span class="brx-lp-chip" data-pin="' + escHtml(v) + '">' +
          '<span class="brx-lp-lbl">' + escHtml(label) + '</span>' +
          ' <button type="button" data-i="' + idx + '" aria-label="Remove">×</button>' +
        '</span>';
      }).join("");
      chips.querySelectorAll("button").forEach(btn => {
        btn.addEventListener("click", () => {
          setValues(getValues().filter((_, idx) => idx !== Number(btn.dataset.i)));
        });
      });
      vals.forEach(v => {
        if (/^\d{6}$/.test(v) && !getPinDisplayName(v)) {
          lookupPincode(v).then(res => {
            if (!res.ok || !res.name) return;
            const span = chips.querySelector('.brx-lp-chip[data-pin="' + v + '"] .brx-lp-lbl');
            if (span) span.textContent = v + " (" + (getPinDisplayName(v) || res.name) + ")";
          });
        }
      });
    }

    function showPinAdder(options, defaultPin){
      subrow.innerHTML = "";
      subrow.style.display = "flex";

      const drop = document.createElement("select");
      drop.className = "brx-lp-sel";
      drop.style.maxWidth = "100%";
      drop.innerHTML = '<option value="">Choose pincode / area (' + options.length + ')</option>' +
        options.map(o => '<option value="' + escHtml(o.val) + '">' + escHtml(o.lbl) + '</option>').join("");

      const editIn = document.createElement("input");
      editIn.type = "text";
      editIn.className = "brx-lp-in";
      editIn.style.width = "190px";
      editIn.placeholder = "Edit place name...";

      let selectedPin = defaultPin || "";
      if (options.length > 0) {
        const parts = options[0].val.split("||");
        selectedPin = parts[0];
        editIn.value = getPinDisplayName(selectedPin) || parts[1] || "";
      }

      drop.addEventListener("change", () => {
        if (!drop.value) return;
        const parts = drop.value.split("||");
        selectedPin = parts[0];
        editIn.value = parts[1] || "";
      });

      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "brx-lp-btn brx-lp-btn-add";
      addBtn.textContent = "+ Add Pincode";
      addBtn.addEventListener("click", () => {
        const edited = (editIn.value || "").trim();
        const pinToAdd = selectedPin || (/^\d{6}$/.test(edited) ? edited : "");
        if (!pinToAdd) {
          msg.className = "brx-lp-msg brx-lp-err";
          msg.textContent = "Choose a pincode from the dropdown.";
          return;
        }
        if (edited) saveCustomLabel(pinToAdd, edited);
        addValue(pinToAdd);
        msg.className = "brx-lp-msg brx-lp-ok";
        msg.textContent = "✓ Added " + pinToAdd + (edited ? " (" + edited + ")" : "") + " — pick more one by one.";
      });

      if (options.length > 0) subrow.appendChild(drop);
      subrow.appendChild(editIn);
      subrow.appendChild(addBtn);
    }

    async function renderControls(){
      const scope = (scopeSel.value || "all_india").toLowerCase();
      row.innerHTML = "";
      subrow.innerHTML = "";
      subrow.style.display = "none";
      msg.textContent = "";
      msg.className = "brx-lp-msg";

      if (scope === "all_india" || scope === "online" || scope === "worldwide") {
        locInput.style.display = "none";
        chips.style.display = "none";
        return;
      }
      locInput.style.display = "";
      chips.style.display = "flex";

      const data = await loadIndiaData();
      const states = Object.keys(data).sort();

      // 1) STATE / MULTI_STATE
      if (scope === "state" || scope === "multi_state") {
        const sel = document.createElement("select");
        sel.className = "brx-lp-sel";
        sel.innerHTML = '<option value="">+ Select State / UT</option>' +
          states.map(s => '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>').join("");
        sel.addEventListener("change", () => {
          if (sel.value) {
            addValue(sel.value);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + sel.value + " — select another to add more.";
            sel.value = "";
          }
        });
        row.appendChild(sel);
        return;
      }

      // Common State -> District cascading dropdowns for District, Taluk & Pincode
      const stSel = document.createElement("select");
      stSel.className = "brx-lp-sel";
      stSel.innerHTML = '<option value="">1. State</option>' +
        states.map(s => '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>').join("");

      const distSel = document.createElement("select");
      distSel.className = "brx-lp-sel";
      distSel.innerHTML = '<option value="">2. District</option>';
      distSel.disabled = true;

      stSel.addEventListener("change", () => {
        const list = data[stSel.value] || [];
        distSel.innerHTML = '<option value="">2. District</option>' +
          list.map(d => '<option value="' + escHtml(d) + '">' + escHtml(d) + '</option>').join("");
        distSel.disabled = list.length === 0;
      });

      row.appendChild(stSel);
      row.appendChild(distSel);

      // 2) DISTRICT / MULTI_DISTRICT
      if (scope === "district" || scope === "multi_district") {
        distSel.addEventListener("change", () => {
          if (distSel.value) {
            addValue(distSel.value);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + distSel.value + " — select another to add more.";
            distSel.value = "";
          }
        });
        return;
      }

      // 3) TALUK dropdown (loaded live from District)
      const talukSel = document.createElement("select");
      talukSel.className = "brx-lp-sel";
      talukSel.innerHTML = '<option value="">3. Taluk</option>';
      talukSel.disabled = true;
      row.appendChild(talukSel);

      let distOffices = [];

      distSel.addEventListener("change", async () => {
        talukSel.innerHTML = '<option value="">Loading taluks...</option>';
        talukSel.disabled = true;
        subrow.style.display = "none";
        if (!distSel.value) {
          talukSel.innerHTML = '<option value="">3. Taluk</option>';
          return;
        }
        msg.className = "brx-lp-msg";
        msg.textContent = "Loading taluks for " + distSel.value + "...";
        const res = await searchGeo(distSel.value);
        distOffices = filterByStateDistrict(res.offices || [], stSel.value, distSel.value);
        const taluks = extractTaluks(distOffices);
        if (taluks.length > 0) {
          talukSel.innerHTML = '<option value="">3. Select Taluk (' + taluks.length + ')</option>' +
            taluks.map(t => '<option value="' + escHtml(t) + '">' + escHtml(t) + '</option>').join("");
          talukSel.disabled = false;
          msg.className = "brx-lp-msg brx-lp-ok";
          msg.textContent = "Found " + taluks.length + " taluk(s) in " + distSel.value + ".";
        } else {
          talukSel.innerHTML = '<option value="">No taluks found</option>';
          msg.className = "brx-lp-msg brx-lp-warn";
          msg.textContent = "Could not load taluks — try direct search below.";
        }
      });

      if (scope === "taluk") {
        talukSel.addEventListener("change", () => {
          if (talukSel.value) {
            addValue(talukSel.value);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + talukSel.value + " — select another taluk to add more.";
            talukSel.value = "";
          }
        });
        return;
      }

      // 4) PINCODE: Cascade (State -> District -> Taluk -> Pincode) AND Direct Pincode box
      talukSel.addEventListener("change", async () => {
        if (!talukSel.value) return;
        const chosen = talukSel.value;
        let filtered = distOffices.filter(o => (o.taluk || o.name).toLowerCase() === chosen.toLowerCase());
        if (filtered.length === 0) {
          msg.className = "brx-lp-msg";
          msg.textContent = "Loading pincodes for " + chosen + "...";
          const res = await searchGeo(chosen);
          filtered = res.offices || [];
        }
        const pinOpts = buildPinOptions(filtered);
        showPinAdder(pinOpts, "");
        msg.className = "brx-lp-msg brx-lp-ok";
        msg.textContent = "Found " + pinOpts.length + " pincode(s) in " + chosen + " — pick/edit and click + Add Pincode.";
      });

      const directRow = document.createElement("div");
      directRow.className = "brx-lp-row";
      directRow.style.marginTop = "2px";
      const orTag = document.createElement("span");
      orTag.className = "brx-lp-or";
      orTag.textContent = "OR Direct:";
      const qIn = document.createElement("input");
      qIn.type = "text";
      qIn.placeholder = "6-digit Pincode (636110) or Area name";
      qIn.className = "brx-lp-in";
      qIn.style.width = "240px";
      const vBtn = document.createElement("button");
      vBtn.type = "button";
      vBtn.className = "brx-lp-btn";
      vBtn.textContent = "Verify";

      async function doDirect(){
        const q = (qIn.value || "").trim();
        if (!q) return;
        vBtn.disabled = true;
        msg.className = "brx-lp-msg";
        msg.textContent = "Verifying...";
        const res = await searchGeo(q);
        vBtn.disabled = false;
        if (!res.ok && !res.offline) {
          msg.className = "brx-lp-msg brx-lp-err";
          msg.textContent = res.error || "Not found.";
          return;
        }
        const pinOpts = buildPinOptions(res.offices || []);
        showPinAdder(pinOpts, /^\d{6}$/.test(q) ? q : "");
        msg.className = res.ok ? "brx-lp-msg brx-lp-ok" : "brx-lp-msg brx-lp-warn";
        msg.textContent = res.ok
          ? "Found " + pinOpts.length + " area(s) — pick/edit and click + Add Pincode."
          : "Offline — edit manually and click + Add Pincode.";
      }
      vBtn.addEventListener("click", doDirect);
      qIn.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); doDirect(); } });
      directRow.appendChild(orTag);
      directRow.appendChild(qIn);
      directRow.appendChild(vBtn);
      wrap.insertBefore(directRow, subrow);
    }

    locInput.addEventListener("input", renderChips);
    scopeSel.addEventListener("change", renderControls);
    renderChips();
    renderControls();
  }

  window.BrovexLocationPicker = { version: "20261231.9", init, lookupPincode, searchGeo };
})();
