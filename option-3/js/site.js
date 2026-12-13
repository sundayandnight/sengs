/* Seng's Martial Arts site script. Schedule data lives here and in schedule.html. */
(function () {
  var C = window.SENGS_CONFIG || {};
  var WEEK = {
    1: [['5:45', 'Kids jiu jitsu', 'Ages 5 to 7'], ['6:30', 'Kids jiu jitsu', 'Ages 8 to 10'], ['7:15', 'Kids jiu jitsu', 'Ages 11 to 14'], ['8:00', 'Adult jiu jitsu, gi', 'Adults, all levels']],
    2: [['5:00', 'Kids jiu jitsu', 'Ages 5 to 7'], ['5:45', 'Kids karate', 'Ages 5 to 7'], ['6:30', 'Kids karate', 'Ages 8 to 10'], ['7:15', 'Kids karate', 'Ages 11 to 14'], ['8:00', 'Adult jiu jitsu, no-gi', 'Adults, all levels']],
    3: [['5:45', 'Kids jiu jitsu', 'Ages 5 to 7'], ['6:30', 'Kids jiu jitsu', 'Ages 8 to 10'], ['7:15', 'Kids jiu jitsu', 'Ages 11 to 14'], ['8:00', 'Adult jiu jitsu, gi', 'Adults, all levels']],
    4: [['5:00', 'Kids jiu jitsu', 'Ages 5 to 7'], ['5:45', 'Kids karate', 'Ages 5 to 7'], ['6:30', 'Kids karate', 'Ages 8 to 10'], ['7:15', 'Kids karate', 'Ages 11 to 14'], ['8:00', 'Adult jiu jitsu, no-gi', 'Adults, all levels']],
    5: [['5:00', 'Gi fundamentals', 'Beginners, 14 and up'], ['5:45', 'Kickboxing and MMA', 'Adults'], ['6:45', 'No-gi open mat', 'Adults']]
  };
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  function el(tag, attrs, text) { var e = document.createElement(tag); for (var k in (attrs || {})) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; }
  var book = C.growTrialCalendarUrl || 'free-class.html';

  // Tonight strip and board (home page). Uses the local date in Kingsville's browser.
  var d = new Date().getDay(), list = WEEK[d], label = DAYS[d];
  if (!list) { var n = d; do { n = (n + 1) % 7; } while (!WEEK[n]); list = WEEK[n]; label = 'Next class day: ' + DAYS[n]; }
  document.querySelectorAll('[data-tonight-strip]').forEach(function (box) {
    box.textContent = '';
    box.appendChild(el('span', { 'class': 'k' }, WEEK[d] ? 'Tonight' : DAYS[(function(){var n=d;do{n=(n+1)%7}while(!WEEK[n]);return n})()]));
    list.forEach(function (c) { box.appendChild(el('span', null, c[0] + ' ' + c[1] + ' · ' + c[2].replace('Ages ', ''))); });
  });
  document.querySelectorAll('[data-tonight-board]').forEach(function (b) {
    var hd = b.querySelector('[data-day]'); if (hd) hd.textContent = (WEEK[d] ? DAYS[d] : label) + ' · 47 Pearl St E';
    var rows = b.querySelector('[data-rows]'); rows.textContent = '';
    list.forEach(function (c) {
      var r = el('div', { 'class': 'r' });
      r.appendChild(el('span', { 'class': 't' }, c[0]));
      var cc = el('span', { 'class': 'c' }); cc.appendChild(el('strong', null, c[1])); cc.appendChild(el('span', null, c[2])); r.appendChild(cc);
      var a = el('a', { 'class': 'btn', href: book }, 'Try it free'); r.appendChild(a);
      rows.appendChild(r);
    });
  });

  // Book links: point every [data-book] at Grow's trial calendar once it's set.
  if (C.growTrialCalendarUrl) document.querySelectorAll('[data-book]').forEach(function (a) { a.href = C.growTrialCalendarUrl; });
  // Waitlist links: Grow form if set, else the free-class page with the group filled in.
  document.querySelectorAll('[data-waitlist]').forEach(function (a) {
    var g = a.getAttribute('data-waitlist');
    a.href = C.growWaitlistFormUrl ? C.growWaitlistFormUrl : 'free-class.html?waitlist=1&group=' + encodeURIComponent(g);
  });

  // PushPress Core live calendar embeds.
  document.querySelectorAll('[data-pp-calendar]').forEach(function (box) {
    if (!C.pushpressSubdomain) return;
    var sub = String(C.pushpressSubdomain).replace(/[^a-z0-9-]/gi, '');
    box.textContent = '';
    box.appendChild(el('iframe', { src: 'https://' + sub + '.pushpress.com/landing/calendar?framed=1', title: 'Book a class on PushPress', loading: 'lazy' }));
    var p = el('p', { 'class': 'wrap dim', style: 'font-size:13px;padding:12px 18px;margin:0' });
    var a = el('a', { href: 'https://' + sub + '.pushpress.com/landing/calendar?framed=0', target: '_blank', rel: 'noopener' }, 'Open the schedule in PushPress');
    p.appendChild(a); box.appendChild(p);
  });
  document.querySelectorAll('[data-grow-trial]').forEach(function (box) {
    if (!C.growTrialCalendarUrl || !/^https:\/\//.test(C.growTrialCalendarUrl)) return;
    box.textContent = '';
    box.appendChild(el('iframe', { src: C.growTrialCalendarUrl, title: 'Book your free class', loading: 'lazy', style: 'width:100%;height:1100px;border:0;background:#fff' }));
  });

  // Schedule filters.
  var chips = document.querySelectorAll('[data-filter]');
  chips.forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-filter');
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      document.querySelectorAll('[data-tags]').forEach(function (li) {
        var show = f === 'all' || li.getAttribute('data-tags').split(' ').indexOf(f) > -1;
        li.classList.toggle('hidden', !show);
      });
      document.querySelectorAll('.day').forEach(function (day) {
        day.style.display = day.querySelector('[data-tags]:not(.hidden)') || !day.querySelector('[data-tags]') ? '' : 'none';
      });
    });
  });

  // Sticky section nav: highlight the section in view.
  var links = document.querySelectorAll('.snav a[href^="#"]');
  if ('IntersectionObserver' in window && links.length) {
    var map = {}; links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { links.forEach(function (a) { a.classList.remove('on'); }); var a = map[e.target.id]; if (a) { a.classList.add('on'); var nav = a.closest('.snav'); if (nav) nav.scrollLeft = Math.max(0, a.offsetLeft - 24); } } });
    }, { rootMargin: '-40% 0px -55% 0px' });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  // Free class form.
  var form = document.querySelector('[data-trial-form]');
  if (form) {
    var q = new URLSearchParams(location.search);
    if (q.get('waitlist')) {
      var t = document.querySelector('[data-form-title]'); if (t) t.textContent = 'Join the waitlist';
      var g = q.get('group'); if (g) { var sel = form.querySelector('[name=group]'); if (sel) sel.value = g; var who = form.querySelector('[name=who][value=child]'); if (who) who.checked = true; }
      var btn = form.querySelector('[type=submit]'); if (btn) btn.textContent = 'Join the waitlist';
      form.querySelector('[name=kind]').value = 'waitlist';
    }
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (form.querySelector('[name=website]').value) return; // spam trap
      var data = new FormData(form), lines = [];
      data.forEach(function (v, k) { if (k !== 'website' && v) lines.push(k + ': ' + v); });
      var done = function () { form.hidden = true; document.querySelector('[data-form-done]').hidden = false; };
      if (C.formEndpoint) {
        fetch(C.formEndpoint, { method: 'POST', body: data }).then(done, function () { alert('That did not send. Please call (519) 324-5307.'); });
      } else {
        location.href = 'mailto:' + C.gymEmail + '?subject=' + encodeURIComponent((data.get('kind') === 'waitlist' ? 'Waitlist: ' : 'Free class: ') + (data.get('program') || '')) + '&body=' + encodeURIComponent(lines.join('\n'));
        done();
      }
    });
  }
})();
