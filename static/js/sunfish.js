/* Sunfish Boat Rides Naivasha — Progressive Enhancement & PII-Free Analytics */
(function () {
  'use strict';

  var DISPATCHED_EVENTS = new Set();

  window.sunfishAnalytics = {
    dispatch: function (eventName, payload, dedupeKey) {
      if (!eventName) return;
      if (dedupeKey) {
        if (DISPATCHED_EVENTS.has(dedupeKey)) return;
        DISPATCHED_EVENTS.add(dedupeKey);
      }
      var safe = {
        event: eventName,
        event_id: (dedupeKey || (eventName + ':' + Date.now() + ':' + Math.random().toString(36).slice(2, 7))),
        path: window.location.pathname,
      };
      if (payload && typeof payload === 'object') {
        ['experience_code', 'option_code', 'cta_location', 'segment', 'estimate_status'].forEach(function (k) {
          if (payload[k]) safe[k] = String(payload[k]).slice(0, 80);
        });
      }
      if (Array.isArray(window.dataLayer)) {
        window.dataLayer.push(safe);
      }
    },
  };

  function initHeaderScroll() {
    var heroHeader = document.querySelector('.sf-header--hero');
    if (!heroHeader) return;
    var onScroll = function () {
      heroHeader.classList.toggle('is-scrolled', window.scrollY > 36);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  function initMobileMenu() {
    var menu = document.querySelector('.sf-mobile-menu');
    if (!menu) return;
    var summary = menu.querySelector('summary');
    var stickyBar = document.querySelector('[data-sf-sticky-bar]');
    menu.addEventListener('toggle', function () {
      if (stickyBar) stickyBar.classList.toggle('is-hidden', menu.open);
    });
    menu.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && menu.open) {
        menu.open = false;
        if (summary) summary.focus();
      }
      if (ev.key === 'Tab' && menu.open) {
        var nodes = Array.from(menu.querySelectorAll('summary, a[href], button:not([disabled])'));
        if (!nodes.length) return;
        if (ev.shiftKey && document.activeElement === nodes[0]) {
          ev.preventDefault();
          nodes[nodes.length - 1].focus();
        } else if (!ev.shiftKey && document.activeElement === nodes[nodes.length - 1]) {
          ev.preventDefault();
          nodes[0].focus();
        }
      }
    });
    document.addEventListener('click', function (ev) {
      if (menu.open && (!menu.contains(ev.target) || ev.target.closest('a[href]'))) {
        menu.open = false;
      }
    });
  }

  function initStickyBarKeyboardGuard() {
    var bar = document.querySelector('[data-sf-sticky-bar]');
    if (!bar) return;
    var isField = function (el) {
      return Boolean(el && el.matches && el.matches('input, select, textarea'));
    };
    document.addEventListener('focusin', function (ev) {
      if (isField(ev.target)) bar.classList.add('is-hidden');
    });
    document.addEventListener('focusout', function () {
      window.setTimeout(function () {
        if (!isField(document.activeElement)) bar.classList.remove('is-hidden');
      }, 120);
    });
    if (window.visualViewport) {
      var initialH = window.visualViewport.height;
      window.visualViewport.addEventListener('resize', function () {
        bar.classList.toggle('is-hidden', window.visualViewport.height < initialH * 0.78);
      });
    }
  }

  function initClickTracking() {
    document.addEventListener('click', function (ev) {
      var el = ev.target.closest('[data-sf-track]');
      if (!el) return;
      // Non-blocking: native wa.me / tel: navigation proceeds immediately
      window.sunfishAnalytics.dispatch(el.getAttribute('data-sf-track'), {
        cta_location: el.getAttribute('data-sf-loc') || 'page',
        experience_code: el.getAttribute('data-sf-exp') || '',
        option_code: el.getAttribute('data-sf-opt') || '',
        segment: el.getAttribute('data-sf-segment') || 'b2c',
      });
    });
  }

  function initFormSubmitGuard() {
    document.addEventListener('submit', function (ev) {
      var form = ev.target.closest('[data-sf-submit-guard]');
      if (!form) return;
      var btn = form.querySelector('button[type="submit"]');
      if (btn && !btn.disabled) {
        btn.disabled = true;
        btn.setAttribute('data-original-label', btn.textContent);
        btn.textContent = btn.getAttribute('data-pending-label') || 'Sending request…';
      }
    });
  }

  function initCopyButtons() {
    document.addEventListener('click', function (ev) {
      var btn = ev.target.closest('[data-sf-copy-target]');
      if (!btn) return;
      var sel = btn.getAttribute('data-sf-copy-target');
      var target = document.querySelector(sel);
      if (!target || !navigator.clipboard) return;
      navigator.clipboard.writeText(target.value || target.textContent || '').then(function () {
        var orig = btn.textContent;
        btn.textContent = 'Copied';
        window.setTimeout(function () { btn.textContent = orig; }, 1800);
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initHeaderScroll();
    initMobileMenu();
    initStickyBarKeyboardGuard();
    initClickTracking();
    initFormSubmitGuard();
    initCopyButtons();
    window.sunfishAnalytics.dispatch('page_view', {}, 'pv:' + window.location.pathname);
  });
})();
