/* Brovex Catalogue Workspace Core JS */

document.addEventListener("DOMContentLoaded", function() {
    const scopeEl = document.querySelector('select[name="delivery_scope"]');
    const wrapper = document.getElementById("deliveryLocationWrapper");
    const labelEl = document.getElementById("deliveryLocationLabel");
    const hiddenEl = document.getElementById("deliveryLocationsHidden");
    const sdBox = document.getElementById("stateDistrictSelectBox");
    const pinBox = document.getElementById("pincodeLookupBox");
    const multiEl = document.getElementById("locationMultiSelect");
    const pinChipsEl = document.getElementById("pinChipContainer");
    const rawData = JSON.parse(document.getElementById("india-locations-data").textContent || "{}");

    const allStates = Object.keys(rawData).sort();
    const allDistricts = [];
    allStates.forEach(st => {
        (rawData[st] || []).forEach(d => allDistricts.push({ val: d, text: `${d} (${st})` }));
    });

    let tsLoc = null;
    let pinTags = [];

    function syncPinTags() {
        hiddenEl.value = pinTags.join(", ");
        pinChipsEl.innerHTML = pinTags.map((t, idx) =>
            `<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-100 dark:bg-amber-900/50 text-amber-900 dark:text-amber-200 text-xs font-bold">${t}<button type="button" onclick="removePinTag(${idx})" class="text-rose-600 font-black cursor-pointer">&times;</button></span>`
        ).join("");
    }
    window.removePinTag = function(idx) {
        pinTags.splice(idx, 1);
        syncPinTags();
    };
    window.lookupIndiaPostPin = async function() {
        const inp = document.getElementById("pinLookupInput");
        const val = (inp.value || "").trim();
        if (!val) return;
        const scopeVal = (scopeEl ? scopeEl.value : "").toLowerCase();
        if (/^\d{6}$/.test(val)) {
            try {
                const res = await fetch(`https://api.postalpincode.in/pincode/${val}`);
                const data = await res.json();
                if (data && data[0] && data[0].Status === "Success" && data[0].PostOffice && data[0].PostOffice.length) {
                    if (scopeVal.includes("taluk")) {
                        const blocks = [...new Set(data[0].PostOffice.map(po => po.Block || po.Name).filter(Boolean))];
                        blocks.forEach(b => { if (!pinTags.includes(b)) pinTags.push(b); });
                    } else {
                        if (!pinTags.includes(val)) pinTags.push(val);
                    }
                    inp.value = "";
                    syncPinTags();
                    return;
                }
            } catch (e) {}
        }
        if (!pinTags.includes(val)) pinTags.push(val);
        inp.value = "";
        syncPinTags();
    };

    function initTomSelectLoc(optionsList, maxItems) {
        if (tsLoc) { tsLoc.destroy(); tsLoc = null; }
        multiEl.innerHTML = "";
        tsLoc = new TomSelect(multiEl, {
            options: optionsList,
            valueField: "val",
            labelField: "text",
            searchField: ["text", "val"],
            maxItems: maxItems,
            maxOptions: 100,
            plugins: ["remove_button"],
            onChange: function(vals) {
                hiddenEl.value = Array.isArray(vals) ? vals.join(", ") : (vals || "");
            }
        });
    }

    function updateScopeUI() {
        if (!scopeEl || !wrapper) return;
        const v = (scopeEl.value || "").toLowerCase();
        hiddenEl.value = "";
        if (!v || v.includes("all")) {
            wrapper.classList.add("hidden");
            sdBox.classList.add("hidden");
            pinBox.classList.add("hidden");
        } else if (v.includes("state")) {
            wrapper.classList.remove("hidden");
            sdBox.classList.remove("hidden");
            pinBox.classList.add("hidden");
            labelEl.textContent = v.includes("multi") ? "Select Covered States (All India)" : "Select Covered State (All India)";
            initTomSelectLoc(allStates.map(s => ({ val: s, text: s })), v.includes("multi") ? null : 1);
        } else if (v.includes("district")) {
            wrapper.classList.remove("hidden");
            sdBox.classList.remove("hidden");
            pinBox.classList.add("hidden");
            labelEl.textContent = v.includes("multi") ? "Select Covered Districts (All India)" : "Select Covered District (All India)";
            initTomSelectLoc(allDistricts, v.includes("multi") ? null : 1);
        } else {
            wrapper.classList.remove("hidden");
            sdBox.classList.add("hidden");
            pinBox.classList.remove("hidden");
            labelEl.textContent = v.includes("taluk") ? "Lookup & Add Taluks (via 6-digit Pincode)" : "Lookup & Add Covered Pincodes";
            syncPinTags();
        }
    }

    if (scopeEl) {
        scopeEl.addEventListener("change", updateScopeUI);
        updateScopeUI();
    }
});

