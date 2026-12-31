#!/usr/bin/env python3
"""The component spec sheet.

A review artefact, not a published page. It lives outside the site directory so
the published inventory stays at 31 files. It links the real stylesheet, so the
sheet shows the primitives as the reader will meet them, in both themes.

Usage:
    python3 build/spec_sheet.py [--out /tmp/opencode/mm-qa/spec-sheet.html]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
DEFAULT_OUT = "/tmp/opencode/mm-qa/spec-sheet.html"

# The sheet's own layout. It styles nothing that belongs to the site.
SHEET_CSS = """
  :root { color-scheme: dark; }
  body {
    margin: 0; padding: 30px 26px 90px;
    font-family: 'Inter', system-ui, sans-serif;
    background: #111; color: #eee;
  }
  html[data-theme='light'] body { background: #f2f1ed; color: #111; }
  .sheet-head { max-width: 900px; margin: 0 auto 26px; }
  .sheet-head h1 { font: 500 26px/1.1 'Space Grotesk', system-ui, sans-serif; margin: 0 0 8px; letter-spacing: -0.03em; }
  .sheet-head p { margin: 0; opacity: 0.72; font-size: 14px; line-height: 1.55; }
  .group { max-width: 1180px; margin: 0 auto 34px; }
  .group > h2 {
    font: 500 12px/1 'JetBrains Mono', monospace; letter-spacing: 0.2em;
    text-transform: uppercase; opacity: 0.6; margin: 0 0 4px;
  }
  .group > .note { margin: 0 0 14px; font-size: 13px; opacity: 0.6; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 14px; }
  .cell { border: 1px solid rgba(127,127,127,.3); border-radius: 4px; padding: 14px; }
  .cell > .cap {
    font: 500 10px/1 'JetBrains Mono', monospace; letter-spacing: .16em;
    text-transform: uppercase; opacity: .55; display: block; margin-bottom: 11px;
  }
  .stack { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  .wide { grid-column: 1 / -1; }
  .swatches { display: grid; grid-template-columns: repeat(auto-fill, minmax(128px, 1fr)); gap: 8px; }
  .sw { border: 1px solid rgba(127,127,127,.3); border-radius: 3px; padding: 9px; font: 500 10px/1.4 'JetBrains Mono', monospace; }
  .sw i { display: block; height: 26px; border-radius: 2px; margin-bottom: 7px; }
  table { width: 100%; border-collapse: collapse; }
  th, td { text-align: left; padding: 5px 8px 5px 0; font-size: 12px; }
  .hint { font: 500 10px/1.5 'JetBrains Mono', monospace; opacity: .5; letter-spacing: .1em; }
"""

STATES = ["default", "hover", "focus", "active", "disabled"]


def head(title, theme, css_rel):
    return f"""<!doctype html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{css_rel}">
<style>{SHEET_CSS}</style>
</head>
<body>
<div class="sheet-head">
  <h1>Machine Map, year 4000. Component spec sheet.</h1>
  <p>Every primitive the site uses, in every state it can be seen in. Theme:
    <strong>{theme}</strong>. The stylesheet is the real one, linked from the
    published site, so this sheet cannot drift from what the reader gets.</p>
</div>
"""


def cell(cap, body, wide=False):
    cls = "cell wide" if wide else "cell"
    return f'<div class="{cls}"><span class="cap">{cap}</span>{body}</div>'


def group(title, note, cells):
    out = [f'<section class="group"><h2>{title}</h2>']
    if note:
        out.append(f'<p class="note">{note}</p>')
    out.append('<div class="grid">')
    out.extend(cells)
    out.append("</div></section>")
    return "\n".join(out)


def build(theme, css_rel):
    parts = [head("Component spec sheet, " + theme, theme, css_rel)]

    # ---------------------------------------------------------------- tokens
    swatches = []
    tokens = [
        ("--void", "var(--void)"), ("--p0", "var(--p0)"), ("--p1", "var(--p1)"),
        ("--p2", "var(--p2)"), ("--p3", "var(--p3)"), ("--p4", "var(--p4)"),
        ("--ink", "var(--ink)"), ("--ink-2", "var(--ink-2)"), ("--ink-3", "var(--ink-3)"),
        ("--hue", "var(--hue)"), ("--good", "var(--good)"), ("--warn", "var(--warn)"),
        ("--bad", "var(--bad)"), ("--code", "var(--code)"), ("--pdf", "var(--pdf)"),
        ("--img", "var(--img)"), ("--data", "var(--data)"), ("--arc", "var(--arc)"),
    ]
    for name, val in tokens:
        swatches.append(
            f'<div class="sw"><i style="background:{val}"></i>{name}</div>'
        )
    parts.append(group("Token ladder", "The material and the ink, as the reader sees them.", [
        cell("surface and ink", '<div class="swatches">' + "".join(swatches) + "</div>", True),
    ]))

    # ------------------------------------------------------------ primitives
    parts.append(group("Primitives", "The eyebrow, the tick and the icon.", [
        cell("eyebrow", '<p class="eyebrow"><i class="tick"></i>Deep field index</p>'),
        cell("tick", '<i class="tick" style="height:24px"></i>'),
        cell("icon", '<i class="icon" style="width:32px;height:32px"></i>'),
        cell("micro", '<span class="micro">local index</span>'),
        cell("muted", '<span class="muted">muted text</span>'),
        cell("dim", '<span class="dim">dim text, one size smaller</span>'),
    ]))

    # ------------------------------------------------------------- controls
    btn = '<button class="btn">instrument</button>'
    parts.append(group("Controls", "Every control in every state.", [
        cell("button, default", btn),
        cell("button, primary", '<button class="btn btn-primary">primary</button>'),
        cell("button, disabled", '<button class="btn" disabled>disabled</button>'),
        cell("icon button", '<button class="icon-btn" aria-label="Theme"><svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="8" cy="8" r="3"/></svg></button>'),
        cell("chip", '<div class="chips"><button class="chip on">code <span class="n">12</span></button><button class="chip">pdf</button></div>'),
        cell("segmented", '<div class="seg"><button class="on">list</button><button>grid</button></div>'),
        cell("select", '<div class="select-wrap"><select><option>newest</option></select></div>'),
        cell("filter", '<div class="filter"><svg viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="7.2" cy="7.2" r="4.2"/><path d="m10.4 10.4 3 3"/></svg><input placeholder="filter entries"></div>'),
        cell("root item", '<button class="root-item on">All roots<span class="ct">552</span></button>'),
    ]))

    # ------------------------------------------------------------- surfaces
    parts.append(group("Surfaces", "The plate, the atmosphere and the field.", [
        cell("plate", '<div class="plate" style="min-height:180px;padding:22px"><p class="eyebrow"><i class="tick"></i>plate</p><h3 class="plate-title" style="font-size:2rem">A lit surface</h3></div>', True),
        cell("atmos", '<div style="position:relative;height:170px;border:1px solid var(--hair);border-radius:3px;overflow:hidden"><div class="atmos" style="position:absolute"></div><span style="position:relative;z-index:2;padding:14px;font:500 11px/1 \'JetBrains Mono\',monospace;letter-spacing:.16em;text-transform:uppercase">atmosphere</span></div>'),
        cell("field stage", '<div class="field-stage" style="min-height:170px"></div>'),
        cell("telemetry", '<div class="telemetry"><div><span class="v">209,873</span><span class="k">files</span></div><div><span class="v">24.4 GB</span><span class="k">on disk</span></div></div>', True),
        cell("legend", '<div class="field-legend" style="position:static"><a href="#"><span class="dot" style="background:var(--d-programming)"></span><span class="nm">Programming</span><span class="ct">106,027</span></a><a href="#"><span class="dot" style="background:var(--d-ai-ml)"></span><span class="nm">AI and ML</span><span class="ct">24,920</span></a></div>'),
    ]))

    # ------------------------------------------------------------ instruments
    arc = ('<div class="gauge-wrap"><svg class="gauge-arc" viewBox="0 0 120 62" aria-hidden="true">'
           '<path class="gauge-bg" pathLength="100" d="M8 56 A 52 52 0 0 1 112 56"/>'
           '<path class="gauge-met" pathLength="100" d="M8 56 A 52 52 0 0 1 112 56" style="stroke-dasharray:46 54;stroke-dashoffset:0"/>'
           '<path class="gauge-part" pathLength="100" d="M8 56 A 52 52 0 0 1 112 56" style="stroke-dasharray:20 80;stroke-dashoffset:-46"/>'
           '<path class="gauge-gap" pathLength="100" d="M8 56 A 52 52 0 0 1 112 56" style="stroke-dasharray:14 86;stroke-dashoffset:-66"/>'
           '</svg><div class="gauge-value"><b>6</b><span>of 10 met</span></div></div>')
    track = ('<div class="meter-track"><i class="m-met" style="width:46%"></i>'
             '<i class="m-part" style="width:20%"></i><i class="m-gap" style="width:14%"></i></div>')
    legend = ('<div class="meter-legend"><span class="g"><b>6</b> met</span>'
              '<span class="g"><b>2</b> partial</span><span class="g"><b>2</b> gap</span></div>')
    ribbon = ('<span class="spectral" role="img" aria-label="folder 37.7 percent, code 30.8 percent">'
              '<i class="spectral-seg" style="background:var(--hue);width:37.7%"></i>'
              '<i class="spectral-seg" style="background:var(--code);width:30.8%"></i>'
              '<i class="spectral-seg" style="background:var(--img);width:31.5%"></i></span>')
    parts.append(group("Instruments", "The four bespoke data instruments.", [
        cell("readiness gauge", f'<div class="meter">{arc}<div style="flex:1;min-width:130px">{track}{legend}</div></div>', True),
        cell("spectral ribbon", ribbon),
        cell("ribbon legend", '<div class="comp-legend"><span class="comp-item"><span class="sw" style="background:var(--hue)"></span>folder<span class="p">37.7%</span></span><span class="comp-item"><span class="sw" style="background:var(--code)"></span>code<span class="p">30.8%</span></span></div>', True),
        cell("strata slot", '<div class="strata-track" style="height:80px"><button class="strata-band on"><i class="fill" style="height:70%"></i><span class="lab">2024</span></button><button class="strata-band"><i class="fill" style="height:38%"></i><span class="lab">2025</span></button></div>'),
        cell("axis", '<div class="strata-axis"><span>2021</span><span>2025</span><span>2026</span></div>'),
    ]))

    # ----------------------------------------------------------------- marks
    marks = ('<div class="stack">'
             '<span class="state state-met"><span class="glyph"><svg viewBox="0 0 16 16" width="11" height="11"><circle cx="8" cy="8" r="4.6" fill="currentColor"/></svg></span>held</span>'
             '<span class="state state-part"><span class="glyph"><svg viewBox="0 0 16 16" width="11" height="11"><circle cx="8" cy="8" r="4.6" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 3.4a4.6 4.6 0 0 1 0 9.2Z" fill="currentColor"/></svg></span>coursework</span>'
             '<span class="state state-gap"><span class="glyph"><svg viewBox="0 0 16 16" width="11" height="11"><circle cx="8" cy="8" r="4.6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg></span>target</span>'
             "</div>")
    parts.append(group("Marks", "The credential states, as filled, half and open.", [
        cell("state badges", marks, True),
        cell("state key", '<div class="statekey" style="border-top:0;padding-top:0"><ul><li><span class="g met"><svg viewBox="0 0 16 16" width="12" height="12"><circle cx="8" cy="8" r="4.6" fill="currentColor"/></svg></span><b>held</b><span>verified and issued</span></li></ul></div>'),
        cell("rung", '<div style="display:flex;align-items:center;gap:10px"><span style="width:3px;height:22px;background:var(--good)"></span><span class="mono" style="font-size:12px">held</span></div>'),
    ]))

    # ------------------------------------------------------------- structure
    matrix = ('<table class="matrix"><thead><tr><th>Requirement</th><th>State</th>'
              '<th>Evidence</th></tr></thead><tbody><tr><td class="req">Docker in production</td>'
              '<td class="st state-part"><span class="glyph"></span>coursework</td>'
              '<td class="ev"><a href="#">~/DEVOPS/deploy/docker-compose.yml</a></td></tr>'
              '<tr><td class="req">Incident review</td><td class="st state-gap"><span class="glyph"></span>target</td>'
              '<td class="ev"><a href="#">~/DEVOPS/notes/</a></td></tr></tbody></table>')
    parts.append(group("Structure", "Tables, the week rail and the path lists.", [
        cell("evidence matrix", matrix, True),
        cell("week rail", '<ol class="ledger"><li><i class="node"></i><span class="wk">week 1</span><h3>Read the logs</h3><ul><li>Collect ten incidents</li></ul><p class="ck"><b>checkpoint</b> ten rows written</p></li></ol>'),
        cell("path list", '<ul class="pathlist"><li><b>OpenVINO notebooks</b><span>labs and notes</span><span class="path-evidence"><a href="#">~/AI/openvino_notebooks/</a></span></li></ul>'),
        cell("ticks", '<ul class="ticks"><li><b>Files counted</b> every entry on disk</li></ul>'),
        cell("key values", '<dl class="kv"><dt>files</dt><dd>209,873</dd><dt>roots</dt><dd>52</dd></dl>'),
        cell("callout", '<div class="callout"><b>Note.</b> the index is local.</div>'),
        cell("related", '<div class="related"><a href="#"><span class="t">Programming</span><span class="d">106,027 files</span></a><a href="#"><span class="t">DevOps</span><span class="d">35,557 files</span></a></div>', True),
        cell("grid", '<div class="grid-3"><div><span class="num">52</span><h4>roots</h4><p>visited during the scan</p></div><div><span class="num">12</span><h4>domains</h4><p>named by the scan</p></div></div>', True),
    ]))

    # --------------------------------------------------------------- records
    rows = ('<ul class="rowlist"><li class="row"><span class="row-icon"><svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 2.8h5l3 3v9.4H4z"/></svg></span>'
            '<span><span class="row-title">docker-compose.yml</span><span class="row-path">~/DEVOPS/deploy/docker-compose.yml</span></span>'
            '<span class="row-meta"><span class="row-size">2.1 kB</span></span></li></ul>')
    parts.append(group("Records", "The explorer rows and the shell chrome.", [
        cell("row", rows, True),
        cell("status bar", '<div class="statusbar" style="position:static;height:auto;padding:10px 14px"><span class="status-dot"></span><span class="status-lamp"><b>local index</b></span><i class="status-rule"></i><span>209,873 files</span><span>24.4 GB</span><div class="sb-right"><i class="status-rule"></i><button type="button">shortcuts ?</button><button type="button">print / pdf</button></div></div>', True),
        cell("top bar", '<div class="topbar" style="position:static;height:auto;padding:10px 14px"><a class="brand" href="#"><span class="brand-word">Machine Map</span></a><span class="rail-mark">Programming</span><button class="cmd-trigger" type="button"><span class="cmd-label cmd-label-long">Search pages, domains, dossiers, files</span></button><button class="icon-btn" type="button" aria-label="Menu"><svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M2.6 4.4h10.8M2.6 8h10.8M2.6 11.6h10.8"/></svg></button></div>', True),
        cell("menu panel", '<div class="menu-panel" style="position:static;display:block;width:100%"><div class="menu-head">Pages</div><a class="menu-item" href="#" aria-current="true"><span>Careers</span></a><a class="menu-item" href="#"><span>Methodology</span></a></div>'),
        cell("palette", '<div class="palette" style="position:static;transform:none;width:100%"><div class="palette-input-row"><input class="palette-input" placeholder="Search pages, domains, dossiers, files"></div><div class="palette-results"><div class="palette-group">Domains</div><div class="palette-item sel"><span class="nm">Programming</span><span class="pth">programming.html</span></div><div class="palette-item"><span class="nm">DevOps</span><span class="pth">devops.html</span></div></div><div class="palette-foot"><span>Ctrl K to open</span><span>Esc to close</span></div></div>', True),
        cell("shortcut sheet", '<div class="sheet" style="width:100%"><h2>Keyboard</h2><div class="keylist"><kbd class="kbd">Ctrl K</kbd><span>Open the command palette</span></div></div>', True),
    ]))

    # ------------------------------------------------------------ empty state
    parts.append(group("Empty states", "What a reader sees when a query finds nothing.", [
        cell("palette, empty", '<div class="palette" style="position:static;transform:none;width:100%"><div class="palette-input-row"><input class="palette-input" placeholder="Search"></div><div class="palette-results"><div class="palette-empty">no match for that query</div></div></div>'),
        cell("table, empty", '<table class="dtable"><thead><tr><th>Root</th><th class="num">Files</th></tr></thead><tbody><tr><td class="nm">nothing here</td><td class="num">0</td></tr></tbody></table>'),
    ]))

    parts.append("</div>\n</body>\n</html>\n")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    css_rel = os.path.relpath(os.path.join(SITE, "style.css"), os.path.dirname(out))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build("dark", css_rel))
    light = out.replace(".html", "-light.html")
    with open(light, "w", encoding="utf-8") as fh:
        fh.write(build("light", css_rel))
    print("spec sheet", out, os.path.getsize(out), "bytes")
    print("spec sheet", light, os.path.getsize(light), "bytes")


if __name__ == "__main__":
    sys.exit(main())
