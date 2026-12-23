/* Brovex catalogue_marketplace JS (extracted verbatim, no Django tags) */

const hmCmpMap = new Map();
window.toggleCompareItem = function(btn) {
    const id = btn.dataset.id;
    if (hmCmpMap.has(id)) {
        hmCmpMap.delete(id);
        btn.classList.remove("bg-indigo-600", "text-white", "border-indigo-600");
        btn.textContent = "+ Compare";
    } else {
        if (hmCmpMap.size >= 3) return alert("You can compare up to 3 catalogues at once.");
        hmCmpMap.set(id, {...btn.dataset});
        btn.classList.add("bg-indigo-600", "text-white", "border-indigo-600");
        btn.textContent = "Added";
    }
    const bar = document.getElementById("hmCompareBar");
    document.getElementById("hmCompareCount").textContent = `${hmCmpMap.size}/3 Selected`;
    bar.classList.toggle("hidden", hmCmpMap.size < 2);
};
window.clearCompare = function() {
    hmCmpMap.clear();
    document.querySelectorAll(".cmp-btn").forEach(b => { b.classList.remove("bg-indigo-600", "text-white", "border-indigo-600"); b.textContent = "+ Compare"; });
    document.getElementById("hmCompareBar").classList.add("hidden");
};
window.openCompareModal = function() {
    const items = Array.from(hmCmpMap.values());
    const rows = [
        ["Price", items.map(i => `<span class="font-black text-emerald-600">&#8377;${i.price}</span>`)],
        ["Rating", items.map(i => `${i.rating} &#9733;`)],
        ["Min Order Qty", items.map(i => `${i.moq} unit(s)`)],
        ["Dispatch SLA", items.map(i => i.dispatch)],
        ["Warranty", items.map(i => i.warranty)],
        ["HSN Code", items.map(i => i.hsn)],
        ["Top Feature", items.map(i => i.feat)],
        ["Action", items.map(i => `<a href="${i.url}" class="px-3 py-1 rounded-lg bg-amber-500 text-slate-950 font-extrabold inline-block">View</a>`)],
    ];
    let html = `<table class="w-full text-xs text-left border-collapse"><thead><tr class="border-b dark:border-slate-800"><th class="p-2 text-slate-400">Attribute</th>${items.map(i => `<th class="p-2 font-black text-slate-900 dark:text-white">${i.name}</th>`).join("")}</tr></thead><tbody class="divide-y dark:divide-slate-800">`;
    rows.forEach(([label, vals]) => {
        html += `<tr><td class="p-2 font-bold text-slate-500">${label}</td>${vals.map(v => `<td class="p-2">${v}</td>`).join("")}</tr>`;
    });
    html += "</tbody></table>";
    document.getElementById("hmCompareTableWrap").innerHTML = html;
    document.getElementById("hmCompareModal").classList.remove("hidden");
};

let mUrls = [], mIdx = 0, mRot = 0, mSpin = null, mDrag = false, mX = 0;
window.open360Modal = function(title, urlsStr, detailUrl) {
    mUrls = (urlsStr || "").split("|").filter(Boolean);
    mIdx = 0; mRot = 0;
    document.getElementById("modal360Title").textContent = title + " ? 360? / 3D";
    document.getElementById("modal360DetailLink").href = detailUrl;
    const img = document.getElementById("modal360Img");
    img.src = mUrls[0] || "";
    img.style.transform = "rotateY(0deg)";
    document.getElementById("modal360").classList.remove("hidden");
    if (mSpin) { clearInterval(mSpin); mSpin = null; }
    window.toggleModalSpin();
};
window.close360Modal = function() {
    document.getElementById("modal360").classList.add("hidden");
    if (mSpin) { clearInterval(mSpin); mSpin = null; }
};
window.toggleModalSpin = function() {
    if (mSpin) { clearInterval(mSpin); mSpin = null; return; }
    const img = document.getElementById("modal360Img");
    let mTicks = 0;
    mSpin = setInterval(() => {
        mTicks += 1;
        mRot = Math.sin(mTicks * 0.045) * 28;
        const mTilt = Math.cos(mTicks * 0.03) * 7;
        if (mUrls.length > 1 && mTicks % 70 === 0) {
            mIdx = (mIdx + 1) % mUrls.length;
            img.src = mUrls[mIdx];
        }
        img.style.transform = `rotateY(${mRot}deg) rotateX(${mTilt}deg)`;
    }, 45);
};
document.addEventListener("DOMContentLoaded", function() {
    const st = document.getElementById("modal360Stage");
    if (!st) return;
    st.addEventListener("pointerdown", e => { mDrag = true; mX = e.clientX; if (mSpin) { clearInterval(mSpin); mSpin = null; } });
    window.addEventListener("pointerup", () => { mDrag = false; });
    st.addEventListener("pointermove", e => {
        if (!mDrag) return;
        const dx = e.clientX - mX;
        if (Math.abs(dx) > 6) {
            mRot = (mRot + dx * 0.9) % 360;
            const img = document.getElementById("modal360Img");
            if (mUrls.length > 1 && Math.abs(dx) > 18) {
                mIdx = (mIdx + (dx > 0 ? 1 : -1) + mUrls.length) % mUrls.length;
                img.src = mUrls[mIdx];
            }
            img.style.transform = `rotateY(${mRot}deg)`;
            mX = e.clientX;
        }
    });
});

function sortCatalogueCards(mode) {
        const container = document.getElementById("catalogueContainer");
        if (!container) return;
        const cards = Array.from(container.querySelectorAll(".catalogue-card"));
        if (!cards.length || mode === "default") return;
        cards.sort((a, b) => {
            const pa = parseFloat(a.dataset.price || 0);
            const pb = parseFloat(b.dataset.price || 0);
            const ma = parseInt(a.dataset.moq || 1, 10);
            const mb = parseInt(b.dataset.moq || 1, 10);
            if (mode === "price_asc") return pa - pb;
            if (mode === "price_desc") return pb - pa;
            if (mode === "moq_asc") return ma - mb;
            return 0;
        });
        cards.forEach(c => container.appendChild(c));
    }
