#!/usr/bin/env python3
"""Generate every Machine Map page from data.js plus the authored content.

Usage:
  python3 build/generate.py            # build all pages
  python3 build/generate.py --check    # validate only, no writes

Every artefact path referenced by the content must exist on disk. Every
statement about the machine must trace to data.js or to a named file.
A generation that cannot verify a path fails rather than publishing a guess.
"""
import json, os, sys, html, re, time
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from content import E as EVID, PATHS, HOME, REPO
from roles_a import ROLES_A
from roles_b import ROLES_B
from roles_c import ROLES_C
from domains import DOMAINS, DOMAIN_CAREERS
from vision import VISION, VISION_TREE
from decision_tree import validate_trees
from sitecontent import SITE as SITE_META, OPERATOR, METHOD, PAGE_REGISTRY, HOME_PROSE, CAREERS_PROSE

ROLES = ROLES_A + ROLES_B + ROLES_C
ROLES_BY_SLUG = {r["slug"]: r for r in ROLES}

# Same table app.js uses. The build asserts the two agree.
DOMAIN_HUES = {
    "programming":   "#d99a4e",
    "blockchain":    "#63a9a3",
    "cybersecurity": "#9b86b8",
    "ai-ml":         "#b9796a",
    "devops":        "#8aa66c",
    "mobile-dev":    "#c9a35e",
    "web-dev":       "#6f9bc4",
    "linux-os":      "#c08497",
    "networking":    "#7fa88a",
    "data-sql":      "#a8926d",
    "research":      "#8d8ab5",
    "projects":      "#b3876a",
}

EXT = html.escape


def esc(s):
    return EXT(str(s), quote=True)


def furl(path):
    """(retired) Local filesystem paths are never emitted as links."""
    return None


def fmt_bytes(n):
    n = float(n)
    for unit in ("B", "kB", "MB", "GB", "TB"):
        if abs(n) < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:,.1f} {unit}"
        n /= 1000.0


def fmt_count(n):
    return f"{n:,}"


def short(p):
    """Render an absolute path compactly for prose."""
    p = str(p)
    if p.startswith(REPO + "/"):
        return p[len(REPO) + 1:]
    if p.startswith(HOME + "/"):
        return "~/" + p[len(HOME) + 1:]
    return p


def path_html(p):
    """Render a path so that it wraps between folders, never inside a name."""
    parts = short(p).split("/")
    return "/".join(f'<span class="pseg">{esc(part)}</span>' for part in parts)


# --------------------------------------------------------------------------
# Machine data
# --------------------------------------------------------------------------

def load_machine():
    raw = open(os.path.join(SITE_DIR, "data.js"), encoding="utf-8").read()
    raw = raw[raw.index("{"): raw.rindex("}") + 1]
    return json.loads(raw)


def type_of(entry):
    if entry.get("d"):
        return "folder"
    name = entry.get("n", "")
    i = name.rfind(".")
    e = name[i + 1:].lower() if i > 0 else ""
    if not e:
        return "file"
    if e == "pdf":
        return "pdf"
    if e in ("png", "jpg", "jpeg", "gif", "webp", "svg", "bmp", "ico", "heic"):
        return "image"
    if e in ("zip", "tar", "gz", "bz2", "xz", "7z", "rar", "jar", "apk"):
        return "archive"
    if e in ("mp4", "mkv", "mov", "avi", "webm", "mp3", "wav", "flac"):
        return "media"
    if e in ("csv", "json", "xlsx", "xls", "parquet", "db", "sqlite", "sql", "tsv"):
        return "data"
    if e in ("py", "js", "ts", "tsx", "jsx", "java", "kt", "c", "cpp", "h", "hpp", "cs",
             "go", "rs", "php", "html", "css", "scss", "sh", "bash", "lua", "rb", "swift",
             "dart", "ipynb", "tex", "md", "txt", "xml", "yml", "yaml", "gradle", "toml",
             "ini", "mq5", "mqh"):
        return "code"
    return "file"


TYPE_ORDER = ["folder", "code", "image", "pdf", "data", "archive", "media", "file"]


def composition(entries):
    counts = {}
    for it in entries:
        t = type_of(it)
        counts[t] = counts.get(t, 0) + 1
    total = len(entries) or 1
    return counts, total


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------

def collect_paths():
    """Every path the content claims exists."""
    paths = []
    paths.extend(EVID.values())
    for r in ROLES:
        for row in r["matrix"]:
            paths.extend(row["evidence"])
        for _, p in r["toolchain"]:
            paths.append(p)
        for c in r["credentials"]:
            if c.get("file"):
                paths.append(c["file"])
        for step in r["plan"]:
            # checkpoints may reference paths in <b> tags; not enforced
            pass
    for d in DOMAINS.values():
        for _, p in d["highlights"]:
            paths.append(p)
        for _, _, p in d["learning_path"]:
            paths.append(p)
    for c in OPERATOR["credentials"]:
        paths.append(c["file"])
    for row in OPERATOR["timeline"]:
        paths.append(row[2])
    for row in OPERATOR["delivered"]:
        paths.append(row[2])
    for row in OPERATOR["declared"]:
        paths.append(row[2])
    return paths


def validate():
    errors = []
    for p in collect_paths():
        if not isinstance(p, str):
            errors.append(f"non-string path in content: {p!r}")
            continue
        if not p or p.startswith("<") or p.startswith("http"):
            continue
        if not os.path.exists(p):
            errors.append(p)
    # hue agreement: the stylesheet holds the domain spectrum, and the build
    # fails if the generator's table and the stylesheet's tokens drift apart.
    css = open(os.path.join(SITE_DIR, "style.css"), encoding="utf-8").read()

    def css_block(selector):
        m = re.search(re.escape(selector) + r"\s*\{(.*?)\n\}", css, re.S)
        return m.group(1) if m else ""

    dark_map = dict(re.findall(r"--d-([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\s*;", css_block(":root")))
    light_map = dict(re.findall(r"--d-([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\s*;", css_block("html[data-theme='light']")))
    keys = [d["key"] for d in load_machine()["domains"]]
    for k in keys:
        if k not in dark_map:
            errors.append(f"style.css has no --d-{k} token")
        elif DOMAIN_HUES.get(k) != dark_map[k]:
            errors.append(f"hue mismatch for {k}: build {DOMAIN_HUES.get(k)} vs style.css {dark_map[k]}")
        if k not in light_map:
            errors.append(f"style.css has no light theme --d-{k} token")
    for k in dark_map:
        if k not in DOMAIN_HUES:
            errors.append(f"style.css declares an unknown hue key {k}")
    # dossier depth gates
    for r in ROLES:
        states = [row["state"] for row in r["matrix"]]
        if len(states) < 8:
            errors.append(f"{r['slug']}: fewer than 8 matrix rows")
        if len(states) > 12:
            errors.append(f"{r['slug']}: more than 12 matrix rows")
        if len(r["plan"]) < 5:
            errors.append(f"{r['slug']}: fewer than 5 plan blocks")
        if len(r["plan"]) != 6:
            errors.append(f"{r['slug']}: plan must have 6 two week blocks, found {len(r['plan'])}")
        if not (5 <= len(r["work"]) <= 7):
            errors.append(f"{r['slug']}: work section must hold 5 to 7 items, found {len(r['work'])}")
        if not any(s in ("met", "partial") for s in states):
            errors.append(f"{r['slug']}: no met or partial evidence")
        for s in states:
            if s not in ("met", "partial", "gap"):
                errors.append(f"{r['slug']}: unknown matrix state {s}")
        for c in r["credentials"]:
            if c["state"] not in CRED_STATE:
                errors.append(f"{r['slug']}: unknown credential state {c['state']}")
            if c["state"] == "held" and not c.get("file"):
                errors.append(f"{r['slug']}: credential {c['name']} is held but cites no document")
        if len(r["related"]) < 2:
            errors.append(f"{r['slug']}: fewer than 2 related dossiers")
        if len(r["interview"]) < 5:
            errors.append(f"{r['slug']}: fewer than 5 interview questions")
    # the operator evidence lists carry a path in every row
    for label, rows_ in (("delivered", OPERATOR["delivered"]), ("declared", OPERATOR["declared"])):
        for row in rows_:
            if len(row) < 3 or not row[2]:
                errors.append(f"operator {label}: row without an evidence path")
    errors.extend(validate_trees({"vision": {"decision_tree": VISION_TREE}}))
    return sorted(set(errors))


# --------------------------------------------------------------------------
# Shared fragments
# --------------------------------------------------------------------------

