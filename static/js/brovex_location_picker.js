(function(){
  if (window.BrovexLocationPicker) return;

  let INDIA_CACHE = null;
  let INDIA_PROMISE = null;
  const PIN_CACHE = {};

  function injectStyles(){
    if (document.getElementById("brx-loc-picker-css")) return;
    const st = document.createElement("style");
    st.id = "brx-loc-picker-css";
    st.textContent = `
      .brx-lp-wrap{margin-top:6px;display:flex;flex-direction:column;gap:6px}
      .brx-lp-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
      .brx-lp-sel,.brx-lp-in{padding:6px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;background:#fff;color:#0f172a;min-height:34px}
      .brx-lp-btn{padding:6px 12px;border:none;border-radius:8px;font-size:12px;font-weight:700;background:#1d4ed8;color:#fff;cursor:pointer;min-height:34px}
      .brx-lp-btn:disabled{opacity:.55;cursor:not-allowed}
      .brx-lp-chips{display:flex;flex-wrap:wrap;gap:5px}
      .brx-lp-chip{display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border-radius:999px;background:#eff6ff;border:1px solid #bfdbfe;color:#1e40af;font-size:12px;font-weight:600}
      .brx-lp-chip button{border:none;background:transparent;color:#1e40af;font-size:14px;line-height:1;cursor:pointer;padding:0 1px}
      .brx-lp-msg{font-size:12px;font-weight:600;color:#475569}
      .brx-lp-ok{color:#15803d}
      .brx-lp-warn{color:#b45309}
      .brx-lp-err{color:#b91c1c}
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
        const names = [...new Set(first.PostOffice.map(x => (x.Name || "").trim()).filter(Boolean))];
        const area = (po.Name || "").trim();
        const taluk = (po.Block && po.Block !== "NA" ? po.Block : (po.Taluk && po.Taluk !== "NA" ? po.Taluk : "")).trim();
        const district = (po.District || "").trim();
        const state = (po.State || "").trim();
        const fullParts = [area];
        if (taluk && taluk.toLowerCase() !== area.toLowerCase()) fullParts.push(taluk);
        if (district && district.toLowerCase() !== area.toLowerCase() && district.toLowerCase() !== taluk.toLowerCase()) fullParts.push(district);
        if (state) fullParts.push(state);
        const res = {
          ok: true,
          pincode: clean,
          name: area,
          taluk: taluk,
          district: district,
          state: state,
          areas: names.slice(0, 6),
          display: fullParts.filter(Boolean).join(", ")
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

  function initOfficePincodeAutofill(pinEl, cityEl){
    if (!pinEl || !cityEl || pinEl.dataset.brxPinBound) return;
    pinEl.dataset.brxPinBound = "1";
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
        hint.textContent = "✓ " + (res.display || [res.district, res.state].filter(Boolean).join(", "));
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

    if (opts.officePinName && opts.officeCityName) {
      initOfficePincodeAutofill(
        document.querySelector('input[name="' + opts.officePinName + '"]'),
        document.querySelector('input[name="' + opts.officeCityName + '"]')
      );
    }

    // Normalize legacy list repr if present
    locInput.value = parseList(locInput.value).join(", ");

    const wrap = document.createElement("div");
    wrap.className = "brx-lp-wrap";
    const row = document.createElement("div");
    row.className = "brx-lp-row";
    const chips = document.createElement("div");
    chips.className = "brx-lp-chips";
    const msg = document.createElement("div");
    msg.className = "brx-lp-msg";

    wrap.appendChild(row);
    wrap.appendChild(chips);
    wrap.appendChild(msg);
    if (statusEl) {
      statusEl.insertAdjacentElement("beforebegin", wrap);
    } else {
      locInput.insertAdjacentElement("afterend", wrap);
    }

    function getValues(){
      return parseList(locInput.value);
    }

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

    function addValue(v, replace){
      if (!v) return;
      const cur = getValues();
      setValues(replace ? [v] : cur.concat([v]));
    }

    function renderChips(){
      const vals = getValues();
      chips.innerHTML = vals.map((v, idx) => {
        const cached = PIN_CACHE[v];
        const label = (cached && cached.ok && cached.name) ? (v + " (" + cached.name + ")") : v;
        return '<span class="brx-lp-chip" data-pin="' + v.replace(/"/g,"&quot;") + '">' +
          '<span class="brx-lp-lbl">' + label.replace(/&/g,"&amp;").replace(/</g,"&lt;") + '</span>' +
          ' <button type="button" data-i="' + idx + '" aria-label="Remove">×</button>' +
        '</span>';
      }).join("");
      chips.querySelectorAll("button").forEach(btn => {
        btn.addEventListener("click", () => {
          const i = Number(btn.dataset.i);
          const next = getValues().filter((_, idx) => idx !== i);
          setValues(next);
        });
      });
      // Auto-resolve exact location names for existing 6-digit pincode chips
      vals.forEach(v => {
        if (/^\d{6}$/.test(v) && !PIN_CACHE[v]) {
          lookupPincode(v).then(res => {
            if (!res.ok || !res.name) return;
            const span = chips.querySelector('.brx-lp-chip[data-pin="' + v + '"] .brx-lp-lbl');
            if (span) span.textContent = v + " (" + res.name + ")";
          });
        }
      });
    }

    async function renderControls(){
      const scope = (scopeSel.value || "all_india").toLowerCase();
      row.innerHTML = "";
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
        sel.innerHTML = '<option value="">+ Select State / UT</option>' +
          Object.keys(data).sort().map(s => '<option value="' + s + '">' + s + '</option>').join("");
        sel.addEventListener("change", () => {
          if (sel.value) {
            addValue(sel.value, false);
            sel.value = "";
          }
        });
        row.appendChild(sel);
      } else if (scope === "district" || scope === "multi_district") {
        const data = await loadIndiaData();
        const stSel = document.createElement("select");
        stSel.className = "brx-lp-sel";
        stSel.innerHTML = '<option value="">1. Select State</option>' +
          Object.keys(data).sort().map(s => '<option value="' + s + '">' + s + '</option>').join("");
        const distSel = document.createElement("select");
        distSel.className = "brx-lp-sel";
        distSel.innerHTML = '<option value="">2. Select District</option>';
        distSel.disabled = true;

        stSel.addEventListener("change", () => {
          const list = data[stSel.value] || [];
          distSel.innerHTML = '<option value="">2. Select District</option>' +
            list.map(d => '<option value="' + d + '">' + d + '</option>').join("");
          distSel.disabled = list.length === 0;
        });
        distSel.addEventListener("change", () => {
          if (distSel.value) {
            addValue(distSel.value, false);
            distSel.value = "";
          }
        });
        row.appendChild(stSel);
        row.appendChild(distSel);
      } else if (scope === "pincode") {
        const pinIn = document.createElement("input");
        pinIn.type = "text";
        pinIn.maxLength = 6;
        pinIn.placeholder = "6-digit Pincode (e.g. 641001)";
        pinIn.className = "brx-lp-in";
        pinIn.style.width = "190px";
        const addBtn = document.createElement("button");
        addBtn.type = "button";
        addBtn.className = "brx-lp-btn";
        addBtn.textContent = "Verify & Add";

        async function doAddPin(){
          const clean = (pinIn.value || "").replace(/\D/g, "").slice(0, 6);
          if (clean.length !== 6) {
            msg.className = "brx-lp-msg brx-lp-err";
            msg.textContent = "Enter a valid 6-digit pincode.";
            return;
          }
          addBtn.disabled = true;
          msg.className = "brx-lp-msg";
          msg.textContent = "Verifying pincode...";
          const res = await lookupPincode(clean);
          addBtn.disabled = false;
          if (res.ok) {
            addValue(res.pincode, false);
            msg.className = "brx-lp-msg brx-lp-ok";
            const moreAreas = res.areas && res.areas.length > 1 ? " | Areas: " + res.areas.slice(0, 4).join(", ") : "";
            msg.textContent = "✓ Added " + res.pincode + " — " + (res.display || [res.district, res.state].filter(Boolean).join(", ")) + moreAreas;
            pinIn.value = "";
          } else if (res.offline) {
            addValue(clean, false);
            msg.className = "brx-lp-msg brx-lp-warn";
            msg.textContent = "Added " + clean + " (API offline — unverified).";
            pinIn.value = "";
          } else {
            msg.className = "brx-lp-msg brx-lp-err";
            msg.textContent = res.error || "Pincode not found.";
          }
        }
        addBtn.addEventListener("click", doAddPin);
        pinIn.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); doAddPin(); } });
        row.appendChild(pinIn);
        row.appendChild(addBtn);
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
          addValue(val, false);
          tIn.value = "";
        }
        addBtn.addEventListener("click", doAddTaluk);
        tIn.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); doAddTaluk(); } });
        row.appendChild(tIn);
        row.appendChild(addBtn);
      }
    }

    locInput.addEventListener("input", renderChips);
    scopeSel.addEventListener("change", () => { renderControls(); });
    renderChips();
    renderControls();
  }

  window.BrovexLocationPicker = { init, lookupPincode };
})();
