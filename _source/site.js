/* Seng's Martial Arts: PushPress hooks and the inquiry form. Settings live in js/config.js. */
(function () {
  var C = window.SENGS_CONFIG || {};
  function el(tag, attrs, text) { var e = document.createElement(tag); for (var k in (attrs || {})) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; }
  var growOk = /^https:\/\//.test(C.growTrialCalendarUrl || '');

  // Book links go to PushPress Grow's free trial calendar once it is set.
  if (growOk) document.querySelectorAll('[data-book]').forEach(function (a) { a.href = C.growTrialCalendarUrl; });

  // Waitlist links: a Grow waitlist form if set, otherwise the inquiry form with the age group filled in.
  document.querySelectorAll('[data-waitlist]').forEach(function (a) {
    var g = a.getAttribute('data-waitlist');
    if (/^https:\/\//.test(C.growWaitlistFormUrl || '')) { a.href = C.growWaitlistFormUrl; return; }
    a.href = 'index.html?waitlist=1&group=' + encodeURIComponent(g) + '#trial';
  });

  // PushPress Core public calendar (members book, full classes show a waitlist button).
  document.querySelectorAll('[data-pp-calendar]').forEach(function (box) {
    var sub = String(C.pushpressSubdomain || '').replace(/[^a-z0-9-]/gi, '');
    if (!sub) return;
    box.textContent = '';
    box.appendChild(el('iframe', { src: 'https://' + sub + '.pushpress.com/landing/calendar?framed=1', title: "Seng's class calendar on PushPress", loading: 'lazy' }));
    var p = el('p', { 'class': 'missing', style: 'padding:14px 20px;margin:0' });
    p.appendChild(el('a', { 'class': 'link', href: 'https://' + sub + '.pushpress.com/landing/calendar?framed=0', target: '_blank', rel: 'noopener' }, 'Open the calendar in PushPress'));
    box.appendChild(p);
  });

  // Grow trial calendar replaces the inquiry form when set.
  document.querySelectorAll('[data-grow-trial]').forEach(function (box) {
    if (!growOk) return;
    box.appendChild(el('iframe', { src: C.growTrialCalendarUrl, title: 'Book your free class', loading: 'lazy', style: 'width:100%;height:1100px;border:0;border-radius:6px;background:#fff' }));
    var f = document.querySelector('[data-trial-form]'); if (f) f.hidden = true;
  });

  // Inquiry form (also the waitlist form when opened from a "Join the waitlist" link).
  var form = document.querySelector('[data-trial-form]');
  if (form) {
    var q = new URLSearchParams(location.search);
    if (q.get('waitlist')) {
      form.querySelector('[name=kind]').value = 'waitlist';
      var t = document.querySelector('[data-form-title]'); if (t) t.textContent = 'Join the waitlist.';
      var g = q.get('group'); if (g) { var gs = form.querySelector('[name=group]'); if (gs) gs.value = g; var tf = form.querySelector('[name=training_for]'); if (tf) tf.value = 'My child'; }
      var b = form.querySelector('[type=submit]'); if (b) b.textContent = 'Join the waitlist';
    }
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (form.querySelector('[name=website]').value) return; // spam trap
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var data = new FormData(form), lines = [];
      data.forEach(function (v, k) { if (k !== 'website' && v) lines.push(k.replace('_', ' ') + ': ' + v); });
      var done = function () { form.hidden = true; document.querySelector('[data-form-done]').hidden = false; };
      if (C.formEndpoint) {
        fetch(C.formEndpoint, { method: 'POST', body: data }).then(function (r) { if (!r.ok) throw 0; done(); }).catch(function () { alert('That did not send. Please call (519) 324-5307.'); });
      } else {
        location.href = 'mailto:' + C.gymEmail + '?subject=' + encodeURIComponent((data.get('kind') === 'waitlist' ? 'Waitlist: ' : 'Class inquiry: ') + (data.get('program') || '')) + '&body=' + encodeURIComponent(lines.join('\n'));
        done();
      }
    });
  }
})();