def shell(title, desc, page_key, hue, body, h1_present=False):
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Machine Map</title>
<meta name="description" content="{esc(desc)}">
<meta name="color-scheme" content="dark light">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
<style>:root {{ --hue: {esc(hue)}; }}</style>
</head>
<body data-page="{esc(page_key)}" data-hue="{esc(hue)}">
<a class="skip-link" href="#main">Skip to content</a>
<div class="atmos" aria-hidden="true"></div>
<header class="topbar" data-shell="topbar"></header>
<main class="page" id="main">
{body}
</main>
<footer class="statusbar" data-shell="statusbar"></footer>
<script src="data.js"></script>
<script src="site-index.js"></script>
<script src="app.js"></script>
<script src="pages.js"></script>
</body>
</html>
"""


def band_head(label, note="", title=None):
    """The head of a band. The label is a real heading so the document has a
    navigable structure for a screen reader and for the browser outline."""
    n = f'<span class="band-note">{esc(note)}</span>' if note else ""
    t = f'<h3 class="band-title">{title}</h3>' if title else ""
    return (f'<div class="band-head"><h2 class="band-label">{esc(label)}</h2>'
            f'<span class="band-rule"></span>{n}</div>{t}')


def page_crumb(items):
    parts = []
    for i, (label, href) in enumerate(items):
        sep = '<span class="sep">/</span>' if i else ""
        if href:
            parts.append(f'{sep}<a href="{href}">{esc(label)}</a>')
        else:
            parts.append(f'{sep}<span>{esc(label)}</span>')
    return f'<nav class="crumbline" aria-label="Breadcrumb">{"".join(parts)}</nav>'


# The three states, drawn as marks rather than typed as characters, so they
# survive on paper, in print and for a reader who cannot separate the three
# badge colours.
STATE_GLYPH = {
    "met": '<svg viewBox="0 0 16 16" width="11" height="11" aria-hidden="true" focusable="false">'
           '<circle cx="8" cy="8" r="4.6" fill="currentColor"/></svg>',
    "part": '<svg viewBox="0 0 16 16" width="11" height="11" aria-hidden="true" focusable="false">'
            '<circle cx="8" cy="8" r="4.6" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            '<path d="M8 3.4a4.6 4.6 0 0 1 0 9.2Z" fill="currentColor"/></svg>',
    "gap": '<svg viewBox="0 0 16 16" width="11" height="11" aria-hidden="true" focusable="false">'
           '<circle cx="8" cy="8" r="4.6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
}
STATE_TEXT = {"met": "met", "part": "partial", "gap": "gap"}

# The order of the credential ladder. A credential that is held sits at the
# top of the ladder and a target sits at the bottom.
CRED_RANK = {"held": 0, "coursework": 1, "in progress": 2, "next": 3, "target": 4}


# The same single stroke set the shell uses, so an icon in the page and an icon
# in the chrome are drawn by the same hand.
ICON_PATHS = {
    "layers": '<path d="m8 2.4 5.6 3-5.6 3-5.6-3 5.6-3Z"/><path d="m2.4 8.6 5.6 3 5.6-3"/>',
    "gauge": '<path d="M2.6 12.4a6.2 6.2 0 0 1 10.8 0"/><path d="m8 12.4 2.3-3.9"/><circle cx="8" cy="12.4" r="0.9"/>',
    "spectral": '<path d="M2.4 12.4h2.8v-3H2.4z"/><path d="M5.6 12.4h3.2V6.2H5.6z"/>'
                '<path d="M9.2 12.4h2.4V3.6H9.2z"/><path d="M12 12.4h1.6"/>',
    "rungs": '<path d="M4.6 2.8v10.4"/><path d="M11.4 2.8v10.4"/><path d="M4.6 5.4h6.8"/><path d="M4.6 8.2h6.8"/><path d="M4.6 11h6.8"/>',
}


def icon(name):
    """An inline mark on the shared 16 pixel grid."""
    return (f'<svg class="icon" viewBox="0 0 16 16" width="16" height="16" fill="none" '
            f'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">'
            f'{ICON_PATHS[name]}</svg>')


CRED_STATE = {"held": "met", "coursework": "part", "in progress": "part", "next": "part", "target": "gap"}


def state_badge(state, label=None):
    """state is the CSS key; label overrides the visible text.

    The glyph is there so the state survives on paper and for a reader who
    cannot separate the three badge colours.
    """
    css = {"met": "met", "partial": "part", "part": "part", "gap": "gap"}[state]
    text = label or STATE_TEXT[css]
    return (f'<span class="state state-{css}">'
            f'<span class="glyph" aria-hidden="true">{STATE_GLYPH[css]}</span>'
            f'{esc(text)}</span>')


def readiness(matrix):
    met = sum(1 for r in matrix if r["state"] == "met")
    part = sum(1 for r in matrix if r["state"] == "partial")
    gap = sum(1 for r in matrix if r["state"] == "gap")
    total = len(matrix)
    return met, part, gap, total


def meter_html(matrix, arc=True):
    """The readiness of a role, drawn as an arc with a linear fallback.

    Both readings come from the same three counts, so the gauge can never
    disagree with the matrix it summarises. The arc normalises itself with
    pathLength, so the dash values are percentages and need no trigonometry.
    """
    met, part, gap, total = readiness(matrix)
    tm = 100.0 * met / total
    tp = 100.0 * part / total
    tg = 100.0 * gap / total
    label = f"Readiness: {met} of {total} requirements met, {part} partial, {gap} gap"

    gauge = ""
    if arc:
        d = "M8 56 A 52 52 0 0 1 112 56"
        gauge = f"""<div class="gauge-wrap">
<svg class="gauge-arc" viewBox="0 0 120 62" aria-hidden="true">
<path class="gauge-bg" pathLength="100" d="{d}"/>
<path class="gauge-met" pathLength="100" d="{d}" style="stroke-dasharray:{tm:.2f} {100-tm:.2f};stroke-dashoffset:0"/>
<path class="gauge-part" pathLength="100" d="{d}" style="stroke-dasharray:{tp:.2f} {100-tp:.2f};stroke-dashoffset:{-tm:.2f}"/>
<path class="gauge-gap" pathLength="100" d="{d}" style="stroke-dasharray:{tg:.2f} {100-tg:.2f};stroke-dashoffset:{-(tm+tp):.2f}"/>
</svg>
<div class="gauge-value"><b>{met}</b><span>of {total} met</span></div>
</div>"""

    return f'''<div class="meter" role="img" aria-label="{esc(label)}">
{gauge}
<div class="meter-side">
<div class="meter-track"><i class="m-met" style="width:{tm:.1f}%"></i><i class="m-part" style="width:{tp:.1f}%"></i><i class="m-gap" style="width:{tg:.1f}%"></i></div>
<div class="meter-legend"><span class="g"><b>{met}</b> met</span><span class="g"><b>{part}</b> partial</span><span class="g"><b>{gap}</b> gap</span></div>
</div>
</div>'''


def md_inline(text):
    """`code` and <em> passthrough, escaped otherwise."""
    out = []
    parts = str(text).split("`")
    for i, p in enumerate(parts):
        if i % 2:
            out.append(f"<code>{esc(p)}</code>")
        else:
            out.append(p)
    return "".join(out)


# --------------------------------------------------------------------------
# Home
# --------------------------------------------------------------------------

def render_home(machine):
    t = machine["totals"]
    hue = DOMAIN_HUES["programming"]

    # the telemetry: four figures on the bottom edge of the plate
    telemetry = f"""<div class="telemetry">
<div><span class="v">{fmt_count(t['files'])}</span><span class="k">files scanned</span></div>
<div><span class="v">{fmt_bytes(t['size'])}</span><span class="k">on disk</span></div>
<div><span class="v">{len(machine['domains'])}</span><span class="k">domains</span></div>
<div><span class="v">{sum(len(d['roots']) for d in machine['domains'])}</span><span class="k">root folders</span></div>
</div>"""

    # the legend: the vertical index of the twelve bodies
    legend_cells = []
    for d in machine["domains"]:
        legend_cells.append(
            f'<a href="{d["key"]}.html"><span class="dot bg--d-{d["key"]}"></span>'
            f'<span class="nm">{esc(d["label"])}</span><span class="ct">{fmt_count(d["files"])}</span></a>'
        )

    # the plate: a viewport with the field as the primary object
    plate = f"""<section class="plate-stage">
<div class="plate">
  <div class="plate-canvas">
    <canvas id="field" aria-hidden="true"></canvas>
  </div>
  <div class="plate-inner">
    <p class="eyebrow"><i class="tick"></i>Deep field index</p>
    <h1 class="plate-title">One machine.<br>Twelve <em>domains</em>.<br>Every file counted.</h1>
    <p class="plate-lede">This is not a bookmark list. It is a scan of the filesystem, rebuilt from the directory tree itself: what is here, how large it is, when it was last touched, and which domain each root belongs to. Every number below comes from the scan, and every claim in the career dossiers names a file that exists.</p>
    <div class="field-hint">hover isolates, click opens</div>
  </div>
  <div class="plate-legend">
    <div class="field-readout" id="field-readout">
      <span class="t">Deep field atlas</span>
      <dl>
        <dt>bodies</dt><dd>{len(machine['domains'])}</dd>
        <dt>shared roots</dt><dd id="field-edges">-</dd>
        <dt>scan date</dt><dd>{esc(machine['generated'][:10])}</dd>
      </dl>
      <div class="field-focus" id="field-focus">Hover a body to isolate it. This panel names its size, its roots and its shared folders. Click to open the domain.</div>
    </div>
    <nav class="field-legend" aria-label="Domain index">{''.join(legend_cells)}</nav>
  </div>
  {telemetry}
</div>
</section>"""

    # connective prose: how to read the site
    prose_cards = "".join(
        f'<div class="prose-card"><h3>{esc(h)}</h3><p>{esc(t)}</p></div>'
        for h, t in HOME_PROSE
    )
    howto = f"""<section class="band scroll-rise">
{band_head("How to read this map", "three short notes on the instruments")}
<div class="prose-grid">{prose_cards}</div>
</section>"""

    # canonical table
    rows = []
    for d in machine["domains"]:
        rows.append(f"""<tr>
