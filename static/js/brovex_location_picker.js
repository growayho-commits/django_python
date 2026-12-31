/* Brovex Best-of-Both Location Picker (v20261231.8)
   - State / Multi-State: Instant dropdown -> multi-add chips one by one
   - District / Multi-District: Instant State -> District dropdown -> multi-add chips one by one
   - Taluk: Live geo search (name or pincode) -> dropdown + edit -> + Add
   - Pincode: Direct 6-digit pincode OR place name search -> dropdown + edit place name -> + Add */
(function(){
  if (window.BrovexLocationPicker && window.BrovexLocationPicker.version === "20261231.8") return;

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
      return { ok:false, offline:true, pincode:clean, offices:[], error:"API offline — you can still type & add manually" };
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
      return { ok:false, offline:true, query:q, offices:[], error:"API offline — you can still type & add manually" };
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

  function buildScopeOptions(scope, offices){
    const seen = new Set();
    const out = [];
    for (const o of (offices || [])) {
      let val = "", lbl = "";
      if (scope === "pincode") {
        if (!o.pincode) continue;
        val = o.pincode + "||" + (o.name || o.taluk || o.district);
        lbl = o.pincode + " — " + [o.name, o.district].filter(Boolean).join(", ");
      } else if (scope === "taluk") {
        const t = o.taluk || o.name;
        if (!t) continue;
        val = t;
        lbl = t + (o.district ? " (" + o.district + ")" : "");
      }
      const k = val.toLowerCase();
      if (val && !seen.has(k)) { seen.add(k); out.push({ val, lbl }); }
    }
    return out.sort((a, b) => a.lbl.localeCompare(b.lbl));
  }

  function initOfficePincodeAutofill(pinEl, cityEl){
    if (!pinEl || !cityEl || pinEl.dataset.brxPinBound === "20261231.8") return;
    pinEl.dataset.brxPinBound = "20261231.8";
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

      // 1) STATE / MULTI_STATE: Instant dropdown -> add many one by one
      if (scope === "state" || scope === "multi_state") {
        const data = await loadIndiaData();
        const sel = document.createElement("select");
        sel.className = "brx-lp-sel";
        sel.innerHTML = '<option value="">+ Select State / UT to add</option>' +
          Object.keys(data).sort().map(s => '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>').join("");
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

      // 2) DISTRICT / MULTI_DISTRICT: Instant State -> District dropdown -> add many one by one
      if (scope === "district" || scope === "multi_district") {
        const data = await loadIndiaData();
        const stSel = document.createElement("select");
        stSel.className = "brx-lp-sel";
        stSel.innerHTML = '<option value="">1. Select State</option>' +
          Object.keys(data).sort().map(s => '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>').join("");
        const distSel = document.createElement("select");
        distSel.className = "brx-lp-sel";
        distSel.innerHTML = '<option value="">2. Select District to add</option>';
        distSel.disabled = true;

        stSel.addEventListener("change", () => {
          const list = data[stSel.value] || [];
          distSel.innerHTML = '<option value="">2. Select District to add</option>' +
            list.map(d => '<option value="' + escHtml(d) + '">' + escHtml(d) + '</option>').join("");
          distSel.disabled = list.length === 0;
        });
        distSel.addEventListener("change", () => {
          if (distSel.value) {
            addValue(distSel.value);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + distSel.value + " — select another to add more.";
            distSel.value = "";
          }
        });
        row.appendChild(stSel);
        row.appendChild(distSel);
        return;
      }

      // 3) TALUK & PINCODE: Live geo search (direct 6-digit pincode OR place name) -> dropdown + edit -> + Add
      const isPin = (scope === "pincode");
      const qIn = document.createElement("input");
      qIn.type = "text";
      qIn.placeholder = isPin
        ? "Direct Pincode (636110) or Area name (Thammampatti)"
        : "Taluk name (Avinashi) or Pincode (636110)";
      qIn.className = "brx-lp-in";
      qIn.style.width = "310px";
      qIn.style.maxWidth = "100%";

      const vBtn = document.createElement("button");
      vBtn.type = "button";
      vBtn.className = "brx-lp-btn";
      vBtn.textContent = isPin ? "Verify / Search" : "Find Taluk";

      async function doSearch(){
        const q = (qIn.value || "").trim();
        subrow.innerHTML = "";
        subrow.style.display = "none";
        if (!q) {
          msg.className = "brx-lp-msg brx-lp-err";
          msg.textContent = "Enter a pincode or place name.";
          return;
        }
        vBtn.disabled = true;
        msg.className = "brx-lp-msg";
        msg.textContent = "Searching live geo location...";
        const res = await searchGeo(q);
        vBtn.disabled = false;

        if (!res.ok && !res.offline) {
          msg.className = "brx-lp-msg brx-lp-err";
          msg.textContent = res.error || "No matching location found.";
          return;
        }

        const options = buildScopeOptions(scope, res.offices || []);
        subrow.style.display = "flex";

        const drop = document.createElement("select");
        drop.className = "brx-lp-sel";
        drop.style.maxWidth = "100%";
        drop.innerHTML = '<option value="">Choose ' + (isPin ? 'area' : 'taluk') + ' (' + options.length + ')</option>' +
          options.map(o => '<option value="' + escHtml(o.val) + '">' + escHtml(o.lbl) + '</option>').join("");

        const editIn = document.createElement("input");
        editIn.type = "text";
        editIn.className = "brx-lp-in";
        editIn.style.width = "190px";
        editIn.placeholder = isPin ? "Edit place name..." : "Edit taluk name...";

        let selectedPin = (/^\d{6}$/.test(q) ? q : "");
        if (options.length > 0) {
          if (isPin) {
            const parts = options[0].val.split("||");
            selectedPin = parts[0];
            editIn.value = getPinDisplayName(selectedPin) || parts[1] || "";
          } else {
            editIn.value = options[0].val;
          }
        } else {
          editIn.value = q;
        }

        drop.addEventListener("change", () => {
          if (!drop.value) return;
          if (isPin) {
            const parts = drop.value.split("||");
            selectedPin = parts[0];
            editIn.value = parts[1] || "";
          } else {
            editIn.value = drop.value;
          }
        });

        const addBtn = document.createElement("button");
        addBtn.type = "button";
        addBtn.className = "brx-lp-btn brx-lp-btn-add";
        addBtn.textContent = "+ Add";
        addBtn.addEventListener("click", () => {
          const edited = (editIn.value || "").trim();
          if (isPin) {
            const pinToAdd = selectedPin || (/^\d{6}$/.test(edited) ? edited : "");
            if (!pinToAdd) {
              msg.className = "brx-lp-msg brx-lp-err";
              msg.textContent = "Choose a valid pincode from the dropdown.";
              return;
            }
            if (edited) saveCustomLabel(pinToAdd, edited);
            addValue(pinToAdd);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + pinToAdd + (edited ? " (" + edited + ")" : "") + " — pick another or search again.";
          } else {
            if (!edited) return;
            addValue(edited);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + edited + " — pick another or search again.";
          }
        });

        if (options.length > 0) subrow.appendChild(drop);
        subrow.appendChild(editIn);
        subrow.appendChild(addBtn);

        msg.className = res.ok ? "brx-lp-msg brx-lp-ok" : "brx-lp-msg brx-lp-warn";
        msg.textContent = res.ok
          ? "Found " + options.length + " — choose/edit and click + Add (one by one)."
          : "Offline — edit manually and click + Add.";
      }

      vBtn.addEventListener("click", doSearch);
      qIn.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); doSearch(); } });
      row.appendChild(qIn);
      row.appendChild(vBtn);
    }

    locInput.addEventListener("input", renderChips);
    scopeSel.addEventListener("change", renderControls);
    renderChips();
    renderControls();
  }

  window.BrovexLocationPicker = { version: "20261231.8", init, lookupPincode, searchGeo };
})();
