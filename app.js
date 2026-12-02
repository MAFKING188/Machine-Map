/* ==========================================================================
   Machine Map — shell
   Vanilla JS, no build step. Runs from file:// (data arrives via data.js).
   The shell renders into [data-shell] mounts and never touches <main>.
   ========================================================================== */
(function () {
  'use strict';

  var DATA = window.MACHINE_DATA || { domains: [], files: [], totals: {} };
  var SITE_PAGES = window.SITE_PAGES || [];
  window.MM = { data: DATA, pages: SITE_PAGES };

  /* ------------------------------------------------------------ utilities */

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      for (var k in attrs) {
        if (!Object.prototype.hasOwnProperty.call(attrs, k)) continue;
        var v = attrs[k];
        if (v === null || v === undefined || v === false) continue;
        if (k === 'class') node.className = v;
        else if (k === 'html') node.innerHTML = v;
        else if (k === 'text') node.textContent = v;
        else if (k.slice(0, 2) === 'on') node.addEventListener(k.slice(2), v);
        else if (k === 'dataset') { for (var d in v) node.dataset[d] = v[d]; }
        else node.setAttribute(k, v === true ? '' : v);
      }
    }
    (children || []).forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      node.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    });
    return node;
  }
  window.MM.el = el;

  function fmtBytes(n) {
    if (!n) return '0 B';
    var units = ['B', 'kB', 'MB', 'GB', 'TB'], i = 0, v = n;
    while (v >= 1024 && i < units.length - 1) { v /= 1024; i++; }
    return (v < 10 && i > 0 ? v.toFixed(1) : Math.round(v)) + ' ' + units[i];
  }
  window.MM.fmtBytes = fmtBytes;

  function fmtCount(n) {
    if (n === undefined || n === null) return '0';
    return n.toLocaleString('en-US');
  }
  window.MM.fmtCount = fmtCount;

  function fmtDate(ts) {
    var d = new Date(ts * 1000);
    if (isNaN(d.getTime())) return '';
    var now = Date.now() / 1000;
    var diff = now - ts;
    if (diff < 86400) return d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    if (diff < 86400 * 300) return d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
    return d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: '2-digit' });
  }
  window.MM.fmtDate = fmtDate;

  /* Links to artefacts are expressed relative to the directory that holds
     index.html, so the site keeps working if the tree is moved. The absolute
     path is still what the file system knows; the link is what the browser
     resolves. */
  function relUrl(path) {
    var p = String(path).replace(/\\/g, '/');
    var base;
    try {
      base = decodeURIComponent(new URL('.', document.baseURI).pathname).replace(/\/+$/, '');
    } catch (e) {
      return p;
    }
    var from = base.split('/').filter(Boolean);
    var to = p.split('/').filter(Boolean);
    var i = 0;
    while (i < from.length && i < to.length && from[i] === to[i]) i++;
    var out = [];
    for (var k = i; k < from.length; k++) out.push('..');
    out = out.concat(to.slice(i));
    return out.map(function (seg) { return encodeURIComponent(seg); }).join('/');
  }
  function fileUrl(path) { return relUrl(path); }
  window.MM.fileUrl = fileUrl;

  function extOf(name) {
    var i = String(name).lastIndexOf('.');
    return i > 0 ? String(name).slice(i + 1).toLowerCase() : '';
  }
  window.MM.extOf = extOf;

  function typeOf(entry) {
    if (entry.d === true) return 'folder';
    var e = extOf(entry.n);
    if (!e) return 'file';
    if (e === 'pdf') return 'pdf';
    if (['png', 'jpg', 'jpeg', 'gif', 'webp', 'svg', 'bmp', 'ico', 'heic'].indexOf(e) >= 0) return 'image';
    if (['zip', 'tar', 'gz', 'bz2', 'xz', '7z', 'rar', 'jar', 'apk'].indexOf(e) >= 0) return 'archive';
    if (['mp4', 'mkv', 'mov', 'avi', 'webm', 'mp3', 'wav', 'flac'].indexOf(e) >= 0) return 'media';
    if (['csv', 'json', 'xlsx', 'xls', 'parquet', 'db', 'sqlite', 'sql', 'tsv'].indexOf(e) >= 0) return 'data';
    if (['py', 'js', 'ts', 'tsx', 'jsx', 'java', 'kt', 'c', 'cpp', 'h', 'hpp', 'cs', 'go', 'rs', 'php',
      'html', 'css', 'scss', 'sh', 'bash', 'lua', 'rb', 'swift', 'dart', 'ipynb', 'tex', 'md', 'txt',
      'xml', 'yml', 'yaml', 'gradle', 'toml', 'ini', 'mq5', 'mqh'].indexOf(e) >= 0) return 'code';
    return 'file';
  }
  window.MM.typeOf = typeOf;

  function typeOfFile(entry) { return typeOf({ n: entry.n, d: false }); }
  window.MM.typeOfFile = typeOfFile;

  /* Tooling directories are noise in a "what did I work on" list. */
  function isUserWork(path) {
    var parts = String(path).split('/');
    for (var i = 0; i < parts.length - 1; i++) {
      var seg = parts[i];
      if (!seg) continue;
      if (seg.charAt(0) === '.' && seg.length > 1) return false;
    }
    return true;
  }
  window.MM.isUserWork = isUserWork;

  var TYPE_COLOR = {
    folder: 'var(--hue)', code: 'var(--code)', pdf: 'var(--pdf)',
    image: 'var(--img)', archive: 'var(--arc)', media: 'var(--img)',
    data: 'var(--data)', file: 'var(--ink-4)'
  };
  window.MM.TYPE_COLOR = TYPE_COLOR;

  /* ---------------------------------------------------------------- icons */
  /* Custom 1.5px stroke set. Distinct from stock icon packs. */

  var P = {
    folder: '<path d="M2 5.2c0-.9.7-1.6 1.6-1.6h3.1c.6 0 1.1.3 1.4.8l.5.8h4.8c.9 0 1.6.7 1.6 1.6v6.4c0 .9-.7 1.6-1.6 1.6H3.6A1.6 1.6 0 0 1 2 13.2V5.2Z"/>',
    file: '<path d="M4 2.8h5l3 3v9.4H4z"/><path d="M9 2.8v3h3"/>',
    code: '<path d="m6 8-2.6 2.6L6 13.2"/><path d="m10.6 8 2.6 2.6-2.6 2.6"/>',
    pdf: '<path d="M4 2.8h5l3 3v9.4H4z"/><path d="M9 2.8v3h3"/><path d="M6.2 12.4c2.2-.5 3.6-2 3.9-4.4.2-1.9-.7-2.7-1.6-2.2-.9.5-1 2.6-.2 4 .5.9 1.4 1.4 2.4 1.4"/>',
    image: '<rect x="3" y="3.4" width="10" height="9.2" rx="1.2"/><circle cx="6.4" cy="6.6" r=".9"/><path d="m3.6 11 2.8-2.6 2.2 2 2-1.7 2 2"/>',
    archive: '<rect x="3" y="3" width="10" height="10" rx="1.2"/><path d="M3 6.8h10"/><path d="M7.2 9.6h1.6"/>',
    media: '<rect x="2.6" y="3.6" width="10.8" height="8.8" rx="1.2"/><path d="m7 6.6 3 1.9-3 1.9z"/>',
    data: '<ellipse cx="8" cy="4.4" rx="4.6" ry="1.9"/><path d="M3.4 4.4v7.2c0 1 2 1.9 4.6 1.9s4.6-.9 4.6-1.9V4.4"/><path d="M3.4 8c0 1 2 1.9 4.6 1.9s4.6-.9 4.6-1.9"/>',
    search: '<circle cx="7.2" cy="7.2" r="4.2"/><path d="m10.4 10.4 3 3"/>',
    arrow: '<path d="M3.6 8h8.8"/><path d="m9 4.6 3.4 3.4L9 11.4"/>',
    external: '<path d="M9.4 3.4h3.2v3.2"/><path d="m12.6 3.4-5 5"/><path d="M11 9.6v2.9H3.4V4.9h2.9"/>',
    sun: '<circle cx="8" cy="8" r="3"/><path d="M8 1.6v1.6M8 12.8v1.6M1.6 8h1.6M12.8 8h1.6M3.5 3.5l1.1 1.1M11.4 11.4l1.1 1.1M12.5 3.5l-1.1 1.1M4.6 11.4l-1.1 1.1"/>',
    moon: '<path d="M13 9.6A5.6 5.6 0 0 1 6.4 3a5.6 5.6 0 1 0 6.6 6.6Z"/>',
    grid: '<rect x="2.6" y="2.6" width="4.6" height="4.6" rx="1"/><rect x="8.8" y="2.6" width="4.6" height="4.6" rx="1"/><rect x="2.6" y="8.8" width="4.6" height="4.6" rx="1"/><rect x="8.8" y="8.8" width="4.6" height="4.6" rx="1"/>',
    rows: '<path d="M2.6 4.4h10.8M2.6 8h10.8M2.6 11.6h10.8"/>',
    menu: '<path d="M2.6 4.4h10.8M2.6 8h10.8M2.6 11.6h10.8"/>',
    close: '<path d="m4.4 4.4 7.2 7.2M11.6 4.4l-7.2 7.2"/>',
    copy: '<rect x="5.4" y="5.4" width="8" height="8" rx="1.2"/><path d="M10.6 5.4V3.8c0-.7-.5-1.2-1.2-1.2H3.8c-.7 0-1.2.5-1.2 1.2v5.6c0 .7.5 1.2 1.2 1.2h1.6"/>',
    clock: '<circle cx="8" cy="8" r="5.8"/><path d="M8 4.6V8l2.4 1.6"/>',
    layers: '<path d="m8 2.4 5.6 3-5.6 3-5.6-3 5.6-3Z"/><path d="m2.4 8.6 5.6 3 5.6-3"/>',

    /* The instrument marks. Each is drawn on the same 16 grid, with the same
       1.5 stroke, so a row of them reads as one family. */
    chevron: '<path d="m6.2 4 4 4-4 4"/>',
    gauge: '<path d="M2.6 12.4a6.2 6.2 0 0 1 10.8 0"/><path d="m8 12.4 2.3-3.9"/><circle cx="8" cy="12.4" r="0.9"/>',
    rungs: '<path d="M4.6 2.8v10.4"/><path d="M11.4 2.8v10.4"/><path d="M4.6 5.4h6.8"/><path d="M4.6 8.2h6.8"/><path d="M4.6 11h6.8"/>',
    timeline: '<path d="M2.6 8h10.8"/><path d="M5.4 5.4v5.2"/><path d="M8.8 6.4v3.2"/><path d="M12.2 4.6v6.8"/>',
    layersAlt: '<path d="m8 2.4 5.6 3-5.6 3-5.6-3 5.6-3Z"/><path d="m2.4 8.6 5.6 3 5.6-3"/><path d="m5 12.8 5.6-3"/>',
    target: '<circle cx="8" cy="8" r="4.8"/><circle cx="8" cy="8" r="1.4"/><path d="M8 1.6v2.1M8 12.3v2.1M1.6 8h2.1M12.3 8h2.1"/>',

    /* The three credential states. A filled disc, a half disc, an open ring. */
    met: '<circle cx="8" cy="8" r="4.6" fill="currentColor" stroke="none"/>',
    part: '<circle cx="8" cy="8" r="4.6"/><path d="M8 3.4a4.6 4.6 0 0 1 0 9.2Z" fill="currentColor" stroke="none"/>',
    gap: '<circle cx="8" cy="8" r="4.6"/>',
    held: '<path d="M4.2 7.2 8 11l5.8-6.2"/><circle cx="8" cy="8" r="6.2"/>',
    partial: '<path d="M8 2.2a5.8 5.8 0 1 0 5.8 5.8"/><path d="M8 2.2v5.8h5.8"/>'
  };

  function icon(name, cls) {
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 16 16');
    svg.setAttribute('width', '16');
    svg.setAttribute('height', '16');
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '1.5');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    svg.setAttribute('aria-hidden', 'true');
    if (cls) svg.setAttribute('class', cls);
    svg.innerHTML = P[name] || P.file;
    return svg;
  }
  window.MM.icon = icon;

  /* Keep the tail of a path visible; the filename matters more than the root. */
  function shortPath(p, keep) {
    var parts = String(p).split('/').filter(Boolean);
    if (parts.length <= (keep || 2)) return p;
    return parts.slice(-(keep || 2)).join('/');
  }
  window.MM.shortPath = shortPath;

  /* --------------------------------------------------------------- theme */

  var THEME_KEY = 'mm-theme';

  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem(THEME_KEY, t); } catch (e) {}
    document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
      b.innerHTML = '';
      b.appendChild(icon(t === 'dark' ? 'sun' : 'moon'));
      b.setAttribute('aria-label', t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
      b.setAttribute('title', t === 'dark' ? 'Light theme' : 'Dark theme');
    });
  }
  window.MM.applyTheme = applyTheme;

  function initTheme() {
    var t = null;
    try { t = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (t !== 'dark' && t !== 'light') t = 'dark';
    applyTheme(t);
  }

  /* ---------------------------------------------------------- fuzzy match */

  function fuzzy(needle, haystack) {
    var n = needle.toLowerCase(), h = haystack.toLowerCase();
    if (!n) return { score: 0, hits: [] };
    var direct = h.indexOf(n);
    if (direct >= 0) {
      var hits = [];
      for (var i = 0; i < n.length; i++) hits.push(direct + i);
      return { score: 1000 - direct + (direct === 0 ? 120 : 0), hits: hits };
    }
    var hi = 0, score = 0, hits = [], streak = 0;
    for (var j = 0; j < n.length; j++) {
      var c = n[j];
      var found = h.indexOf(c, hi);
      if (found < 0) return null;
      hits.push(found);
      streak = (found === hi && hi > 0) ? streak + 1 : 0;
      score += 12 + streak * 6 - Math.min(found - hi, 10);
      hi = found + 1;
    }
    return { score: score - h.length * 0.25, hits: hits };
  }
  window.MM.fuzzy = fuzzy;

  /* --------------------------------------------------------------- shell */

  function currentPage() {
    var p = document.body.dataset.page || 'index';
    return p === 'home' ? 'index' : p;
  }
  window.MM.currentPage = currentPage;

  function domainByKey(key) {
    for (var i = 0; i < DATA.domains.length; i++) if (DATA.domains[i].key === key) return DATA.domains[i];
    return null;
  }
  window.MM.domainByKey = domainByKey;

  /* ------------------------------------------------------- domain palette */

  /* The domain spectrum lives in the stylesheet as twelve custom properties,
     one per domain. The browser resolves them, so there is no second table
     to keep in step with the generator. */
  function domainColor(key) {
    if (!key) return 'var(--hue)';
    var v = '';
    try {
      v = getComputedStyle(document.documentElement)
        .getPropertyValue('--d-' + key).trim();
    } catch (e) {}
    return v || 'var(--hue)';
  }
  window.MM.domainColor = domainColor;

  /* The section marker names where the reader is, in the plainest words. */
  function sectionLabel() {
    var key = currentPage();
    var d = domainByKey(key);
    if (d) return d.label;
    if (String(key).indexOf('career-') === 0) return 'Career dossiers';
    return 'Pages';
  }
  window.MM.sectionLabel = sectionLabel;

  function pagesInGroup(group) {
    return SITE_PAGES.filter(function (p) { return p.group === group; });
  }
  window.MM.pagesInGroup = pagesInGroup;

  function buildTopbar() {
    var bar = document.querySelector('[data-shell="topbar"]');
    if (!bar) return;

    var mark = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    mark.setAttribute('viewBox', '0 0 24 24');
    mark.setAttribute('class', 'brand-mark');
    mark.setAttribute('fill', 'none');
    mark.setAttribute('stroke', 'currentColor');
    mark.setAttribute('stroke-width', '1.6');
    mark.setAttribute('stroke-linecap', 'round');
    mark.innerHTML = '<circle cx="12" cy="12" r="2.6"/><circle cx="12" cy="3.6" r="1.7"/><circle cx="19" cy="8" r="1.7"/><circle cx="19" cy="16" r="1.7"/><circle cx="12" cy="20.4" r="1.7"/><circle cx="5" cy="16" r="1.7"/><circle cx="5" cy="8" r="1.7"/><path d="M12 5.3v4.1M17.6 9.1l-3.7 1.9M17.6 14.9l-3.7-1.9M12 18.7v-4.1M6.4 14.9l3.7-1.9M6.4 9.1l3.7 1.9"/>';

    var brand = el('a', { class: 'brand', href: 'index.html' }, [
      mark,
      el('span', { text: 'Machine Map' }),
      el('span', { class: 'brand-sub', text: 'index of this machine' })
    ]);

    var trigger = el('button', {
      class: 'cmd-trigger', type: 'button',
      onclick: function () { openPalette(); },
      'aria-label': 'Open command palette'
    }, [
      icon('search'),
      el('span', { class: 'cmd-label cmd-label-long', text: 'Search pages, domains, dossiers, files' }),
      el('span', { class: 'cmd-label cmd-label-short', text: 'Search' }),
      el('kbd', { class: 'kbd', text: navigator.platform.indexOf('Mac') >= 0 ? '⌘K' : 'Ctrl K' })
    ]);

    bar.appendChild(brand);

    /* The section marker: where the reader is, stated in one short phrase.
       It is informational, never a live signal. */
    bar.appendChild(el('span', {
      class: 'rail-mark', text: sectionLabel(), 'aria-label': 'Current section'
    }));

    bar.appendChild(trigger);
    bar.appendChild(buildMenu());
    bar.appendChild(el('button', {
      class: 'icon-btn', type: 'button', 'data-theme-toggle': 'true', onclick: function () {
        var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        applyTheme(next);
      }
    }));
  }

  /* Three-level navigation: pages, domains, career dossiers. */
  function buildMenu() {
    var wrap = el('div', { class: 'menu-wrap' });
    var btn = el('button', {
      class: 'icon-btn', type: 'button', 'aria-haspopup': 'true', 'aria-expanded': 'false',
      title: 'Browse the map', 'aria-label': 'Browse the map',
      onclick: function (e) { e.stopPropagation(); toggle(); }
    }, [icon('menu')]);

    var panel = el('div', { class: 'menu-panel', role: 'menu', 'aria-label': 'Site navigation' });

    function group(title) {
      panel.appendChild(el('div', { class: 'menu-head', text: title }));
    }

    function item(href, label, right, hue) {
      var kids = [];
      if (hue) kids.push(el('span', { class: 'swatch', style: 'background:' + hue }));
      kids.push(el('span', { text: label }));
      if (right) kids.push(el('span', { class: 'count', text: right }));
      return el('a', {
        class: 'menu-item', href: href, role: 'menuitem',
        'aria-current': currentPage() === pageKeyOf(href) ? 'true' : null
      }, kids);
    }

    group('Pages');
    pagesInGroup('Pages').forEach(function (p) {
      panel.appendChild(item(p.href, p.label, p.note));
    });

    group('Domains');
    DATA.domains.forEach(function (d) {
      panel.appendChild(item(d.key + '.html', d.label, fmtCount(d.files) + ' files', domainColor(d.key)));
    });

    group('Career dossiers');
    pagesInGroup('Career dossiers').forEach(function (p) {
      panel.appendChild(item(p.href, p.label, dossierDomain(p)));
    });

    wrap.appendChild(btn);
    wrap.appendChild(panel);

    function toggle() {
      var open = panel.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    document.addEventListener('click', function (e) {
      if (!wrap.contains(e.target) && panel.classList.contains('open')) {
        panel.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel.classList.contains('open')) {
        panel.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
        btn.focus();
      }
    });
    return wrap;
  }

  function pageKeyOf(href) {
    var m = /([a-z0-9-]+)\.html$/.exec(String(href));
    if (!m) return null;
    return m[1] === 'home' ? 'index' : m[1];
  }

  /* The dossier's home domain, shown on the right of its menu entry. */
  function dossierDomain(page) {
    var d = page && page.domain ? domainByKey(page.domain) : null;
    return d ? d.label : '';
  }

  /* -------------------------------------------------------------- palette */

  var paletteEl, backdrop, input, results, paletteIndex = 0, paletteRows = [];

  function buildPalette() {
    backdrop = el('div', { class: 'backdrop', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Command palette' });
    paletteEl = el('div', { class: 'palette' });

    var row = el('div', { class: 'palette-input-row' }, [icon('search')]);
    input = el('input', {
      class: 'palette-input', type: 'text', autocomplete: 'off', spellcheck: 'false',
      placeholder: 'Jump to a page, domain, dossier, folder or file…',
      role: 'combobox', 'aria-expanded': 'true', 'aria-autocomplete': 'list',
      'aria-controls': 'palette-results'
    });
    row.appendChild(input);
    paletteEl.appendChild(row);

    results = el('div', { class: 'palette-results', id: 'palette-results', role: 'listbox' });
    paletteEl.appendChild(results);

    paletteEl.appendChild(el('div', { class: 'palette-foot' }, [
      el('span', {}, [el('kbd', { class: 'kbd', text: '↑↓' }), el('span', { text: 'navigate' })]),
      el('span', {}, [el('kbd', { class: 'kbd', text: '↵' }), el('span', { text: 'open' })]),
      el('span', {}, [el('kbd', { class: 'kbd', text: 'esc' }), el('span', { text: 'close' })])
    ]));

    backdrop.appendChild(paletteEl);
    document.body.appendChild(backdrop);

    backdrop.addEventListener('click', function (e) { if (e.target === backdrop) closePalette(); });
    input.addEventListener('input', function () { renderPalette(input.value); });
    input.addEventListener('keydown', onPaletteKey);
  }

  function openPalette() {
    if (!paletteEl) buildPalette();
    backdrop.classList.add('open');
    input.value = '';
    renderPalette('');
    setTimeout(function () { input.focus(); }, 20);
    document.body.style.overflow = 'hidden';
  }
  window.MM.openPalette = openPalette;

  function closePalette() {
    if (!backdrop) return;
    backdrop.classList.remove('open');
    document.body.style.overflow = '';
  }
  window.MM.closePalette = closePalette;

  function onPaletteKey(e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); moveSelection(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); moveSelection(-1); }
    else if (e.key === 'Enter') {
      e.preventDefault();
      var row = paletteRows[paletteIndex];
      if (row) row.go();
    } else if (e.key === 'Escape') { e.preventDefault(); closePalette(); }
    else if (e.key === 'Tab') {
      e.preventDefault();
      moveSelection(e.shiftKey ? -1 : 1);
    }
  }

  function moveSelection(delta) {
    if (!paletteRows.length) return;
    paletteIndex = (paletteIndex + delta + paletteRows.length) % paletteRows.length;
    paletteRows.forEach(function (r, i) {
      var on = i === paletteIndex;
      r.node.setAttribute('aria-selected', on ? 'true' : 'false');
      r.node.classList.toggle('sel', on);
    });
    var active = paletteRows[paletteIndex].node;
    /* the input keeps the focus, so the active option is named for it */
    if (input && active.id) input.setAttribute('aria-activedescendant', active.id);
    if (active.scrollIntoView) active.scrollIntoView({ block: 'nearest' });
  }

  function renderPalette(q) {
    if (!results) return;
    results.innerHTML = '';
    paletteRows = [];
    paletteIndex = 0;

    var pageHits = [], rootHits = [], fileHits = [];
    var optN = 0;

    SITE_PAGES.forEach(function (p) {
      var m = fuzzy(q, p.label + ' ' + p.note + ' ' + p.href);
      if (m) pageHits.push({ p: p, score: m.score + (p.group === 'Pages' ? 30 : 10) });
    });

    DATA.domains.forEach(function (d) {
      d.roots.forEach(function (r) {
        var m = fuzzy(q, r.name + ' ' + r.rel);
        if (m) rootHits.push({ d: d, r: r, score: m.score + 20 });
      });
    });

    var pool = DATA.files.slice();
    if (q) {
      pool = pool.map(function (f) {
        var m = fuzzy(q, f.n);
        return m ? { f: f, score: m.score + (f.d === currentPage() ? 25 : 0) } : null;
      }).filter(Boolean);
    } else {
      pool = pool.filter(function (f) { return isUserWork(f.p); })
        .sort(function (a, b) { return b.m - a.m; })
        .slice(0, 24).map(function (f) { return { f: f, score: 0 }; });
    }
    pool.sort(function (a, b) { return b.score - a.score; });
    fileHits = pool.slice(0, q ? 40 : 16);

    pageHits.sort(function (a, b) { return b.score - a.score; });
    rootHits.sort(function (a, b) { return b.score - a.score; });

    function addGroup(label, items, render) {
      if (!items.length) return;
      results.appendChild(el('div', { class: 'palette-group', text: label }));
      items.forEach(function (item) {
        var built = render(item);
        if (!built) return;
        var node = built.node;
        node.setAttribute('role', 'option');
        node.setAttribute('aria-selected', 'false');
        node.id = 'palette-opt-' + (++optN);
        node.addEventListener('click', function () { closePalette(); built.go(); });
        node.addEventListener('mouseenter', function () {
          paletteIndex = paletteRows.findIndex(function (r) { return r.node === node; });
          paletteRows.forEach(function (r) {
            r.node.setAttribute('aria-selected', r.node === node ? 'true' : 'false');
            r.node.classList.toggle('sel', r.node === node);
          });
        });
        results.appendChild(node);
        paletteRows.push({ node: node, go: built.go });
      });
    }

    var byGroup = {};
    pageHits.forEach(function (hit) {
      var g = hit.p.group || 'Pages';
      (byGroup[g] = byGroup[g] || []).push(hit);
    });

    addGroup('Pages', byGroup['Pages'] || [], function (hit) {
      var p = hit.p;
      return {
        node: el('div', { class: 'palette-item' }, [
          icon('layers'),
          el('span', { class: 'nm', text: p.label }),
          el('span', { class: 'pth', text: p.note })
        ]),
        go: function () { window.location.href = p.href; }
      };
    });

    addGroup('Domains', byGroup['Domains'] || [], function (hit) {
      var p = hit.p;
      var d = domainByKey(pageKeyOf(p.href));
      return {
        node: el('div', { class: 'palette-item' }, [
          el('span', { class: 'swatch', style: 'background:' + domainColor(p.href.replace('.html', '')) }),
          el('span', { class: 'nm', text: p.label }),
          el('span', { class: 'pth', text: d ? fmtCount(d.files) + ' files' : p.note })
        ]),
        go: function () { window.location.href = p.href; }
      };
    });

    addGroup('Career dossiers', byGroup['Career dossiers'] || [], function (hit) {
      var p = hit.p;
      return {
        node: el('div', { class: 'palette-item' }, [
          icon('rows'),
          el('span', { class: 'nm', text: p.label }),
          el('span', { class: 'pth', text: p.note })
        ]),
        go: function () { window.location.href = p.href; }
      };
    });

    addGroup('Folders', rootHits.slice(0, q ? 10 : 6), function (hit) {
      var d = hit.d, r = hit.r;
      return {
        node: el('div', { class: 'palette-item' }, [
          icon('folder'),
          el('span', { class: 'nm', text: r.name }),
          el('span', { class: 'pth', text: r.rel })
        ]),
        go: function () { window.location.href = d.key + '.html#' + encodeURIComponent(r.root); }
      };
    });

    addGroup('Files', fileHits, function (hit) {
      var f = hit.f;
      return {
        node: el('div', { class: 'palette-item' }, [
          el('span', { class: 'swatch', style: 'background:' + (TYPE_COLOR[typeOfFile(f)] || 'currentColor') }),
          el('span', { class: 'nm', text: f.n }),
          el('span', { class: 'pth', text: shortPath(f.p, 3) })
        ]),
        go: function () { window.open(fileUrl(f.p), '_blank'); }
      };
    });

    if (!paletteRows.length) {
      results.appendChild(el('div', { class: 'palette-empty' }, [
        el('div', { text: 'Nothing matches "' + q + '"' }),
        el('div', { class: 'mono', style: 'margin-top:8px;font-size:.76rem', text: 'Try a domain name, a dossier, a folder, or a file extension.' })
      ]));
    } else {
      moveSelection(0);
    }
  }

  /* ------------------------------------------------------------- statusbar */

  function buildStatusbar() {
    var bar = document.querySelector('[data-shell="statusbar"]');
    if (!bar) return;
    var t = DATA.totals || {};
    var scan = DATA.generated ? new Date(DATA.generated) : null;

    /* The lamp says the index was loaded from this machine. It is not a feed
       and it never claims to be one. */
    bar.appendChild(el('span', { class: 'status-dot', 'aria-hidden': 'true' }));
    bar.appendChild(el('span', { class: 'status-lamp' }, [el('b', { text: 'local index' })]));
    bar.appendChild(el('i', { class: 'status-rule', 'aria-hidden': 'true' }));

    bar.appendChild(el('span', { class: 'hide-sm', text: fmtCount(t.files) + ' files' }));
    bar.appendChild(el('span', { class: 'hide-sm', text: fmtBytes(t.size) }));
    bar.appendChild(el('span', { class: 'hide-sm', text: (t.domains || 0) + ' domains' }));

    var right = el('div', { class: 'sb-right' });
    right.appendChild(el('span', {
      class: 'hide-sm',
      text: scan ? 'scanned ' + scan.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }) : ''
    }));
    right.appendChild(el('i', { class: 'status-rule', 'aria-hidden': 'true' }));
    right.appendChild(el('button', {
      type: 'button', text: 'shortcuts ?', 'aria-label': 'Show keyboard shortcuts',
      onclick: function () { toggleSheet(); }
    }));
    right.appendChild(el('button', {
      type: 'button', text: 'print / pdf', 'aria-label': 'Print this page to PDF',
      onclick: function () { window.print(); }
    }));
    bar.appendChild(right);
  }

  /* --------------------------------------------------------- shortcut sheet */

  var sheetBackdrop;

  function buildSheet() {
    sheetBackdrop = el('div', { class: 'sheet-backdrop', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'Keyboard shortcuts' });
    var sheet = el('div', { class: 'sheet' }, [
      el('h2', { text: 'Keyboard' }),
      el('div', { class: 'keylist' }, [
        el('kbd', { class: 'kbd', text: 'Ctrl K' }), el('span', { text: 'Open the command palette' }),
        el('kbd', { class: 'kbd', text: '/' }), el('span', { text: 'Focus the explorer filter' }),
        el('kbd', { class: 'kbd', text: '?' }), el('span', { text: 'Show this list' }),
        el('kbd', { class: 'kbd', text: 'Esc' }), el('span', { text: 'Close overlay or menu' }),
        el('kbd', { class: 'kbd', text: 'Alt ←/→' }), el('span', { text: 'Previous or next page in this section' })
      ])
    ]);
    sheetBackdrop.appendChild(sheet);
    sheetBackdrop.addEventListener('click', function (e) { if (e.target === sheetBackdrop) closeSheet(); });
    document.body.appendChild(sheetBackdrop);
  }

  function toggleSheet() {
    if (!sheetBackdrop) buildSheet();
    var open = sheetBackdrop.classList.toggle('open');
    document.body.style.overflow = open ? 'hidden' : '';
  }
  window.MM.toggleSheet = toggleSheet;

  function closeSheet() {
    if (!sheetBackdrop) return;
    sheetBackdrop.classList.remove('open');
    document.body.style.overflow = '';
  }

  /* ----------------------------------------------------------- global keys */

  /* The page list for Alt+arrow: the section the current page belongs to. */
  function sectionPages() {
    var key = currentPage();
    if (DATA.domains.some(function (d) { return d.key === key; })) {
      return DATA.domains.map(function (d) { return d.key + '.html'; });
    }
    var group = null;
    SITE_PAGES.forEach(function (p) {
      if (pageKeyOf(p.href) === key) group = p.group;
    });
    if (!group) return [];
    return pagesInGroup(group).map(function (p) { return p.href; });
  }

  function initKeys() {
    document.addEventListener('keydown', function (e) {
      var tag = (e.target.tagName || '').toLowerCase();
      var typing = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;

      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        if (backdrop && backdrop.classList.contains('open')) closePalette(); else openPalette();
        return;
      }
      if (typing) return;

      if (e.key === '?') { e.preventDefault(); toggleSheet(); return; }
      if (e.key === '/') {
        var f = document.querySelector('.filter input');
        if (f) { e.preventDefault(); f.focus(); f.select(); }
        return;
      }
      if (e.key === 'Escape') { closeSheet(); closePalette(); return; }

      if (e.altKey && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
        var list = sectionPages();
        if (!list.length) return;
        var cur = list.indexOf(currentPage() + '.html');
        if (cur < 0) cur = -1;
        var next = e.key === 'ArrowRight'
          ? (cur + 1) % list.length
          : (cur - 1 + list.length) % list.length;
        e.preventDefault();
        window.location.href = list[next];
      }
    });
  }

  /* --------------------------------------------------------- copy-to-clip */

  window.MM.copyText = function (text, btn) {
    function done() {
      var old = btn.innerHTML;
      btn.innerHTML = '';
      btn.appendChild(icon('copy'));
      btn.setAttribute('aria-label', 'Copied');
      setTimeout(function () { btn.innerHTML = old; btn.setAttribute('aria-label', 'Copy path'); }, 1400);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () {});
    } else {
      var ta = document.createElement('textarea');
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); done(); } catch (e) {}
      document.body.removeChild(ta);
    }
  };

  /* ------------------------------------------------------------------ init */

  /* The pointer light: one listener writes the pointer position into the root
     as two custom properties, and the plate uses them for a single radial
     highlight. The listener is not attached to a coarse pointer, and the
     highlight is removed when the reader asks for reduced motion. */
  function initPointerLight() {
    if (!window.matchMedia || !window.matchMedia('(pointer: fine)').matches) return;
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (reduce.matches) return;
    var root = document.documentElement;
    var pending = false;
    document.addEventListener('pointermove', function (e) {
      if (pending) return;
      pending = true;
      window.requestAnimationFrame(function () {
        pending = false;
        /* the plate measures the pointer against itself, so the highlight
           stays on the surface instead of on the viewport */
        var plate = document.querySelector('.plate');
        var x = e.clientX, y = e.clientY;
        if (plate) {
          var r = plate.getBoundingClientRect();
          x = e.clientX - r.left;
          y = e.clientY - r.top;
        }
        root.style.setProperty('--px', x + 'px');
        root.style.setProperty('--py', y + 'px');
      });
    }, { passive: true });
  }

  /* ------------------------------------------------------ career progress */

  /* On the career atlas page, mark each role row with done/not-done status
     based on progress saved from the domain decision trees. A dossier is
     "done" when any leaf node leading to that career has been marked
     complete on any domain page. */
  function initCareerProgress() {
    if (currentPage() !== 'careers') return;
    var links = document.querySelectorAll('a[href^="career-"]');
    links.forEach(function (a) {
      var m = /career-([a-z0-9-]+)\.html$/.exec(a.getAttribute('href'));
      if (!m) return;
      var slug = m[1];
      try {
        var done = localStorage.getItem('mm-dt-career-done-' + slug) === '1';
      } catch (e) {
        var done = false;
      }
      var tr = a.closest('tr');
      if (tr) {
        tr.classList.toggle('done', done);
        tr.classList.toggle('not-done', !done);
        a.setAttribute('aria-label', a.textContent.trim() + (done ? ' — completed' : ' — not started'));
      }
    });
  }

  function init() {
    initTheme();
    buildTopbar();
    buildStatusbar();
    initKeys();
    initPointerLight();
    initCareerProgress();
    document.documentElement.classList.add('mm-ready');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
