(function () {
  var root = document.documentElement;

  // Theme toggle. Initial theme is set by an inline script in <head>
  // (saved choice, else system preference), so there is no flash.
  var btn = document.querySelector('.theme-toggle');
  if (btn) {
    btn.addEventListener('click', function () {
      var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('theme', next); } catch (e) {}
    });
  }

  // Nav dropdowns: hover/focus open them via CSS; the caret button toggles for touch and keyboard.
  var menus = document.querySelectorAll('.has-menu');
  function closeMenus(except) {
    menus.forEach(function (m) {
      if (m === except) return;
      m.classList.remove('open');
      m.querySelector('.menu-toggle').setAttribute('aria-expanded', 'false');
    });
  }
  menus.forEach(function (m) {
    var t = m.querySelector('.menu-toggle');
    t.addEventListener('click', function (ev) {
      ev.stopPropagation();
      m.classList.remove('dismissed');
      var open = !m.classList.contains('open');
      closeMenus(m);
      m.classList.toggle('open', open);
      t.setAttribute('aria-expanded', open);
    });
    m.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') { closeMenus(); m.classList.add('dismissed'); t.focus(); }
    });
    // Escape hides the menu even while focus is inside; re-hovering or leaving resets it.
    m.addEventListener('mouseenter', function () { m.classList.remove('dismissed'); });
    m.addEventListener('focusout', function (ev) { if (!m.contains(ev.relatedTarget)) m.classList.remove('dismissed'); });
  });
  document.addEventListener('click', function (ev) {
    if (!ev.target.closest || !ev.target.closest('.has-menu')) closeMenus();
  });

  // Header gets a shadow and shrinks once the page is scrolled.
  var header = document.querySelector('.site-header');
  function onScroll() { header.classList.toggle('scrolled', window.scrollY > 20); }
  if (header) { onScroll(); window.addEventListener('scroll', onScroll, { passive: true }); }

  // Side rails start just below the header and slide down as the page scrolls; their lines run to the window bottom.
  var rails = Array.prototype.slice.call(document.querySelectorAll('.rail'));
  var RAIL_TOP = 124;      // px from the top of the window when the page is at the top
  var about = document.getElementById('about');
  // The rails finish sliding where the About link scrolls to; pages without that section use the same distance in window heights.
  function railTravel() {
    if (about) {
      var pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
      return Math.max(1, about.getBoundingClientRect().top + window.scrollY - pad);
    }
    return window.innerHeight * 0.8;
  }
  function placeRails() {
    var maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    var range = Math.min(railTravel(), maxScroll);
    var p = range > 0 ? Math.min(1, Math.max(0, window.scrollY / range)) : 1;
    rails.forEach(function (r) {
      var content = r.firstElementChild.offsetHeight + 20 + 90;
      var end = Math.max(RAIL_TOP, window.innerHeight - content);
      r.style.paddingTop = (RAIL_TOP + p * (end - RAIL_TOP)).toFixed(1) + 'px';
    });
  }
  if (rails.length) {
    placeRails();
    window.addEventListener('scroll', placeRails, { passive: true });
    window.addEventListener('resize', placeRails);
  }

  // Experience tabs (all panels stay visible if JS is off).
  var list = document.querySelector('.tab-list');
  if (list) {
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role=tab]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
    function select(i, focus) {
      tabs.forEach(function (t, j) {
        var on = i === j;
        t.setAttribute('aria-selected', on);
        t.tabIndex = on ? 0 : -1;
        panels[j].hidden = !on;
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (ev) {
        var k = ev.key, n = tabs.length, to = null;
        if (k === 'ArrowDown' || k === 'ArrowRight') to = (i + 1) % n;
        else if (k === 'ArrowUp' || k === 'ArrowLeft') to = (i - 1 + n) % n;
        else if (k === 'Home') to = 0;
        else if (k === 'End') to = n - 1;
        if (to !== null) { ev.preventDefault(); select(to, true); }
      });
    });
    select(0);
  }

  // Home page: mark the nav link of the section currently in view.
  var links = document.querySelectorAll('.topnav a[href*="index.html#"]');
  var sections = [];
  links.forEach(function (a) {
    var el = document.getElementById(a.getAttribute('href').split('#')[1]);
    if (el) sections.push([a, el]);
  });
  var onHome = /(^|\/)(index\.html)?$/.test(location.pathname);
  if (onHome && 'IntersectionObserver' in window && sections.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        sections.forEach(function (s) {
          if (s[1] === en.target) s[0].setAttribute('aria-current', 'page');
          else s[0].removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-35% 0px -55% 0px' });
    sections.forEach(function (s) { io.observe(s[1]); });
  }
})();
