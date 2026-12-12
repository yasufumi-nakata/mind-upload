/* mind-upload.com — shared behaviour. Every page reads fully without this script. */
(function () {
  'use strict';
  var root = document.documentElement;
  var ja = root.lang === 'ja';

  // Navigation panel below 1120px.
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.querySelector('.primary-nav');
  if (toggle && nav) {
    var header = toggle.closest('.site-header');
    var setOpen = function (open) {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', function () { setOpen(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) setOpen(false);
    });
    document.addEventListener('click', function (event) {
      if (nav.classList.contains('open') && !header.contains(event.target)) setOpen(false);
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && nav.classList.contains('open')) {
        setOpen(false);
        toggle.focus();
      }
    });
    var desktop = window.matchMedia('(min-width: 1120px)');
    desktop.addEventListener('change', function (event) {
      if (event.matches) setOpen(false);
    });
    // Wide system fonts can make the inline row too long even on a desktop viewport:
    // fall back to the menu button instead of clipping labels.
    var fitQueued = false;
    var fitNav = function () {
      fitQueued = false;
      var wasCollapsed = header.classList.contains('nav-collapsed');
      header.classList.remove('nav-collapsed');
      var collapse = desktop.matches && nav.scrollWidth > nav.clientWidth + 1;
      header.classList.toggle('nav-collapsed', collapse);
      if (wasCollapsed && !collapse) setOpen(false);
    };
    window.addEventListener('resize', function () {
      if (!fitQueued) { fitQueued = true; requestAnimationFrame(fitNav); }
    }, { passive: true });
    window.addEventListener('load', fitNav);
    fitNav();
  }

  // Theme: an explicit choice is stored; otherwise the system setting applies.
  var themeToggle = document.getElementById('theme-toggle');
  var systemDark = window.matchMedia('(prefers-color-scheme: dark)');
  var effectiveTheme = function () {
    return root.dataset.theme || (systemDark.matches ? 'dark' : 'light');
  };
  var describeTheme = function () {
    var dark = effectiveTheme() === 'dark';
    // An explicit choice overrides the media-conditioned browser chrome colours.
    if (root.dataset.theme) {
      document.querySelectorAll('meta[name="theme-color"]').forEach(function (meta) {
        meta.content = dark ? '#050608' : '#0a1122';
      });
    }
    if (!themeToggle) return;
    var label = ja ? 'ダークテーマ' : 'Dark theme';
    themeToggle.setAttribute('aria-label', label);
    themeToggle.setAttribute('title', label);
    themeToggle.setAttribute('aria-pressed', String(dark));
  };
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      var next = effectiveTheme() === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('mu-theme', next); } catch (e) {}
      describeTheme();
    });
  }
  systemDark.addEventListener('change', describeTheme);
  describeTheme();

  // Chapter contents: a rail beside the text on wide screens, one folded row above it on narrow ones.
  var tocDetails = document.querySelector('.toc-details');
  if (tocDetails) {
    var wide = window.matchMedia('(min-width: 1024px)');
    var tocSummary = tocDetails.querySelector('summary');
    var syncToc = function () {
      tocDetails.open = wide.matches;
      // Beside the text the label is only a heading, so it leaves the tab order.
      if (tocSummary) tocSummary.tabIndex = wide.matches ? -1 : 0;
    };
    syncToc();
    wide.addEventListener('change', syncToc);
    tocDetails.addEventListener('toggle', function () {
      if (wide.matches && !tocDetails.open) tocDetails.open = true;
    });
    tocDetails.addEventListener('click', function (event) {
      if (!wide.matches && event.target.closest('a')) tocDetails.open = false;
    });
  }

  // On narrow screens the chapter track scrolls sideways: start it at the current chapter.
  var step = document.querySelector('.chapter-stepper [aria-current="step"]');
  if (step) {
    var track = step.parentElement;
    if (track.scrollWidth > track.clientWidth) track.scrollLeft = step.offsetLeft - track.offsetLeft;
  }

  // Panels catch a soft light under a mouse or pen pointer (decorative; the CSS defaults leave it off).
  var spotPanels = '.card,.entry-door,.project-card,.route-card,.join-mode,.join-task,.chapter-pager a,.page-takeaways,.progress-summary,.calculator,.project-related a';
  document.addEventListener('pointermove', function (event) {
    if (event.pointerType === 'touch' || !event.target.closest) return;
    var panel = event.target.closest(spotPanels);
    if (!panel) return;
    var box = panel.getBoundingClientRect();
    panel.style.setProperty('--mx', (event.clientX - box.left) + 'px');
    panel.style.setProperty('--my', (event.clientY - box.top) + 'px');
  }, { passive: true });
  document.addEventListener('pointerout', function (event) {
    var panel = event.target.closest && event.target.closest(spotPanels);
    if (panel && !panel.contains(event.relatedTarget)) {
      panel.style.removeProperty('--mx');
      panel.style.removeProperty('--my');
    }
  }, { passive: true });

  // Mark the section being read in the chapter contents.
  var tocLinks = new Map();
  document.querySelectorAll('.toc a[href^="#"]').forEach(function (link) {
    tocLinks.set(decodeURIComponent(link.getAttribute('href').slice(1)), link);
  });
  var sections = Array.from(document.querySelectorAll('main section[id]')).filter(function (section) {
    return tocLinks.has(section.id);
  });
  var current = null;
  var markSection = function () {
    if (!sections.length) return;
    // The section whose top has passed just below the sticky header; at the page end, the last one.
    var reading = sections[0];
    sections.forEach(function (section) {
      if (section.getBoundingClientRect().top <= 100) reading = section;
    });
    if (root.scrollTop + root.clientHeight >= root.scrollHeight - 2) reading = sections[sections.length - 1];
    var link = tocLinks.get(reading.id);
    if (link === current) return;
    if (current) { current.classList.remove('active'); current.removeAttribute('aria-current'); }
    current = link;
    link.classList.add('active');
    link.setAttribute('aria-current', 'location');
    // Keep the marked entry in view inside the sticky rail without moving the page.
    var rail = link.closest('.monograph-toc');
    if (rail && rail.scrollHeight > rail.clientHeight) {
      var box = link.getBoundingClientRect();
      var railBox = rail.getBoundingClientRect();
      if (box.top < railBox.top) rail.scrollTop -= railBox.top - box.top;
      else if (box.bottom > railBox.bottom) rail.scrollTop += box.bottom - railBox.bottom;
    }
  };

  // Reading progress hairline; one frame-throttled pass also updates the contents marker.
  var progress = document.getElementById('progress');
  var queued = false;
  var onScroll = function () {
    queued = false;
    if (progress) {
      var max = root.scrollHeight - root.clientHeight;
      progress.style.width = (max > 0 ? Math.min(100, root.scrollTop / max * 100) : 0) + '%';
    }
    markSection();
  };
  var queueScroll = function () {
    if (!queued) { queued = true; requestAnimationFrame(onScroll); }
  };
  window.addEventListener('scroll', queueScroll, { passive: true });
  window.addEventListener('resize', queueScroll, { passive: true });
  onScroll();

  // Glossary filter.
  var filter = document.getElementById('glossary-filter');
  var entries = Array.from(document.querySelectorAll('.glossary-entry'));
  var applyFilter = function () {
    if (!filter) return;
    var query = filter.value.trim().toLocaleLowerCase();
    var shown = 0;
    entries.forEach(function (entry) {
      var match = !query || entry.textContent.toLocaleLowerCase().includes(query);
      entry.hidden = !match;
      if (match) shown++;
    });
    var count = document.getElementById('glossary-count');
    if (count) count.textContent = ja ? shown + ' / ' + entries.length + ' 語' : shown + ' / ' + entries.length + ' terms';
  };
  if (filter) {
    filter.addEventListener('input', applyFilter);
    applyFilter();
  }

  // A link may point at a filtered-out term or into a closed disclosure: show the target first.
  var showTarget = function () {
    var id = decodeURIComponent(location.hash.slice(1));
    var target = id && document.getElementById(id);
    if (!target) return;
    var changed = false;
    if (filter && target.closest('.glossary-entry[hidden]')) {
      filter.value = '';
      applyFilter();
      changed = true;
    }
    for (var details = target.closest('details'); details; details = details.parentElement.closest('details')) {
      if (!details.open) { details.open = true; changed = true; }
    }
    if (changed) target.scrollIntoView();
  };
  window.addEventListener('hashchange', showTarget);
  // Following a link to the hash already in the address bar fires no hashchange.
  document.addEventListener('click', function (event) {
    if (event.target.closest('a[href*="#"]')) setTimeout(showTarget);
  });
  showTarget();
})();
