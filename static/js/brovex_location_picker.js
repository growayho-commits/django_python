/* Brovex 7-Level Cascading Location Picker (v2027.01.01) */
(function(){
  if (window.BrovexLocationPicker && window.BrovexLocationPicker.version === "2027.01.01") return;

  var INDIA_CACHE = null;
  var INDIA_PROMISE = null;
  var PIN_CACHE = {};
  var QUERY_CACHE = {};
  var CUSTOM_LABELS_KEY = "brx_pin_custom_labels";
  var SIX_DIGITS = /^\d{6}$/;

  function loadCustomLabels(){
    try { return JSON.parse(localStorage.getItem(CUSTOM_LABELS_KEY) || "{}") || {}; }
    catch(e){ return {}; }
  }
  function saveCustomLabel(pin, label){
    if (!pin || !label) return;
    var map = loadCustomLabels();
    map[String(pin)] = String(label).trim();
    try { localStorage.setItem(CUSTOM_LABELS_KEY, JSON.stringify(map)); } catch(e){}
  }

  function injectStyles(){
    if (document.getElementById("brx-loc-picker-css")) return;
    var st = document.createElement("style");
    st.id = "brx-loc-picker-css";
    st.textContent = ".brx-lp-wrap{margin-top:6px;display:flex;flex-direction:column;gap:6px}" +
      ".brx-lp-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}" +
      ".brx-lp-sel,.brx-lp-in{padding:6px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;background:#fff;color:#0f172a;min-height:36px}" +
      ".brx-lp-btn{padding:6px 12px;border:none;border-radius:8px;font-size:12px;font-weight:700;background:#1d4ed8;color:#fff;cursor:pointer;min-height:36px}" +
      ".brx-lp-btn-add{background:#15803d}" +
      ".brx-lp-btn:disabled{opacity:.55;cursor:not-allowed}" +
      ".brx-lp-chips{display:flex;flex-wrap:wrap;gap:6px}" +
      ".brx-lp-chip{display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:999px;background:#eff6ff;border:1px solid #bfdbfe;color:#1e40af;font-size:12px;font-weight:600}" +
      ".brx-lp-chip button{border:none;background:transparent;color:#1e40af;font-size:15px;line-height:1;cursor:pointer;padding:0 2px}" +
      ".brx-lp-msg{font-size:12px;font-weight:600;color:#475569}" +
      ".brx-lp-ok{color:#15803d}.brx-lp-warn{color:#b45309}.brx-lp-err{color:#b91c1c}" +
      ".brx-lp-subrow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px;border:1px solid #bfdbfe;background:#f8fafc;border-radius:10px}" +
      ".brx-lp-or{font-size:11px;font-weight:700;color:#64748b;text-transform:uppercase;padding:0 2px}";
    document.head.appendChild(st);
  }

  function loadIndiaData(){
    if (INDIA_CACHE) return Promise.resolve(INDIA_CACHE);
    if (INDIA_PROMISE) return INDIA_PROMISE;
    INDIA_PROMISE = fetch("/static/data/india_states_districts.json", {cache:"force-cache"})
      .then(function(r){ return r.json(); })
      .then(function(d){ INDIA_CACHE = d || {}; return INDIA_CACHE; })
      .catch(function(){ INDIA_CACHE = {}; return INDIA_CACHE; });
    return INDIA_PROMISE;
  }

  function cleanTaluk(po){
    var raw = (po.Block && po.Block !== "NA") ? po.Block : ((po.Taluk && po.Taluk !== "NA") ? po.Taluk : "");
    return String(raw || "").trim();
  }

  function normalizePostOffices(list){
    return (list || []).map(function(po){
      return {
        name: String(po.Name || "").trim(),
        taluk: cleanTaluk(po),
        district: String(po.District || "").trim(),
        state: String(po.State || "").trim(),
        pincode: String(po.Pincode || "").trim(),
        delivery: po.DeliveryStatus === "Delivery"
      };
    }).filter(function(x){ return x.name || x.district || x.state; });
  }

  async function lookupPincode(pin){
    var clean = String(pin || "").replace(/\D/g, "").slice(0, 6);
    if (clean.length !== 6) return { ok:false, error:"Enter valid 6-digit pincode" };
    if (PIN_CACHE[clean]) return PIN_CACHE[clean];
    try {
      var resp = await fetch("https://api.postalpincode.in/pincode/" + clean);
      var data = await resp.json();
      var first = Array.isArray(data) && data[0];
      if (first && first.Status === "Success" && Array.isArray(first.PostOffice) && first.PostOffice.length > 0) {
        var offices = normalizePostOffices(first.PostOffice);
        var po = offices.find(function(x){ return x.delivery; }) || offices[0];
        var fullParts = [];
        [po.name, po.taluk, po.district, po.state].forEach(function(p){
          if (p && !fullParts.some(function(x){ return x.toLowerCase() === p.toLowerCase(); })) fullParts.push(p);
        });
        var res = {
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
    var q = String(query || "").trim();
    if (!q) return { ok:false, error:"Type a pincode or place name" };
    if (SIX_DIGITS.test(q)) return lookupPincode(q);
    var key = q.toLowerCase();
    if (QUERY_CACHE[key]) return QUERY_CACHE[key];
    try {
      var resp = await fetch("https://api.postalpincode.in/postoffice/" + encodeURIComponent(q));
      var data = await resp.json();
      var first = Array.isArray(data) && data[0];
      if (first && first.Status === "Success" && Array.isArray(first.PostOffice) && first.PostOffice.length > 0) {
        var offices = normalizePostOffices(first.PostOffice);
        var po = offices.find(function(x){ return x.delivery; }) || offices[0];
        var res = {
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

  function stripQuotes(str){
    var t = String(str || "").trim();
    while (t.length > 0 && (t[0] === "'" || t[0] === '"')) t = t.slice(1);
    while (t.length > 0 && (t[t.length - 1] === "'" || t[t.length - 1] === '"')) t = t.slice(0, -1);
    return t.trim();
  }

  function parseList(raw){
    var s = String(raw || "").trim();
    if (s.startsWith("[") && s.endsWith("]")) {
      s = s.slice(1, -1).split(",").map(stripQuotes).filter(Boolean).join(", ");
    }
    return s.split(",").map(function(x){ return x.trim(); }).filter(Boolean);
  }

  function escHtml(s){
    return String(s || "").split("&").join("&amp;").split("<").join("&lt;").split(">").join("&gt;").split('"').join("&quot;");
  }

  function filterByStateDistrict(offices, state, dist){
    var sL = (state || "").toLowerCase();
    var dL = (dist || "").toLowerCase();
    var exact = (offices || []).filter(function(o){
      return (!sL || o.state.toLowerCase() === sL) &&
        (!dL || o.district.toLowerCase() === dL || o.district.toLowerCase().indexOf(dL.slice(0, 5)) !== -1);
    });
    return exact.length > 0 ? exact : (offices || []);
  }

  function extractTaluks(offices){
    var seen = {};
    var out = [];
    (offices || []).forEach(function(o){
      var t = o.taluk || o.name;
      if (t) {
        var k = t.toLowerCase();
        if (!seen[k]) { seen[k] = true; out.push(t); }
      }
    });
    return out.sort(function(a, b){ return a.localeCompare(b); });
  }

  function buildPinOptions(offices){
    var seen = {};
    var out = [];
    (offices || []).forEach(function(o){
      if (!o.pincode) return;
      var nm = o.name || o.taluk || o.district;
      var val = o.pincode + "||" + nm;
      var lbl = o.pincode + " — " + [o.name, o.taluk].filter(Boolean).join(", ");
      var k = val.toLowerCase();
      if (!seen[k]) { seen[k] = true; out.push({ val: val, lbl: lbl }); }
    });
    return out.sort(function(a, b){ return a.lbl.localeCompare(b.lbl); });
  }

  function initOfficePincodeAutofill(pinEl, cityEl){
    if (!pinEl || !cityEl || pinEl.dataset.brxPinBound === "2027.01.01") return;
    pinEl.dataset.brxPinBound = "2027.01.01";
    var hint = document.createElement("small");
    hint.className = "brx-lp-msg";
    hint.style.display = "block";
    hint.style.marginTop = "3px";
    pinEl.insertAdjacentElement("afterend", hint);

    var lastPin = "";
    pinEl.addEventListener("input", async function(){
      var clean = (pinEl.value || "").replace(/\D/g, "").slice(0, 6);
      if (clean.length !== 6) { hint.textContent = ""; return; }
      if (clean === lastPin) return;
      lastPin = clean;
      hint.className = "brx-lp-msg";
      hint.textContent = "Checking pincode...";
      var res = await lookupPincode(clean);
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
    var scopeSel = document.getElementById(opts.scopeId);
    var locInput = document.getElementById(opts.locId);
    var statusEl = opts.statusId ? document.getElementById(opts.statusId) : null;
    if (!scopeSel || !locInput) return;

    var officePinEl = opts.officePinName ? document.querySelector('input[name="' + opts.officePinName + '"]') : null;
    var officeCityEl = opts.officeCityName ? document.querySelector('input[name="' + opts.officeCityName + '"]') : null;
    if (officePinEl && officeCityEl) initOfficePincodeAutofill(officePinEl, officeCityEl);

    locInput.value = parseList(locInput.value).join(", ");

    var wrap = document.createElement("div");
    wrap.className = "brx-lp-wrap";
    var row = document.createElement("div");
    row.className = "brx-lp-row";
    var subrow = document.createElement("div");
    subrow.className = "brx-lp-subrow";
    subrow.style.display = "none";
    var chips = document.createElement("div");
    chips.className = "brx-lp-chips";
    var msg = document.createElement("div");
    msg.className = "brx-lp-msg";

    wrap.appendChild(row);
    wrap.appendChild(subrow);
    wrap.appendChild(chips);
    wrap.appendChild(msg);
    if (statusEl) statusEl.insertAdjacentElement("beforebegin", wrap);
    else locInput.insertAdjacentElement("afterend", wrap);

    function getValues(){ return parseList(locInput.value); }
    function setValues(arr){
      var uniq = [];
      var seen = {};
      arr.forEach(function(v){
        var t = String(v || "").trim();
        var k = t.toLowerCase();
        if (t && !seen[k]) { seen[k] = true; uniq.push(t); }
      });
      locInput.value = uniq.join(", ");
      renderChips();
      if (typeof opts.onUpdate === "function") opts.onUpdate();
    }
    function addValue(v){ if (v) setValues(getValues().concat([v])); }

    function getPinDisplayName(pin){
      var custom = loadCustomLabels();
      if (custom[pin]) return custom[pin];
      var cached = PIN_CACHE[pin];
      return (cached && cached.ok && cached.name) ? cached.name : "";
    }

    function renderChips(){
      var vals = getValues();
      chips.innerHTML = vals.map(function(v, idx){
        var pname = SIX_DIGITS.test(v) ? getPinDisplayName(v) : "";
        var label = pname ? (v + " (" + pname + ")") : v;
        return '<span class="brx-lp-chip" data-pin="' + escHtml(v) + '">' +
          '<span class="brx-lp-lbl">' + escHtml(label) + '</span>' +
          ' <button type="button" data-i="' + idx + '" aria-label="Remove">×</button>' +
        '</span>';
      }).join("");
      chips.querySelectorAll("button").forEach(function(btn){
        btn.addEventListener("click", function(){
          var idxToDrop = Number(btn.dataset.i);
          setValues(getValues().filter(function(_, idx){ return idx !== idxToDrop; }));
        });
      });
      vals.forEach(function(v){
        if (SIX_DIGITS.test(v) && !getPinDisplayName(v)) {
          lookupPincode(v).then(function(res){
            if (!res.ok || !res.name) return;
            var span = chips.querySelector('.brx-lp-chip[data-pin="' + v + '"] .brx-lp-lbl');
            if (span) span.textContent = v + " (" + (getPinDisplayName(v) || res.name) + ")";
          });
        }
      });
    }

    function showPinAdder(options, defaultPin){
      subrow.innerHTML = "";
      subrow.style.display = "flex";

      var drop = document.createElement("select");
      drop.className = "brx-lp-sel";
      drop.style.maxWidth = "100%";
      drop.innerHTML = '<option value="">Choose pincode / area (' + options.length + ')</option>' +
        options.map(function(o){
          return '<option value="' + escHtml(o.val) + '">' + escHtml(o.lbl) + '</option>';
        }).join("");

      var editIn = document.createElement("input");
      editIn.type = "text";
      editIn.className = "brx-lp-in";
      editIn.style.width = "190px";
      editIn.placeholder = "Edit place name...";

      var selectedPin = defaultPin || "";
      if (options.length > 0) {
        var parts = options[0].val.split("||");
        selectedPin = parts[0];
        editIn.value = getPinDisplayName(selectedPin) || parts[1] || "";
      }

      drop.addEventListener("change", function(){
        if (!drop.value) return;
        var parts = drop.value.split("||");
        selectedPin = parts[0];
        editIn.value = parts[1] || "";
      });

      var addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "brx-lp-btn brx-lp-btn-add";
      addBtn.textContent = "+ Add Pincode";
      addBtn.addEventListener("click", function(){
        var edited = (editIn.value || "").trim();
        var pinToAdd = selectedPin || (SIX_DIGITS.test(edited) ? edited : "");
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
      var scope = (scopeSel.value || "all_india").toLowerCase();
      row.innerHTML = "";
      subrow.innerHTML = "";
      subrow.style.display = "none";
      var oldDirect = wrap.querySelector(".brx-lp-direct");
      if (oldDirect) oldDirect.remove();
      msg.textContent = "";
      msg.className = "brx-lp-msg";

      if (scope === "all_india" || scope === "online" || scope === "worldwide") {
        locInput.style.display = "none";
        chips.style.display = "none";
        return;
      }
      locInput.style.display = "";
      chips.style.display = "flex";

      var data = await loadIndiaData();
      var states = Object.keys(data).sort();

      if (scope === "state" || scope === "multi_state") {
        var sel = document.createElement("select");
        sel.className = "brx-lp-sel";
        sel.innerHTML = '<option value="">+ Select State / UT</option>' +
          states.map(function(s){ return '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>'; }).join("");
        sel.addEventListener("change", function(){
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

      var stSel = document.createElement("select");
      stSel.className = "brx-lp-sel";
      stSel.innerHTML = '<option value="">1. State</option>' +
        states.map(function(s){ return '<option value="' + escHtml(s) + '">' + escHtml(s) + '</option>'; }).join("");

      var distSel = document.createElement("select");
      distSel.className = "brx-lp-sel";
      distSel.innerHTML = '<option value="">2. District</option>';
      distSel.disabled = true;

      stSel.addEventListener("change", function(){
        var list = data[stSel.value] || [];
        distSel.innerHTML = '<option value="">2. District</option>' +
          list.map(function(d){ return '<option value="' + escHtml(d) + '">' + escHtml(d) + '</option>'; }).join("");
        distSel.disabled = list.length === 0;
      });

      row.appendChild(stSel);
      row.appendChild(distSel);

      if (scope === "district" || scope === "multi_district") {
        distSel.addEventListener("change", function(){
          if (distSel.value) {
            addValue(distSel.value);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + distSel.value + " — select another to add more.";
            distSel.value = "";
          }
        });
        return;
      }

      var talukSel = document.createElement("select");
      talukSel.className = "brx-lp-sel";
      talukSel.innerHTML = '<option value="">3. Taluk</option>';
      talukSel.disabled = true;
      row.appendChild(talukSel);

      var distOffices = [];

      distSel.addEventListener("change", async function(){
        talukSel.innerHTML = '<option value="">Loading taluks...</option>';
        talukSel.disabled = true;
        subrow.style.display = "none";
        if (!distSel.value) {
          talukSel.innerHTML = '<option value="">3. Taluk</option>';
          return;
        }
        msg.className = "brx-lp-msg";
        msg.textContent = "Loading taluks for " + distSel.value + "...";
        var res = await searchGeo(distSel.value);
        distOffices = filterByStateDistrict(res.offices || [], stSel.value, distSel.value);
        var taluks = extractTaluks(distOffices);
        if (taluks.length > 0) {
          talukSel.innerHTML = '<option value="">3. Select Taluk (' + taluks.length + ')</option>' +
            taluks.map(function(t){ return '<option value="' + escHtml(t) + '">' + escHtml(t) + '</option>'; }).join("");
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
        talukSel.addEventListener("change", function(){
          if (talukSel.value) {
            addValue(talukSel.value);
            msg.className = "brx-lp-msg brx-lp-ok";
            msg.textContent = "✓ Added " + talukSel.value + " — select another taluk to add more.";
            talukSel.value = "";
          }
        });
        return;
      }

      talukSel.addEventListener("change", async function(){
        if (!talukSel.value) return;
        var chosen = talukSel.value;
        var filtered = distOffices.filter(function(o){
          return (o.taluk || o.name).toLowerCase() === chosen.toLowerCase();
        });
        if (filtered.length === 0) {
          msg.className = "brx-lp-msg";
          msg.textContent = "Loading pincodes for " + chosen + "...";
          var res = await searchGeo(chosen);
          filtered = res.offices || [];
        }
        var pinOpts = buildPinOptions(filtered);
        showPinAdder(pinOpts, "");
        msg.className = "brx-lp-msg brx-lp-ok";
        msg.textContent = "Found " + pinOpts.length + " pincode(s) in " + chosen + " — pick/edit and click + Add Pincode.";
      });

      var directRow = document.createElement("div");
      directRow.className = "brx-lp-row brx-lp-direct";
      directRow.style.marginTop = "2px";
      var orTag = document.createElement("span");
      orTag.className = "brx-lp-or";
      orTag.textContent = "OR Direct:";
      var qIn = document.createElement("input");
      qIn.type = "text";
      qIn.placeholder = "6-digit Pincode (636110) or Area name";
      qIn.className = "brx-lp-in";
      qIn.style.width = "240px";
      var vBtn = document.createElement("button");
      vBtn.type = "button";
      vBtn.className = "brx-lp-btn";
      vBtn.textContent = "Verify";

      async function doDirect(){
        var q = (qIn.value || "").trim();
        if (!q) return;
        vBtn.disabled = true;
        msg.className = "brx-lp-msg";
        msg.textContent = "Verifying...";
        var res = await searchGeo(q);
        vBtn.disabled = false;
        if (!res.ok && !res.offline) {
          msg.className = "brx-lp-msg brx-lp-err";
          msg.textContent = res.error || "Not found.";
          return;
        }
        var pinOpts = buildPinOptions(res.offices || []);
        showPinAdder(pinOpts, SIX_DIGITS.test(q) ? q : "");
        msg.className = res.ok ? "brx-lp-msg brx-lp-ok" : "brx-lp-msg brx-lp-warn";
        msg.textContent = res.ok
          ? "Found " + pinOpts.length + " area(s) — pick/edit and click + Add Pincode."
          : "Offline — edit manually and click + Add Pincode.";
      }
      vBtn.addEventListener("click", doDirect);
      qIn.addEventListener("keydown", function(e){
        if (e.key === "Enter") { e.preventDefault(); doDirect(); }
      });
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

  window.BrovexLocationPicker = { version: "2027.01.01", init: init, lookupPincode: lookupPincode, searchGeo: searchGeo };
})();