<td class="nm"><a class="row-link" href="{d['key']}.html"><span class="dot bg--d-{d['key']}"></span>{esc(d['label'])}</a></td>
<td class="num">{fmt_count(d['files'])}</td>
<td class="num hide-xs">{fmt_count(d['size'])}</td>
<td class="num">{len(d['roots'])}</td>
<td class="hide-xs">{composition_bar(d.get('_entries', []))}</td>
<td class="num hide-xs">{fmt_count(len(d.get('_entries', [])))}</td>
</tr>""")
    table = f"""<section class="band scroll-rise">
{band_head("Domain index", "sortable on the domain index page")}
<table class="dtable">
<caption>Twelve technical domains on this machine, ranked by file count. The bar shows the composition of the browsable index for each domain. Open the domain page for the full explorer, its narrative and its career links.</caption>
<thead><tr><th>Domain</th><th class="num">Files</th><th class="num hide-xs">Bytes</th><th class="num">Roots</th><th class="hide-xs">Composition of index</th><th class="num hide-xs">Indexed</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
</section>"""

    recent = f"""<section class="band scroll-rise" data-mount="recent">
<div class="live-region"></div>
{recent_twin(machine)}
</section>"""

    operator = f"""<section class="band scroll-rise">
{band_head("The operator", "identity and credentials")}
<div class="two-col">
<div class="prose">
<p><strong>{esc(SITE_META['owner'])}</strong>, {esc(OPERATOR['role'])}. {esc(OPERATOR['programme'])}, {esc(OPERATOR['institution'])}. Second year, academic year 2026 and 2027.</p>
<p>Five verified credentials are held, one further credential was completed below its pass mark and is published as such, and one research proposal is drafted and unsubmitted. The full record, including the credential documents, is on the operator page.</p>
<p><a class="btn btn-primary" href="operator.html">The Operator</a> <a class="btn" href="vision.html">Vision 2030</a> <a class="btn" href="careers.html">Career Atlas</a> <a class="btn" href="methodology.html">Methodology</a></p>
</div>
<dl class="kv">
<dt>Scan date</dt><dd>{esc(machine['generated'][:10])}</dd>
<dt>Script</dt><dd><a href="methodology.html">scan.py</a>, {sum(len(d['roots']) for d in machine['domains'])} roots</dd>
<dt>Coverage</dt><dd>{fmt_count(t['files'])} files, {fmt_count(len(machine['domains']))} domains</dd>
<dt>Ships with</dt><dd>14 career dossiers, each with an evidence matrix</dd>
<dt>Prints</dt><dd>Every page is tested for PDF output</dd>
</dl>
</div>
</section>"""

    body = plate + howto + table + recent + operator
    return shell("The Field", "A deep field index of one machine: 12 domains, 209,873 files, 14 career dossiers, each grounded in real artefacts on disk.", "home", hue, body)


TYPE_COLOR_CSS = {
    "folder": "var(--hue)", "code": "var(--code)", "pdf": "var(--pdf)",
    "image": "var(--img)", "archive": "var(--arc)", "media": "var(--img)",
    "data": "var(--data)", "file": "var(--ink-4)",
}

# Maps each entry-type key to the background class that carries its colour, so
# presentational colour lives in stylesheet tokens and only data-driven
# geometry stays inline in the markup.
TYPE_BG_CLASS = {
    "folder": "hue", "code": "code", "pdf": "pdf", "image": "img",
    "archive": "arc", "media": "img", "data": "data", "file": "ink-4",
}


# --------------------------------------------------------------------------
# Domain index page
# --------------------------------------------------------------------------

def sort_th(label, key, cls=""):
    """A sortable column header. The table stays a plain table without JavaScript."""
    attr = f' class="{cls}"' if cls else ""
    return (f'<th{attr}><button type="button" class="sort-btn" data-sort-key="{key}">'
            f'<span>{esc(label)}</span><span class="sort-ind" aria-hidden="true"></span>'
            f'</button></th>')


def sort_values(*vals):
    return "|".join(str(v) for v in vals)


def spectral_ribbon(entries):
    """The composition of an index, drawn as a spectrum.

    The ribbon carries the same facts as the legend beside it: every kind that
    is present, in the same order, with its share. Segments narrower than a
    percent and a half are still emitted, so the shares always add to a
    hundred and the label never disagrees with the bar.
    """
    c, total = composition(entries)
    if not c:
        return ('<span class="spectral" role="img" aria-label="nothing indexed" '
                'data-label="nothing indexed"></span>')
    segs = []
    parts = []
    for k in TYPE_ORDER:
        if k not in c:
            continue
        pct = 100.0 * c[k] / total
        segs.append(
            f'<i class="spectral-seg bg--{TYPE_BG_CLASS[k]}" style="width:{pct:.2f}%"></i>'
        )
        parts.append(f"{k} {pct:.1f} percent")
    label = ", ".join(parts)
    return (f'<span class="spectral" role="img" aria-label="{esc(label)}" '
            f'data-label="{esc(label)}"><span class="spectral-track">'
            f'{"".join(segs)}</span></span>')


def composition_bar(entries):
    """The share of each entry type, as a spectral ribbon."""
    return spectral_ribbon(entries)


# The aligned legend is packed for the narrowest width at which it is shown,
# so a wider column only gains room between the labels. Every label is placed
# at a position that scales with the ribbon (a share of the width, with a
# fixed offset for the swatch), so the packing stays valid at every width the
# legend is shown at.
LEGEND_REF_PX = 480
LEGEND_CHAR_PX = 6.55
LEGEND_SW_PX = 12
LEGEND_GAP_PX = 10


def legend_items(entries):
    """The segments of a composition ribbon, in ribbon order."""
    c, total = composition(entries)
    items = []
    x = 0.0
    for k in TYPE_ORDER:
        if k not in c:
            continue
        pct = 100.0 * c[k] / total
        items.append({"k": k, "pct": pct, "x": x, "color": TYPE_COLOR_CSS[k]})
        x += pct
    return items


def aligned_legend(entries):
    """The legend under the domain page ribbon, aligned to the ribbon.

    A label is placed under the segment it names. It is placed at the start
    of its own segment when that fits, at the centre of the segment when the
    start would run into the previous label, and at the end of the segment
    when even the centre would. A segment too narrow to carry its own label
    is named in a second line under the ribbon instead, so no label ever
    overlaps another, no label is ever cut, and no segment is ever left
    unnamed.

    The flow legend carries the same information for a narrow screen and for
    paper, where an absolute legend would not survive the reflow.
    """
    items = legend_items(entries)
    if not items:
        return ""

    R = LEGEND_REF_PX
    placed = []
    aligned = []
    tail = []

    for it in items:
        w = LEGEND_SW_PX + len(it["k"]) * LEGEND_CHAR_PX
        start_pct = it["x"]
        end_pct = it["x"] + it["pct"]
        start = start_pct / 100.0 * R
        end = end_pct / 100.0 * R
        centre = (start + end) / 2.0
        candidates = (
            (start, f"{start_pct:.4f}%"),
            (centre - w / 2.0,
             f"calc({(start_pct + it['pct'] / 2.0):.4f}% - {w / 2.0:.1f}px)"),
            (end - w, f"calc({end_pct:.4f}% - {w:.1f}px)"),
        )
        chosen = None
        for left, expr in candidates:
            right = left + w
            if left < 0 or right > R:
                continue
            if any(not (right + LEGEND_GAP_PX <= pl or left >= pr + LEGEND_GAP_PX)
                   for pl, pr in placed):
                continue
            chosen = (left, expr, w)
            break
        if chosen is None:
            tail.append(it)
            continue
        left, expr, w = chosen
        placed.append((left, left + w))
        aligned.append((it, expr, w))

    if not aligned:
        return ""

    names = []
    pcts = []
    for it, expr, w in aligned:
        names.append(
            f'<span class="comp-item" style="left:{expr}">'
            f'<span class="sw bg--{TYPE_BG_CLASS[it["k"]]}"></span>'
            f'{esc(it["k"])}</span>')
        pcts.append(
            f'<span class="comp-pct" style="left:calc({expr} + {LEGEND_SW_PX}px)">'
            f'{it["pct"]:.1f}%</span>')

    tail_html = ""
    if tail:
        tail_items = "".join(
            f'<span class="comp-item"><span class="sw bg--{TYPE_BG_CLASS[it["k"]]}"></span>'
            f'{esc(it["k"])}<span class="p">{it["pct"]:.1f}%</span></span>'
            for it in tail
        )
        tail_html = (f'<div class="comp-legend comp-legend--tail">'
                     f'<span class="comp-key">remaining shares</span>'
                     f'{tail_items}</div>')

    flow_items = "".join(
        f'<span class="comp-item"><span class="sw bg--{TYPE_BG_CLASS[it["k"]]}"></span>'
        f'{esc(it["k"])}<span class="p">{it["pct"]:.1f}%</span></span>'
        for it in items
    )
    flow = f'<div class="comp-legend comp-legend--flow">{flow_items}</div>'

    return (f'<div class="comp-legend comp-legend--aligned">'
            f'{"".join(names)}{"".join(pcts)}</div>{tail_html}{flow}')


# --------------------------------------------------------------------------
# Static twins
#
# Every JavaScript rendered region has a twin written by the generator. The
# twin is what a reader without scripting sees, and what a printed page
# carries. The runtime hides it as soon as it renders the live region.
# --------------------------------------------------------------------------

def strata_twin(entries):
    """The years of a domain, with the number of entries in each."""
    years = {}
    for e in entries:
        m = e.get("m")
        if not m or m <= 0:
            continue
        y = time.gmtime(m).tm_year
        years[y] = years.get(y, 0) + 1
    if not years:
        return ('<div class="static-twin"><p class="muted">No dated entries in this '
                'domain.</p></div>')
    rows = "".join(
        f'<tr><td>{y}</td><td>{fmt_count(years[y])}</td></tr>'
        for y in sorted(years)
    )
    total = sum(years.values())
    return ('<div class="static-twin">'
            '<table class="twin-table"><thead><tr><th>Year</th><th>Entries</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
            f'<p class="comp-foot">{len(years)} years, {fmt_count(total)} dated entries.</p>'
            '</div>')


def explorer_twin(d):
    """The roots of a domain, with the path and the file count of each."""
    rows = "".join(
        f'<tr><td>{esc(r["name"])}</td><td class="path">{esc(r["rel"])}</td>'
        f'<td>{fmt_count(r["files"])}</td></tr>'
        for r in d["roots"]
    )
    return ('<div class="static-twin">'
            '<table class="twin-table"><thead><tr><th>Root</th><th>Path</th>'
            '<th>Files</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def recent_twin(machine):
    """The newest entries on the machine, across every domain."""
    dated = []
    for dom in machine["domains"]:
        for e in dom.get("_entries", []):
            m = e.get("m")
            if not m:
                continue
            p = e.get("p", "")
            parts = str(p).split("/")
            if any(seg.startswith(".") and len(seg) > 1 for seg in parts[:-1]):
                continue
            dated.append((m, dom, e))
    dated.sort(key=lambda x: -x[0])
    top = dated[:18]
    if not top:
        return ('<div class="static-twin"><p class="muted">No dated files in the '
                'index.</p></div>')
    rows = "".join(
        f'<li><span class="nm">{esc(e["n"])}</span>'
        f'<span class="ct">{fmt_bytes(e.get("s", 0))}</span>'
        f'<span class="pth">{esc(dom["label"])} · {esc(short(e["p"]))}</span></li>'
        for _, dom, e in top
    )
    return ('<div class="static-twin"><ul class="entry-list">'
            f'{rows}</ul></div>')


def render_domain_index(machine):
    hue = DOMAIN_HUES["programming"]
    head = f"""<section class="hero">