window.addSpecRow = function(g = "", k = "", v = "") {
    const c = document.getElementById("specsContainer");
    if (!c) return;
    const row = document.createElement("div");
    row.className = "grid grid-cols-1 sm:grid-cols-3 gap-2";
    row.innerHTML = `
        <input type="text" name="spec_group[]" value="${String(g).replace(/"/g, '&quot;')}" placeholder="Group" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs">
        <input type="text" name="spec_key[]" value="${String(k).replace(/"/g, '&quot;')}" placeholder="Attribute" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs">
        <input type="text" name="spec_value[]" value="${String(v).replace(/"/g, '&quot;')}" placeholder="Value" class="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs">
    `;
    c.appendChild(row);
};

document.addEventListener("DOMContentLoaded", function() {
    const photoInp = document.getElementById("aiPhotoInput");
    const thumb = document.getElementById("aiPreviewThumb");
    if (photoInp && thumb) {
        photoInp.addEventListener("change", function() {
            if (this.files && this.files[0]) {
                thumb.src = URL.createObjectURL(this.files[0]);
                thumb.classList.remove("hidden");
            }
        });
    }
});

window.runAiCatalogueFill = async function() {
    const btn = document.getElementById("aiAnalyzeBtn");
    const badge = document.getElementById("aiStatusBadge");
    const photoInp = document.getElementById("aiPhotoInput");
    const nameInp = document.querySelector('input[name="name"]');
    const fd = new FormData();
    if (photoInp && photoInp.files && photoInp.files[0]) {
        fd.append("image", photoInp.files[0]);
    }
    if (nameInp && nameInp.value.trim()) {
        fd.append("hint_name", nameInp.value.trim());
    }
    const csrf = document.querySelector('#addCatalogueForm input[name="csrfmiddlewaretoken"]').value;
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin mr-1"></i> Analyzing...';
    try {
        const res = await fetch("/api/v1/catalogs/core_catalogs/ai-analyze/", {
            method: "POST",
            headers: {"X-CSRFToken": csrf},
            body: fd
        });
        const data = await res.json();
        if (data.name && nameInp && !nameInp.value.trim()) nameInp.value = data.name;
        else if (data.name && nameInp && data.ai_mode === "gemini_vision") nameInp.value = data.name;

        const brandInp = document.querySelector('input[name="brand_name"]');
        if (data.brand_name && brandInp) brandInp.value = data.brand_name;

        const hsnInp = document.querySelector('input[name="hsn_sac_code"]');
        if (data.hsn_sac_code && hsnInp) hsnInp.value = data.hsn_sac_code;

        const gstInp = document.querySelector('input[name="gst_percentage"]');
        if (data.gst_percentage !== undefined && gstInp) gstInp.value = data.gst_percentage;

        const descInp = document.querySelector('textarea[name="description"]');
        if (data.description && descInp) descInp.value = data.description;

        const catSel = document.querySelector('select[name="category"]');
        if (data.category_id && catSel) {
            if (catSel.tomselect) {
                catSel.tomselect.addOption({id: data.category_id, name: data.category_name});
                catSel.tomselect.setValue(data.category_id);
            } else {
                catSel.value = data.category_id;
            }
        }

        const mediaBox = document.getElementById("mediaUrlsInput");
        if (data.uploaded_image_url && mediaBox) {
            const cur = mediaBox.value.trim();
            mediaBox.value = cur ? (cur + "\n" + data.uploaded_image_url) : data.uploaded_image_url;
        }

        if (Array.isArray(data.key_features) && document.getElementById("keyFeaturesInput")) {
            document.getElementById("keyFeaturesInput").value = data.key_features.join("\n");
        }
        if (data.in_box_contents && document.getElementById("inBoxInput")) document.getElementById("inBoxInput").value = data.in_box_contents;
        if (data.warranty_summary && document.getElementById("warrantyInput")) document.getElementById("warrantyInput").value = data.warranty_summary;
        if (data.return_policy && document.getElementById("returnPolicyInput")) document.getElementById("returnPolicyInput").value = data.return_policy;
        if (data.search_tags && document.getElementById("searchTagsInput")) document.getElementById("searchTagsInput").value = data.search_tags;
        if (data.external_source_url && document.getElementById("externalSourceUrlInput")) document.getElementById("externalSourceUrlInput").value = data.external_source_url;
        if (data.image_url && mediaBox && !mediaBox.value.includes(data.image_url)) {
            mediaBox.value = mediaBox.value.trim() ? (mediaBox.value.trim() + "\n" + data.image_url) : data.image_url;
        }
        if (data.price) {
            const bp = document.querySelector('input[name="base_price"]');
            if (bp && (!bp.value || bp.value === "0" || bp.value === "0.00")) bp.value = data.price;
        }

        if (Array.isArray(data.specifications) && data.specifications.length) {
            const c = document.getElementById("specsContainer");
            c.innerHTML = "";
            data.specifications.forEach(s => addSpecRow(s.group || "General", s.key || "", s.value || ""));
        }

        badge.textContent = data.ai_mode === "gemini_vision" ? "Gemini Vision Auto-Filled" : "Smart Auto-Filled";
        badge.classList.remove("hidden");
    } catch (e) {
        alert("Could not analyze right now. You can fill fields manually.");
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-sparkles mr-1"></i> AI Auto-Fill from Photo / Name';
    }
};
