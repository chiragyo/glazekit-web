/* GlazeKit website — small, dependency-free. Live clock (once a minute), calendar,
   Studio demo, scroll reveals and a gentle phone tilt on desktop pointers only. */
(function () {
  'use strict';
  var doc = document;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Live clock & date ---------- */
  var locale = navigator.language || 'en';
  var fmt = {
    time: new Intl.DateTimeFormat(locale, { hour: '2-digit', minute: '2-digit' }),
    short: new Intl.DateTimeFormat(locale, { hour: 'numeric', minute: '2-digit' }),
    date: new Intl.DateTimeFormat('en', { weekday: 'long', day: 'numeric', month: 'long' }),
    weekday: new Intl.DateTimeFormat('en', { weekday: 'long' }),
    longdate: new Intl.DateTimeFormat('en', { day: 'numeric', month: 'long', year: 'numeric' }),
    month: new Intl.DateTimeFormat('en', { month: 'long' })
  };
  function strip(s) { return s.replace(/\s?[AP]\.?M\.?$/i, ''); }

  function tick() {
    var now = new Date();
    doc.querySelectorAll('[data-clock]').forEach(function (el) {
      var k = el.getAttribute('data-clock');
      var v = fmt[k].format(now);
      if (k === 'time') v = strip(v);
      if (k === 'date') v = v.replace(/^(\w+) (\d+) (\w+)$/, '$1, $2 $3');
      el.textContent = v;
    });
    setTimeout(tick, 60000 - (now.getSeconds() * 1000 + now.getMilliseconds()) + 50);
  }

  function calendar() {
    var grid = doc.querySelector('[data-cal="grid"]');
    if (!grid) return;
    var now = new Date(), y = now.getFullYear(), m = now.getMonth();
    doc.querySelector('[data-cal="month"]').textContent = fmt.month.format(now);
    var first = (new Date(y, m, 1).getDay() + 6) % 7; // Monday first
    var days = new Date(y, m + 1, 0).getDate();
    var html = ['M', 'T', 'W', 'T', 'F', 'S', 'S'].map(function (d) { return '<span class="h">' + d + '</span>'; }).join('');
    for (var i = 0; i < first; i++) html += '<span></span>';
    for (var d = 1; d <= days; d++) html += '<span' + (d === now.getDate() ? ' class="today"' : '') + '>' + d + '</span>';
    grid.innerHTML = html;
  }

  /* ---------- Studio demo ---------- */
  var presets = {
    emerald:  { dark: ['18,72,54', '#effff8', 'rgba(239,255,248,.68)', '#7ff0c6', '#04241a'], light: ['226,250,240', '#0b3326', 'rgba(11,51,38,.66)', '#0d8a63', '#ffffff'] },
    ocean:    { dark: ['16,50,92', '#eef6ff', 'rgba(238,246,255,.68)', '#7fd0ff', '#04203a'], light: ['226,240,255', '#0c2a4a', 'rgba(12,42,74,.66)', '#1f6fc2', '#ffffff'] },
    amethyst: { dark: ['58,30,92', '#f6eeff', 'rgba(246,238,255,.68)', '#d0b0ff', '#25103f'], light: ['240,230,255', '#2f1450', 'rgba(47,20,80,.66)', '#7a45c7', '#ffffff'] },
    amber:    { dark: ['86,54,12', '#fff7ea', 'rgba(255,247,234,.7)', '#ffc766', '#3a2300'], light: ['255,242,220', '#4a2c00', 'rgba(74,44,0,.68)', '#b86e00', '#ffffff'] },
    smoke:    { dark: ['36,36,40', '#f4f4f5', 'rgba(244,244,245,.66)', '#d6d6dc', '#1a1a1d'], light: ['240,240,242', '#1d1d20', 'rgba(29,29,32,.64)', '#4a4a52', '#ffffff'] },
    clear:    { dark: ['255,255,255', '#ffffff', 'rgba(255,255,255,.76)', '#ffffff', '#111111'], light: ['255,255,255', '#111414', 'rgba(17,20,20,.66)', '#111414', '#ffffff'] }
  };
  var walls = {
    dark: 'radial-gradient(120% 90% at 15% 10%, #1f6b55, transparent 60%), radial-gradient(90% 80% at 100% 100%, #20406b, transparent 60%), #0b1513',
    light: 'radial-gradient(120% 90% at 15% 10%, #f6d6c2, transparent 60%), radial-gradient(90% 80% at 100% 100%, #bfe3f0, transparent 60%), #eef1ec'
  };
  var state = { preset: 'emerald', theme: 'dark', tpl: 'stacked', radius: 26, opacity: 60 };
  var demo = doc.getElementById('demo');
  var stage = doc.getElementById('studioPreview');

  function render() {
    if (!demo) return;
    var p = presets[state.preset][state.theme];
    var a = state.preset === 'clear' ? state.opacity / 100 * (state.theme === 'dark' ? .3 : .75) : state.opacity / 100;
    var s = demo.style;
    s.setProperty('--tint', 'rgba(' + p[0] + ',' + a.toFixed(2) + ')');
    s.setProperty('--ink', p[1]);
    s.setProperty('--sub', p[2]);
    s.setProperty('--acc', p[3]);
    s.setProperty('--pill-ink', p[4]);
    s.borderRadius = state.radius + 'px';
    demo.setAttribute('data-tpl', state.tpl);
    stage.style.setProperty('--wall', walls[state.theme]);
    doc.getElementById('presetName').textContent = state.preset.charAt(0).toUpperCase() + state.preset.slice(1);
    doc.getElementById('radiusOut').textContent = state.radius;
    doc.getElementById('opacityOut').textContent = state.opacity + '%';
  }

  function group(id, key) {
    var el = doc.getElementById(id);
    if (!el) return;
    el.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      el.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      state[key] = b.getAttribute('data-' + key);
      render();
    });
  }
  function slider(id, key) {
    var el = doc.getElementById(id);
    if (!el) return;
    el.addEventListener('input', function () { state[key] = +el.value; render(); });
  }

  /* ---------- Reveal on scroll ---------- */
  function reveals() {
    var items = doc.querySelectorAll('.reveal');
    if (reduce || !('IntersectionObserver' in window)) { items.forEach(function (el) { el.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ---------- Header border once scrolled (no scroll listener) ---------- */
  function header() {
    var h = doc.querySelector('.site-header');
    var hero = doc.querySelector('.hero');
    if (!h || !hero || !('IntersectionObserver' in window)) return;
    var sentinel = doc.createElement('div');
    sentinel.style.cssText = 'position:absolute;top:0;height:1px;width:1px';
    hero.prepend(sentinel);
    new IntersectionObserver(function (e) { h.classList.toggle('scrolled', !e[0].isIntersecting); }).observe(sentinel);
  }

  /* ---------- Phone tilt (fine pointers, motion allowed) ---------- */
  function tilt() {
    var phone = doc.getElementById('phone');
    if (!phone || reduce || !matchMedia('(pointer: fine)').matches) return;
    var stageEl = phone.parentElement, raf = 0, x = 0, y = 0;
    stageEl.addEventListener('pointermove', function (e) {
      var r = stageEl.getBoundingClientRect();
      x = (e.clientX - r.left) / r.width - .5;
      y = (e.clientY - r.top) / r.height - .5;
      if (!raf) raf = requestAnimationFrame(function () {
        phone.style.setProperty('--ry', (x * 14 - 4).toFixed(2) + 'deg');
        phone.style.setProperty('--rx', (-y * 10 + 2).toFixed(2) + 'deg');
        raf = 0;
      });
    });
    stageEl.addEventListener('pointerleave', function () {
      phone.style.removeProperty('--ry');
      phone.style.removeProperty('--rx');
    });
  }

  tick();
  calendar();
  group('presets', 'preset');
  group('templates', 'tpl');
  group('themes', 'theme');
  slider('radius', 'radius');
  slider('opacity', 'opacity');
  render();
  reveals();
  header();
  tilt();
})();
