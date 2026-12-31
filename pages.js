/* ==========================================================================
   Machine Map — page renderers
   Everything below renders into [data-mount] slots. The authored prose in
   <main> is never touched, so every page still reads without JavaScript.
   ========================================================================== */
(function () {
  'use strict';

  var MM = window.MM;
  if (!MM) return;
  var DATA = MM.data;
  var el = MM.el, icon = MM.icon;

  function page() { return MM.currentPage(); }

  function mount(name) {
    return document.querySelector('[data-mount="' + name + '"]');
  }

  /* The live region of a mount: the part the runtime owns. The mount is only
     marked live once the runtime has actually filled it, so a mount that
     fails still shows the static twin the generator wrote. */
  function liveIn(slot) {
    var r = slot.querySelector('.live-region');
    if (!r) {
      r = el('div', { class: 'live-region' });
      slot.appendChild(r);
    }
    slot.setAttribute('data-live', 'true');
    return r;
  }

  function bandHead(label, note) {
    return el('div', { class: 'band-head' }, [
      el('span', { class: 'band-label', text: label }),
      el('span', { class: 'band-rule' }),
      note ? el('span', { class: 'band-note', text: note }) : null
    ]);
  }

  function rowNode(name, path, right, iconName, hue) {
    var href = right && right.href ? right.href : null;
    var attrs = { class: 'row' };
    if (href) {
      attrs.href = href;
      if (right.blank) { attrs.target = '_blank'; attrs.rel = 'noopener'; }
    }
    return el(href ? 'a' : 'div', attrs, [
      el('span', { class: 'row-icon', style: hue ? 'color:' + hue : null }, [icon(iconName || 'file')]),
      el('span', {}, [
        el('span', { class: 'row-title', text: name }),
        el('span', { class: 'row-path', text: path })
      ]),
      el('span', { class: 'row-meta' }, right && right.meta ? right.meta : [])
    ]);
  }

  /* ---------------------------------------------------------- home: recent */

  function renderRecent() {
    var slot = mount('recent');
    if (!slot) return;

    var t = DATA.totals || {};
    var recent = DATA.files.slice()
      .filter(function (f) { return MM.isUserWork(f.p); })
      .sort(function (a, b) { return b.m - a.m; }).slice(0, 18);

    var region = liveIn(slot);
    region.innerHTML = '';
    region.appendChild(bandHead('Recently touched', 'newest first across all domains'));

    var list = el('div', { class: 'rowlist' });
    if (!recent.length) {
      list.appendChild(el('div', { class: 'palette-empty', text: 'No dated files in the index.' }));
    }
    recent.forEach(function (f) {
      var ty = MM.typeOfFile(f);
      var dom = MM.domainByKey(f.d);
      var href = MM.fileUrl(f.p);
      var meta = [
        el('span', { class: 'row-size', text: MM.fmtBytes(f.s) }),
        el('span', { class: 'row-date', text: MM.fmtDate(f.m) })
      ];
      if (href) meta.push(el('span', { class: 'row-open' }, [icon('external')]));
      list.appendChild(rowNode(
        f.n,
        (dom ? dom.label + ' · ' : '') + MM.shortPath(f.p, 3),
        { href: href, blank: true, meta: meta },
        ty,
        MM.TYPE_COLOR[ty]
      ));
    });
    region.appendChild(list);
    region.appendChild(el('p', {
      class: 'comp-foot', style: 'margin-top:14px',
      text: MM.fmtCount(t.files) + ' files were scanned. This list shows the eighteen most recently modified, excluding hidden tooling directories.'
    }));
  }

  /* -------------------------------------------------------- home: the field */

  function renderField() {
    var canvas = document.getElementById('field');
    if (!canvas) return;
    var stage = canvas.parentElement;
    var ctx = canvas.getContext('2d');
    if (!ctx) {
      /* no canvas, no field: the plate says so and the table below carries
         the same twelve domains as text */
      var plate = document.querySelector('.plate');
      if (plate) plate.classList.add('no-canvas');
      return;
    }

    var W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    /* edges: two domains joined when they browse the same root folder */
    var edges = [];
    for (var i = 0; i < DATA.domains.length; i++) {
      for (var j = i + 1; j < DATA.domains.length; j++) {
        var shared = null;
        DATA.domains[i].roots.forEach(function (r1) {
          DATA.domains[j].roots.forEach(function (r2) {
            if (!shared && r1.root === r2.root) shared = r1.root;
          });
        });
        if (shared) edges.push({ a: i, b: j, shared: shared });
      }
    }

    var maxFiles = Math.max.apply(null, DATA.domains.map(function (d) { return d.files; }));
    var maxSize = Math.max.apply(null, DATA.domains.map(function (d) { return d.size || 0; }));

    /* The field is an instrument, not a simulation. Each body sits on one of
       three rings so no two overlap, and the whole assembly turns slowly. */
    var RING = [0.36, 0.60, 0.82, 1.0];
    var nodes = DATA.domains.map(function (d, i) {
      var ring = i % 4;
      var spoke = Math.floor(i / 4);
      var spokes = Math.ceil(DATA.domains.length / 4);
      return {
        d: d,
        x: 0, y: 0,
        r: 7 + Math.sqrt(d.files / maxFiles) * 24,
        halo: 2.4 + 1.8 * Math.sqrt((d.size || 0) / (maxSize || 1)),
        hue: MM.domainColor(d.key),
        ring: ring,
        angle: (spoke / spokes) * Math.PI * 2 - Math.PI / 2 + ring * (Math.PI / spokes),
        seed: i
      };
    });

    var rotation = 0;
    var cx = 0, cy = 0, spread = 0;

    /* The particulate backdrop: a slow drift of faint points, so the plate
       never reads as a static texture. */
    var dust = [];
    for (var q = 0; q < 120; q++) {
      var s = (q * 9301 + 49297) % 233280;
      var t = (q * 4811 + 12983) % 65521;
      dust.push({
        x: s / 233280, y: t / 65521,
        r: 0.4 + (s % 7) * 0.16,
        a: 0.03 + (t % 100) / 100 * 0.05,
        vx: 0.000018 + (s % 13) * 0.000004,
        vy: -0.000012 - (t % 11) * 0.000004
      });
    }

    function layout() {
      var rect = stage.getBoundingClientRect();
      W = Math.max(320, Math.round(rect.width));
      H = Math.max(280, Math.round(rect.height));
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
      canvas.style.width = W + 'px';
      canvas.style.height = H + 'px';
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      /* the title sits in the lower left and the rail on the right, so the
         field is centred in the space that is actually free */
      cx = W > 900 ? W * 0.59 : W * 0.5;
      cy = H * (W > 900 ? 0.38 : 0.46);
      spread = Math.min(W * (W > 900 ? 0.30 : 0.36), H * (W > 900 ? 0.33 : 0.40));

      /* A body is a mark of evidence, so the field is bounded by the free
         space: no disc may slide under the rail, which stands over the
         canvas with its own surface. */
      var rail = document.querySelector('.plate-legend');
      if (rail && W > 900) {
        var railLeft = rail.getBoundingClientRect().left - rect.left;
        var room = railLeft - cx - 46;
        if (room > 60) spread = Math.min(spread, room);
      }
      place();
    }

    function place() {
      nodes.forEach(function (n) {
        var a = n.angle + rotation;
        n.x = cx + Math.cos(a) * spread * RING[n.ring];
        n.y = cy + Math.sin(a) * spread * RING[n.ring] * 0.84;
      });
    }

    var focused = -1;

    /* The canvas paints its own ink, so it has to know the theme. */
    function inks() {
      var light = document.documentElement.getAttribute('data-theme') === 'light';
      return {
        label: light ? '#131417' : '#eef0f4',
        sub: light ? 'rgba(24,22,18,0.52)' : 'rgba(255,255,255,0.40)',
        ring: light ? 'rgba(24,22,18,0.10)' : 'rgba(255,255,255,0.045)',
        edge: light ? 'rgba(24,22,18,0.16)' : 'rgba(255,255,255,0.07)',
        edgeHot: light ? 'rgba(24,22,18,0.5)' : 'rgba(255,255,255,0.34)',
        dust: light ? 'rgba(24,22,18,0.30)' : 'rgba(255,255,255,0.55)',
        /* on white the halo reads as ink spreading on paper, not as light */
        haloA: light ? 0.17 : 0.26,
        haloB: light ? 0.05 : 0.08,
        orbitA: light ? 0.42 : 0.5,
        discA: light ? 0.9 : 0.88,
        dimDisc: light ? 0.18 : 0.16
      };
    }

    function neighbours(i) {
      var set = {};
      edges.forEach(function (e) {
        if (e.a === i) set[e.b] = true;
        if (e.b === i) set[e.a] = true;
      });
      return set;
    }


    function draw() {
      ctx.clearRect(0, 0, W, H);
      var ink = inks();

      /* the particulate backdrop */
      ctx.fillStyle = ink.dust;
      for (var p = 0; p < dust.length; p++) {
        var d = dust[p];
        var dx = (d.x + rotation * d.vx * 90) % 1;
        var dy = (d.y + rotation * d.vy * 90) % 1;
        if (dx < 0) dx += 1;
        if (dy < 0) dy += 1;
        ctx.globalAlpha = d.a;
        ctx.beginPath();
        ctx.arc(dx * W, dy * H, d.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;

      /* faint orbital structure */
      ctx.strokeStyle = ink.ring;
      ctx.lineWidth = 1;
      RING.forEach(function (f) {
        ctx.beginPath();
        ctx.ellipse(cx, cy, spread * f, spread * f * 0.84, 0, 0, Math.PI * 2);
        ctx.stroke();
      });

      /* edges */
      edges.forEach(function (e) {
        var a = nodes[e.a], b = nodes[e.b];
        var hot = focused >= 0 && (e.a === focused || e.b === focused);
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
        ctx.strokeStyle = hot ? ink.edgeHot : ink.edge;
        ctx.lineWidth = hot ? 1.2 : 1;
        ctx.stroke();
      });

      var near = focused >= 0 ? neighbours(focused) : {};

      nodes.forEach(function (n, i) {
        var dim = focused >= 0 && i !== focused && !near[i];
        var r = n.r;

        /* the halo carries the byte volume, the disc carries the file count */
        var halo = r * n.halo;
        var glow = ctx.createRadialGradient(n.x, n.y, r * 0.2, n.x, n.y, halo);
        glow.addColorStop(0, hexA(n.hue, dim ? 0.04 : ink.haloA));
        glow.addColorStop(0.55, hexA(n.hue, dim ? 0.015 : ink.haloB));
        glow.addColorStop(1, hexA(n.hue, 0));
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(n.x, n.y, halo, 0, Math.PI * 2);
        ctx.fill();

        /* the orbit ring around the body */
        ctx.beginPath();
        ctx.arc(n.x, n.y, r + 5, 0, Math.PI * 2);
        ctx.strokeStyle = hexA(n.hue, dim ? 0.12 : ink.orbitA);
        ctx.lineWidth = 1;
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
        ctx.fillStyle = hexA(n.hue, dim ? ink.dimDisc : ink.discA);
        ctx.fill();

        /* focus ring around the selected body: a bright, pressable target */
        if (i === focused) {
          ctx.beginPath();
          ctx.arc(n.x, n.y, r + 8, 0, Math.PI * 2);
          ctx.strokeStyle = hexA(n.hue, 0.9);
          ctx.lineWidth = 2;
          ctx.stroke();
        }
      });
    }

    function hexA(hex, alpha) {
      if (!hex || hex[0] !== '#') return 'rgba(255,255,255,' + alpha + ')';
      var v = hex.length === 4
        ? hex[1] + hex[1] + hex[2] + hex[2] + hex[3] + hex[3]
        : hex.slice(1);
      var num = parseInt(v, 16);
      return 'rgba(' + ((num >> 16) & 255) + ',' + ((num >> 8) & 255) + ',' + (num & 255) + ',' + alpha + ')';
    }

    var raf = null;
    var last = 0;

    /* The field turns at 0.02 radians per second. Nothing else on the site
       loops, so this is the only motion the reader cannot dismiss. */
    function loop(ts) {
      if (!last) last = ts;
      var dt = Math.min((ts - last) / 1000, 0.05);
      last = ts;
      rotation += 0.02 * dt;
      place();
      draw();
      raf = requestAnimationFrame(loop);
    }

    function start() {
      layout();
      if (reduced) { draw(); return; }
      if (raf) cancelAnimationFrame(raf);
      last = 0;
      raf = requestAnimationFrame(loop);
    }

    function hit(cx, cy) {
      var best = -1, bestD = Infinity;
      nodes.forEach(function (n, i) {
        var dx = n.x - cx, dy = n.y - cy;
        var d = Math.sqrt(dx * dx + dy * dy);
        /* invisible hit ring: 2× the visible disc radius, floored at 26px
           so even the smallest body clears the 24px touch target */
        if (d < Math.max(n.r * 2, 26) && d < bestD) { bestD = d; best = i; }
      });
      return best;
    }

    function setFocus(i) {
      if (focused === i) return;
      focused = i;
      draw();
      var box = document.getElementById('field-focus');
      if (!box) return;
      if (i < 0) {
        box.textContent = 'Hover a body to isolate it. This panel names its size, its roots and its shared folders. Click to open the domain.';
        box.classList.remove('on');
        return;
      }
      var d = nodes[i].d;
      var shared = [];
      edges.forEach(function (e) {
        if (e.a === i) shared.push(nodes[e.b].d.label);
        if (e.b === i) shared.push(nodes[e.a].d.label);
      });
      box.classList.add('on');
      box.innerHTML = '<b>' + d.label + '</b><br>' +
        MM.fmtCount(d.files) + ' files · ' + MM.fmtBytes(d.size) + ' · ' + d.roots.length + ' roots<br>' +
        (shared.length ? 'shares a root with ' + shared.join(', ') : 'shares no root folder') +
        '<br><span class="muted">click to open</span>';
    }

    canvas.addEventListener('mousemove', function (e) {
      var rect = canvas.getBoundingClientRect();
      setFocus(hit(e.clientX - rect.left, e.clientY - rect.top));
    });
    canvas.addEventListener('mouseleave', function () { setFocus(-1); });
    canvas.addEventListener('click', function (e) {
      var rect = canvas.getBoundingClientRect();
      var i = hit(e.clientX - rect.left, e.clientY - rect.top);
      if (i >= 0) window.location.href = nodes[i].d.key + '.html';
    });

    var edgeCount = document.getElementById('field-edges');
    if (edgeCount) edgeCount.textContent = String(edges.length);

    /* a theme change repaints the canvas with the other ink, and the domain
       hues change with the theme, so they are read again here */
    if (window.MutationObserver) {
      new MutationObserver(function () {
        nodes.forEach(function (n) { n.hue = MM.domainColor(n.d.key); });
        draw();
      }).observe(document.documentElement,
        { attributes: true, attributeFilter: ['data-theme'] });
    }

    start();

    var resizeTimer = null;
    window.addEventListener('resize', function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(start, 180);
    });
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { if (raf) cancelAnimationFrame(raf); raf = null; last = 0; }
      else if (!reduced && !raf) { last = 0; raf = requestAnimationFrame(loop); }
    });
  }

  /* ------------------------------------------------- domain: strata + explorer */

  function yearOf(ts) { return new Date(ts * 1000).getUTCFullYear(); }

  function renderDomainPage(d) {
    var slot = mount('explorer');
    if (!slot) return;

    var state = {
      domain: d,
      root: -1,
      type: 'all',
      query: '',
      sort: 'size',
      year: null,
      shown: 80
    };

    var all = [];
    d.roots.forEach(function (r, ri) {
      r.items.forEach(function (it) {
        all.push({ it: it, root: r.root, rel: r.rel, ri: ri });
      });
    });

    /* deep time strata: one band per calendar year across the domain span */
    var years = {};
    var dated = 0;
    all.forEach(function (e) {
      if (!e.it.m || e.it.m <= 0) return;
      dated++;
      var y = yearOf(e.it.m);
      years[y] = (years[y] || 0) + 1;
    });
    var yearList = Object.keys(years).map(Number).sort(function (a, b) { return a - b; });

    var strataSlot = mount('strata');
    if (strataSlot) {
      liveIn(strataSlot);
      var legend = document.getElementById('strata-legend');
      var track = document.getElementById('strata-track');
      var axis = document.getElementById('strata-axis');
      var first = yearList.length ? yearList[0] : null;
      var last = yearList.length ? yearList[yearList.length - 1] : null;
      var maxCount = yearList.reduce(function (m, y) { return Math.max(m, years[y]); }, 0);

      if (legend) {
        legend.textContent = yearList.length
          ? yearList.length + ' years · ' + MM.fmtCount(dated) + ' dated entries'
          : 'no dated entries';
      }

      if (track) {
        track.innerHTML = '';
        yearList.forEach(function (y) {
          var band = el('button', {
            class: 'strata-band', type: 'button',
            'aria-pressed': 'false',
            'aria-label': y + ', ' + years[y] + ' entries',
            title: y + ' · ' + years[y] + ' entries',
            style: '--h:' + (maxCount ? (100 * years[y] / maxCount).toFixed(1) : 0) + '%'
          }, [
            el('span', { class: 'fill' }),
            el('span', { class: 'cnt', text: MM.fmtCount(years[y]) }),
            el('span', { class: 'lab', text: String(y) })
          ]);
          band.addEventListener('click', function () {
            state.year = state.year === y ? null : y;
            state.shown = 80;
            track.querySelectorAll('.strata-band').forEach(function (b, i) {
              var on = yearList[i] === state.year;
              b.classList.toggle('on', on);
              b.setAttribute('aria-pressed', on ? 'true' : 'false');
            });
            if (legend) {
              legend.textContent = state.year
                ? state.year + ' · ' + MM.fmtCount(years[state.year]) + ' entries · click again to clear'
                : yearList.length + ' years · ' + MM.fmtCount(dated) + ' dated entries';
            }
            buildChips();
            renderRows();
          });
          track.appendChild(band);
        });
      }

      if (axis) {
        axis.innerHTML = '';
        axis.appendChild(el('span', { text: first ? String(first) : 'no dates' }));
        axis.appendChild(el('span', { text: state.year ? String(state.year) : '' }));
        axis.appendChild(el('span', { text: last ? String(last) : '' }));
      }
    }

    /* ---- the explorer ---- */
    var head = slot.querySelector('.panel-head');
    var count = document.getElementById('ex-count');

    var wrap = el('div', { class: 'explorer' });

    /* roots */
    var rootList = el('div', { class: 'rootlist' });
    rootList.appendChild(el('div', { class: 'rootlist-head', text: 'Roots' }));
    var rootButtons = [];

    function rootButton(i, name, path, ct) {
      var b = el('button', {
        class: 'root-item', type: 'button', 'aria-pressed': 'false',
        onclick: function () { selectRoot(i); },
        title: path
      }, [
        el('span', { class: 'ct', text: MM.fmtCount(ct) }),
        el('span', { class: 'name', text: name }),
        el('span', { class: 'pth', text: path })
      ]);
      rootButtons.push(b);
      return b;
    }

    rootList.appendChild(rootButton(-1, 'All roots',
      d.roots.length + ' roots · ' + d.roots.slice(0, 3).map(function (r) { return r.rel; }).join(' · '),
      d.items));
    d.roots.forEach(function (r, i) {
      rootList.appendChild(rootButton(i, r.name, r.rel, r.files));
    });
    wrap.appendChild(rootList);

    /* main column */
    var mainCol = el('div', { class: 'explorer-main' });

    var filterInput = el('input', {
      type: 'text', placeholder: 'Filter by name…', 'aria-label': 'Filter entries by name'
    });
    var filter = el('div', { class: 'filter' }, [icon('search'), filterInput]);
    filterInput.addEventListener('input', function () {
      state.query = filterInput.value.trim().toLowerCase();
      state.shown = 80;
      renderRows();
    });

    var chips = el('div', { class: 'chips' });
    var sortSel = el('select', { 'aria-label': 'Sort entries' }, [
      el('option', { value: 'size', text: 'Largest first' }),
      el('option', { value: 'name', text: 'Name A-Z' }),
      el('option', { value: 'date', text: 'Newest first' })
    ]);
    sortSel.addEventListener('change', function () { state.sort = sortSel.value; renderRows(); });

    var seg = el('div', { class: 'seg', role: 'group', 'aria-label': 'Layout' });
    var btnRows = el('button', { type: 'button', class: 'on', title: 'Detailed rows', 'aria-label': 'Detailed rows' }, [icon('rows')]);
    var btnGrid = el('button', { type: 'button', title: 'Compact rows', 'aria-label': 'Compact rows' }, [icon('grid')]);
    btnRows.addEventListener('click', function () { setView(false); });
    btnGrid.addEventListener('click', function () { setView(true); });
    seg.appendChild(btnRows); seg.appendChild(btnGrid);

    var copyBtn = el('button', {
      class: 'btn', type: 'button', title: 'Copy the absolute path of this root',
      onclick: function () {
        var r = state.root >= 0 ? d.roots[state.root] : null;
        var txt = r ? r.root : d.roots.map(function (x) { return x.root; }).join('\n');
        MM.copyText(txt, this);
      }
    }, [icon('copy'), el('span', { text: 'Copy path' })]);

    var toolbar = el('div', { class: 'toolbar' }, [
      filter,
      el('div', { class: 'wrap', style: 'margin-left:auto' }, [
        el('div', { class: 'select-wrap' }, [sortSel]),
        seg,
        copyBtn
      ])
    ]);
    var chipRow = el('div', { class: 'toolbar' }, [chips]);

    var list = el('div', { class: 'rowlist' });
    var moreWrap = el('div', { class: 'list-more' });

    mainCol.appendChild(toolbar);
    mainCol.appendChild(chipRow);
    mainCol.appendChild(list);
    mainCol.appendChild(moreWrap);
    wrap.appendChild(mainCol);
    liveIn(slot).appendChild(wrap);

    function setView(compact) {
      list.classList.toggle('compact', compact);
      btnRows.classList.toggle('on', !compact);
      btnGrid.classList.toggle('on', compact);
      btnRows.setAttribute('aria-pressed', compact ? 'false' : 'true');
      btnGrid.setAttribute('aria-pressed', compact ? 'true' : 'false');
    }

    function visibleEntries() {
      var out = all.filter(function (e) {
        if (state.root >= 0 && e.ri !== state.root) return false;
        if (state.year !== null) {
          if (!e.it.m || e.it.m <= 0 || yearOf(e.it.m) !== state.year) return false;
        }
        if (state.type !== 'all' && MM.typeOf(e.it) !== state.type) return false;
        if (state.query) {
          var n = String(e.it.n).toLowerCase(), p = String(e.it.p).toLowerCase();
          if (n.indexOf(state.query) < 0 && p.indexOf(state.query) < 0) return false;
        }
        return true;
      });
      out.sort(function (a, b) {
        if (state.sort === 'name') return String(a.it.n).localeCompare(String(b.it.n));
        if (state.sort === 'date') return (b.it.m || 0) - (a.it.m || 0);
        if (a.it.d !== b.it.d) return a.it.d ? -1 : 1;
        return (b.it.s || 0) - (a.it.s || 0);
      });
      return out;
    }

    function buildChips() {
      chips.innerHTML = '';
      var counts = { all: 0 };
      all.forEach(function (e) {
        if (state.root >= 0 && e.ri !== state.root) return;
        if (state.year !== null && (e.it.m <= 0 || yearOf(e.it.m) !== state.year)) return;
        var ty = MM.typeOf(e.it);
        counts[ty] = (counts[ty] || 0) + 1;
        counts.all++;
      });
      ['all', 'folder', 'code', 'pdf', 'image', 'data', 'archive', 'media', 'file'].forEach(function (ty) {
        if (!counts[ty]) return;
        var b = el('button', {
          class: 'chip' + (state.type === ty ? ' on' : ''), type: 'button',
          'aria-pressed': state.type === ty ? 'true' : 'false',
          onclick: function () { state.type = ty; state.shown = 80; buildChips(); renderRows(); }
        }, [
          el('span', { text: ty }),
          el('span', { class: 'n', text: String(counts[ty]) })
        ]);
        chips.appendChild(b);
      });
    }

    function renderRows() {
      list.innerHTML = '';
      moreWrap.innerHTML = '';
      var rows = visibleEntries();
      if (count) {
        count.textContent = MM.fmtCount(rows.length) + (state.year ? ' in ' + state.year : '') +
          (state.root >= 0 ? ' · ' + d.roots[state.root].name : '');
      }

      if (!rows.length) {
        list.appendChild(el('div', { class: 'palette-empty' }, [
          el('div', { text: 'No entries match this filter.' }),
          el('div', { class: 'mono', style: 'margin-top:8px;font-size:.76rem', text: 'Clear the search, switch type, or pick another year.' })
        ]));
        return;
      }

      state.shown = Math.min(state.shown, rows.length);
      rows.slice(0, state.shown).forEach(function (e) {
        var ty = MM.typeOf(e.it);
        var href = MM.fileUrl(e.root + '/' + e.it.p);
        var sub = e.it.d
          ? e.it.p + (e.it.c ? '  ·  ' + MM.fmtCount(e.it.c) + ' items' : '')
          : (state.root < 0 ? e.rel + '/' + e.it.p : e.it.p);
        var meta = [
          el('span', { class: 'row-size', text: e.it.d ? (e.it.c ? MM.fmtCount(e.it.c) + ' items' : 'folder') : MM.fmtBytes(e.it.s) }),
          el('span', { class: 'row-date', text: e.it.m ? MM.fmtDate(e.it.m) : '' })
        ];
        if (href) meta.push(el('span', { class: 'row-open' }, [icon(e.it.d ? 'arrow' : 'external')]));
        list.appendChild(rowNode(
          e.it.n, sub,
          { href: href, blank: !e.it.d, meta: meta },
          ty,
          MM.TYPE_COLOR[ty]
        ));
      });

      if (state.shown < rows.length) {
        moreWrap.appendChild(el('button', {
          class: 'btn', type: 'button',
          onclick: function () { state.shown += 80; renderRows(); }
        }, [
          el('span', { text: 'Show ' + Math.min(80, rows.length - state.shown) + ' more' }),
          el('span', { class: 'mono muted', text: MM.fmtCount(rows.length - state.shown) + ' remaining' })
        ]));
      }
    }

    function selectRoot(i) {
      state.root = i;
      state.shown = 80;
      rootButtons.forEach(function (b, j) {
        var on = j === i + 1;
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      buildChips();
      renderRows();
      if (history.replaceState) {
        history.replaceState(null, '', i < 0 ? location.pathname : '#' + encodeURIComponent(d.roots[i].root));
      }
    }

    buildChips();
    renderRows();

    if (location.hash) {
      var target = decodeURIComponent(location.hash.slice(1));
      for (var i = 0; i < d.roots.length; i++) {
        if (d.roots[i].root === target) { selectRoot(i); return; }
      }
    }
    selectRoot(-1);

    if (head) {
      var label = head.querySelector('.t');
      if (label) label.textContent = 'File explorer';
    }
  }

  /* ---------------------------------------------------------- sortable tables

     The tables are static and complete without this. The controller only
     reorders the rows that the generator already wrote, and every header
     button is a real button so the keyboard works. */

  function renderSortable() {
    var tables = document.querySelectorAll('table[data-sortable]');
    Array.prototype.forEach.call(tables, function (table) {
      var tbody = table.tBodies[0];
      if (!tbody) return;
      var buttons = table.querySelectorAll('.sort-btn');
      Array.prototype.forEach.call(buttons, function (btn) {
        var th = btn.closest('th') || btn.parentElement;
        btn.addEventListener('click', function () {
          var key = parseInt(btn.getAttribute('data-sort-key'), 10) || 0;
          var asc = th.getAttribute('aria-sort') !== 'ascending';
          Array.prototype.forEach.call(buttons, function (other) {
            var oth = other.closest('th') || other.parentElement;
            oth.removeAttribute('aria-sort');
            var oind = other.querySelector('.sort-ind');
            if (oind) oind.textContent = '';
          });
          th.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
          var ind = btn.querySelector('.sort-ind');
          if (ind) ind.textContent = asc ? '↑' : '↓';
          var rows = Array.prototype.slice.call(tbody.rows);
          rows.sort(function (a, b) {
            var av = a.getAttribute('data-sort-values').split('|');
            var bv = b.getAttribute('data-sort-values').split('|');
            var x = av[key] || '', y = bv[key] || '';
            var nx = Number(x), ny = Number(y);
            var out;
            if (x !== '' && y !== '' && !isNaN(nx) && !isNaN(ny)) out = nx - ny;
            else out = x.localeCompare(y, undefined, { numeric: true, sensitivity: 'base' });
            if (out === 0) out = a.getAttribute('data-sort-values').localeCompare(b.getAttribute('data-sort-values'));
            return asc ? out : -out;
          });
          rows.forEach(function (r) { tbody.appendChild(r); });
        });
      });
    });
  }

  /* ------------------------------------------------------------------ boot */

  function boot() {
    var key = page();
    if (key === 'index' || key === 'home') {
      renderRecent();
      renderField();
      renderSortable();
      return;
    }
    var d = MM.domainByKey(key);
    renderSortable();
    if (d) {
      renderDomainPage(d);
      initDecisionTree(d.key);
      return;
    }
    /* non-domain pages can carry a decision tree too (Vision 2030) */
    if (document.querySelector('.dt-glass')) initDecisionTree(key);
  }

  /* ------------------------------------------------------ decision tree */

  /* localStorage key per domain. Progress is a map of nodeId -> true. */
  function dtStorageKey(domainKey) {
    return 'mm-dt-progress-' + domainKey;
  }

  function dtLoadProgress(domainKey) {
    try {
      var raw = localStorage.getItem(dtStorageKey(domainKey));
      if (raw) return JSON.parse(raw);
    } catch (e) {}
    return {};
  }

  function dtSaveProgress(domainKey, progress) {
    try {
      localStorage.setItem(dtStorageKey(domainKey), JSON.stringify(progress));
    } catch (e) {}
  }

  function dtIsDone(progress, nodeId) {
    return !!progress[nodeId];
  }

  /* A node can be unlocked when all its prerequisites are done. Root nodes
     (no prereqs) are always unlockable. */
  function dtCanUnlock(node, progress) {
    var prereqs = node.getAttribute('data-prereqs');
    if (!prereqs || !prereqs.trim()) return true;
    var list = prereqs.split(',').filter(Boolean);
    return list.every(function (p) { return dtIsDone(progress, p); });
  }

  function dtGoalKey(domainKey) {
    return 'mm-dt-goal-' + domainKey;
  }

  function dtLoadGoal(domainKey) {
    try {
      var raw = localStorage.getItem(dtGoalKey(domainKey));
      if (raw) {
        var goal = JSON.parse(raw);
        if (goal && goal.career) return goal;
      }
    } catch (e) {}
    return null;
  }

  function dtSaveGoal(domainKey, goal) {
    try { localStorage.setItem(dtGoalKey(domainKey), JSON.stringify(goal)); } catch (e) {}
  }

  function dtRender(domainKey) {
    var shell = document.querySelector('.dt-shell[data-dt-key="' + domainKey + '"]');
    var container = shell ? shell.querySelector('.dt-glass') : document.querySelector('.dt-glass');
    if (!container) return;
    var progress = dtLoadProgress(domainKey);
    var goal = dtLoadGoal(domainKey);
    var goalCareer = goal ? goal.career : '';
    var nodes = container.querySelectorAll('.dt-node[data-node-id]');
    var doneCount = 0, total = 0, nextNode = null, nextMatch = null;

    nodes.forEach(function (node) {
      var id = node.getAttribute('data-node-id');
      var done = dtIsDone(progress, id);
      var canUnlock = dtCanUnlock(node, progress);
      var titleEl = node.querySelector('.dt-title');
      var title = titleEl ? titleEl.textContent : '';
      var base = node.getAttribute('data-req-label') || 'Ready to start';
      var matched = !!goalCareer && node.getAttribute('data-career') === goalCareer;

      total++;
      if (done) doneCount++;
      node.classList.toggle('done', done);
      node.classList.toggle('locked', !done && !canUnlock);
      node.classList.toggle('available', !done && canUnlock);
      node.classList.toggle('matched', matched && !done);

      node.setAttribute('aria-expanded', done ? 'true' : 'false');
      node.setAttribute('aria-disabled', (!done && !canUnlock) ? 'true' : 'false');
      node.setAttribute('aria-label', title + ': ' + (
        done ? 'completed, press Enter to undo'
          : (!canUnlock ? 'needs prerequisites first, ' + base
            : 'ready, press Enter to mark complete')));

      var status = node.querySelector('.dt-status');
      if (status) {
        status.textContent = done ? 'Done. Click to undo.'
          : (!canUnlock ? base : 'Ready. Click to mark complete.');
      }

      if (!done && canUnlock) {
        if (matched && !nextMatch) nextMatch = node;
        else if (!nextNode) nextNode = node;
      }
    });

    if (shell) {
      var doneEl = shell.querySelector('[data-dt-done]');
      if (doneEl) doneEl.textContent = String(doneCount);

      var meter = shell.querySelector('[data-dt-meter]');
      if (meter) {
        meter.setAttribute('aria-valuenow', String(doneCount));
        var fill = meter.querySelector('i');
        if (fill) fill.style.width = total ? (doneCount / total * 100).toFixed(1) + '%' : '0%';
      }

      var nextEl = shell.querySelector('[data-dt-next]');
      if (nextEl) {
        var pick = nextMatch || nextNode;
        if (pick) {
          var pickTitle = pick.querySelector('.dt-title');
          nextEl.textContent = pickTitle ? pickTitle.textContent : '';
        } else {
          nextEl.textContent = total && doneCount === total ? 'All nodes complete' : 'No node ready';
        }
      }

      var goalLine = shell.querySelector('[data-dt-goal-line]');
      var goalText = shell.querySelector('[data-dt-goal-text]');
      if (goalLine && goalText) {
        if (goal) {
          goalLine.hidden = false;
          goalText.textContent = (goal.careerLabel || goal.career) + ' · ' +
            (goal.levelLabel || goal.level);
        } else {
          goalLine.hidden = true;
          goalText.textContent = '';
        }
      }

      var setupDone = false;
      try { setupDone = !!localStorage.getItem('mm-dt-wizard-' + domainKey); } catch (e) {}
      var editBtn = shell.querySelector('[data-dt-goal-edit]');
      if (editBtn) {
        editBtn.hidden = !setupDone;
        editBtn.textContent = goal ? 'Change goal' : 'Set a goal';
      }
      var resetBtn = shell.querySelector('[data-dt-reset]');
      if (resetBtn) resetBtn.hidden = doneCount === 0;
    }
  }

  function dtToggle(node, domainKey) {
    var id = node.getAttribute('data-node-id');
    var progress = dtLoadProgress(domainKey);

    if (dtIsDone(progress, id)) {
      delete progress[id];
      /* if this was the last done node for its career, clear the career mark */
      var career = node.getAttribute('data-career');
      if (career) {
        var anyOtherDone = false;
        document.querySelectorAll('.dt-node.done[data-career="' + career + '"]').forEach(function (n) {
          if (n.getAttribute('data-node-id') !== id) anyOtherDone = true;
        });
        if (!anyOtherDone) {
          try { localStorage.removeItem('mm-dt-career-done-' + career); } catch (e) {}
        }
      }
    } else {
      if (!dtCanUnlock(node, progress)) return;
      progress[id] = true;
      var career = node.getAttribute('data-career');
      if (career) {
        try { localStorage.setItem('mm-dt-career-done-' + career, '1'); } catch (e) {}
      }
    }

    dtSaveProgress(domainKey, progress);
    dtRender(domainKey);
  }

  function dtReset(domainKey) {
    try { localStorage.removeItem(dtStorageKey(domainKey)); } catch (e) {}
    var container = document.querySelector('.dt-shell[data-dt-key="' + domainKey + '"] .dt-glass') ||
      document.querySelector('.dt-glass');
    if (container) {
      var careers = {};
      container.querySelectorAll('.dt-node[data-career]').forEach(function (n) {
        var c = n.getAttribute('data-career');
        if (c) careers[c] = true;
      });
      Object.keys(careers).forEach(function (c) {
        try { localStorage.removeItem('mm-dt-career-done-' + c); } catch (e) {}
      });
    }
    dtRender(domainKey);
  }

  function dtReadChoice(setup, groupName) {
    var group = setup.querySelector('[data-dt-group="' + groupName + '"]');
    if (!group) return null;
    var on = group.querySelector('.dt-choice.on');
    if (!on) return null;
    return { value: on.getAttribute('data-value'), label: on.textContent.trim() };
  }

  function initDecisionTree(domainKey) {
    var shell = document.querySelector('.dt-shell[data-dt-key="' + domainKey + '"]');
    var container = shell ? shell.querySelector('.dt-glass') : document.querySelector('.dt-glass');
    if (!container) return;

    dtRender(domainKey);

    if (!container.getAttribute('data-dt-bound')) {
      container.setAttribute('data-dt-bound', '1');
      container.addEventListener('click', function (e) {
        if (e.target.closest('a, button, input, select, label')) return;
        var card = e.target.closest('.dt-node-card');
        if (!card) return;
        var node = card.closest('.dt-node');
        if (!node || !container.contains(node)) return;
        if (node.classList.contains('locked')) return;
        dtToggle(node, domainKey);
      });
      container.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter' && e.key !== ' ') return;
        if (e.target.closest('a, button, input, select, label')) return;
        var node = e.target.closest('.dt-node');
        if (!node || !container.contains(node)) return;
        e.preventDefault();
        if (node.classList.contains('locked')) return;
        dtToggle(node, domainKey);
      });
    }

    if (!shell) return;

    var setup = shell.querySelector('[data-dt-setup]');
    if (setup) {
      var wizardDone = null;
      try { wizardDone = localStorage.getItem('mm-dt-wizard-' + domainKey); } catch (e) {}
      setup.hidden = !!wizardDone;
      if (!setup.getAttribute('data-dt-bound')) {
        setup.setAttribute('data-dt-bound', '1');
        setup.addEventListener('click', function (e) {
          var choice = e.target.closest('.dt-choice');
          if (choice) {
            var row = choice.parentNode;
            row.querySelectorAll('.dt-choice').forEach(function (b) {
              var on = b === choice;
              b.classList.toggle('on', on);
              b.setAttribute('aria-pressed', on ? 'true' : 'false');
            });
            return;
          }
          if (e.target.closest('[data-dt-skip]')) {
            try { localStorage.setItem('mm-dt-wizard-' + domainKey, '1'); } catch (e2) {}
            setup.hidden = true;
            dtRender(domainKey);
            return;
          }
          if (e.target.closest('[data-dt-apply]')) {
            var career = dtReadChoice(setup, 'career');
            var level = dtReadChoice(setup, 'level');
            if (!career) return;
            dtSaveGoal(domainKey, {
              career: career.value,
              careerLabel: career.label,
              level: level ? level.value : 'beginner',
              levelLabel: level ? level.label : 'Beginner'
            });
            try { localStorage.setItem('mm-dt-wizard-' + domainKey, '1'); } catch (e3) {}
            setup.hidden = true;
            dtRender(domainKey);
          }
        });
      }
    }

    var editBtn = shell.querySelector('[data-dt-goal-edit]');
    if (editBtn && !editBtn.getAttribute('data-dt-bound')) {
      editBtn.setAttribute('data-dt-bound', '1');
      editBtn.addEventListener('click', function () {
        if (setup) setup.hidden = false;
      });
    }

    var resetBtn = shell.querySelector('[data-dt-reset]');
    if (resetBtn && !resetBtn.getAttribute('data-dt-bound')) {
      resetBtn.setAttribute('data-dt-bound', '1');
      resetBtn.addEventListener('click', function () { dtReset(domainKey); });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
