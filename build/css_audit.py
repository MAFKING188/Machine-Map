#!/usr/bin/env python3
"""Audit the stylesheet in both directions.

Forward: a class the markup or the runtime names but the stylesheet never
defines. The browser falls back to its defaults and the element quietly stops
looking designed.

Backward: a class the stylesheet defines that nothing uses. Dead CSS that
misleads the next person who reads the sheet.

The forward check reads class attributes and class assignments. The backward
check is deliberately generous: any word the runtime mentions in a string
counts as a use, so the audit never recommends deleting a rule that the
runtime still needs.

Usage:
    python3 build/css_audit.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)

# classes that exist only as a hook for the runtime, not as a styling target
HOOK_ONLY = {"sortable"}


def main():
    css = open(os.path.join(SITE, "style.css"), encoding="utf-8").read()

    # every class the stylesheet defines. The urls are stripped first, so a
    # dotted host name inside a data URI cannot read as a class name.
    without_urls = re.sub(r"url\([^)]*\)", "url()", css)
    defined = set(re.findall(r"\.([A-Za-z][A-Za-z0-9_-]*)", without_urls))

    # classes the markup and the runtime assign
    named = set()
    # every word the runtime mentions, used only to be generous about dead code
    mentioned = set()

    for name in sorted(os.listdir(SITE)):
        if not name.endswith(".html"):
            continue
        html = open(os.path.join(SITE, name), encoding="utf-8").read()
        for m in re.finditer(r"class\s*=\s*([\"'])([^\"']*)\1", html):
            named.update(m.group(2).split())

    for name in ("app.js", "pages.js"):
        js = open(os.path.join(SITE, name), encoding="utf-8").read()
        for m in re.finditer(r"class(?:Name)?\s*[:=]\s*([\"'])([A-Za-z0-9_ -]+)\1", js):
            named.update(m.group(2).split())
        for m in re.finditer(r"[\"']([A-Za-z][A-Za-z0-9_-]*)[\"']", js):
            mentioned.add(m.group(1))

    used = named | mentioned

    orphans = sorted(c for c in named if c not in defined and c not in HOOK_ONLY)
    hooks = sorted(c for c in named if c not in defined and c in HOOK_ONLY)

    print(f"classes the site names: {len(named)}")
    print(f"classes the stylesheet defines: {len(defined)}")
    print("")

    status = 0
    if orphans:
        status = 1
        print(f"ORPHANED CLASSES ({len(orphans)}) - no rule exists, so the browser")
        print("uses its defaults and the element loses the design:")
        for c in orphans:
            print(f"  . {c}")
    else:
        print("no orphaned classes: every styling class the site uses has a rule")

    if hooks:
        print("")
        print(f"runtime hook classes ({len(hooks)}), no styling needed:")
        for c in hooks:
            print(f"  . {c}")

    # backward direction: rules nothing uses
    dead = sorted(c for c in defined if c not in used and c not in HOOK_ONLY)
    if dead:
        print("")
        print(f"DEAD CLASSES ({len(dead)}) - defined but never used by the site:")
        for c in dead:
            print(f"  . {c}")

    return status


if __name__ == "__main__":
    sys.exit(main())
