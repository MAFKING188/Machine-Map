#!/usr/bin/env python3
"""Migrate presentational inline styles to CSS classes across all HTML pages.

Replacements (data-driven geometry such as width/left/top/stroke-dasharray
stays inline; presentational colour/typography/spacing moves to classes):

  <span class="sw" style="background:var(--TOKEN)">
    -> <span class="sw bg--TOKEN">

  <i class="spectral-seg" style="background:var(--TOKEN);width:N%">
    -> <i class="spectral-seg bg--TOKEN" style="width:N%">

  <span class="muted" style="font-size:.78rem">
    -> <span class="muted muted-sm">
  <span class="muted" style="font-size:.82rem">
    -> <span class="muted muted-md">

  margin one-offs -> corresponding margin classes.
"""
import glob
import re

TOKENS = [
    "hue", "code", "pdf", "img", "data", "arc", "ink-4",
    "d-ai-ml", "d-programming", "d-research", "d-projects",
    "d-linux-os", "d-data-sql", "d-devops", "d-web-dev",
    "d-networking", "d-mobile-dev", "d-cybersecurity", "d-blockchain",
]

# Order matters: longest/most specific patterns first.
PATTERNS = []

# 1. spectral-seg: background:var(--TOKEN);width:N%  ->  keep width inline, add bg class
for tok in TOKENS:
    PATTERNS.append(
        (re.compile(r'<i class="spectral-seg" style="background:var\(--%s\);width:([\d.]+)%%"' % tok),
         lambda m, t=tok: '<i class="spectral-seg bg--%s" style="width:%s%%"' % (t, m.group(1)))
    )

# 2. swatch: <span class="sw" style="background:var(--TOKEN)">  ->  add bg class
for tok in TOKENS:
    PATTERNS.append(
        (re.compile(r'<span class="sw" style="background:var\(--%s\)"' % tok),
         '<span class="sw bg--%s"' % tok)
    )

# 3. muted font-size (HTML uses .78rem, no leading zero)
PATTERNS.append(
    (re.compile(r'<span class="muted" style="font-size:\.78rem">'),
     '<span class="muted muted-sm">')
)
PATTERNS.append(
    (re.compile(r'<span class="muted" style="font-size:\.82rem">'),
     '<span class="muted muted-md">')
)

# 4. domain-hue dots: <span class="dot" style="background:var(--d-X)">
for tok in ["d-ai-ml", "d-blockchain", "d-cybersecurity", "d-data-sql", "d-devops",
            "d-linux-os", "d-mobile-dev", "d-networking", "d-programming",
            "d-projects", "d-research", "d-web-dev"]:
    PATTERNS.append(
        (re.compile(r'<span class="dot" style="background:var\(--%s\)"' % tok),
         '<span class="dot bg--%s">' % tok)
    )

# 5. margin one-offs
PATTERNS.append(
    (re.compile(r'<h3 class="micro" style="margin:22px 0 12px">'),
     '<h3 class="micro micro-gap">')
)
PATTERNS.append(
    (re.compile(r'<h3 class="micro" style="margin-bottom:12px">'),
     '<h3 class="micro mb-12">')
)
PATTERNS.append(
    (re.compile(r'<p class="dim" style="margin-top:14px">'),
     '<p class="dim mt-14">')
)
PATTERNS.append(
    (re.compile(r'<p style="margin-top:14px">'),
     '<p class="mt-14">')
)
PATTERNS.append(
    (re.compile(r'<p style="margin-top:16px">'),
     '<p class="mt-16">')
)


def migrate(path):
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    original = html
    count = 0
    for pattern, repl in PATTERNS:
        html, n = pattern.subn(repl, html)
        count += n
    if html != original:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(html)
    return count


def main():
    pages = sorted(glob.glob("*.html"))
    total = 0
    for page in pages:
        n = migrate(page)
        total += n
        if n:
            print(f"{page}: {n} replacements")
    print(f"TOTAL: {total} presentational inline styles migrated")


if __name__ == "__main__":
    main()
