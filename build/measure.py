#!/usr/bin/env python3
"""Measure one page in the browser and print the geometry that matters.

A review tool, not a published artefact.

Usage:
    python3 build/measure.py index.html --width 1440
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome, SITE  # noqa: E402

SCRIPT = r"""
(function () {
  function box(sel) {
    var e = document.querySelector(sel);
    if (!e) return null;
    var r = e.getBoundingClientRect();
    return { x: Math.round(r.left), y: Math.round(r.top),
             w: Math.round(r.width), h: Math.round(r.height) };
  }
  var out = {};
  ['.plate', '.plate-inner', '.plate-title', '.plate-lede', '.plate-legend',
   '.field-legend', '.field-readout', '.telemetry', '.field-canvas',
   '.band', 'main.page', 'body'].forEach(function (s) { out[s] = box(s); });
  var t = document.querySelector('.plate-title');
  if (t) {
    var cs = getComputedStyle(t);
    out.titleStyle = { fontSize: cs.fontSize, lineHeight: cs.lineHeight,
                       scrollW: t.scrollWidth, clientW: t.clientWidth };
    out.titleRects = Array.prototype.map.call(t.getClientRects ? [] : [], function () {});
    /* the real line boxes, via a range per word */
    var range = document.createRange();
    range.selectNodeContents(t);
    out.titleLines = Array.prototype.map.call(range.getClientRects(), function (r) {
      return { x: Math.round(r.left), y: Math.round(r.top),
               w: Math.round(r.width), h: Math.round(r.height) };
    });
  }
  var l = document.querySelector('.field-legend a');
  if (l) {
    var r = l.getBoundingClientRect();
    out.legendA = { x: Math.round(r.left), w: Math.round(r.width) };
    var ct = l.querySelector('.ct');
    if (ct) {
      var c = ct.getBoundingClientRect();
      out.legendCt = { x: Math.round(c.left), w: Math.round(c.width) };
    }
  }
  out.docW = document.documentElement.scrollWidth;
  out.winW = window.innerWidth;
  return out;
})()
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", default="index.html")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=1000)
    ap.add_argument("--light", action="store_true")
    args = ap.parse_args()
    chrome = Chrome()
    chrome.start()
    try:
        chrome.viewport(args.width, args.height)
        chrome.goto("file://" + os.path.join(SITE, args.page))
        chrome.evaluate("document.fonts.ready.then(function () { return true; })",
                        await_promise=True)
        if args.light:
            chrome.evaluate("document.documentElement.setAttribute('data-theme','light')")
        print(json.dumps(chrome.evaluate(SCRIPT), indent=1))
    finally:
        chrome.stop()


if __name__ == "__main__":
    main()
