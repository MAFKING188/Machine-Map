#!/usr/bin/env python3
"""Screenshot any local file at several viewports and themes.

A review tool, not a published artefact.

Usage:
    python3 build/shot_page.py --url /tmp/opencode/mm-qa/spec-sheet.html \
        --name spec-sheet --sizes 1440x900,390x844 --themes dark,light
"""
import argparse
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome  # noqa: E402

OUT = "/tmp/opencode/mm-qa/shots"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--sizes", default="1440x900")
    ap.add_argument("--themes", default="dark,light")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--selector", default=None,
                    help="clip to the first matching element instead of the viewport")
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    url = args.url
    if not url.startswith("http") and not url.startswith("file:"):
        url = "file://" + os.path.abspath(url)

    chrome = Chrome()
    chrome.start()
    try:
        for spec in args.sizes.split(","):
            w, h = spec.split("x")
            chrome.viewport(int(w), int(h))
            for theme in args.themes.split(","):
                chrome.goto(url)
                chrome.evaluate(
                    "document.documentElement.setAttribute('data-theme','%s');"
                    "try{localStorage.setItem('mm-theme','%s')}catch(e){};"
                    "window.dispatchEvent(new Event('load'));" % (theme, theme)
                )
                shot_params = {"format": "jpeg", "quality": 86}
                if args.full:
                    shot_params["captureBeyondViewport"] = True
                if args.selector:
                    box = chrome.evaluate(
                        "(function(){var e=document.querySelector('%s');if(!e)return null;"
                        "var r=e.getBoundingClientRect();"
                        "return {x:r.left+window.scrollX,y:r.top+window.scrollY,"
                        "w:r.width,h:r.height};})()" % args.selector
                    )
                    if not box:
                        print("selector not found:", args.selector)
                        continue
                    shot_params["captureBeyondViewport"] = True
                    shot_params["clip"] = {"x": box["x"], "y": box["y"],
                                           "width": box["w"], "height": box["h"],
                                           "scale": 1}
                r = chrome.send("Page.captureScreenshot", shot_params)
                path = os.path.join(OUT, f"{args.name}-{theme}-{w}x{h}.jpg")
                with open(path, "wb") as fh:
                    fh.write(base64.b64decode(r["data"]))
                print("shot", path)
    finally:
        chrome.stop()


if __name__ == "__main__":
    main()
