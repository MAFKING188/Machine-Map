#!/usr/bin/env python3
"""Quality assurance suite for the Machine Map static site.

Drives a real headless Chrome over the DevTools protocol against every
generated page and checks the things that actually break a static site:
console errors, horizontal overflow, the command palette keyboard flow,
theme persistence, the deep time strata filter, the dossier evidence
matrix, the field canvas, print output, and dead relative links.

Usage:
    python3 build/qa.py                # full suite
    python3 build/qa.py --pages index.html careers.html
    python3 build/qa.py --skip print   # skip the PDF pass
    python3 build/qa.py --shots        # also write full page screenshots
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PORT = int(os.environ.get("MM_CHROME_PORT", "9422"))
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("google-chrome-stable")
WORK = os.environ.get("MM_CHROME_PROFILE", "/tmp/opencode/mm-qa/profile")

PAGES = sorted(
    f for f in os.listdir(SITE)
    if f.endswith(".html") and os.path.isfile(os.path.join(SITE, f))
)

FAILURES = []
CHECKS = [0]


def check(name, ok, detail=""):
    CHECKS[0] += 1
    if not ok:
        FAILURES.append(f"{name}: {detail}")
        print(f"  FAIL  {name} {detail}")
    else:
        print(f"  ok    {name}")


# --------------------------------------------------------------------------
# CDP client
# --------------------------------------------------------------------------

class Chrome:
    def __init__(self, port=PORT):
        self.port = port
        self.proc = None
        self.ws = None
        self.id = 0
        self.events = []
        self.handlers = []

    def start(self):
        shutil.rmtree(WORK, ignore_errors=True)
        os.makedirs(WORK, exist_ok=True)
        self.proc = subprocess.Popen(
            [
                CHROME,
                "--headless=new",
                f"--remote-debugging-port={self.port}",
                f"--user-data-dir={WORK}",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--allow-file-access-from-files",
                "--window-size=1440,900",
                "--hide-scrollbars",
                "--disable-lcd-text",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=1) as r:
                    json.load(r)
                break
            except Exception:
                time.sleep(0.25)
        else:
            raise RuntimeError("chrome did not expose a debugging port")
        import websocket
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/json/new?about:blank", method="PUT")
        with urllib.request.urlopen(req) as r:
            target = json.load(r)
        self.ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=30)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Log.enable")
        self.send("Network.enable")

    def send(self, method, params=None, timeout=30):
        self.id += 1
        mid = self.id
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        deadline = time.time() + timeout
        while time.time() < deadline:
            msg = json.loads(self.ws.recv())
            if msg.get("method") == "Page.loadEventFired":
                self.events.append(msg)
            if msg.get("method") in ("Runtime.consoleAPICalled", "Runtime.exceptionThrown", "Log.entryAdded"):
                self.events.append(msg)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})
        raise TimeoutError(method)

    def drain(self):
        """Collect queued events without blocking."""
        self.ws.settimeout(0.05)
        out = []
        try:
            while True:
                msg = json.loads(self.ws.recv())
                out.append(msg)
        except Exception:
            pass
        self.ws.settimeout(30)
        return out

    def goto(self, url):
        self.events = []
        self.send("Page.navigate", {"url": url})
        time.sleep(0.9)
        self.drain()
        # wait for the embedded fonts: a fallback face has different metrics,
        # and a measurement taken against the fallback is not a measurement of
        # what the reader sees
        self.evaluate("document.fonts.ready.then(function () { return true; })",
                      await_promise=True)

    def evaluate(self, expression, await_promise=False, args=None):
        r = self.send("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": True,
            "awaitPromise": await_promise,
            "arguments": [{"value": a} for a in (args or [])],
        })
        if r.get("exceptionDetails"):
            return {"__error": str(r["exceptionDetails"].get("text")) + " " +
                    str(r["exceptionDetails"].get("exception", {}).get("description", ""))}
        return r.get("result", {}).get("value")

    def key(self, key, code, vk, text=None, modifiers=0):
        params = {"key": key, "code": code, "windowsVirtualKeyCode": vk,
                  "nativeVirtualKeyCode": vk, "modifiers": modifiers}
        if text:
            params["text"] = text
        self.send("Input.dispatchKeyEvent", dict(params, type="keyDown"))
        self.send("Input.dispatchKeyEvent", dict(params, type="keyUp"))

    def type_text(self, s):
        self.send("Input.insertText", {"text": s})

    def viewport(self, width, height):
        # mobile=False keeps the layout viewport honest: with mobile emulation
        # Chrome silently widens the viewport to fit wide content, which would
        # hide exactly the overflow this check exists to catch.
        self.send("Emulation.setDeviceMetricsOverride", {
            "width": width, "height": height, "deviceScaleFactor": 1, "mobile": False
        })

    def pdf(self, path):
        r = self.send("Page.printToPDF", {"printBackground": True, "preferCSSPageSize": True})
        data = r.get("data")
        if not data:
            return 0
        import base64
        raw = base64.b64decode(data)
        with open(path, "wb") as fh:
            fh.write(raw)
        return raw.count(b"/Type /Page") - raw.count(b"/Type /Pages")

    def reset(self):
        """Swap in a fresh tab so a long capture run cannot exhaust the renderer."""
        import websocket
        try:
            self.ws.close()
        except Exception:
            pass
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/json/new?about:blank", method="PUT")
        with urllib.request.urlopen(req) as r:
            target = json.load(r)
        self.ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=30)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Log.enable")

    def shot(self, path):
        r = self.send("Page.captureScreenshot", {
            "format": "jpeg", "quality": 82, "captureBeyondViewport": True
        })
        import base64
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(r["data"]))

    def errors(self):
        out = []
        for e in self.events:
            m = e.get("method")
            if m == "Runtime.consoleAPICalled":
                p = e.get("params", {})
                if p.get("type") in ("error", "assert"):
                    text = " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))
                    out.append(f"console.{p.get('type')}: {text}")
            elif m == "Runtime.exceptionThrown":
                p = e.get("params", {})
                d = p.get("exceptionDetails", {})
                out.append("exception: " + (d.get("exception", {}).get("description") or d.get("text", "")))
            elif m == "Log.entryAdded":
                p = e.get("params", {})
                e2 = p.get("entry", {})
                if e2.get("level") == "error":
                    out.append("log: " + str(e2.get("text", ""))[:200])
        return out

    def stop(self):
        try:
            self.ws.close()
        except Exception:
            pass
        if self.proc:
            self.proc.terminate()


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def url(page):
    return "file://" + os.path.join(SITE, page)


def dead_links(pages):
    """Relative href targets that do not exist on disk.

    Every link on the site is relative to the site directory, so a target is
    resolved against that directory and then percent decoded. An absolute
    file:// target is treated as a failure of the relative links rule.
    """
    bad = []
    for page in pages:
        html = open(os.path.join(SITE, page), encoding="utf-8").read()
        for href in re.findall(r'href="([^"]+)"', html):
            if href.startswith(("http://", "https://", "mailto:", "data:", "#")):
                continue
            target = href.split("#")[0]
            if not target:
                continue
            if target.startswith("file://"):
                bad.append(f"{page} -> {href} (absolute, must be relative)")
                continue
            p = os.path.join(SITE, urllib.parse.unquote(target))
            if not os.path.exists(p):
                bad.append(f"{page} -> {href}")
    return bad


def absolute_links(pages):
    """Links that escape the relative rule, for the pages the runtime builds."""
    bad = []
    for page in pages:
        html = open(os.path.join(SITE, page), encoding="utf-8").read()
        for href in re.findall(r'href="(file://[^"]+)"', html):
            bad.append(f"{page} -> {href}")
    return bad


import urllib.parse  # noqa: E402  (used by dead_links)


# --------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------

def check_without_javascript(chrome, pages):
    print("\n[without javascript]")
    for page in pages:
        chrome.send("Emulation.setScriptExecutionDisabled", {"value": True})
        try:
            chrome.goto(url(page))
            doc = chrome.send("DOM.getDocument", {"depth": -1})
            dom = chrome.send("DOM.getOuterHTML", {"nodeId": doc["root"]["nodeId"]}).get("outerHTML", "")
        finally:
            chrome.send("Emulation.setScriptExecutionDisabled", {"value": False})
        # strip tags and measure the prose that a reader would actually see
        text = re.sub(r"<[^>]+>", " ", dom)
        text = re.sub(r"\s+", " ", text).strip()
        headings = re.findall(r"<h2[\s>]", dom)
        check(f"{page}: one h1 without javascript", len(re.findall(r"<h1[\s>]", dom)) == 1)
        check(f"{page}: section headings survive without javascript", len(headings) >= 2,
              f"{len(headings)} h2")
        check(f"{page}: prose survives without javascript", len(text) > 1200, f"{len(text)} characters")
        if page.startswith("career-"):
            check(f"{page}: evidence matrix is static", 'class="matrix"' in dom)
        if page == "index.html":
            check("index: domain table is static", dom.count('class="dtable"') >= 1)
            check("index: canvas fallback table has twelve rows",
                  dom.count('class="dtable"') >= 1 and len(re.findall(r"<tr", dom)) >= 13)


def domain_pages():
    """The twelve domain page file names, read from the scan."""
    raw = open(os.path.join(SITE, "data.js"), encoding="utf-8").read()
    raw = raw[raw.index("{"):raw.rindex("}") + 1]
    return [d["key"] + ".html" for d in json.loads(raw)["domains"]]


def check_static_markup():
    print("\n[static markup]")
    domains = domain_pages()
    for page in PAGES:
        html = open(os.path.join(SITE, page), encoding="utf-8").read()
        check(f"{page}: one h1", len(re.findall(r"<h1[\s>]", html)) == 1,
              f"found {len(re.findall(r'<h1[\\s>]', html))}")
        check(f"{page}: title", "<title>" in html and "</title>" in html)
        check(f"{page}: description", 'name="description"' in html)
        check(f"{page}: shell contract",
              'data-shell="topbar"' in html and 'data-shell="statusbar"' in html)
        check(f"{page}: main mount", '<main class="page" id="main">' in html)
        # the pages that need a runtime slot carry one, the static pages do not
        if page == "index.html":
            check("index: carries the recent mount", 'data-mount="recent"' in html)
        elif page in domains:
            check(f"{page}: carries its runtime mounts",
                  'data-mount="strata"' in html and 'data-mount="explorer"' in html)
        check(f"{page}: no absolute file links", 'href="file://' not in html)


def check_dashes():
    print("\n[typography]")
    for page in PAGES:
        html = open(os.path.join(SITE, page), encoding="utf-8").read()
        bad = re.findall(r"[\u2014\u2013]", html)
        check(f"{page}: no em dash or en dash", not bad, f"{len(bad)} found")
        emoji = re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", html)
        check(f"{page}: no emoji", not emoji, f"{len(emoji)} found")


def check_console(chrome, pages):
    print("\n[console and runtime]")
    for page in pages:
        chrome.goto(url(page))
        errs = chrome.errors()
        check(f"{page}: no console errors", not errs, "; ".join(errs)[:400])


def check_overflow(chrome, pages):
    print("\n[horizontal overflow]")
    for width in (1440, 390):
        chrome.viewport(width, 900)
        for page in pages:
            chrome.goto(url(page))
            v = chrome.evaluate(
                "({sw: document.documentElement.scrollWidth, iw: window.innerWidth, "
                "body: document.body.scrollWidth})"
            )
            over = max(v["sw"], v["body"]) - v["iw"]
            check(f"{page} @{width}: no overflow", over <= 1, f"overflows by {over}px")
    chrome.viewport(1440, 900)


def check_shell(chrome, pages):
    print("\n[shell]")
    chrome.goto(url("index.html"))
    v = chrome.evaluate("({top: document.querySelector('[data-shell=topbar]').children.length, "
                        "status: document.querySelector('[data-shell=statusbar]').children.length, "
                        "main: document.querySelector('main.page').children.length})")
    check("topbar rendered", v["top"] > 0, f"children {v['top']}")
    check("statusbar rendered", v["status"] > 0, f"children {v['status']}")
    check("main not cleared", v["main"] >= 5, f"children {v['main']}")

    # three level nav: menu panel carries pages, domains and career dossiers
    v = chrome.evaluate("(function(){var p=document.querySelector('.menu-panel');"
                        "if(!p) return {missing:true};"
                        "var heads=[].map.call(p.querySelectorAll('.menu-head'),function(h){return h.textContent;});"
                        "return {heads:heads, items:p.querySelectorAll('.menu-item').length};})()")
    check("menu panel exists", not v.get("missing"), str(v))
    check("menu has three groups", len(v.get("heads", [])) == 3, str(v.get("heads")))
    check("menu lists all pages", v.get("items", 0) >= 31, f"items {v.get('items')}")

    # aria-current marks the page you are on
    for page, key in (("career-ai-ml.html", "career-ai-ml"), ("networking.html", "networking"),
                      ("careers.html", "careers"), ("index.html", "index")):
        chrome.goto(url(page))
        v = chrome.evaluate("(function(){var p=document.querySelector('.menu-panel');"
                            "if(!p) return {missing:true};"
                            "var cur=p.querySelectorAll('[aria-current=true]');"
                            "return {n:cur.length, href:cur.length?cur[0].getAttribute('href'):null};})()")
        check(f"{page}: menu marks the current page", v.get("n") == 1 and v.get("href") == key + ".html",
              str(v))

    # alt+arrow moves inside the current section
    chrome.goto(url("index.html"))
    chrome.key("ArrowRight", "ArrowRight", 39, modifiers=1)
    time.sleep(0.7)
    v = chrome.evaluate("location.pathname")
    check("alt+arrow leaves the home page inside the Pages section",
          v.endswith("domains.html") or v.endswith("careers.html"), v)

    # the theme toggle exists on every page
    for page in ("index.html", "methodology.html", "career-data.html"):
        chrome.goto(url(page))
        v = chrome.evaluate("!!document.querySelector('[data-theme-toggle]')")
        check(f"{page}: theme toggle present", v)


def check_palette(chrome):
    print("\n[command palette]")
    chrome.goto(url("index.html"))
    chrome.key("k", "KeyK", 75, modifiers=2)
    time.sleep(0.4)
    v = chrome.evaluate("({open: !!document.querySelector('.backdrop.open'), "
                        "focus: document.activeElement.className})")
    check("ctrl+k opens palette", v["open"], str(v))
    check("palette input focused", "palette-input" in (v.get("focus") or ""), str(v))
    chrome.type_text("network engineer")
    time.sleep(0.4)
    v = chrome.evaluate("(function(){var rows=[].map.call(document.querySelectorAll('.palette-item'),"
                        "function(r){return r.textContent;});"
                        "var groups=[].map.call(document.querySelectorAll('.palette-group'),"
                        "function(g){return g.textContent;});"
                        "return {rows:rows, groups:groups};})()")
    joined = " | ".join(v["rows"])
    check("palette finds the network dossier", "Network Engineer" in joined, joined[:300])
    check("palette ranks the dossier first", "Network Engineer" in (v["rows"][0] if v["rows"] else ""),
          str(v["rows"][:2]))
    check("palette groups dossiers", any("Career" in g for g in v["groups"]), str(v["groups"]))
    chrome.key("Enter", "Enter", 13)
    time.sleep(0.9)
    v = chrome.evaluate("location.pathname")
    check("palette enter navigates", "career-network-engineer" in v, v)

    # esc closes
    chrome.goto(url("index.html"))
    chrome.key("k", "KeyK", 75, modifiers=2)
    time.sleep(0.3)
    chrome.key("Escape", "Escape", 27)
    time.sleep(0.3)
    v = chrome.evaluate("!!document.querySelector('.backdrop.open')")
    check("escape closes palette", not v)


def check_theme(chrome):
    print("\n[theme]")
    chrome.goto(url("index.html"))
    before = chrome.evaluate("document.documentElement.getAttribute('data-theme')")
    chrome.evaluate("document.querySelector('[data-theme-toggle]').click()")
    time.sleep(0.3)
    after = chrome.evaluate("document.documentElement.getAttribute('data-theme')")
    check("theme toggles", before != after, f"{before} -> {after}")
    chrome.goto(url("methodology.html"))
    persisted = chrome.evaluate("document.documentElement.getAttribute('data-theme')")
    check("theme persists across pages", persisted == after, f"{persisted} != {after}")
    chrome.evaluate("document.querySelector('[data-theme-toggle]').click()")
    time.sleep(0.2)


def check_field(chrome):
    print("\n[field canvas]")
    chrome.goto(url("index.html"))
    time.sleep(1.0)
    v = chrome.evaluate("(function(){var c=document.getElementById('field');"
                        "if(!c) return {missing:true};"
                        "var ctx=c.getContext('2d');"
                        "var px=ctx.getImageData(0,0,c.width,c.height).data;"
                        "var lit=0; for(var i=3;i<px.length;i+=4000){if(px[i]>0) lit++;}"
                        "return {w:c.width,h:c.height,lit:lit,"
                        "edges:document.getElementById('field-edges').textContent};})()")
    check("field canvas exists", not v.get("missing"), str(v))
    check("field canvas has size", v.get("w", 0) > 100 and v.get("h", 0) > 100, str(v))
    check("field canvas paints", v.get("lit", 0) > 0, str(v))
    check("field reports shared roots", v.get("edges") not in (None, "-", ""), str(v))
    v = chrome.evaluate("document.querySelectorAll('.field-legend a').length")
    check("field legend lists twelve domains", v == 12, str(v))
    v = chrome.evaluate("document.querySelectorAll('main.page table.dtable tbody tr').length")
    check("static domain table behind the field", v == 12, str(v))


def check_explorer(chrome):
    print("\n[explorer and strata]")
    chrome.goto(url("programming.html"))
    time.sleep(0.6)
    v = chrome.evaluate("({rows: document.querySelectorAll('.rowlist .row').length, "
                        "roots: document.querySelectorAll('.root-item').length, "
                        "bands: document.querySelectorAll('.strata-band').length, "
                        "count: (document.getElementById('ex-count')||{}).textContent})")
    check("explorer renders rows", v["rows"] > 0, str(v))
    check("explorer lists roots", v["roots"] > 1, str(v))
    check("strata renders bands", v["bands"] >= 4, str(v))
    check("explorer shows a count", bool(v["count"]), str(v))

    # slash focuses the explorer filter
    chrome.evaluate("document.body.focus()")
    chrome.key("/", "Slash", 191, text="/")
    time.sleep(0.3)
    focused = chrome.evaluate("(document.activeElement.tagName || '') + '|' + "
                              "((document.activeElement.closest && document.activeElement.closest('.filter')) ? 'in-filter' : 'not-in-filter')")
    check("slash focuses the filter", focused.startswith("INPUT|") and "in-filter" in focused, str(focused))

    # filtering still works
    chrome.evaluate("(function(){var i=document.querySelector('.filter input');"
                    "i.value='zzzznomatch'; i.dispatchEvent(new Event('input'));})()")
    time.sleep(0.3)
    v = chrome.evaluate("document.querySelectorAll('.rowlist .row').length")
    check("explorer filter empties the list", v == 0, str(v))
    chrome.evaluate("(function(){var i=document.querySelector('.filter input');"
                    "i.value=''; i.dispatchEvent(new Event('input'));})()")
    time.sleep(0.3)

    # strata selection changes the row set
    before = chrome.evaluate("document.querySelectorAll('.rowlist .row').length")
    chrome.evaluate("(function(){var b=document.querySelectorAll('.strata-band');"
                    "b[b.length-1].click();})()")
    time.sleep(0.5)
    after = chrome.evaluate("document.querySelectorAll('.rowlist .row').length")
    on = chrome.evaluate("document.querySelectorAll('.strata-band.on').length")
    check("strata band selects", on == 1, f"selected {on}")
    check("strata band filters the list", after != before or after == 0,
          f"before {before} after {after}")


def check_dossiers(chrome):
    print("\n[dossiers]")
    for page in [p for p in PAGES if p.startswith("career-")]:
        chrome.goto(url(page))
        v = chrome.evaluate("(function(){"
                            "var tables=document.querySelectorAll('.matrix');"
                            "var req=tables[0];"
                            "var rows=req?req.querySelectorAll('tbody tr'):[];"
                            "var met=req?req.querySelectorAll('.state-met').length:0;"
                            "var part=req?req.querySelectorAll('.state-part').length:0;"
                            "var gap=req?req.querySelectorAll('.state-gap').length:0;"
                            "var links=document.querySelectorAll('.matrix .ev .path-ref').length;"
                            "var plan=document.querySelectorAll('.ledger > li').length;"
                            "var meter=document.querySelector('.meter');"
                            "var glyphs=req?req.querySelectorAll('.state .glyph').length:0;"
                            "return {rows:rows.length, met:met, part:part, gap:gap, links:links, "
                            "plan:plan, meter:meter?meter.getAttribute('aria-label'):null, "
                            "glyphs:glyphs, creds:tables.length};})()")
        check(f"{page}: requirements matrix has 8 to 12 rows", 8 <= v["rows"] <= 12, str(v))
        check(f"{page}: matrix shows artefact paths", v["links"] > 0, str(v))
        check(f"{page}: plan has 6 blocks", v["plan"] == 6, str(v))
        check(f"{page}: readiness meter present", bool(v["meter"]), str(v))
        check(f"{page}: every state carries a glyph", v["glyphs"] == v["rows"], str(v))
        # the meter is computed from the matrix, so the two must agree exactly
        m = re.search(r"(\d+) of (\d+) requirements met, (\d+) partial, (\d+) gap",
                      v["meter"] or "")
        check(f"{page}: meter agrees with the matrix", bool(m) and
              [int(x) for x in m.groups()] == [v["met"], v["rows"], v["part"], v["gap"]],
              f"meter {v['meter']} vs rows {v['rows']} met {v['met']} part {v['part']} gap {v['gap']}")
        check(f"{page}: states sum to rows", v["met"] + v["part"] + v["gap"] == v["rows"], str(v))
        check(f"{page}: credential ladder is present", v["creds"] >= 2, str(v))


def check_sortable(chrome):
    print("\n[sortable tables]")
    chrome.goto(url("domains.html"))
    time.sleep(0.5)
    v = chrome.evaluate("(function(){var t=document.querySelector('table[data-sortable]');"
                        "return {tables:document.querySelectorAll('table[data-sortable]').length, "
                        "buttons:t?t.querySelectorAll('.sort-btn').length:0, "
                        "rows:t?t.tBodies[0].rows.length:0};})()")
    check("domain index has sortable tables", v["tables"] == 2, str(v))
    check("domain index table has sort buttons", v["buttons"] >= 6, str(v))
    check("domain index table has twelve domains", v["rows"] == 12, str(v))
    before = chrome.evaluate("document.querySelector('table[data-sortable]').tBodies[0].rows[0].textContent")
    chrome.evaluate("(function(){var b=document.querySelectorAll('table[data-sortable] .sort-btn')[1];"
                    "b.click();})()")
    time.sleep(0.4)
    after = chrome.evaluate("document.querySelector('table[data-sortable]').tBodies[0].rows[0].textContent")
    check("sorting by files reorders the table", before != after, f"{before!r} then {after!r}")
    v = chrome.evaluate("(function(){var th=document.querySelector('table[data-sortable] th[aria-sort]');"
                        "return {sort:th?th.getAttribute('aria-sort'):null, "
                        "ind:document.querySelector('table[data-sortable] .sort-ind').textContent};})()")
    check("sorted column is announced", v["sort"] in ("ascending", "descending"), str(v))
    # sorting must not lose a row
    v = chrome.evaluate("(function(){var rows=document.querySelectorAll('table[data-sortable]')[1].tBodies[0].rows.length;"
                        "var exp=window.MACHINE_DATA.domains.reduce(function(a,d){return a+d.roots.length;},0);"
                        "return {rows:rows, exp:exp};})()")
    check(f"the roots table keeps all {v['exp']} rows", v["rows"] == v["exp"], str(v))


def check_runtime_links(chrome):
    print("\n[runtime links]")
    for page in ["index.html", "programming.html", "blockchain.html", "career-ai-ml.html"]:
        chrome.goto(url(page))
        time.sleep(0.6)
        v = chrome.evaluate("(function(){var out=[], abs=0, dead=0;"
                            "var a=document.querySelectorAll('a[href]');"
                            "for(var i=0;i<a.length;i++){var h=a[i].getAttribute('href');"
                            "if(h.indexOf('file://')===0){abs++;out.push(h);}}"
                            "return {n:a.length, abs:abs, sample:out.slice(0,5)};})()")
        check(f"{page}: runtime links are relative", v["abs"] == 0, str(v))
    # an explorer row shows its exact path as text; local files are not linked
    chrome.goto(url("blockchain.html"))
    time.sleep(0.8)
    v = chrome.evaluate("(function(){var rows=document.querySelectorAll('.rowlist .row');"
                        "for(var i=0;i<rows.length;i++){var p=rows[i].querySelector('.row-path');"
                        "var t=p?p.textContent:'';"
                        "if(t.indexOf('PROJECTS/')===0) return {path:t};}"
                        "return {path:null};})()")
    check("a nested folder row shows the nested path", bool(v.get("path")) and
          v["path"] != "PROJECTS", str(v))


def check_focus(chrome):
    print("\n[focus]")
    # focus emulation makes the page behave as if the keyboard was used, which
    # is the only way :focus-visible applies to a scripted focus()
    chrome.send("Emulation.setFocusEmulationEnabled", {"enabled": True})
    try:
        for page, sels in (
            ("index.html", [".topbar a", ".topbar button", ".row-link"]),
            ("domains.html", [".sort-btn", ".dtable a.row-link"]),
            ("programming.html", [".filter input", ".strata-band", ".root-item"]),
        ):
            chrome.goto(url(page))
            time.sleep(0.5)
            v = chrome.evaluate("(function(){"
                                "var sels=" + json.dumps(sels) + ";"
                                "var out=[];"
                                "for(var i=0;i<sels.length;i++){var e=document.querySelector(sels[i]);"
                                "if(!e){out.push({sel:sels[i],missing:true});continue;}"
                                "e.focus();"
                                "var node=e, ring=null;"
                                "for(var d=0;d<3 && node;d++){var s=getComputedStyle(node);"
                                "var w=parseFloat(s.outlineWidth)||0;"
                                "if(s.outlineStyle && s.outlineStyle!=='none' && w>0){ring='outline';break;}"
                                "if(s.boxShadow && s.boxShadow!=='none'){ring='shadow';break;}"
                                "node=node.parentElement;}"
                                "var s=getComputedStyle(e);"
                                "out.push({sel:sels[i], active:document.activeElement===e, "
                                "ring:ring, outline:s.outlineStyle, width:s.outlineWidth, "
                                "shadow:s.boxShadow});}"
                                "return out;})()")
            for item in v:
                sel = item.get("sel")
                if item.get("missing"):
                    check(f"focus: {page} {sel} exists", False, "not found")
                    continue
                check(f"focus: {page} {sel} shows a focus ring",
                      bool(item.get("active")) and bool(item.get("ring")), str(item))
    finally:
        chrome.send("Emulation.setFocusEmulationEnabled", {"enabled": False})


def check_reduced_motion(chrome):
    print("\n[reduced motion]")
    chrome.send("Emulation.setEmulatedMedia", {
        "features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
    try:
        chrome.goto(url("index.html"))
        time.sleep(0.4)
        v = chrome.evaluate("(function(){"
                            "var bad=[];"
                            "var all=document.querySelectorAll('*');"
                            "for(var i=0;i<all.length;i++){var s=getComputedStyle(all[i]);"
                            "var d=parseFloat(s.animationDuration)||0;"
                            "if(d>0.01){bad.push(all[i].tagName+' '+s.animationDuration);}"
                            "if(bad.length>3) break;}"
                            "return bad;})()")
        check("reduced motion stops the animations", not v, str(v))
    finally:
        chrome.send("Emulation.setEmulatedMedia", {"features": []})


def check_print(chrome, pages):
    print("\n[print]")
    os.makedirs("/tmp/opencode/mm-qa/pdf", exist_ok=True)
    for page in pages:
        chrome.goto(url(page))
        path = f"/tmp/opencode/mm-qa/pdf/{page.replace('.html', '.pdf')}"
        n = chrome.pdf(path)
        check(f"{page}: prints to pdf", n >= 1, f"{n} pages")
        # a blank page would still be a pdf, so read the text back
        source = open(os.path.join(SITE, page), encoding="utf-8").read()
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", source, re.S)
        heading = re.sub(r"<[^>]+>", " ", h1.group(1)) if h1 else ""
        heading = re.sub(r"\s+", " ", heading).strip()
        text = ""
        try:
            out = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, timeout=60)
            text = out.stdout
        except Exception as exc:
            check(f"{page}: pdf text is readable", False, str(exc))
            continue
        # the renderer wraps lines, so compare on normalised whitespace
        flat = re.sub(r"\s+", " ", text).strip().lower()
        flat = re.sub(r"\s+([.,;:!?])", r"\1", flat)
        wanted = re.sub(r"\s+([.,;:!?])", r"\1", heading.lower())
        check(f"{page}: pdf carries the page heading", wanted in flat,
              f"expected {wanted!r}")
        check(f"{page}: pdf is not blank", len(text.strip()) > 200, f"{len(text.strip())} characters")
        # an evidence path is made of folder segments, and a print rule that
        # hides the explorer layout control must not hide the paths with it
        paths = re.findall(r'<span class="pseg">([^<]+)</span>', source)
        if paths:
            sample = re.sub(r"\s+", " ", paths[0]).strip().lower()
            check(f"{page}: pdf carries an evidence path", sample in flat,
                  f"expected {sample!r}")


def check_dead_links(pages):
    print("\n[links]")
    bad = dead_links(pages)
    check("no dead relative links", not bad, "; ".join(bad[:10]))


def check_numbers(chrome):
    print("\n[numbers against data.js]")
    chrome.goto(url("index.html"))
    v = chrome.evaluate("(function(){var d=window.MACHINE_DATA; var t=d.totals;"
                        "var s=document.body.textContent;"
                        "return {files:t.files, has: s.indexOf(t.files.toLocaleString('en-US'))>=0};})()")
    check("home shows the scanned file count", v["has"], str(v))
    chrome.goto(url("methodology.html"))
    v = chrome.evaluate("(function(){var d=window.MACHINE_DATA; var s=document.body.textContent;"
                        "return {ok: s.indexOf(d.totals.files.toLocaleString('en-US'))>=0};})()")
    check("methodology shows the scanned file count", v["ok"], str(v))

    # every per domain count on the domain index must be the scan's own number
    chrome.goto(url("domains.html"))
    time.sleep(0.4)
    v = chrome.evaluate("(function(){var d=window.MACHINE_DATA, bad=[];"
                        "var rows=document.querySelectorAll('table[data-sortable]')[0].tBodies[0].rows;"
                        "for(var i=0;i<rows.length;i++){var cells=rows[i].querySelectorAll('td');"
                        "var label=cells[0].textContent.trim();"
                        "var files=cells[1].textContent.replace(/[^0-9]/g,'');"
                        "var dom=d.domains.filter(function(x){return x.label===label;})[0];"
                        "if(!dom){bad.push(label+': no domain');continue;}"
                        "if(String(dom.files)!==files){bad.push(label+': '+files+' vs '+dom.files);}}"
                        "return bad;})()")
    check("domain index counts match the scan", not v, "; ".join(v[:6]))

    # and the same counts on every domain page
    bad = []
    for page in domain_pages():
        chrome.goto(url(page))
        time.sleep(0.35)
        v = chrome.evaluate("(function(){var d=window.MACHINE_DATA; var key=document.body.dataset.page;"
                            "var dom=d.domains.filter(function(x){return x.key===key;})[0];"
                            "var s=document.body.textContent;"
                            "return {key:key, files:dom?dom.files:null, "
                            "has:dom?s.indexOf(dom.files.toLocaleString('en-US'))>=0:false};})()")
        if not v.get("has"):
            bad.append(f"{page} {v}")
    check("domain pages show their own scanned file count", not bad, "; ".join(bad[:4]))


def check_instruments(chrome):
    """The arc, the linear track and the matrix must agree.

    The gauge is computed from the matrix, but a gauge that disagrees with the
    table it summarises is worse than no gauge. This reads the three dash
    lengths out of the DOM and checks them against the row counts.
    """
    print("\n[instrument agreement]")
    for page in [p for p in PAGES if p.startswith("career-")]:
        chrome.goto(url(page))
        time.sleep(0.5)
        v = chrome.evaluate("""(function(){
          var svg=document.querySelector('.gauge-arc');
          if(!svg) return {missing:true};
          function dash(cls){
            var p=svg.querySelector('.'+cls); if(!p) return null;
            var m=(p.getAttribute('style')||'').match(/stroke-dasharray:\\s*([\\d.]+)/);
            return m?parseFloat(m[1]):null;
          }
          var req=document.querySelector('table.matrix');
          var rows=req?req.querySelectorAll('tbody tr').length:0;
          var met=req?req.querySelectorAll('.state-met').length:0;
          var part=req?req.querySelectorAll('.state-part').length:0;
          var gap=req?req.querySelectorAll('.state-gap').length:0;
          var track=document.querySelector('.meter-track');
          var segs=[].map.call(track?track.children:[],function(i){
            return parseFloat(i.style.width)||0;});
          var label=(document.querySelector('.meter')||{getAttribute:function(){return null;}})
                     .getAttribute('aria-label');
          return {metArc:dash('gauge-met'), partArc:dash('gauge-part'),
                  gapArc:dash('gauge-gap'), rows:rows, met:met, part:part,
                  gap:gap, segs:segs, label:label};})()""")
        if v.get("missing"):
            check(f"{page}: readiness arc present", False, "no arc")
            continue
        total = v["rows"]
        ok = True
        detail = []
        for name, arc, count in (("met", v["metArc"], v["met"]),
                                 ("partial", v["partArc"], v["part"]),
                                 ("gap", v["gapArc"], v["gap"])):
            if arc is None:
                ok = False
                detail.append(f"{name} arc missing")
                continue
            want = 100.0 * count / total if total else 0
            if abs(arc - want) > 0.51:
                ok = False
                detail.append(f"{name} arc {arc} want {want:.2f}")
            seg = v["segs"][{"met": 0, "partial": 1, "gap": 2}[name]] if len(v["segs"]) > 2 else None
            if seg is None or abs(seg - want) > 0.51:
                ok = False
                detail.append(f"{name} track {seg} want {want:.2f}")
        if abs((v["metArc"] or 0) + (v["partArc"] or 0) + (v["gapArc"] or 0) - 100) > 0.51:
            ok = False
            detail.append("arc segments do not sum to 100")
        check(f"{page}: arc and track agree with the matrix", ok, "; ".join(detail) or str(v))

    # the group gauges on the atlas pool the rows of their group
    chrome.goto(url("careers.html"))
    time.sleep(0.5)
    v = chrome.evaluate("""(function(){
      var out=[];
      document.querySelectorAll('.group-instrument .meter').forEach(function(m){
        var svg=m.querySelector('.gauge-arc');
        var sum=0;
        ['gauge-met','gauge-part','gauge-gap'].forEach(function(c){
          var p=svg?svg.querySelector('.'+c):null;
          var mm=p?(p.getAttribute('style')||'').match(/stroke-dasharray:\\s*([\\d.]+)/):null;
          sum+=mm?parseFloat(mm[1]):0;
        });
        out.push({sum:Math.round(sum*100)/100,
                  label:m.getAttribute('aria-label'),
                  note:(m.parentElement.querySelector('.gi-note')||{textContent:''}).textContent});
      });
      return out;})()""")
    check("career atlas: four group gauges", len(v) == 4, str(len(v)))
    for item in v:
        check("career atlas: a group gauge closes at 100",
              abs(item["sum"] - 100) < 0.51, str(item))
        check("career atlas: a group gauge names its pooled rows",
              "requirements pooled across" in (item["note"] or ""), str(item))


def check_static_twins(chrome):
    """Every mount carries a twin, and the twin is what a reader without
    scripting sees. A mount that renders live must not lose the twin from the
    printed page either."""
    print("\n[static twins]")
    for page in [p for p in PAGES if p == "index.html" or p in domain_pages()]:
        chrome.send("Emulation.setScriptExecutionDisabled", {"value": True})
        try:
            chrome.goto(url(page))
            v = chrome.evaluate("""(function(){
              var out=[];
              document.querySelectorAll('[data-mount]').forEach(function(m){
                var twin=m.querySelector('.static-twin');
                var live=m.querySelector('.live-region');
                out.push({mount:m.getAttribute('data-mount'),
                          twin:!!twin,
                          text:twin?(twin.textContent||'').replace(/\\s+/g,' ').trim().length:0,
                          rows:twin?twin.querySelectorAll('tr, li').length:0,
                          live:live?getComputedStyle(live).display:null});
              });
              return out;})()""")
        finally:
            chrome.send("Emulation.setScriptExecutionDisabled", {"value": False})
        check(f"{page}: every mount carries a twin", v and all(i["twin"] for i in v), str(v))
        check(f"{page}: every twin holds content", v and all(i["text"] > 20 for i in v), str(v))
        check(f"{page}: every twin holds rows", v and all(i["rows"] > 0 for i in v), str(v))
        check(f"{page}: the live region is hidden without scripting",
              v and all(i["live"] == "none" for i in v), str(v))

    # with scripting on, the twin steps aside and the live region takes over
    for page in [p for p in PAGES if p == "index.html" or p in domain_pages()]:
        chrome.goto(url(page))
        time.sleep(0.7)
        v = chrome.evaluate("""(function(){
          var out=[];
          document.querySelectorAll('[data-mount]').forEach(function(m){
            var twin=m.querySelector('.static-twin');
            var live=m.querySelector('.live-region');
            out.push({mount:m.getAttribute('data-mount'),
                      live:m&&live?getComputedStyle(live).display:null,
                      twin:twin?getComputedStyle(twin).display:null});
          });
          return out;})()""")
        check(f"{page}: the live region takes over when scripting runs",
              v and all(i["live"] == "block" for i in v), str(v))
        check(f"{page}: the twin steps aside when scripting runs",
              v and all(i["twin"] == "none" for i in v), str(v))


def check_focus_new_controls(chrome):
    """The controls the year 4000 shell added must show a focus ring."""
    print("\n[focus: new controls]")
    chrome.send("Emulation.setFocusEmulationEnabled", {"enabled": True})
    try:
        # the command palette: its input and its results
        chrome.goto(url("index.html"))
        chrome.key("k", "KeyK", 75, modifiers=2)
        time.sleep(0.5)
        v = chrome.evaluate("""(function(){
          var out=[];
          var e=document.querySelector('.palette-input');
          if(!e){out.push({sel:'.palette-input',missing:true});return out;}
          e.focus();
          var node=e, ring=null;
          for(var d=0;d<3 && node;d++){var s=getComputedStyle(node);
            var w=parseFloat(s.outlineWidth)||0;
            if(s.outlineStyle && s.outlineStyle!=='none' && w>0){ring='outline';break;}
            if(s.boxShadow && s.boxShadow!=='none'){ring='shadow';break;}
            node=node.parentElement;}
          out.push({sel:'.palette-input', active:document.activeElement===e, ring:ring});
          /* the options are driven by the input, so the input must name the
             active one and the active one must say that it is active */
          var ad=e.getAttribute('aria-activedescendant');
          var sel=document.querySelector('.palette-item.sel');
          out.push({sel:'.palette-item',
                    activeDescendant:ad,
                    selected:sel?sel.getAttribute('aria-selected'):null,
                    same:!!(ad && sel && ad===sel.id),
                    marked:!!(sel && getComputedStyle(sel).outlineStyle!=='none' ||
                      getComputedStyle(sel).boxShadow!=='none' ||
                      sel.getAttribute('aria-selected')==='true')});
          return out;})()""")
        for item in v:
            if item["sel"] == ".palette-item":
                check("palette: the input names the active option", bool(item.get("same")),
                      str(item))
                check("palette: the active option is marked", bool(item.get("marked")),
                      str(item))
            else:
                check(f"focus: palette {item['sel']} shows a focus ring",
                      bool(item.get("active")) and bool(item.get("ring")), str(item))
        chrome.key("Escape", "Escape", 27)
        time.sleep(0.3)

        # the navigation menu
        chrome.goto(url("index.html"))
        chrome.evaluate("(function(){var b=document.querySelector('.menu-wrap .icon-btn');"
                        "if(b) b.click();})()")
        time.sleep(0.4)
        v = chrome.evaluate("""(function(){
          var e=document.querySelector('.menu-item'); if(!e) return {missing:true};
          e.focus();
          var node=e, ring=null;
          for(var d=0;d<3 && node;d++){var s=getComputedStyle(node);
            var w=parseFloat(s.outlineWidth)||0;
            if(s.outlineStyle && s.outlineStyle!=='none' && w>0){ring='outline';break;}
            if(s.boxShadow && s.boxShadow!=='none'){ring='shadow';break;}
            node=node.parentElement;}
          return {active:document.activeElement===e, ring:ring,
                  open:!!document.querySelector('.menu-panel.open')};})()""")
        check("focus: menu item shows a focus ring",
              bool(v.get("active")) and bool(v.get("ring")), str(v))
        chrome.key("Escape", "Escape", 27)
        time.sleep(0.3)

        # the domain legend on the landing plate
        chrome.goto(url("index.html"))
        time.sleep(0.4)
        v = chrome.evaluate("""(function(){
          var e=document.querySelector('.field-legend a'); if(!e) return {missing:true};
          e.focus();
          var node=e, ring=null;
          for(var d=0;d<3 && node;d++){var s=getComputedStyle(node);
            var w=parseFloat(s.outlineWidth)||0;
            if(s.outlineStyle && s.outlineStyle!=='none' && w>0){ring='outline';break;}
            if(s.boxShadow && s.boxShadow!=='none'){ring='shadow';break;}
            node=node.parentElement;}
          return {active:document.activeElement===e, ring:ring};})()""")
        check("focus: plate legend link shows a focus ring",
              bool(v.get("active")) and bool(v.get("ring")), str(v))

        # the gauge is a reading, not a control: it must carry its own text
        chrome.goto(url("career-ai-ml.html"))
        time.sleep(0.5)
        v = chrome.evaluate("""(function(){
          var m=document.querySelector('.meter');
          var arc=document.querySelector('.gauge-arc');
          return {label:m?m.getAttribute('aria-label'):null,
                  role:m?m.getAttribute('role'):null,
                  arc:!!arc,
                  text:m?(m.textContent||'').replace(/\\s+/g,' ').trim():''};})()""")
        check("gauge: carries an accessible label", bool(v.get("label")), str(v))
        check("gauge: is announced as an image", v.get("role") == "img", str(v))
        check("gauge: its reading is in the text too", len(v.get("text") or "") > 4, str(v))
    finally:
        chrome.send("Emulation.setFocusEmulationEnabled", {"enabled": False})


def main():
    args = sys.argv[1:]
    pages = PAGES
    if "--pages" in args:
        i = args.index("--pages")
        pages = args[i + 1].split(",")
    do_print = "--skip" not in args or "print" not in args[args.index("--skip") + 1:]
    shots = "--shots" in args or "--shots-only" in args

    check_static_markup()
    check_dashes()
    check_dead_links(PAGES)

    if "--shots-only" in args:
        width = 1440
        suffix = ""
        if "--mobile" in args:
            width = 390
            suffix = "-m"
        if "--light" in args:
            suffix += "-light"
        chrome = Chrome()
        chrome.start()
        try:
            capture_shots(chrome, pages, width, suffix, light="--light" in args)
        finally:
            chrome.stop()
        print("\nscreenshots written to /tmp/opencode/mm-qa/shots")
        return

    chrome = Chrome()
    chrome.start()
    try:
        check_console(chrome, pages)
        check_shell(chrome, pages)
        check_overflow(chrome, pages)
        check_palette(chrome)
        check_theme(chrome)
        check_field(chrome)
        check_explorer(chrome)
        check_dossiers(chrome)
        check_instruments(chrome)
        check_static_twins(chrome)
        check_sortable(chrome)
        check_runtime_links(chrome)
        check_focus(chrome)
        check_focus_new_controls(chrome)
        check_reduced_motion(chrome)
        check_numbers(chrome)
        check_without_javascript(chrome, PAGES)
        if do_print:
            check_print(chrome, pages)
        if shots:
            capture_shots(chrome, pages)
    finally:
        chrome.stop()

    print("\n" + "=" * 60)
    print(f"{CHECKS[0] - len(FAILURES)}/{CHECKS[0]} checks passed")
    if FAILURES:
        print(f"{len(FAILURES)} failures:")
        for f in FAILURES:
            print("  -", f)
        sys.exit(1)
    print("all green")


def capture_shots(chrome, pages, width=1440, suffix="", light=False):
    os.makedirs("/tmp/opencode/mm-qa/shots", exist_ok=True)
    chrome.viewport(width, 900 if width > 500 else 844)
    for page in pages:
        try:
            chrome.reset()
            chrome.viewport(width, 900 if width > 500 else 844)
            chrome.goto(url(page))
            # the stored preference may be either theme, so set it explicitly
            chrome.evaluate(
                "document.documentElement.setAttribute('data-theme', %s);"
                "try{localStorage.setItem('mm-theme', %s)}catch(e){}"
                % ("'light'" if light else "'dark'", "'light'" if light else "'dark'")
            )
            time.sleep(0.7)
            chrome.shot(f"/tmp/opencode/mm-qa/shots/{page.replace('.html', '')}{suffix}.jpg")
            print(f"  shot  {page}{suffix}")
        except Exception as exc:
            print(f"  shot failed {page}: {exc}")


if __name__ == "__main__":
    main()
