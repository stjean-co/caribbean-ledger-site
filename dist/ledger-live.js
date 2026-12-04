/* The Caribbean Ledger: live update.
   Every built page carries the build id of the version it came from
   (<meta name="ledger-build">). This script checks /version.json, which the
   build writes on every publish. When a newer build is live:
   - if the reader is on another tab, the page reloads when they come back;
   - if the reader is on this tab, a small bar offers a refresh and nothing
     moves under them until they choose. */
(function () {
  var meta = document.querySelector('meta[name="ledger-build"]');
  var current = meta ? meta.getAttribute('content') : '';
  if (!current) return;

  var CHECK_MS = 5 * 60 * 1000;
  var pending = false;

  function showBar() {
    if (document.getElementById('ledger-update')) return;
    var bar = document.createElement('div');
    bar.id = 'ledger-update';
    bar.setAttribute('role', 'status');
    bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483000;' +
      'background:#1b1a17;color:#FBF6E9;font:600 14px/1.4 Inter,Arial,sans-serif;' +
      'padding:12px 16px;display:flex;gap:14px;align-items:center;justify-content:center;flex-wrap:wrap;' +
      'box-shadow:0 -2px 10px rgba(0,0,0,.25)';
    var msg = document.createElement('span');
    msg.textContent = 'The Ledger has new coverage.';
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Refresh to see the latest';
    btn.style.cssText = 'background:#B89849;color:#1b1a17;border:0;border-radius:4px;' +
      'padding:8px 14px;font:700 13px/1 Inter,Arial,sans-serif;cursor:pointer';
    btn.addEventListener('click', function () { location.reload(); });
    bar.appendChild(msg);
    bar.appendChild(btn);
    document.body.appendChild(bar);
  }

  function check() {
    fetch('/version.json', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        if (!j || !j.build || j.build === current) return;
        pending = true;
        if (!document.hidden) showBar();
      })
      .catch(function () { /* offline or blocked: try again at the next check */ });
  }

  setInterval(check, CHECK_MS);

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) return;
    if (pending) { location.reload(); return; }
    check();
  });
})();
