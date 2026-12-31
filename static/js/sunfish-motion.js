/* Sunfish Selective 7-Pillar Progressive Motion (PRD §3.1, <= 25 KB gz)
   - Never hides content if JS fails or prefers-reduced-motion is set.
   - Disposes observers cleanly on HTMX swaps. */
(function () {
  'use strict';

  var mq = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
  if (mq && mq.matches) return;

  var observer = null;
  var rafId = null;

  function initReveals(root) {
    if (observer) observer.disconnect();
    var nodes = Array.from((root || document).querySelectorAll('[data-sf-reveal]'));
    if (!nodes.length || !('IntersectionObserver' in window)) {
      nodes.forEach(function (n) { n.classList.add('is-visible'); });
      return;
    }
    document.documentElement.classList.add('sf-motion-ready');
    observer = new IntersectionObserver(function (entries) {
      var batch = 0;
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var delay = Math.min(batch * 55, 165);
        batch += 1;
        entry.target.style.transitionDelay = delay + 'ms';
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });

    nodes.forEach(function (node) {
      var rect = node.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.92) {
        node.classList.add('is-visible');
      } else {
        observer.observe(node);
      }
    });
  }

  function initParallax() {
    var finePointer = window.matchMedia && window.matchMedia('(pointer: fine)').matches;
    var saveData = navigator.connection && navigator.connection.saveData;
    var lowMem = navigator.deviceMemory && navigator.deviceMemory < 4;
    if (!finePointer || saveData || lowMem) return;

    var el = document.querySelector('[data-sf-parallax]');
    if (!el) return;

    var update = function () {
      rafId = null;
      var rect = el.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > window.innerHeight) return;
      var offset = Math.max(-24, Math.min(24, window.scrollY * 0.07));
      el.style.transform = 'translate3d(0,' + offset.toFixed(1) + 'px,0) scale(1.04)';
    };

    window.addEventListener('scroll', function () {
      if (!rafId) rafId = window.requestAnimationFrame(update);
    }, { passive: true });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initReveals(document);
    initParallax();
  });

  document.addEventListener('htmx:afterSwap', function (ev) {
    initReveals(ev.target || document);
  });

  if (mq && mq.addEventListener) {
    mq.addEventListener('change', function (ev) {
      if (ev.matches) {
        document.documentElement.classList.remove('sf-motion-ready');
        if (observer) observer.disconnect();
      }
    });
  }
})();
