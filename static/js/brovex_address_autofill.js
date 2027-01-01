/* Brovex Centralized Address Autofill (DDD/SoC/DRY) — v2027.01.01
 * Single backend source: /api/v1/common/geo/?pincode=<6-digit>
 */
(function () {
    "use strict";

    var GEO_ENDPOINT = "/api/v1/common/geo/";
    var lastQueried = {};

    async function fetchPin(pin) {
        var clean = String(pin || "").replace(/\D/g, "").slice(0, 6);
        if (clean.length !== 6) return null;
        try {
            var res = await fetch(GEO_ENDPOINT + "?pincode=" + encodeURIComponent(clean));
            if (!res.ok) return null;
            var data = await res.json();
            return data && data.ok ? data : null;
        } catch (e) {
            return null;
        }
    }

    function ensureStatusEl(anchor) {
        var next = anchor.nextElementSibling;
        if (next && next.classList && next.classList.contains("brx-geo-status")) {
            return next;
        }
        var el = document.createElement("div");
        el.className = "brx-geo-status";
        el.style.cssText = "font-size:12px;margin-top:4px;min-height:16px;color:#059669;";
        anchor.insertAdjacentElement("afterend", el);
        return el;
    }

    function setStatus(el, msg, isErr) {
        if (!el) return;
        el.textContent = msg || "";
        el.style.color = isErr ? "#dc2626" : "#059669";
    }

    function resolveEl(ref) {
        if (!ref) return null;
        return typeof ref === "string" ? document.querySelector(ref) : ref;
    }

    function bindFields(opts) {
        var pinEl = resolveEl(opts && opts.pincode);
        if (!pinEl || pinEl.dataset.brxGeoBound === "1") return;
        pinEl.dataset.brxGeoBound = "1";

        var cityEl = resolveEl(opts.city);
        var distEl = resolveEl(opts.district);
        var stateEl = resolveEl(opts.state);
        var areaEl = resolveEl(opts.area);
        var statusEl = resolveEl(opts.status) || ensureStatusEl(pinEl);

        async function runLookup() {
            var clean = (pinEl.value || "").replace(/\D/g, "").slice(0, 6);
            if (clean.length !== 6) {
                if (!clean.length) setStatus(statusEl, "");
                return;
            }
            var key = "f:" + (pinEl.id || pinEl.name) + ":" + clean;
            if (lastQueried[key]) return;
            lastQueried[key] = true;

            setStatus(statusEl, "Looking up pincode " + clean + "...");
            var data = await fetchPin(clean);
            if (!data) {
                delete lastQueried[key];
                setStatus(statusEl, "Pincode not found. You can enter City/State manually.", true);
                return;
            }
            if (areaEl && !areaEl.value.trim()) areaEl.value = data.area || data.name || "";
            if (cityEl) cityEl.value = data.district || data.taluk || data.area || data.name || "";
            if (distEl) distEl.value = data.district || "";
            if (stateEl) stateEl.value = data.state || "";
            setStatus(statusEl, "\u2713 " + (data.display || data.label || clean));
        }

        pinEl.addEventListener("input", function () {
            var digits = (pinEl.value || "").replace(/\D/g, "").slice(0, 6);
            if (digits.length === 6) runLookup();
        });
        pinEl.addEventListener("blur", runLookup);
    }

    function bindTextarea(target, opts) {
        var ta = resolveEl(target);
        if (!ta || ta.dataset.brxGeoTaBound === "1") return;
        ta.dataset.brxGeoTaBound = "1";
        opts = opts || {};

        var wrap = document.createElement("div");
        wrap.className = "brx-geo-ta-helper";
        wrap.style.cssText = "display:flex;gap:8px;align-items:center;margin-bottom:6px;flex-wrap:wrap;";

        var pinInput = document.createElement("input");
        pinInput.type = "text";
        pinInput.inputMode = "numeric";
        pinInput.maxLength = 6;
        pinInput.placeholder = opts.placeholder || "Pincode (6 digits) to auto-fill";
        pinInput.style.cssText = "width:210px;max-width:100%;padding:6px 10px;border:1px solid #cbd5e1;border-radius:10px;font-size:13px;background:#fff;color:#0f172a;";

        var btn = document.createElement("button");
        btn.type = "button";
        btn.textContent = "Fill Area";
        btn.style.cssText = "padding:6px 12px;border:1px solid #0f172a;border-radius:10px;font-size:12px;font-weight:700;background:#0f172a;color:#fbbf24;cursor:pointer;";

        var statusEl = document.createElement("span");
        statusEl.className = "brx-geo-status";
        statusEl.style.cssText = "font-size:12px;color:#059669;";

        wrap.appendChild(pinInput);
        wrap.appendChild(btn);
        wrap.appendChild(statusEl);
        ta.parentNode.insertBefore(wrap, ta);

        async function runTaLookup() {
            var clean = (pinInput.value || "").replace(/\D/g, "").slice(0, 6);
            if (clean.length !== 6) {
                setStatus(statusEl, "Enter valid 6-digit pincode.", true);
                return;
            }
            setStatus(statusEl, "Checking...");
            var data = await fetchPin(clean);
            if (!data) {
                setStatus(statusEl, "Pincode not found.", true);
                return;
            }
            var parts = [data.area || data.name, data.taluk, data.district, data.state]
                .map(function (v) { return String(v || "").trim(); })
                .filter(Boolean);
            var uniqueParts = parts.filter(function (v, idx) {
                return parts.indexOf(v) === idx;
            });
            var suffix = uniqueParts.join(", ") + " - " + clean;
            var cur = (ta.value || "").trim();
            if (cur.indexOf(clean) !== -1) {
                setStatus(statusEl, "\u2713 Already added: " + clean);
                return;
            }
            ta.value = cur ? (cur.replace(/[,\s]+$/, "") + ", " + suffix) : suffix;
            ta.dispatchEvent(new Event("input", { bubbles: true }));
            ta.dispatchEvent(new Event("change", { bubbles: true }));
            setStatus(statusEl, "\u2713 " + (data.label || suffix));
        }

        btn.addEventListener("click", runTaLookup);
        pinInput.addEventListener("input", function () {
            if ((pinInput.value || "").replace(/\D/g, "").length === 6) {
                runTaLookup();
            }
        });
    }

    window.BrovexGeoAddress = {
        bindFields: bindFields,
        bindTextarea: bindTextarea,
        lookup: fetchPin
    };
})();
