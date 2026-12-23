/* abikhn.me: daylight, ledger, email. No tracking, no network except /data/ledger.json. */
(function () {
  var d = document, r = d.documentElement;
  // daylight: window-grid shadow follows local time, off at night
  var now = new Date(), h = now.getHours() + now.getMinutes() / 60, q = /[?&]time=(\d+(\.\d+)?)/.exec(location.search);
  if (q) h = +q[1]; // preview: /?time=17.5
  if (h >= 6.5 && h <= 19.5) {
    var t = (h - 6.5) / 13;
    r.style.setProperty('--sun', (Math.pow(Math.sin(Math.PI * t), .6) * .95).toFixed(2));
    r.style.setProperty('--skew', ((.5 - t) * 46).toFixed(1) + 'deg');
    r.style.setProperty('--shift', ((t - .5) * 160).toFixed(0) + 'px');
    r.style.setProperty('--maskdir', t < .5 ? '100deg' : '260deg');
    r.setAttribute('data-tod', t > .7 ? 'pm' : 'day');
  }
  // email, assembled here so it is not in the page source as plain text
  [].forEach.call(d.querySelectorAll('a[data-u]'), function (a) {
    a.href = 'mailto:' + a.getAttribute('data-u') + '@' + a.getAttribute('data-d');
  });
  // ledger: the last merged PRs, from the static file made by tools/build_ledger.py
  var boxes = d.querySelectorAll('[data-ledger]'), tick = d.querySelector('[data-ticker]');
  if (!boxes.length && !tick) return;
  var M = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  function fmt(s) { var p = s.split('-'); return +p[2] + ' ' + M[+p[1] - 1] + ' ' + p[0]; }
  fetch('/data/ledger.json').then(function (x) { return x.json(); }).then(function (j) {
    var it = j.items;
    if (tick && it.length) {
      tick.textContent = '';
      var b = d.createElement('b'); b.textContent = 'last merged ';
      tick.appendChild(b);
      tick.appendChild(d.createTextNode(it[0].repo.split('/')[1] + ' #' + it[0].number + ' ' + it[0].title + ' (' + fmt(it[0].merged) + ')'));
    }
    [].forEach.call(boxes, function (box) {
      var n = +box.getAttribute('data-ledger') || 8, ol = d.createElement('ol');
      ol.className = 'ledger';
      it.slice(0, n).forEach(function (p) {
        var li = d.createElement('li'), a = d.createElement('a');
        var dt = d.createElement('span'); dt.className = 'd'; dt.textContent = fmt(p.merged);
        var rp = d.createElement('span'); rp.textContent = p.repo.split('/')[1] + ' #' + p.number;
        a.href = p.url; a.textContent = p.title;
        li.appendChild(dt); li.appendChild(rp); li.appendChild(a); ol.appendChild(li);
      });
      box.textContent = ''; box.appendChild(ol);
      var note = d.createElement('p'); note.className = 'ledger-note';
      note.textContent = 'Merged PRs in repos I do not own. File made on ' + fmt(j.generated) + ' by tools/build_ledger.py.';
      box.appendChild(note);
    });
  }).catch(function () {});
})();