<h1 class="dossier-title">Domain Index</h1>
<p class="dossier-def">Every domain, every root folder it comes from, and every number the scan produced. This is the canonical table the field canvas on the home page renders as bodies; if JavaScript is unavailable, this table is the whole map.</p>
</section>"""

    # the twelve domains, with the composition of each browsable index
    dom_rows = []
    for d in machine["domains"]:
        dom_rows.append(f"""<tr data-sort-values="{esc(sort_values(d['label'], d['files'], d['size'], len(d['roots']), len(d.get('_entries', []))))}">
<td class="nm"><a class="row-link" href="{d['key']}.html"><span class="dot bg--d-{d['key']}"></span>{esc(d['label'])}</a></td>
<td class="num">{fmt_count(d['files'])}</td>
<td class="num hide-xs">{fmt_count(d['size'])}</td>
<td class="num">{len(d['roots'])}</td>
<td class="hide-xs">{composition_bar(d.get('_entries', []))}</td>
<td class="num hide-xs">{fmt_count(len(d.get('_entries', [])))}</td>
</tr>""")

    domains_table = f"""<section class="band">
{band_head("The twelve domains", "sortable, with the composition of each browsable index")}
<table class="dtable sortable" data-sortable>
<caption>Files, bytes and roots come from the filesystem scan. The bar shows the composition of the browsable index for that domain. Open a domain for its narrative, its artefacts and its file explorer.</caption>
<thead><tr>{sort_th('Domain', '0')}{sort_th('Files', '1', 'num')}{sort_th('Bytes', '2', 'num hide-xs')}{sort_th('Roots', '3', 'num')}{sort_th('Composition of index', '4', 'hide-xs')}{sort_th('Indexed', '5', 'num hide-xs')}</tr></thead>
<tbody>{''.join(dom_rows)}</tbody>
</table>
</section>"""

    rows = []
    for d in machine["domains"]:
        for r in d["roots"]:
            rows.append(f"""<tr data-sort-values="{esc(sort_values(d['label'], r['rel'], r['files'], r['size'], r['dirs'], len(r['items'])))}">
<td class="nm"><a class="row-link" href="{d['key']}.html"><span class="dot bg--d-{d['key']}"></span>{esc(d['label'])}</a></td>
<td class="path">{esc(r['rel'])}</td>
<td class="num">{fmt_count(r['files'])}</td>
<td class="num hide-xs">{fmt_count(r['size'])}</td>
<td class="num">{r['dirs']:,}</td>
<td class="num hide-xs">{fmt_count(len(r['items']))}</td>
</tr>""")

    total_files = sum(r["files"] for d in machine["domains"] for r in d["roots"])
    total_size = sum(r["size"] for d in machine["domains"] for r in d["roots"])
    total_dirs = sum(r["dirs"] for d in machine["domains"] for r in d["roots"])
    n_roots = sum(len(d["roots"]) for d in machine["domains"])

    roots_table = f"""<section class="band">
{band_head("All roots", f"{n_roots} roots across {len(machine['domains'])} domains, sortable")}
<table class="dtable sortable" data-sortable>
<caption>Files is a full recursive count of the root. Bytes is the total size. Dirs is the number of directories in the tree. Indexed is the number of entries this map browses for that root, which is capped and is not the file count.</caption>
<thead><tr>{sort_th('Domain', '0')}{sort_th('Root', '1')}{sort_th('Files', '2', 'num')}{sort_th('Bytes', '3', 'num hide-xs')}{sort_th('Dirs', '4', 'num')}{sort_th('Indexed', '5', 'num hide-xs')}</tr></thead>
<tbody>{''.join(rows)}</tbody>
<tfoot><tr>
<td class="num" colspan="2"><strong>{n_roots} roots</strong></td>
<td class="num"><strong>{fmt_count(total_files)}</strong></td>
<td class="num hide-xs"><strong>{fmt_count(total_size)}</strong></td>
<td class="num"><strong>{fmt_count(total_dirs)}</strong></td>
<td class="num hide-xs"></td>
</tr></tfoot>
</table>
</section>

<section class="band">
{band_head("Reading the numbers")}
<div class="grid-3">
<div><span class="num">Files</span><p>A full recursive count of every file in the root, including the ones the browse list does not show. A root can report 105,861 files and contribute 120 browsable rows.</p></div>
<div><span class="num">Indexed</span><p>The number of entries the explorer shows for that root, capped per root. The cap applies to browsing, never to the counts.</p></div>
<div><span class="num">Shared</span><p>Two domains share the GNS3 laboratory and both are right: the lab is used for network practicals and for security work, and the map says so.</p></div>
</div>
</section>"""

    body = head + domains_table + roots_table
    return shell("Domain Index", f"All 12 domains and {sum(len(d['roots']) for d in machine['domains'])} root folders on this machine, with file counts, byte totals and browse caps, from the filesystem scan.", "domains", hue, body)


# --------------------------------------------------------------------------
# Career hub
# --------------------------------------------------------------------------

def render_careers(machine):
    hue = DOMAIN_HUES["ai-ml"]

    all_states = []
    for r in ROLES:
        all_states.extend([row["state"] for row in r["matrix"]])
    met = all_states.count("met")
    part = all_states.count("partial")
    gap = all_states.count("gap")

    head = f"""<section class="hero">
<h1 class="dossier-title">Career Atlas</h1>
<p class="dossier-def">Fourteen role dossiers built from what is actually on this machine. Each one opens with a readiness meter computed from an evidence matrix, and every row of that matrix names a file that exists. Gaps are published next to strengths, because a dossier that hides them is a brochure.</p>
<div class="hero-meta">
<div><span class="v">{len(ROLES)}</span><span class="k">dossiers</span></div>
<div><span class="v">{len(all_states)}</span><span class="k">requirements</span></div>
<div><span class="v">{met}</span><span class="k">met</span></div>
<div><span class="v">{part}</span><span class="k">partial</span></div>
<div><span class="v">{gap}</span><span class="k">gap</span></div>
</div>
</section>"""

    # connective prose: how to read the atlas and its instruments
    prose_cards = "".join(
        f'<div class="prose-card"><h3>{esc(h)}</h3><p>{esc(t)}</p></div>'
        for h, t in CAREERS_PROSE
    )
    howto = f"""<section class="band scroll-rise">
{band_head("How to read this atlas", "three short notes on the instruments")}
<div class="prose-grid">{prose_cards}</div>
</section>"""

    def role_rows(slugs):
        out = []
        for slug in slugs:
            r = ROLES_BY_SLUG[slug]
            m, p, g, total = readiness(r["matrix"])
            dom_hue = DOMAIN_HUES[r["domain"]]
            # the readiness meter already carries met / partial / gap with its
            # own labels and swatches, so the table does not repeat the counts
            out.append(f"""<tr>
