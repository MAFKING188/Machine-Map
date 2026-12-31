#!/usr/bin/env python3
"""Audit inline `style=` attributes across all published HTML pages.

Classifies each attribute as:
  * geometry   - left/top/width/height used for instrument positioning
                 (data-driven, allowed to stay inline).
  * presentational - color/background/font-size/etc. (must move to CSS).

Outputs a per-page count and the unique presentational declarations to migrate.
"""
import glob
import os
import re
import sys

STYLE_RE = re.compile(r'style="([^"]*)"')
# Presentational properties that must not be inline. Geometry props stay inline.
PRESENTATIONAL_PROPS = {
    "color", "background", "background-color", "font-family", "font-size",
    "font-weight", "font-style", "letter-spacing", "text-transform",
    "text-decoration", "margin", "margin-top", "margin-right",
    "margin-bottom", "margin-left", "padding", "padding-top",
    "padding-right", "padding-bottom", "padding-left", "border",
    "border-top", "border-right", "border-bottom", "border-left",
    "border-color", "border-width", "border-style", "display",
    "opacity", "visibility", "overflow", "text-align", "line-height",
}

# Data-driven geometry (computed per-instance, stays inline):
GEOMETRY_PROPS = {"left", "top", "width", "height", "stroke-dasharray", "stroke-dashoffset"}


def classify(decls):
    """Return (geometry_count, presentational_count, presentational_decls)."""
    geom = 0
    pres = 0
    pres_decls = []
    for d in decls:
        d = d.strip()
        if not d:
            continue
        prop = d.split(":", 1)[0].strip().lower()
        if prop in PRESENTATIONAL_PROPS:
            pres += 1
            pres_decls.append(d)
        elif prop in GEOMETRY_PROPS:
            geom += 1
        else:
            # Unknown property: treat as presentational to be safe.
            pres += 1
            pres_decls.append(d)
    return geom, pres, pres_decls


def main():
    pages = sorted(glob.glob("*.html"))
    if not pages:
        print("no *.html pages found")
        sys.exit(1)

    total_geom = 0
    total_pres = 0
    all_pres = {}

    for page in pages:
        with open(page, encoding="utf-8") as fh:
            html = fh.read()
        decls = STYLE_RE.findall(html)
        geom, pres, pres_decls = classify(decls)
        total_geom += geom
        total_pres += pres
        for d in pres_decls:
            all_pres[d] = all_pres.get(d, 0) + 1
        if geom or pres:
            print(f"{page}: geometry={geom} presentational={pres} total={len(decls)}")

    print()
    print(f"TOTAL: geometry={total_geom} presentational={total_pres} "
          f"across {len(pages)} pages")
    print()
    print("Unique presentational declarations to migrate to CSS:")
    for d in sorted(all_pres):
        print(f"  x{all_pres[d]:4d}  {d}")


if __name__ == "__main__":
    main()
