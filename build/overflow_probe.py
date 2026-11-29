#!/usr/bin/env python3
"""Find elements that overflow the viewport on a page, at a given width."""
import os, sys, json, subprocess, shutil, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import Chrome, SITE, url

page = sys.argv[1]
width = int(sys.argv[2]) if len(sys.argv) > 2 else 390

chrome = Chrome(port=9433)
chrome.start()
try:
    chrome.viewport(width, 844)
    chrome.goto(url(page))
    time.sleep(1.0)
    v = chrome.evaluate("""(function(){
      var iw = window.innerWidth, out = [];
      document.querySelectorAll('*').forEach(function(e){
        var r = e.getBoundingClientRect();
        if (r.right > iw + 1 || r.left < -1) {
          out.push({tag:e.tagName.toLowerCase(), cls:(e.className||'').toString().slice(0,60),
                    left:Math.round(r.left), right:Math.round(r.right), w:Math.round(r.width),
                    text:(e.textContent||'').trim().slice(0,40)});
        }
      });
      return {iw:iw, sw:document.documentElement.scrollWidth, bw:document.body.scrollWidth, items:out.slice(0,25)};
    })()""")
    print(json.dumps(v, indent=1))
finally:
    chrome.stop()