<td class="nm"><a class="row-link" href="career-{slug}.html"><span class="dot bg--d-{r['domain']}"></span>{esc(r['title'])}</a></td>
<td>{meter_html(r['matrix'], arc=False)}</td>
<td class="num">{total}</td>
</tr>""")
        return "".join(out)

    # the group instrument: one gauge over the requirement rows pooled across
    # the roles of the group, with the role count beside it
    def group_gauge(slugs):
        pooled = []
        for slug in slugs:
            pooled.extend(ROLES_BY_SLUG[slug]["matrix"])
        if not pooled:
            return ""
        m, p, g, total = readiness(pooled)
        return f"""<div class="group-instrument">
{meter_html(pooled)}
<div class="gi-note">{len(slugs)} roles · {total} requirements pooled across them</div>
</div>"""

    # group by path
    path_blocks = []
    for path in PATHS:
        slugs = [r["slug"] for r in ROLES if path["id"] in r["paths"]]
        if not slugs:
            continue
        path_blocks.append(f"""<section class="band scroll-rise">
{band_head(path["title"], path["thesis"])}
{group_gauge(slugs)}
<table class="dtable roletable">
<thead><tr><th>Role</th><th>Readiness</th><th class="num">Rows</th></tr></thead>
<tbody>{role_rows(slugs)}</tbody>
</table>
</section>""")

    other = [r["slug"] for r in ROLES if not r["paths"]]
    extra = f"""<section class="band scroll-rise">
{band_head("Outside the three declared paths", "real work on this machine that does not map to a single declared direction")}
{group_gauge(other)}
<table class="dtable roletable">
<thead><tr><th>Role</th><th>Readiness</th><th class="num">Rows</th></tr></thead>
<tbody>{role_rows(other)}</tbody>
</table>
<p class="dim mt-14">The three declared paths come from the internship applications plan in the Stage folder. Mobile, front-end and algorithmic trading are real on disk and belong to no single path, so they are listed separately rather than forced into one.</p>
</section>"""

    method = """<section class="band scroll-rise">
<div class="callout"><b>How to read a dossier.</b> The readiness meter is the count of matrix rows by state, computed at build time, so it cannot drift from the table beneath it. A <b>met</b> row names artefacts that exist on disk. A <b>partial</b> row names what exists and what is missing. A <b>gap</b> row states the absence plainly. The twelve week plan names a deliverable file for every checkpoint.</div>
</section>"""

    body = head + howto + "".join(path_blocks) + extra + method
    return shell("Career Atlas", "Fourteen career role dossiers with evidence matrices, readiness meters and twelve week plans, grounded in the real artefacts on this machine.", "careers", hue, body)


# --------------------------------------------------------------------------
# Career dossier
# --------------------------------------------------------------------------

def render_career(r):
    hue = DOMAIN_HUES[r["domain"]]
    met, part, gap, total = readiness(r["matrix"])

    head = f"""<section class="dossier-head">
{page_crumb([("Career Atlas", "careers.html"), (r["title"], None)])}
<h1 class="dossier-title">{esc(r['title'])}</h1>
<p class="dossier-def">{esc(r['definition'])}</p>
<div class="dossier-meta">
{meter_html(r['matrix'])}
<div class="cell"><span class="v">{total}</span><span class="k">requirements</span></div>
<div class="cell"><span class="v">{esc(r['domain'].replace('-', ' ').title())}</span><span class="k">hue source</span></div>
</div>
</section>"""

    state_key = f"""<div class="statekey">
<h3 class="micro">Reading the states</h3>
<ul>
<li><span class="g met">{STATE_GLYPH['met']}</span><b>met</b><span>the artefact named in the row exists on disk</span></li>
<li><span class="g part">{STATE_GLYPH['part']}</span><b>partial</b><span>part of it exists; the row names what is missing</span></li>
<li><span class="g gap">{STATE_GLYPH['gap']}</span><b>gap</b><span>the evidence is absent; the row names how to close it</span></li>
</ul>
</div>"""

    mission = "<section class=\"band scroll-rise\"><div class=\"two-col\"><div>" + \
        "<div class=\"prose\">" + "".join(f"<p>{md_inline(p)}</p>" for p in r["mission"]) + "</div>" + \
        state_key + "</div>" + \
        "<div><div class=\"prose\"><h3>The work on this machine</h3><ul class=\"ticks\">" + \
        "".join(f"<li><span>{md_inline(w)}</span></li>" for w in r["work"]) + \
        "</ul></div></div></div></section>"

    # evidence matrix
    rows = []
    for row in r["matrix"]:
        ev = row["evidence"]
        if ev:
            links = "<br>".join(
                f'<span class="path-ref">{path_html(p)}</span>' for p in ev
            )
        else:
            links = '<span class="muted">no artefact on this machine</span>'
        missing = esc(row["missing"]) if row["missing"] else '<span class="muted">nothing outstanding</span>'
        close = esc(row["close"]) if row["close"] else '<span class="muted">maintain</span>'
        rows.append(f"""<tr>
<td class="req">{esc(row['req'])}</td>
<td class="st">{state_badge(row['state'])}</td>
<td class="ev">{links}</td>
<td class="miss">{missing}</td>
<td class="close">{close}</td>
</tr>""")

    matrix = f"""<section class="band scroll-rise">
{band_head("Requirements and evidence", f"{total} rows, computed readiness {met} met / {part} partial / {gap} gap")}
<table class="matrix" data-ledger="true">
<thead><tr><th>Requirement</th><th>State</th><th>Evidence</th><th>What is missing</th><th>How to close it</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
</section>"""

    tc = "<ul class=\"artifact\">" + "".join(
        f'<li><span class="kind">tool</span><span class="path-ref">{esc(short(p))}</span></li>'
        for _, p in r["toolchain"]) + "</ul>"
    toolchain = f"""<section class="band scroll-rise">
{band_head("Toolchain", "what is installed or used, with the path that proves it")}
{tc}
</section>"""

    ledger = "<ol class=\"ledger\">" + "".join(
        f"<li><span class=\"node\"></span><span class=\"wk\">{esc(b['weeks'])}</span><h3>{esc(b['title'])}</h3>"
        f"<ul>{''.join(f'<li>{md_inline(a)}</li>' for a in b['actions'])}</ul>"
        f"<div class=\"ck\"><b>Checkpoint</b> {md_inline(b['checkpoint'])}</div></li>"
        for b in r["plan"]) + "</ol>"
    plan = f"""<section class="band scroll-rise">
{band_head("Twelve week progression", "every checkpoint names a deliverable")}
{ledger}
</section>"""

    cred_rows = []
    for c in sorted(r["credentials"], key=lambda x: CRED_RANK.get(x["state"], 9)):
        st = CRED_STATE[c["state"]]
        link = f'<span class="path-ref">{esc(short(c["file"]))}</span>' if c.get("file") else ""
        rung = c["state"].replace(" ", "-")
        cred_rows.append(f"""<tr>
<td class="req rung-{rung}">{esc(c['name'])}</td>
<td class="st">{state_badge(st, c['state'])}</td>
<td class="detail">{esc(c['detail'])}</td>
<td class="ev">{link}</td>
</tr>""")
    credentials = f"""<section class="band scroll-rise">
{band_head("Credential ladder", "held at the top, target at the bottom")}
<table class="matrix" data-ladder="true">
<thead><tr><th>Credential</th><th>State</th><th>Detail</th><th>Evidence</th></tr></thead>
<tbody>{''.join(cred_rows)}</tbody>
</table>
</section>"""

    qa = "<dl class=\"kv\">" + "".join(
        f"<dt>Q{i+1}</dt><dd><strong>{esc(q)}</strong><br>{esc(a)}</dd>"
        for i, (q, a) in enumerate(r["interview"])) + "</dl>"
    interview = f"""<section class="band scroll-rise">
{band_head("Interview surface", "what an interviewer would actually ask")}
{qa}
</section>"""

    rel = "".join(
        f'<a href="career-{s}.html"><span class="t">{esc(ROLES_BY_SLUG[s]["title"])}</span>'
        f'<span class="d">{esc(ROLES_BY_SLUG[s]["definition"])}</span></a>'
        for s in r["related"])
    related = f"""<section class="band">
{band_head("Related dossiers")}
<nav class="related">{rel}</nav>
</section>"""

    body = head + mission + matrix + toolchain + plan + credentials + interview + related
    return shell(r["title"], f"{r['definition']} Evidence matrix, readiness meter and a twelve week plan, grounded in the real artefacts on this machine.", f"career-{r['slug']}", hue, body)


# --------------------------------------------------------------------------
# Operator
# --------------------------------------------------------------------------

def render_operator():
    hue = DOMAIN_HUES["programming"]
    o = OPERATOR

    head = f"""<section class="dossier-head">
