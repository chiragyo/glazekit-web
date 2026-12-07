/* GlazeKit website — small and dependency-free.
   Glass-look picker (swaps real renders), wallpaper picker, list search + topic filter, scroll reveals. */
(function () {
  'use strict';
  var doc = document;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Segmented button groups ---------- */
  function group(id, onPick) {
    var el = doc.getElementById(id);
    if (!el) return;
    el.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      el.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      onPick(b.getAttribute('data-v'), b);
    });
  }

  /* ---------- Glass looks: real renders, one file per look ---------- */
  var stage = doc.getElementById('looksStage');
  group('lookPicker', function (look, b) {
    doc.getElementById('lookName').textContent = b.textContent.trim();
    doc.querySelectorAll('[data-look]').forEach(function (img) {
      var next = img.src.replace(/p_glass_[a-z]+_/, 'p_glass_' + look + '_');
      if (next === img.src) return;
      img.classList.add('swap');
      var pre = new Image();
      pre.onload = pre.onerror = function () { img.src = next; img.classList.remove('swap'); };
      pre.src = next;
    });
  });
  group('wallPicker', function (wp) {
    if (stage) stage.className = 'looks-stage wp-' + wp;
  });

  /* ---------- Search + topic filter (guides hub, widget catalogue) ---------- */
  var input = doc.querySelector('[data-search-input]');
  var filter = '';
  function applyFilter() {
    if (!input) return;
    var q = input.value.trim().toLowerCase();
    var words = q.split(/\s+/).filter(Boolean);
    var shown = 0;
    doc.querySelectorAll(input.getAttribute('data-search-input')).forEach(function (el) {
      var hay = el.getAttribute('data-search') || '';
      var ok = words.every(function (w) { return hay.indexOf(w) !== -1; }) &&
        (!filter || el.getAttribute('data-cluster') === filter);
      el.hidden = !ok;
      if (ok) shown++;
    });
    doc.querySelectorAll('[data-cluster-section], .wcat').forEach(function (sec) {
      sec.hidden = !sec.querySelector('[data-search]:not([hidden])');
    });
    var empty = doc.querySelector('.search-empty');
    if (empty) empty.hidden = shown > 0;
  }
  if (input) {
    input.addEventListener('input', applyFilter);
    var p = new URLSearchParams(location.search).get('q');
    if (p) { input.value = p; applyFilter(); }
  }
  doc.querySelectorAll('.chips[role="group"]').forEach(function (g) {
    g.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      g.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      filter = b.getAttribute('data-filter');
      applyFilter();
    });
  });

  /* ---------- Reveal on scroll ---------- */
  var items = doc.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
    items.forEach(function (el) { io.observe(el); });
  }
})();
