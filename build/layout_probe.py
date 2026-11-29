#!/usr/bin/env python3
"""Visual layout audit for the Machine Map static site.

This is a report, not a gate. It measures the things that make a page look
broken rather than designed: illegible micro type, text blocks that collapse
into a narrow vertical blob, absolutely positioned panels that sit on top of
the content they belong to, two column rows where one column runs out long
before the other, and grid tracks that leave most of the width empty.

Usage:
    python3 build/layout_probe.py
    python3 build/layout_probe.py --pages index.html,career-ai-ml.html
    python3 build/layout_probe.py --width 390
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from qa import Chrome, PAGES, SITE  # noqa: E402

AUDIT = r"""
(function () {
  var out = { tiny: [], blobs: [], overlays: [], columns: [], tables: [], page: document.title };
  var all = document.querySelectorAll('body *');

  function label(e) {
    var s = e.tagName.toLowerCase();
    if (e.id) s += '#' + e.id;
    if (e.className && typeof e.className === 'string') s += '.' + e.className.trim().split(/\s+/).join('.');
    return s;
  }
  function own(e) {
    var t = '';
    for (var i = 0; i < e.childNodes.length; i++) {
      var n = e.childNodes[i];
      if (n.nodeType === 3) t += n.nodeValue;
    }
    return t.replace(/\s+/g, ' ').trim();
  }
  function visible(e) {
    var s = getComputedStyle(e);
    if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) === 0) return false;
    var r = e.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  }
  /* The height of the text itself, not of the box around it. A table cell is
     as tall as its row, so measuring the cell would blame a short label for
     the height of the long text beside it. */
  function textHeight(e) {
    if (e.tagName !== 'TD' && e.tagName !== 'TH') return e.getBoundingClientRect().height;
    var range = document.createRange();
    range.selectNodeContents(e);
    var rects = range.getClientRects(), h = 0;
    for (var i = 0; i < rects.length; i++) h += rects[i].height;
    range.detach && range.detach();
    return h || e.getBoundingClientRect().height;
  }

  /* 1. type smaller than 10.4px */
  var seen = {};
  for (var i = 0; i < all.length; i++) {
    var e = all[i], s = getComputedStyle(e), fs = parseFloat(s.fontSize);
    var txt = own(e);
    if (!txt || fs >= 10.4) continue;
    var key = label(e) + '@' + fs;
    if (seen[key]) continue;
    seen[key] = 1;
    out.tiny.push({ sel: label(e), size: fs, sample: txt.slice(0, 48) });
  }

  /* 2. tall narrow text blocks */
  for (var i = 0; i < all.length; i++) {
    var e = all[i];
    if (!visible(e)) continue;
    var r = e.getBoundingClientRect();
    if (r.height < 150 || r.width > 260) continue;
    if (textHeight(e) < 150) continue;
    if (own(e).length < 20 && e.querySelectorAll('a').length === 0) continue;
    out.blobs.push({
      sel: label(e), w: Math.round(r.width), h: Math.round(r.height),
      sample: (e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60)
    });
  }

  /* 3. absolutely positioned panels over content */
  var stage = document.querySelector('.field-stage, .plate');
  if (stage) {
    var boxes = [];
    stage.querySelectorAll(':scope > *, :scope > * > *').forEach(function (e) {
      if (!visible(e)) return;
      /* the canvas is the backdrop: panels are meant to sit on top of it */
      if (e.closest('.field-canvas, .plate-canvas') || e.tagName === 'CANVAS') return;
      boxes.push({ sel: label(e), node: e, r: e.getBoundingClientRect() });
    });
    for (var i = 0; i < boxes.length; i++) {
      for (var j = i + 1; j < boxes.length; j++) {
        var a = boxes[i], b = boxes[j];
        /* a child that fills its parent is layout, not an overlay */
        if (a.node.contains(b.node) || b.node.contains(a.node)) continue;
        var ra = a.r, rb = b.r;
        if (ra.left < rb.right && rb.left < ra.right && ra.top < rb.bottom && rb.top < ra.bottom) {
          out.overlays.push({ a: a.sel, b: b.sel });
        }
      }
    }
  }

  /* 4. two column imbalance */
  document.querySelectorAll('.two-col').forEach(function (c) {
    var kids = Array.prototype.filter.call(c.children, visible);
    if (kids.length < 2) return;
    /* once the columns have stacked, their heights are not a balance problem */
    var first = kids[0].getBoundingClientRect();
    var stacked = kids.every(function (k) {
      var r = k.getBoundingClientRect();
      return Math.abs(r.left - first.left) < 2;
    });
    if (stacked) return;
    var hs = kids.map(function (k) { return k.getBoundingClientRect().height; });
    var max = Math.max.apply(null, hs), min = Math.min.apply(null, hs);
    if (max - min > 260) {
      out.columns.push({
        sel: label(c), heights: hs.map(Math.round),
        gap: Math.round(max - min)
      });
    }
  });

  /* 5. table track balance */
  document.querySelectorAll('table.matrix, table.dtable').forEach(function (t) {
    var head = t.querySelector('thead tr');
    if (!head) return;
    var cols = Array.prototype.map.call(head.children, function (c) {
      return { label: (c.textContent || '').trim(), w: Math.round(c.getBoundingClientRect().width) };
    });
    var total = cols.reduce(function (a, c) { return a + c.w; }, 0);
    var widest = cols.reduce(function (a, c) { return Math.max(a, c.w); }, 0);
    var tallest = 0, tallestSel = '';
    t.querySelectorAll('tbody tr').forEach(function (tr) {
      var h = tr.getBoundingClientRect().height;
      if (h > tallest) {
        tallest = h;
        tallestSel = Array.prototype.map.call(tr.children, function (c) {
          return c.textContent.replace(/\s+/g, ' ').trim().slice(0, 34);
        }).join(' | ');
      }
    });
    out.tables.push({
      sel: label(t), total: total, widest: widest,
      widestPct: Math.round(widest / total * 100),
      cols: cols, tallestRow: Math.round(tallest), tallestSel: tallestSel
    });
  });

  return out;
})()
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    args = ap.parse_args()

    pages = [p for p in args.pages.split(",") if p] or PAGES
    chrome = Chrome()
    chrome.start()
    try:
        for page in pages:
            chrome.viewport(args.width, args.height)
            chrome.goto("file://" + os.path.join(SITE, page))
            data = chrome.evaluate(AUDIT)
            print("")
            print("=" * 72)
            print(f"{page}  ({args.width}px)")
            print("=" * 72)
            if data["tiny"]:
                print("  type below 10.4px")
                for t in data["tiny"]:
                    print(f"    {t['size']:>5}px  {t['sel']}  {t['sample']!r}")
            if data["blobs"]:
                print("  narrow tall text blocks")
                for b in data["blobs"]:
                    print(f"    {b['w']}x{b['h']}  {b['sel']}  {b['sample']!r}")
            if data["overlays"]:
                print("  overlapping panels")
                for o in data["overlays"]:
                    print(f"    {o['a']} overlaps {o['b']}")
            if data["columns"]:
                print("  two column imbalance")
                for c in data["columns"]:
                    print(f"    {c['sel']} heights={c['heights']} gap={c['gap']}px")
            for t in data["tables"]:
                print(f"  table {t['sel']}: widest track {t['widestPct']}%, tallest row {t['tallestRow']}px")
                for c in t["cols"]:
                    print(f"      {c['w']:>5}px  {c['label']}")
                if t["tallestRow"] > 190:
                    print(f"      tallest: {t['tallestSel']}")
    finally:
        chrome.stop()


if __name__ == "__main__":
    main()