<h1 class="dossier-title">{esc(o['name'])}</h1>
<p class="dossier-def">{esc(o['role'])}. {esc(o['programme'])}, {esc(o['institution'])}. {esc(o['year'])}.</p>
<div class="dossier-meta">
<div class="cell"><span class="v">{esc(o['location'])}</span><span class="k">based in</span></div>
<div class="cell"><span class="v">{sum(1 for c in o['credentials'] if c['state'] == 'held')}</span><span class="k">credentials held</span></div>
<div class="cell"><span class="v">{len(o['delivered'])}</span><span class="k">projects delivered</span></div>
<div class="cell"><span class="v">{len(o['declared'])}</span><span class="k">paths declared</span></div>
</div>
</section>"""

    statement = "<section class=\"band\"><div class=\"two-col\"><div class=\"prose\">" + \
        "".join(f"<p>{md_inline(p)}</p>" for p in o["statement"]) + "</div><div>" + \
        "<h3 class=\"micro mb-12\">Contact</h3><dl class=\"kv\">" + \
        "".join(f"<dt>{esc(k)}</dt><dd><a href=\"{href}\">{esc(v)}</a></dd>" for k, v, href in o["contact"]) + \
        "</dl><h3 class=\"micro micro-gap\">Languages</h3><dl class=\"kv\">" + \
        "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in o["languages"]) + \
        "</dl></div></div></section>"

    cred_rows = "".join(f"""<tr>
<td class="req rung-{c['state'].replace(' ', '-')}">{esc(c['name'])}<br><span class="muted muted-sm">{esc(c['issuer'])}</span></td>
<td class="st">{state_badge(CRED_STATE[c['state']], c['state'])}</td>
<td class="detail">{esc(c['detail'])}</td>
<td class="ev"><span class="path-ref">{path_html(c['file'])}</span></td>
</tr>""" for c in sorted(o["credentials"], key=lambda x: CRED_RANK.get(x["state"], 9)))
    credentials = f"""<section class="band scroll-rise">
{band_head("Credentials", "every document opened and read before it was published")}
<table class="matrix" data-ladder="true">
<thead><tr><th>Credential</th><th>State</th><th>Detail</th><th>Evidence</th></tr></thead>
<tbody>{cred_rows}</tbody>
</table>
</section>"""

    delivered = "<ol class=\"pathlist\">" + "".join(
        f'<li><div><b>{esc(t)}</b><span>{md_inline(d)}</span>'
        f'<span class="path-evidence"><span class="path-ref">{esc(short(p))}</span></span></div></li>'
        for t, d, p in o["delivered"]) + "</ol>"
    projects = f"""<section class="band scroll-rise">
{band_head("Delivered work", "what actually exists, with the artefact that proves it")}
{delivered}
</section>"""

    # the dated chronology stays dated, and it says so
    timeline = "<ol class=\"ledger ledger-dated\">" + "".join(
        f"<li><span class=\"node\"></span><span class=\"wk\">{esc(y)}</span><div><b>{esc(t)}</b> "
        f'<span class="muted muted-md"> <span class="path-ref">{esc(short(p))}</span></span></div></li>'
        for y, t, p in o["timeline"]) + "</ol>"
    tl = f"""<section class="band scroll-rise">
{band_head("Timeline", "dated entries, newest first")}
{timeline}
</section>"""

    # the three declared paths stay undated: no date is invented for them
    declared = "<ol class=\"pathlist pathlist-undated\">" + "".join(
        f'<li><div><b>{esc(t)}</b><span>{esc(d)}</span>'
        f'<span class="path-evidence"><span class="path-ref">{esc(short(p))}</span></span></div></li>'
        for t, d, p in o["declared"]) + "</ol>"
    paths = f"""<section class="band scroll-rise">
{band_head("Three declared paths", "as written in the internship applications plan, with no dates attached")}
{declared}
<p class="mt-14"><a class="btn btn-primary" href="careers.html">Open the Career Atlas</a></p>
</section>"""

    body = head + statement + credentials + projects + timeline + paths
    return shell("The Operator", "Mafuleti Luwi: identity, verified credentials, delivered work and the three declared career paths, with every artefact on disk.", "operator", hue, body)


# --------------------------------------------------------------------------
# Methodology
# --------------------------------------------------------------------------

def render_methodology(machine):
    hue = DOMAIN_HUES["research"]
    t = machine["totals"]

    head = f"""<section class="hero">
<h1 class="dossier-title">Methodology</h1>
<p class="dossier-def">How this map was produced, what the scan does, what it does not cover, and how to regenerate it. The scan script and the roots table are in one file.</p>
<div class="hero-meta">
<div><span class="v">{esc(machine['generated'][:10])}</span><span class="k">scan date</span></div>
<div><span class="v">{len(machine['domains'])}</span><span class="k">domains</span></div>
<div><span class="v">{sum(len(d['roots']) for d in machine['domains'])}</span><span class="k">roots visited</span></div>
<div><span class="v">{fmt_count(t['files'])}</span><span class="k">files counted</span></div>
<div><span class="v">{fmt_count(t['size'])}</span><span class="k">bytes</span></div>
</div>
</section>"""

    intro = "<section class=\"band\"><div class=\"prose\">" + \
        "".join(f"<p>{md_inline(p)}</p>" for p in METHOD["intro"]) + "</div></section>"

    how = "<ol class=\"pathlist\">" + "".join(
        f"<li><div><b>{esc(k)}</b><span>{esc(v)}</span></div></li>" for k, v in METHOD["how"]) + "</ol>"
    how_block = f"""<section class="band">
{band_head("What the scan does")}
{how}
</section>"""

    # roots table: an index column and a proportional hairline for the share
    all_roots = []
    for d in machine["domains"]:
        for r in d["roots"]:
            all_roots.append((d, r))
    max_root_size = max([r["size"] for _, r in all_roots] + [1])
    rows = []
    for i, (d, r) in enumerate(all_roots, 1):
        pct = 100.0 * r["size"] / max_root_size
        rows.append(f"""<tr>
<td class="idx">{i:02d}</td>
<td class="nm">{esc(d['label'])}</td>
<td class="path">{esc(r['rel'])}</td>
<td class="num">{fmt_count(r['files'])}</td>
<td class="num hide-xs">{fmt_count(r['size'])}</td>
<td class="share hide-xs"><i style="width:{pct:.2f}%"></i></td>
</tr>""")
    roots = f"""<section class="band scroll-rise">
{band_head("Roots visited", f"{sum(len(d['roots']) for d in machine['domains'])} roots in scan order")}
<table class="dtable dtable-ledger">
<thead><tr><th class="idx-head">#</th><th>Domain</th><th>Root</th><th class="num">Files</th><th class="num hide-xs">Bytes</th><th class="hide-xs">Share</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
</section>"""

    limits = "<ul class=\"ticks\">" + "".join(
        f"<li><span><b>{esc(k)}</b> {esc(v)}</span></li>" for k, v in METHOD["limits"]) + "</ul>"
    limits_block = f"""<section class="band">
{band_head("Limits, stated plainly")}
{limits}
</section>"""

    cmds = "<dl class=\"kv\">" + "".join(
        f"<dt>{esc(k)}</dt><dd><code>{esc(v)}</code></dd>" for k, v in METHOD["commands"]) + "</dl>"
    cmds_block = f"""<section class="band">
{band_head("Regenerating")}
<div class="callout">The scan script lives in the site directory and takes the output path as its only argument. It writes one JavaScript file as a JSON assignment, which is why the site has no build step and no network dependency. After regenerating <code>data.js</code>, run the page generator to rebuild the HTML.</div>
<p class="mt-16">{cmds}</p>
</section>"""

    body = head + intro + how_block + roots + limits_block + cmds_block
    return shell("Methodology", "How the Machine Map was produced: scan roots, depth and entry caps, known limits, and the regeneration commands.", "methodology", hue, body)


# --------------------------------------------------------------------------
# Vision 2030 page
# --------------------------------------------------------------------------


def render_vision():
    hue = DOMAIN_HUES["research"]
    v = VISION

    head = f"""<section class="hero">
