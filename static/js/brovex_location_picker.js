/* Brovex Unified 7-8 Level Location Picker (v20261231.6) */
(function(){
  if (window.BrovexLocationPicker && window.BrovexLocationPicker.version === "20261231.6") return;

  let INDIA_CACHE = null;
  let INDIA_PROMISE = null;
  const PIN_CACHE = {};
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

  async function lookupPincode(pin){
    const clean = String(pin || "").replace(/\D/g, "").slice(0, 6);
    if (clean.length !== 6) return { ok:false, error:"Enter valid 6-digit pincode" };
    if (PIN_CACHE[clean]) return PIN_CACHE[clean];
    try {
      const resp = await fetch("https://api.postalpincode.in/pincode/" + clean);
      const data = await resp.json();
      const first = Array.isArray(data) && data[0];
      if (first && first.Status === "Success" && Array.isArray(first.PostOffice) && first.PostOffice.length > 0) {
        const po = first.PostOffice.find(x => x.DeliveryStatus === "Delivery") || first.PostOffice[0];
        const names = [...new Set(first.PostOffice.map(x => (x.Name || "").trim()).filter(Boolean))].sort();
        const area = (po.Name || "").trim();
        const taluk = (po.Block && po.Block !== "NA" ? po.Block : (po.Taluk && po.Taluk !== "NA" ? po.Taluk : "")).trim();
        const district = (po.District || "").trim();
        const state = (po.State || "").trim();
        const fullParts = [];
        [area, taluk, district, state].forEach(p => {
          if (p && !fullParts.some(x => x.toLowerCase() === p.toLowerCase())) fullParts.push(p);
        });
        const res = {
          ok: true,
          pincode: clean,
          name: area,
          taluk: taluk,
          district: district,
          state: state,
          areas: names,
          display: fullParts.join(", ")
        };
        PIN_CACHE[clean] = res;
        return res;
      }
      return { ok:false, error:"Pincode not found" };
    } catch (e) {
      return { ok:false, offline:true, pincode:clean, error:"Offline — added unverified" };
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

  function initOfficePincodeAutofill(pinEl, cityEl){
    if (!pinEl || !cityEl || pinEl.dataset.brxPinBound === "20261231.6") return;
    pinEl.dataset.brxPinBound = "20261231.6";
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
    if (statusEl) {
      statusEl.insertAdjacentElement("beforebegin", wrap);
    } else {
      locInput.insertAdjacentElement("afterend", wrap);
    }

    function getValues(){ return parseList(locInput.value); }

    function setValues(arr){
      const uniq = [];
      const seen = new Set();
      for (const v of arr) {
        const t = String(v || "").trim();
        const k = t.toLowerCase();
        if (t && !seen.has(k)) { seen.add(k); uniq.push(t); }
      }
      locInput.value = uniq.join(", ");
      renderChips();
      if (typeof opts.onUpdate === "function") opts.onUpdate();
    }

    function addValue(v){
      if (!v) return;
      setValues(getValues().concat([v]));
    }

    function getPinDisplayName(pin){
      const custom = loadCustomLabels();
      if (custom[pin]) return custom[pin];
      const cached = PIN_CACHE[pin];
      if (cached && cached.ok && cached.name) return cached.name;
      return "";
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
          const i = Number(btn.dataset.i);
          setValues(getValues().filter((_, idx) => idx !== i));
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

      if (scope === "state" || scope === "multi_state") {
        const data = await loadIndiaData();
        const sel = document.createElement("select");
        sel.className = "brx-lp-sel";
        sel.innerHTML = '<option value="">+ Add State / UT</option>' +
          Object.keys(data).sort().map(s => '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>').join("");
        sel.addEventListener("change", () => {
          if (sel.value) { addValue(sel.value); sel.value = ""; }
        });
        row.appendChild(sel);
      } else if (scope === "district" || scope === "multi_district") {
        const data = await loadIndiaData();
        const stSel = document.createElement("select");
        stSel.className = "brx-lp-sel";
        stSel.innerHTML = '<option value="">1. Select State</option>' +
          Object.keys(data).sort().map(s => '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>').join("");
        const distSel = document.createElement("select");
        distSel.className = "brx-lp-sel";
        distSel.innerHTML = '<option value="">2. Add District</option>';
        distSel.disabled = true;

        stSel.addEventListener("change", () => {
          const list = data[stSel.value] || [];
          distSel.innerHTML = '<option value="">2. Add District</option>' +
            list.map(d => '<option value="' + escHtml(d) + '">' + escHtml(d) + '</option>').join("");
          distSel.disabled = list.length === 0;
        });
        distSel.addEventListener("change", () => {
          if (distSel.value) { addValue(distSel.value); distSel.value = ""; }
        });
        row.appendChild(stSel);
        row.appendChild(distSel);
      } else if (scope === "pincode") {
        const pinIn = document.createElement("input");
        pinIn.type = "text";
        pinIn.maxLength = 6;
        pinIn.placeholder = "6-digit Pincode (e.g. 636110)";
        pinIn.className = "brx-lp-in";
        pinIn.style.width = "205px";
        const verifyBtn = document.createElement("button");
        verifyBtn.type = "button";
        verifyBtn.className = "brx-lp-btn";
        verifyBtn.textContent = "Verify Pincode";

        async function doVerify(){
          const clean = (pinIn.value || "").replace(/\D/g, "").slice(0, 6);
          subrow.innerHTML = "";
          subrow.style.display = "none";
          if (clean.length !== 6) {
            msg.className = "brx-lp-msg brx-lp-err";
            msg.textContent = "Enter a valid 6-digit pincode.";
            return;
          }
          verifyBtn.disabled = true;
          msg.className = "brx-lp-msg";
          msg.textContent = "Checking pincode areas...";
          const res = await lookupPincode(clean);
          verifyBtn.disabled = false;

          if (!res.ok && !res.offline) {
            msg.className = "brx-lp-msg brx-lp-err";
            msg.textContent = res.error || "Pincode not found.";
            return;
          }

          // Build Step 2: pick from all Post Offices OR edit custom place name before adding
          subrow.style.display = "flex";
          const areaSel = document.createElement("select");
          areaSel.className = "brx-lp-sel";
          const areaList = (res.areas && res.areas.length) ? res.areas : [];
          areaSel.innerHTML = '<option value="">Choose area (' + areaList.length + ')</option>' +
            areaList.map(a => '<option value="' + escHtml(a) + '">' + escHtml(a) + '</option>').join("");

          const placeEdit = document.createElement("input");
          placeEdit.type = "text";
          placeEdit.className = "brx-lp-in";
          placeEdit.style.width = "190px";
          placeEdit.placeholder = "Edit place name...";
          placeEdit.value = (getPinDisplayName(clean) || (res.ok ? res.name : "") || "");

          areaSel.addEventListener("change", () => {
            if (areaSel.value) placeEdit.value = areaSel.value;
          });

          const addBtn = document.createElement("button");
          addBtn.type = "button";
          addBtn.className = "brx-lp-btn brx-lp-btn-add";
          addBtn.textContent = "+ Add " + clean;
          addBtn.addEventListener("click", () => {
            const chosenName = (placeEdit.value || "").trim();
            if (chosenName) saveCustomLabel(clean, chosenName);
            addValue(clean);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + clean + (chosenName ? " (" + chosenName + ")" : "");
            pinIn.value = "";
            subrow.innerHTML = "";
            subrow.style.display = "none";
          });

          if (areaList.length) subrow.appendChild(areaSel);
          subrow.appendChild(placeEdit);
          subrow.appendChild(addBtn);

          if (res.ok) {
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "Found " + clean + " — " + res.display + ". Choose or edit place name, then click + Add.";
          } else {
            msg.className = "brx-lp-msg brx-lp-warn";
            msg.textContent = "Offline — type place name and click + Add.";
          }
        }

        verifyBtn.addEventListener("click", doVerify);
        pinIn.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); doVerify(); } });
        row.appendChild(pinIn);
        row.appendChild(verifyBtn);
      } else if (scope === "taluk") {
        const tIn = document.createElement("input");
        tIn.type = "text";
        tIn.placeholder = "Type Taluk name & Add";
        tIn.className = "brx-lp-in";
        tIn.style.width = "190px";
        const addBtn = document.createElement("button");
        addBtn.type = "button";
        addBtn.className = "brx-lp-btn";
        addBtn.textContent = "+ Add Taluk";
        function doAddTaluk(){
          const val = (tIn.value || "").trim();
          if (!val) return;
          addValue(val);
          tIn.value = "";
        }
        addBtn.addEventListener("click", doAddTaluk);
        tIn.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); doAddTaluk(); } });
        row.appendChild(tIn);
        row.appendChild(addBtn);
      }
    }

    locInput.addEventListener("input", renderChips);
    scopeSel.addEventListener("change", renderControls);
    renderChips();
    renderControls();
  }

  window.BrovexLocationPicker = { version: "20261231.6", init, lookupPincode };
})();
