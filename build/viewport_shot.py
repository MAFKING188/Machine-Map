#!/usr/bin/env python3
"""Viewport only screenshots, so the sticky chrome is judged in place."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome, SITE  # noqa: E402

OUT = "/tmp/opencode/mm-qa/viewport"
os.makedirs(OUT, exist_ok=True)

pages = sys.argv[1].split(",") if len(sys.argv) > 1 else ["index.html"]
sizes = [(1440, 900, "desk"), (390, 844, "mob")]

chrome = Chrome()
chrome.start()
try:
    for w, h, tag in sizes:
        chrome.viewport(w, h)
        for page in pages:
            chrome.goto("file://" + os.path.join(SITE, page))
            path = os.path.join(OUT, f"{tag}-{page.replace('.html', '')}.jpg")
            r = chrome.send("Page.captureScreenshot", {"format": "jpeg", "quality": 84})
            import base64
            with open(path, "wb") as fh:
                fh.write(base64.b64decode(r["data"]))
            print("shot", path)
finally:
    chrome.stop()