<div class="hero-bloom" aria-hidden="true"></div>
<p class="eyebrow"><i class="tick"></i>Vision 2030</p>
<h1 class="hero-title">Research Path</h1>
<p class="hero-lede">{esc(v['lede'])}</p>
<div class="hero-meta">
<div><span class="v">Edge AI</span><span class="k">spine</span></div>
<div><span class="v">2</span><span class="k">bridges</span></div>
<div><span class="v">4</span><span class="k">phases</span></div>
<div><span class="v">2030</span><span class="k">horizon</span></div>
</div>
</section>"""

    north = f"""<section class="band scroll-rise">
{band_head("The direction")}
<div class="prose">
<p>{esc(v['north_star'])}</p>
<p><b>Spine:</b> {esc(v['spine'])}. <b>Bridges:</b> {esc(v['bridges'])}.</p>
{''.join(f'<p>{esc(p)}</p>' for p in v['why'])}
</div>
</section>"""

    rows = "".join(
        f'<tr><td class="req">{esc(mt)}</td><td class="ev">{esc(pred)}</td>'
        f'<td class="close">{esc(meaning)}</td></tr>'
        for mt, pred, meaning in v["megatrends"]
    )
    trends = f"""<section class="band scroll-rise">
{band_head("IEEE MegaTrends 2030 signals", "why this research identity is externally grounded")}
<div class="prose"><p>{esc(v['megatrends_intro'])}</p></div>
<table class="matrix">
<thead><tr><th>Megatrend</th><th>IEEE prediction</th><th>What it means for this path</th></tr></thead>
<tbody>{rows}</tbody>
</table>
</section>"""

    tree_html = decision_tree_shell(VISION_TREE, "vision")
    tree_block = f"""<section class="band scroll-rise">
{band_head("Research decision tree", "branch by prerequisite, mark progress locally in the browser")}
{tree_html}
</section>"""

    phase_items = "".join(
        f'<li><div><b>{esc(title)}</b><span>{esc(text)}</span></div></li>'
        for title, text in v["phases"]
    )
    phases = f"""<section class="band scroll-rise">
{band_head("Phase plan")}
<ol class="pathlist">{phase_items}</ol>
</section>"""

    kpi_rows = "".join(
        f'<tr><td class="req">{esc(year)}</td><td class="ev">{esc(target)}</td></tr>'
        for year, target in v["kpis"]
    )
    kpis = f"""<section class="band scroll-rise">
{band_head("Yearly scorecard", "one verifiable thing a year is the non-negotiable")}
<table class="matrix">
<thead><tr><th>Year</th><th>Target</th></tr></thead>
<tbody>{kpi_rows}</tbody>
</table>
</section>"""

    links = "".join(
        f'<a href="{esc(url)}" target="_blank" rel="noopener">'
        f'<span class="t">{esc(label)}</span><span class="d">{esc(url.replace("https://", ""))}</span></a>'
        for label, url in v["links"]
    )
    links_block = f"""<section class="band scroll-rise">
{band_head("Public evidence and links")}
<nav class="related">{links}</nav>
</section>"""

    body = head + north + trends + tree_block + phases + kpis + links_block
    return shell(
        "Vision 2030: Research Path",
        "The research identity, IEEE MegaTrends 2030 signals, four-phase plan and branching research decision tree for a PhD in trustworthy, energy-efficient edge AI.",
        "vision", hue, body)


# --------------------------------------------------------------------------
# Domain page
# --------------------------------------------------------------------------


def _tree_titles(node, out):
    """Map every node id in a tree to its title."""
    out[node["id"]] = node["title"]
    for child in node.get("children") or []:
        _tree_titles(child, out)
    return out


def _tree_order(node, depth, out):
    """Flatten a tree in document order with each node's depth."""
    out.append((node, depth))
    for child in node.get("children") or []:
        _tree_order(child, depth + 1, out)
    return out


def render_decision_tree(node, titles=None, depth=0):
    """Render one decision-tree node (and its children) as flowchart HTML.

    Connecting lines are pure CSS: `.dt-branch` draws the vertical line down
    from a branch node and the horizontal line into each child. Every node
    carries its prerequisite titles as visible copy, so the locked state is
    explained even before JavaScript runs.
    """
    if titles is None:
        titles = _tree_titles(node, {})
    children = node.get("children") or []
    has_children = bool(children)

    # badges on the node
    badges = []
    if node.get("hours"):
        badges.append(f'<span class="dt-badge dt-hours">{node["hours"]}h</span>')
    if node.get("difficulty"):
        badges.append(f'<span class="dt-badge dt-diff">{node["difficulty"]}/5</span>')
    if node.get("career"):
        if has_children:
            badges.append(f'<span class="dt-badge dt-career">{node["career"]}</span>')
        else:
            badges.append(
                f'<a class="dt-badge dt-career" href="career-{esc(node["career"])}.html">'
                f'{node["career"]}</a>'
            )
    badge_html = "".join(badges)

    # prerequisite names are spelled out next to the node
    req_names = [titles.get(p, p) for p in (node.get("prereqs") or [])]
    req_label = ("After: " + ", ".join(req_names)) if req_names else "Ready to start"

    # evidence link: local paths are made relative to the site, public URLs
    # are linked directly
    evidence = ""
    if node.get("evidence"):
        ev = node["evidence"]
        if ev.startswith(("http://", "https://")):
            label = node.get("evidence_label") or ev.replace("https://", "").rstrip("/")
            evidence = (f'<a class="dt-evidence" href="{esc(ev)}" target="_blank" '
                        f'rel="noopener">{esc(label)}</a>')
        else:
            evidence = (f'<span class="dt-evidence">'
                        f'{esc(short(ev))}</span>')

    desc = (f'<p class="dt-desc">{esc(node["description"])}</p>'
            if node.get("description") else "")

    # the node card itself
    node_html = (
        f'<div class="dt-node" data-node-id="{esc(node["id"])}"'
        f' data-prereqs="{esc(",".join(node.get("prereqs") or []))}"'
        f' data-career="{esc(node.get("career") or "")}"'
        f' data-depth="{depth}"'
        f' data-req-label="{esc(req_label)}"'
        f' role="treeitem" tabindex="0" aria-expanded="false">'
        f'<div class="dt-node-card">'
        f'<div class="dt-node-head">'
        f'<span class="dt-title">{esc(node["title"])}</span>'
        f'{badge_html}'
        f'</div>'
        f'{desc}'
        f'<div class="dt-node-foot">'
        f'<span class="dt-status">{esc(req_label)}</span>'
        f'{evidence}'
        f'</div>'
        f'</div>'
        f'</div>'
    )

    if not has_children:
        return node_html

    # children: vertical branch line + horizontal connector into each child
    child_html = "".join(render_decision_tree(c, titles, depth + 1) for c in children)
    return (
        f'<div class="dt-branch" role="none">{node_html}{child_html}</div>'
    )


def decision_tree_shell(tree, key, careers=None):
    """The decision tree as an instrument: a status/readout column beside the
    path, plus an optional inline goal chooser. Nothing here blocks the tree."""
    ordered = _tree_order(tree, 0, [])
    total = len(ordered)
    first_ready = next(
        (n["title"] for n, _ in ordered if not n.get("prereqs")),
        ordered[0][0]["title"] if ordered else "",
    )

    setup = ""
    if careers:
        career_choices = "".join(
            f'<button type="button" class="dt-choice{" on" if i == 0 else ""}" '
            f'data-value="{esc(s)}" aria-pressed="{"true" if i == 0 else "false"}">'
            f'{esc(ROLES_BY_SLUG[s]["title"])}</button>'
            for i, s in enumerate(careers)
        )
        level_choices = "".join(
            f'<button type="button" class="dt-choice{" on" if i == 0 else ""}" '
            f'data-value="{esc(v)}" aria-pressed="{"true" if i == 0 else "false"}">'
            f'{esc(label)}</button>'
            for i, (v, label) in enumerate((
                ("beginner", "Beginner"),
                ("intermediate", "Intermediate"),
                ("advanced", "Advanced"),
            ))
        )
        setup = f"""<div class="dt-setup" data-dt-setup hidden>
<p class="dt-side-label">Tune this path</p>
<p class="dt-setup-copy">Optional. Pick a direction to highlight matching outcomes.</p>
<div class="dt-setup-group" data-dt-group="career">
<span class="dt-side-label">Direction</span>
<div class="dt-choice-row">{career_choices}</div>
</div>
<div class="dt-setup-group" data-dt-group="level">
<span class="dt-side-label">Level</span>
<div class="dt-choice-row">{level_choices}</div>
</div>
<div class="dt-setup-foot">
<button type="button" class="btn btn-primary" data-dt-apply>Apply</button>
<button type="button" class="btn" data-dt-skip>Skip</button>
</div>
</div>"""

    return f"""<div class="dt-shell" data-dt-key="{esc(key)}">
<aside class="dt-side">
<p class="dt-side-label">Progress</p>
<p class="dt-progress"><b data-dt-done>0</b><span>of {total} nodes</span></p>
<div class="dt-meter" role="progressbar" aria-label="Learning path progress" aria-valuemin="0" aria-valuemax="{total}" aria-valuenow="0" data-dt-meter><i></i></div>
<div class="dt-next"><span class="dt-side-label">Next up</span><span class="dt-next-title" data-dt-next>{esc(first_ready)}</span></div>
<div class="dt-goal-line" data-dt-goal-line hidden><span class="dt-side-label">Your goal</span><span data-dt-goal-text></span></div>
{setup}
<ul class="dt-legend">
<li><i class="dt-mark dt-mark-ready" aria-hidden="true"></i>Ready</li>
<li><i class="dt-mark dt-mark-done" aria-hidden="true"></i>Done</li>
<li><i class="dt-mark dt-mark-wait" aria-hidden="true"></i>Needs prerequisites</li>
</ul>
<p class="dt-note">Click a node to mark it done. Progress stays in this browser.</p>
<div class="dt-side-actions">
<button type="button" class="dt-linkbtn" data-dt-goal-edit hidden>Change goal</button>
<button type="button" class="dt-linkbtn" data-dt-reset hidden>Reset progress</button>
</div>
</aside>
<div class="dt-glass" role="tree" aria-label="Learning decision tree">{render_decision_tree(tree)}</div>
</div>"""


