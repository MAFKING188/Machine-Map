#!/usr/bin/env python3
"""Print selected pages to PDF for visual review."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome, url

pages = sys.argv[1].split(",") if len(sys.argv) > 1 else ["index.html"]
outdir = "/tmp/opencode/mm-qa/pdf"
os.makedirs(outdir, exist_ok=True)

chrome = Chrome(port=9455)
chrome.start()
try:
    for page in pages:
        chrome.goto(url(page))
        n = chrome.pdf(os.path.join(outdir, page.replace(".html", ".pdf")))
        print(f"{page}: {n} pages")
finally:
    chrome.stop()
