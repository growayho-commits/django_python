/* Brovex Offline Queue Helper (Idempotent client_uuid + Auto-Flush on Reconnect)
 * Shows a slim pill ONLY when offline or when queued items are waiting to sync.
 */
(function () {
  if (window.BrovexOfflineQueue) return;
  const STORAGE_KEY = "brovex_offline_queue_v1";

  function loadQueue() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
    catch (_) { return []; }
  }
  function saveQueue(q) {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(q)); } catch (_) {}
    renderBanner(q.length);
  }
  function makeUuid() {
    return "off-" + Date.now() + "-" + Math.random().toString(16).slice(2, 10);
  }
  function getCsrf() {
    const inp = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (inp && inp.value) return inp.value;
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  function renderBanner(pendingCount) {
    let pill = document.getElementById("brxOfflinePill");
    const offline = !navigator.onLine;
    if (!offline && pendingCount === 0) {
      if (pill) pill.style.display = "none";
      return;
    }
    if (!pill) {
      pill = document.createElement("div");
      pill.id = "brxOfflinePill";
      pill.style.cssText =
        "position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:9998;" +
        "padding:6px 14px;border-radius:9999px;font-size:12px;font-weight:800;" +
        "box-shadow:0 8px 24px rgba(15,23,42,0.28);display:flex;align-items:center;gap:8px;white-space:nowrap;";
      document.body.appendChild(pill);
    }
    pill.style.display = "flex";
    if (offline) {
      pill.style.background = "#991b1b";
      pill.style.color = "#fff";
      pill.textContent = "Offline Mode" + (pendingCount ? " · " + pendingCount + " queued for auto-sync" : " · Working from cache");
    } else {
      pill.style.background = "#065f46";
      pill.style.color = "#fff";
      pill.textContent = "Back Online · Syncing " + pendingCount + " queued item(s)...";
    }
  }

  let flushing = false;
  async function flush() {
    if (flushing || !navigator.onLine) return;
    const q = loadQueue();
    if (!q.length) { renderBanner(0); return; }
    flushing = true;
    const remaining = [];
    for (const item of q) {
      try {
        const resp = await fetch(item.url, {
          method: item.method || "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrf(),
            "X-Client-UUID": item.client_uuid,
          },
          body: JSON.stringify(Object.assign({}, item.payload || {}, { client_uuid: item.client_uuid })),
        });
        if (!resp.ok && resp.status >= 500) {
          remaining.push(item);
        }
      } catch (_) {
        remaining.push(item);
      }
    }
    flushing = false;
    saveQueue(remaining);
  }

  window.BrovexOfflineQueue = {
    enqueue: function (url, payload, method) {
      const q = loadQueue();
      const entry = { client_uuid: makeUuid(), url: url, method: method || "POST", payload: payload || {}, ts: Date.now() };
      q.push(entry);
      saveQueue(q);
      if (navigator.onLine) flush();
      return entry.client_uuid;
    },
    flush: flush,
    count: function () { return loadQueue().length; },
  };

  window.addEventListener("offline", function () { renderBanner(loadQueue().length); });
  window.addEventListener("online", function () { flush(); });
  document.addEventListener("DOMContentLoaded", function () {
    const c = loadQueue().length;
    renderBanner(c);
    if (navigator.onLine && c > 0) flush();
  });
})();