def render_domain(dkey, machine):
    d = next(x for x in machine["domains"] if x["key"] == dkey)
    hue = DOMAIN_HUES[dkey]
    nd = DOMAINS[dkey]

    head = f"""<section class="hero">
<div class="hero-bloom" aria-hidden="true"></div>
<p class="eyebrow"><i class="tick"></i>Domain</p>
<h1 class="hero-title">{esc(d['label'])}</h1>
<p class="hero-lede">{esc(d['blurb'])}</p>
<div class="hero-meta">
<div><span class="v">{fmt_count(d['files'])}</span><span class="k">files</span></div>
<div><span class="v">{fmt_bytes(d['size'])}</span><span class="k">on disk</span></div>
<div><span class="v">{len(d['roots'])}</span><span class="k">roots</span></div>
<div><span class="v">{fmt_count(d['items'])}</span><span class="k">browsable</span></div>
</div>
</section>"""

    narrative = "".join(f"<p>{md_inline(p)}</p>" for p in nd["narrative"])

    # composition
    c, total = composition(d.get("_entries", []))
    comp = f"""<div class="composition">
<div class="comp-head">{icon('spectral')} Composition of the browsable index</div>
{spectral_ribbon(d.get("_entries", []))}
{aligned_legend(d.get("_entries", []))}
<div class="comp-foot">Composition of the {fmt_count(total)} browsable entries for this domain. The {fmt_count(d['files'])} file count is a full recursive scan and is not capped.</div>
</div>"""

    # the sidebar instrument: where the weight of the domain actually sits
    roots_sorted = sorted(d["roots"], key=lambda r: r["size"], reverse=True)
    max_size = max([r["size"] for r in roots_sorted] + [1])
    root_rows = []
    for r in roots_sorted[:4]:
        pct = 100.0 * r["size"] / max_size
        root_rows.append(
            f'<li><span class="nm">{esc(r["name"])}</span>'
            f'<span class="ct">{fmt_bytes(r["size"])}</span>'
            f'<span class="bar"><i style="width:{pct:.2f}%"></i></span>'
            f'<span class="sub">{fmt_count(r["files"])} files · {fmt_count(len(r["items"]))} browsable</span></li>'
        )
    more_roots = len(roots_sorted) - len(root_rows)
    if more_roots > 0:
        roots_note = (f"{len(roots_sorted)} roots feed this domain. The {len(root_rows)} heaviest are "
                      f"listed here; the explorer carries the rest.")
    else:
        roots_note = f"{len(roots_sorted)} roots feed this domain. The explorer carries every browsable entry."
    roots_panel = f"""<div class="weight">
<h3 class="micro">{icon('layers')} Roots by weight</h3>
<ul class="weight-list">{''.join(root_rows)}</ul>
<p class="weight-foot">{roots_note}</p>
</div>"""

    # the heaviest browsable entries in the domain
    heavy = sorted(d.get("_entries", []), key=lambda e: e.get("s", 0), reverse=True)[:4]
    heavy_rows = []
    for e in heavy:
        label = "folder" if e.get("d") else "file"
        heavy_rows.append(
            f'<li><span class="nm">{esc(e["n"])}</span>'
            f'<span class="ct">{fmt_bytes(e.get("s", 0))}</span>'
            f'<span class="pth">{path_html(e["p"])} · {label}</span></li>'
        )
    heavy_panel = f"""<div class="weight">
<h3 class="micro">{icon('gauge')} Heaviest entries</h3>
<ul class="entry-list">{''.join(heavy_rows)}</ul>
<p class="weight-foot">The {len(heavy)} largest browsable entries, by size on disk.</p>
</div>"""

    narrative_block = f"""<section class="band scroll-rise">
{band_head("What this domain is")}
<div class="two-col">
<div class="prose">{narrative}</div>
<div class="domain-aside">{comp}{heavy_panel}</div>
</div>
</section>"""

    highlights = "<ul class=\"artifact\">" + "".join(
        f'<li><span class="kind">evidence</span><span class="path-ref">{esc(short(p))}</span> <span class="muted">· {esc(t)}</span></li>'
        for t, p in nd["highlights"]) + "</ul>"
    # the roots sit beside the highlights: both are lists of folders on this
    # machine, and neither deserves a band of its own
    highlights_block = f"""<section class="band scroll-rise">
{band_head("Artefact highlights", "the paths that matter most here, and the root folders by size")}
<div class="two-col">
<div>{highlights}</div>
{roots_panel}
</div>
</section>"""

    path = "<ol class=\"pathlist\">" + "".join(
        f'<li><div><b>{esc(t)}</b><span>{esc(d2)}</span>'
        f'<span class="path-evidence"><span class="path-ref">{esc(short(p))}</span></span></div></li>'
        for t, d2, p in nd["learning_path"]) + "</ol>"
    path_block = f"""<section class="band scroll-rise">
{band_head("Learning path", "ordered against the real material on disk")}
{path}
</section>"""

    # decision tree: branching learning path with flowchart connecting lines
    tree = nd.get("decision_tree")
    if tree:
        tree_html = decision_tree_shell(tree, dkey, nd["careers"])
        tree_block = f"""<section class="band scroll-rise">
{band_head("Learning decision tree", "branch by prerequisite, career outcome at each leaf")}
{tree_html}
</section>"""
    else:
        tree_block = ""

    strata = f"""<section class="band scroll-rise" data-mount="strata">
<div class="live-region">
<div class="strata-head">
<span class="band-label">Deep time strata</span>
<span class="strata-legend" id="strata-legend"></span>
</div>
<div class="strata-track" id="strata-track" role="group" aria-label="Filter entries by modification time period"></div>
<div class="strata-axis" id="strata-axis"></div>
</div>
{strata_twin(d.get("_entries", []))}
</section>"""

    careers = "".join(
        f'<a href="career-{s}.html"><span class="t">{esc(ROLES_BY_SLUG[s]["title"])}</span>'
        f'<span class="d">{esc(ROLES_BY_SLUG[s]["definition"])}</span></a>'
        for s in nd["careers"])
    careers_block = f"""<section class="band scroll-rise">
{band_head("Where this leads")}
<nav class="related">{careers}</nav>
</section>"""

    explorer = f"""<section class="band scroll-rise" data-mount="explorer">
{band_head("File explorer", "every browsable entry, by root")}
<div class="live-region">
<div class="panel-head"><span class="t">Live explorer</span><span class="n" id="ex-count"></span></div>
</div>
{explorer_twin(d)}
</section>"""

    # wrap each domain section in a window-pane for the year-4000 instrument look
    def pane(content):
        return f'<div class="window-pane">{content}</div>'

    divider = '<div class="pane-divider"></div>'

    body = head + pane(narrative_block) + divider + pane(highlights_block) + divider + pane(path_block) + divider + pane(tree_block) + divider + pane(strata) + divider + pane(careers_block) + divider + pane(explorer)
    return shell(d["label"], f"{d['blurb']} {fmt_count(d['files'])} files, {len(d['roots'])} roots, with narrative, highlights, learning path and career links.", dkey, hue, body)


# --------------------------------------------------------------------------
# Site index for the command palette
# --------------------------------------------------------------------------

def render_site_index(machine):
    pages = []
    for p in PAGE_REGISTRY:
        pages.append(p)
    for r in ROLES:
        pages.append({
            "href": f"career-{r['slug']}.html",
            "label": r["title"],
            "group": "Career dossiers",
            "note": r["definition"],
            "domain": r["domain"],
        })
    labels = {d["key"]: d for d in machine["domains"]}
    for dkey, d in DOMAINS.items():
        md = labels.get(dkey, {})
        pages.append({
            "href": f"{dkey}.html",
            "label": md.get("label", dkey),
            "group": "Domains",
            "note": md.get("blurb", ""),
            "domain": dkey,
        })
    return "window.SITE_PAGES = " + json.dumps(pages, ensure_ascii=False, indent=1) + ";\n"


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main():
    check_only = "--check" in sys.argv
    errors = validate()
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("validation passed")

    machine = load_machine()
    # attach raw entries for composition
    for d in machine["domains"]:
        d["_entries"] = []
        for r in d["roots"]:
            d["_entries"].extend(r["items"])

    jobs = [("index.html", render_home(machine)),
            ("domains.html", render_domain_index(machine)),
            ("careers.html", render_careers(machine)),
            ("operator.html", render_operator()),
            ("methodology.html", render_methodology(machine)),
            ("vision.html", render_vision())]
    for r in ROLES:
        jobs.append((f"career-{r['slug']}.html", render_career(r)))
    for dkey in DOMAINS:
        jobs.append((f"{dkey}.html", render_domain(dkey, machine)))

    index_js = render_site_index(machine)

    if check_only:
        # the published files must match what the content would produce now
        stale = []
        for fname, html_str in jobs + [("site-index.js", index_js)]:
            path = os.path.join(SITE_DIR, fname)
            if not os.path.exists(path):
                stale.append(f"{fname}: missing")
                continue
            with open(path, encoding="utf-8") as fh:
                if fh.read() != html_str:
                    stale.append(f"{fname}: published output differs from the content")
        print(f"checked {len(jobs)} pages and site-index.js")
        if stale:
            print("STALE:")
            for s in stale:
                print("  -", s)
            sys.exit(1)
        print("published output matches the content")
        return

    for fname, html_str in jobs:
        path = os.path.join(SITE_DIR, fname)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(html_str)
        print(f"  wrote {fname}  {len(html_str):>7,} bytes")

    with open(os.path.join(SITE_DIR, "site-index.js"), "w", encoding="utf-8") as fh:
        fh.write(index_js)
    print("  wrote site-index.js")
    print(f"done: {len(jobs)} pages + site-index.js")


if __name__ == "__main__":
    main()
