#!/usr/bin/env python3
"""Audit the rendered UI for display defects across every page and breakpoint.

The layout probe measures one page at one width. This sweeps the whole site and
looks for the defects that survive a static screenshot:

1. content permanently hidden behind the sticky top bar or the sticky status bar
2. an in page anchor that lands under the sticky top bar when it is followed
3. text cut off by an overflow rule, so a label is lost mid word
4. standalone controls too small to hit on a phone
5. text below the WCAG AA contrast floor, measured against the surface it sits on
6. sections left invisible by the scroll driven reveal
7. runtime mounts that render nothing
8. a page that scrolls sideways

Every check is written to ignore false positives: an element inside a closed
overlay is not visible, an inline link in a sentence is not a touch target, and
a label that was deliberately shortened with an ellipsis is not clipped.

Usage:
    python3 build/ui_audit.py                 # every page, every width
    python3 build/ui_audit.py --pages index.html
    python3 build/ui_audit.py --width 390
    python3 build/ui_audit.py --light
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome, SITE, PAGES  # noqa: E402

WIDTHS = (1440, 1024, 768, 390)

PROBE = r"""
(function () {
  document.documentElement.style.scrollBehavior = 'auto';
  /* freeze every transition, so a theme switch or a hover cannot be measured
     half way through and report a colour nobody ever sees */
  var freeze = document.createElement('style');
  freeze.textContent = '*, *::before, *::after { transition: none !important; animation: none !important; }';
  document.head.appendChild(freeze);
  var out = {
    hidden: [], collision: [], anchor: [], clipped: [], truncated: [], small: [],
    dim: [], invisible: [], empty: [], hscroll: []
  };

  var label = function (e) {
    var s = e.tagName.toLowerCase();
    if (e.id) s += '#' + e.id;
    if (e.className && typeof e.className === 'string') {
      s += '.' + e.className.trim().split(/\s+/).join('.');
    }
    return s;
  };

  var leafText = function (e) {
    var t = '';
    for (var i = 0; i < e.childNodes.length; i++) {
      var n = e.childNodes[i];
      if (n.nodeType === 3 && n.nodeValue.trim()) t += n.nodeValue.trim() + ' ';
    }
    return t;
  };

  /* an element only counts when it and every ancestor actually paint */
  var rendered = function (e) {
    var n = e;
    while (n && n.nodeType === 1) {
      var s = getComputedStyle(n);
      if (s.display === 'none' || s.visibility === 'hidden') return false;
      if (parseFloat(s.opacity) === 0) return false;
      if (n.hasAttribute && n.hasAttribute('hidden')) return false;
      if (n.getAttribute && n.getAttribute('aria-hidden') === 'true') return false;
      n = n.parentElement;
    }
    return true;
  };

  var box = function (e) {
    var r = e.getBoundingClientRect();
    return { t: r.top, b: r.bottom, l: r.left, r: r.right, w: r.width, h: r.height };
  };

  var overlap = function (a, b) {
    return a.t < b.b && a.b > b.t && a.l < b.r && a.r > b.l;
  };

  /* ------------------------------------------------- 1. permanent occlusion */
  var top = document.querySelector('.topbar');
  var bot = document.querySelector('.statusbar');
  var tr = top ? box(top) : null;
  var br = bot ? box(bot) : null;
  var scrolled = window.scrollY;
  var maxScroll = document.documentElement.scrollHeight - window.innerHeight;

  document.querySelectorAll('main *, footer *, header *').forEach(function (e) {
    if (!leafText(e) || !rendered(e)) return;
    if (e.closest('.topbar') || e.closest('.statusbar')) return;
    var r = box(e);
    if (r.w <= 0 || r.h <= 0) return;
    var under = null;
    if (tr && overlap(r, tr)) under = 'topbar';
    else if (br && overlap(r, br)) under = 'statusbar';
    if (!under) return;
    /* A sticky bar only hides content for good at one end of the scroll.
       The top bar covers what is above it, so its damage is permanent at the
       top of the page. The status bar covers what is below it, so its damage
       is permanent at the bottom of the page. Anywhere else the reader can
       scroll the text out from under the bar. */
    var permanent = (under === 'topbar' && scrolled <= 2) ||
                    (under === 'statusbar' && scrolled >= maxScroll - 2);
    var where = under === 'topbar' ? 'top' : 'bottom';
    var item = { sel: label(e), bar: under, where: where, text: leafText(e).slice(0, 44) };
    if (permanent) out.hidden.push(item);
    else out.collision.push(item);
  });

  /* ------------------------------------------- 2. anchor lands under the topbar */
  var main = document.getElementById('main');
  if (main) {
    main.scrollIntoView();
    var r = box(main);
    if (tr && r.t < tr.b - 1) {
      out.anchor.push({ sel: '#main', top: Math.round(r.t), barBottom: Math.round(tr.b) });
    }
  }

  /* --------------------------------------------------------- 3. clipped text */
  document.querySelectorAll('body *').forEach(function (e) {
    if (!leafText(e) || !rendered(e)) return;
    var s = getComputedStyle(e);
    if (s.overflowX !== 'hidden' && s.overflowX !== 'clip') return;
    if (e.clientWidth <= 0) return;
    if (e.scrollWidth <= e.clientWidth + 1) return;
    var item = {
      sel: label(e), need: e.scrollWidth, have: e.clientWidth,
      text: leafText(e).slice(0, 44)
    };
    if (s.textOverflow === 'ellipsis') out.truncated.push(item);
    else out.clipped.push(item);
  });

  /* --------------------------------------------------------- 4. touch targets */
  var proseParent = function (e) {
    var p = e.parentElement;
    while (p && p !== document.body) {
      var t = p.tagName.toLowerCase();
      if (t === 'p' || t === 'li' || t === 'td' || t === 'dd' || t === 'figcaption') return true;
      p = p.parentElement;
    }
    return false;
  };
  document.querySelectorAll('a[href], button, input, select, textarea, [tabindex]').forEach(function (e) {
    if (!rendered(e)) return;
    if (e.closest('.topbar') === null && e.closest('.statusbar') === null) {
      /* only standalone controls, an inline link inside a sentence is exempt */
    }
    var s = getComputedStyle(e);
    var inline = s.display === 'inline' && proseParent(e);
    if (inline && e.tagName.toLowerCase() === 'a') return;
    var r = box(e);
    if (r.w < 24 || r.h < 24) {
      out.small.push({
        sel: label(e), w: Math.round(r.w), h: Math.round(r.h),
        text: leafText(e).slice(0, 28)
      });
    }
  });

  /* ----------------------------------------------------------- 5. contrast */
  /* computed colours can arrive as oklab(), so every colour is resolved by
     painting it into a canvas, which is the only parser that agrees with the
     browser about what the reader actually sees */
  var ctx = document.createElement('canvas').getContext('2d');
  var toRGBA = function (c) {
    if (!c) return null;
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = '#000000';
    ctx.fillStyle = c;
    ctx.fillRect(0, 0, 1, 1);
    var d = ctx.getImageData(0, 0, 1, 1).data;
    if (d[3] === 0) return null;
    return [d[0], d[1], d[2], d[3] / 255];
  };
  var lum = function (rgb) {
    var v = rgb.slice(0, 3).map(function (x) {
      x = x / 255;
      return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
  };
  var blend = function (fg, bg, alpha) {
    return [0, 1, 2].map(function (i) { return fg[i] * alpha + bg[i] * (1 - alpha); });
  };
  var bgOf = function (e) {
    var n = e;
    while (n && n !== document.documentElement) {
      var c = toRGBA(getComputedStyle(n).backgroundColor);
      if (c && c[3] > 0.85) return c;
      n = n.parentElement;
    }
    return toRGBA(getComputedStyle(document.body).backgroundColor) || [0, 0, 0, 1];
  };
  var opacityOf = function (e) {
    var o = 1, n = e;
    while (n && n.nodeType === 1) {
      o *= parseFloat(getComputedStyle(n).opacity);
      n = n.parentElement;
    }
    return o;
  };
  var seen = {};
  document.querySelectorAll('main *, footer *, .topbar *, .statusbar *').forEach(function (e) {
    if (!leafText(e) || !rendered(e)) return;
    if (e.closest('.topbar') || e.closest('.statusbar')) return;
    var s = getComputedStyle(e);
    var fg = toRGBA(s.color);
    if (!fg) return;
    var bg = bgOf(e);
    var alpha = opacityOf(e);
    if (alpha < 1) fg = blend(fg, bg, alpha);
    var l1 = lum(fg), l2 = lum(bg);
    var hi = Math.max(l1, l2), lo = Math.min(l1, l2);
    var ratio = (hi + 0.05) / (lo + 0.05);
    var fs = parseFloat(s.fontSize);
    var weight = parseInt(s.fontWeight, 10) || 400;
    var large = fs >= 24 || (fs >= 18.66 && weight >= 700);
    var floor = large ? 3 : 4.5;
    if (ratio < floor) {
      var key = s.color + '|' + fg.join(',') + '|' + bg.join(',') + '|' + fs + '|' + weight;
      if (seen[key]) return;
      seen[key] = 1;
      out.dim.push({
        sel: label(e), color: s.color, size: fs, weight: weight,
        ratio: Math.round(ratio * 100) / 100, floor: floor,
        text: leafText(e).slice(0, 40)
      });
    }
  });

  /* --------------------------------------------------- 6. reveal left things out */
  document.querySelectorAll('.scroll-rise').forEach(function (e) {
    var s = getComputedStyle(e);
    var o = parseFloat(s.opacity);
    if (o < 0.9) out.invisible.push({ sel: label(e), opacity: o, text: leafText(e).slice(0, 40) });
  });

  /* ------------------------------------------------------- 7. empty mounts */
  document.querySelectorAll('[data-mount], [data-shell]').forEach(function (e) {
    if (!e.textContent.trim()) out.empty.push({ sel: label(e), mount: e.getAttribute('data-mount') || e.getAttribute('data-shell') });
  });

  /* ----------------------------------------------------- 8. sideways scroll */
  if (document.documentElement.scrollWidth > window.innerWidth + 1) {
    out.hscroll.push({
      scrollWidth: document.documentElement.scrollWidth,
      innerWidth: window.innerWidth
    });
  }

  return out;
})()
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="")
    ap.add_argument("--width", type=int, default=0)
    ap.add_argument("--light", action="store_true")
    ap.add_argument("--full", action="store_true", help="print every finding")
    ap.add_argument("--json", default="", help="write the full report as JSON")
    args = ap.parse_args()

    pages = [p for p in args.pages.split(",") if p] or PAGES
    widths = (args.width,) if args.width else WIDTHS

    chrome = Chrome()
    chrome.start()
    totals = {"hidden": 0, "collision": 0, "anchor": 0, "clipped": 0, "truncated": 0,
              "small": 0, "dim": 0, "invisible": 0, "empty": 0, "hscroll": 0}
    details = {k: [] for k in totals}
    try:
        for page in pages:
            for width in widths:
                chrome.viewport(width, 900)
                chrome.goto("file://" + os.path.join(SITE, page))
                # the fonts are embedded, but the first paint can still use a
                # fallback, and a fallback has different metrics
                chrome.evaluate("document.fonts.ready.then(function () { return true; })",
                                await_promise=True)
                if args.light:
                    chrome.evaluate("document.documentElement.setAttribute('data-theme','light')")
                    time.sleep(0.5)
                height = chrome.evaluate("document.documentElement.scrollHeight")
                stops = [0, int(height * 0.25), int(height * 0.5), int(height * 0.75), max(0, height - 900)]
                seen_here = set()
                for y in stops:
                    chrome.evaluate("window.scrollTo(0, %d)" % y)
                    v = chrome.evaluate(PROBE)
                    if not isinstance(v, dict):
                        print("probe error on %s at %d: %r" % (page, width, v))
                        continue
                    for key in totals:
                        for item in v.get(key, []):
                            sig = (key, item.get("sel"), item.get("text") or item.get("mount"))
                            if sig in seen_here:
                                continue
                            seen_here.add(sig)
                            item["page"] = page
                            item["width"] = width
                            details[key].append(item)
                            totals[key] += 1
    finally:
        chrome.stop()

    print("=" * 72)
    print("UI AUDIT  pages=%d widths=%s%s" % (len(pages), ",".join(str(w) for w in widths),
                                              "  light" if args.light else ""))
    print("=" * 72)
    if args.json:
        import json
        with open(args.json, "w") as fh:
            json.dump(details, fh, indent=1)
        print("wrote", args.json)
    limit = None if args.full else 12
    order = ["hidden", "anchor", "clipped", "invisible", "empty", "hscroll", "small", "dim", "collision", "truncated"]
    for key in order:
        items = details[key]
        print("\n%s: %d" % (key.upper(), len(items)))
        for it in items[:limit]:
            extra = {k: v for k, v in it.items() if k not in ("page", "width")}
            print("   %-22s %-5s %s" % (it["page"], it["width"], extra))
        if limit is not None and len(items) > limit:
            print("   ... and %d more" % (len(items) - limit))
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
