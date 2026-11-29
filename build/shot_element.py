#!/usr/bin/env python3
"""Screenshot one element of a page, at one or more viewports.

Usage:
    python3 build/shot_element.py --el .field-stage --out field
    python3 build/shot_element.py --el .field-stage --width 390 --out field-mobile
"""
import argparse
import base64
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome, SITE  # noqa: E402

SHOTS = "/tmp/opencode/mm-qa/shots"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", default="index.html")
    ap.add_argument("--el", default=".field-stage")
    ap.add_argument("--out", default="element")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--light", action="store_true", help="capture in the light theme")
    args = ap.parse_args()

    os.makedirs(SHOTS, exist_ok=True)
    chrome = Chrome()
    chrome.start()
    try:
        chrome.viewport(args.width, args.height)
        chrome.goto("file://" + os.path.join(SITE, args.page))
        # wait for the embedded fonts, a fallback face has different metrics
        chrome.evaluate("document.fonts.ready.then(function () { return true; })",
                        await_promise=True)
        if args.light:
            chrome.evaluate(
                "document.documentElement.setAttribute('data-theme', 'light');"
            )
            time.sleep(0.5)
        chrome.evaluate("window.scrollTo(0, 0)")
        box = chrome.evaluate(
            "(function(){var e=document.querySelector('%s');if(!e)return null;"
            "var r=e.getBoundingClientRect();"
            "return {x:r.left+window.scrollX,y:r.top+window.scrollY,w:r.width,h:r.height};})()"
            % args.el
        )
        if not box:
            print("element not found:", args.el)
            return 1
        shot = chrome.send(
            "Page.captureScreenshot",
            {
                "format": "jpeg",
                "quality": 92,
                "captureBeyondViewport": True,
                "clip": {
                    "x": box["x"],
                    "y": box["y"],
                    "width": box["w"],
                    "height": box["h"],
                    "scale": 1,
                },
            },
        )
        path = os.path.join(SHOTS, args.out + ".jpg")
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(shot["data"]))
        print("wrote", path, json.dumps(box))
    finally:
        chrome.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
