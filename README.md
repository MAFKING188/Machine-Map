# Machine Map

A deep field index of one machine, organised by technical domain. Static HTML, CSS and
JavaScript. No build step for the reader, no server, no network dependency. Open
`index.html` in a browser and it works, including from `file://`.

## Quick start

```bash
cd /home/mafuleti/STCEJORP/machine-map
# Open the landing page in your browser:
open index.html   # macOS
# or: xdg-open index.html  # Linux
# or: start index.html     # Windows
```

Every machine total on the site comes from a filesystem scan (`data.js`). Every project
figure and every credential comes from a named file on disk that was opened and read.
Gaps are published next to strengths.

Version: v1.1.0 (production)

## The map

| Section | Pages | What it holds |
| --- | --- | --- |
| The field | `index.html` | The landing plate: the field canvas as the primary object, the canonical domain table, the recently touched list, the operator strip |
| Domain index | `domains.html` | Two sortable tables: the twelve domains with the composition of each browsable index, and all fifty two root folders with file counts, byte totals, directory counts and browse caps |
| Career atlas | `careers.html` | Fourteen role dossiers grouped by the three declared paths, each with a readiness arc computed from its evidence matrix, and one pooled gauge per group |
| The operator | `operator.html` | Identity, verified credentials, delivered work, the timeline and the three declared paths |
| Methodology | `methodology.html` | What the scan does, every root it visited, the known limits and the regeneration commands |
| Domains | `programming.html`, `blockchain.html`, `cybersecurity.html`, `ai-ml.html`, `devops.html`, `mobile-dev.html`, `web-dev.html`, `linux-os.html`, `networking.html`, `data-sql.html`, `research.html`, `projects.html` | One page per domain: authored narrative, artefact highlights, learning path, deep time strata, career links, file explorer |
| Career dossiers | `career-ai-ml.html`, `career-computer-vision.html`, `career-cybersecurity.html`, `career-network-engineer.html`, `career-devops.html`, `career-backend.html`, `career-mobile.html`, `career-frontend.html`, `career-linux-systems.html`, `career-data.html`, `career-blockchain.html`, `career-research.html`, `career-embedded.html`, `career-quant-trading.html` | Mission, work on this machine, requirements and evidence matrix, toolchain, twelve week progression, credential ladder, interview surface, related dossiers |

Thirty one pages in total.

## Design system

The site is an instrument, not a publication. Every page is a lit surface carrying a
readout: one accent light source, hairline structure, hierarchy carried by luminance
rather than by card borders and heavy shadows, and numbers set in a monospace face so
they can be compared by eye.

### Material

- **Token layer.** One `:root` block holds the surface ladder, the ink ladder, the hairline
  ladder, the semantic colours, the domain spectrum, the type scale, the motion durations
  and the elevation ladder. The light theme redeclares the same names with its own values.
- **Light.** `--lit-1` and `--lit-2` are the lit and shadowed ends of a surface. `--edge-lit`
  is the hairline at the top of a lit face, `--edge-dim` the one at the bottom.
- **Elevation.** `--elev-1`, `--elev-2` and `--elev-3` are one pixel inner lights plus a
  long, soft shadow. Nothing else casts a shadow.
- **One accent per page.** The accent comes from the domain spectrum, which lives in the
  stylesheet as twelve `--d-<key>` custom properties. The generator, the stylesheet and the
  runtime all read the same tokens, and a drift check keeps the generator's table and the
  stylesheet's table in step.
- **Type.** Space Grotesk at display scale, Inter for prose at a 68ch measure, JetBrains
  Mono for every number, label and path. The floor is 0.68rem; nothing goes below it. The
  display scale is `--t-d1` for the landing title, `--t-d2` for a domain title and
  `--t-dos` for a dossier title, so each archetype carries its own weight without one
  archetype's title breaking another.

### Primitives

| Primitive | What it is |
| --- | --- |
| `.atmos` | The fixed page atmosphere: the bloom, the coordinate grid and the grain, in the page hue, never carrying meaning |
| `.plate` | A lit surface: a gradient from `--lit-1` to `--lit-2`, a one pixel lit top edge, a shadowed bottom edge, and a pointer light that follows the cursor |
| `.hero-bloom` | The one light source behind a domain title |
| `.eyebrow` and `.tick` | The section marker: a lit rule and a micro label |
| `.icon` | The inline SVG rule, 16 pixels, `currentColor`, drawn on one grid |
| `.band-label` | The label every band carries, with a light that sweeps across it on entry |

### The four instruments

| Instrument | Where | What it reads |
| --- | --- | --- |
| **The field** | The landing plate | Twelve bodies on four rings, each disc sized by file count and each halo by bytes on disk, turning at 0.02 radians per second |
| **The spectral ribbon** | The landing table, the domain index table, the domain instrument column | The composition of a browsable index by file kind, as a segmented ribbon with a matching legend |
| **The readiness arc** | Every dossier header, and the four group gauges on the atlas | A 180 degree arc split three ways for met, partial and gap, with the met count at the centre, falling back to a linear track on a phone |
| **The strata timeline** | Every domain page | One equal slot per calendar year, a bar as tall as that year's share of the busiest year, a playhead on the selected year and a count above every bar |

Every instrument is computed from the same numbers as the table it summarises, and the QA
suite reads the three dash lengths out of the DOM and checks them against the row counts.
An instrument that disagrees with its own evidence is a defect, not a style.

#### The aligned legend

On a domain page the ribbon is wide enough to carry its own legend. The generator packs
the legend for the narrowest ribbon it is shown at (480 pixels) and places every name
under the segment it names: at the start of the segment, at its centre when the start
would run into the previous name, or at its end when even the centre would. A segment too
narrow to carry a name is called out in a second line under the ribbon, in ribbon order,
so no name ever overlaps another and no segment is ever left unnamed. The positions are
shares of the ribbon, so the packing holds at every width. Below 480 pixels, or on paper,
the flow legend takes over and the same information is carried as a list.

#### The learning decision tree

Every domain page carries a branching decision tree beside its linear learning path. The
tree is authored as nested data in `build/domains.py` (one `decision_tree` key per
domain). Each node carries a title, description, evidence link on disk, optional
estimated hours and difficulty, and optional prerequisite node ids. Leaf nodes carry a
career outcome that links to the matching `career-<slug>.html` dossier.

On the page the tree renders as a flowchart with CSS connecting lines — no JavaScript is
needed to read it. With JavaScript, a one-time setup wizard asks the reader's career
goal and experience level, then biases which branches start unlocked. Readers mark nodes
complete; progress is stored in `localStorage` per domain and persists across reloads.
Locked nodes (prerequisites not yet done) are dimmed and cannot be advanced. On the
career atlas (`careers.html`), each role row shows done / not-done status aggregated
from all domain trees, so a reader can see at a glance which dossiers they have worked
toward.


### Motion

Six motions, all disabled under `prefers-reduced-motion`: the field drift, the band
reveal, the light sweep across a band label, the pointer light on a plate, the hover
isolation on the field, and the control transitions. Durations are `--dur-1` (140ms),
`--dur-2` (240ms) and `--dur-3` (620ms), plus `--dur-4` (900ms) and `--dur-5` (1200ms)
for the slower ambient motions. Nothing loops except the field drift, which drifts the
plate bloom in an unpredictable, never-quite-periodic pattern. Band headings pulse
gently, the hero bloom wanders slightly, and a light shimmer sweeps the plate inner edge.
Nothing exceeds 620ms except the field drift, and the field draws once and holds when
the reader asks for reduced motion.


### The light theme

The light theme is a designed theme, not an inverted dark theme. It carries its own
elevation ladder, its own edge colours, its own twelve domain hues at a weight that
clears the contrast floor on white, and its own field ink: on paper the halo reads as ink
spreading, not as light. The bloom is a warm wash, never a stain.

## Interaction

| Key | Action |
| --- | --- |
| `Ctrl K` / `Cmd K` | Command palette: pages, domains, dossiers, folders and files |
| `/` | Focus the explorer filter on a domain page |
| `?` | Keyboard shortcuts |
| `Alt` + arrows | Previous or next page inside the current section |
| `Esc` | Close the palette, the menu or the shortcut sheet |

The command palette groups its results as Pages, Domains, Career dossiers, Folders and
Files. The top bar menu carries the same three level structure.

## The shell contract

Every page is generated with the same skeleton:

```html
<body data-page="<slug>" data-hue="#rrggbb">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="topbar" data-shell="topbar"></header>
  <main class="page" id="main">
    <div data-mount="<slot>"></div>
  </main>
  <footer class="statusbar" data-shell="statusbar"></footer>
  <script src="data.js"></script>
  <script src="site-index.js"></script>
  <script src="app.js"></script>
  <script src="pages.js"></script>
</body>
```

`app.js` renders the top bar and the status bar into `[data-shell]`. `pages.js` renders
into `[data-mount]` and never clears `<main>`, so every page still reads without
JavaScript. The mount slots in use are `recent` (home), `strata` and `explorer` (domain
pages). The five hub pages and the fourteen career dossiers are fully static: their
prose is authored in the markup and needs no slot at all.

### Static twins

Every JavaScript rendered region has a twin written by the generator, inside the same
mount element, in a `.static-twin` container:

| Mount | Twin |
| --- | --- |
| `strata` | A table of year and entry count |
| `explorer` | A table of root, path and file count |
| `recent` | A list of the eighteen newest entries |

The twin is what a reader without scripting sees, and what a printed page carries. The
runtime marks a mount live only once it has actually filled it, so a mount that fails
still shows its twin rather than a hole. In print the live region is dropped and the twin
is kept, so every printed page carries the years, the roots and the recent entries as
text.

### Window panes

Every domain page reads as a set of window-like panes: glass borders with backdrop-filter
blur, a corner accent mark in the page hue, and ruled dividers between stacked panes.
Nothing casts a shadow except the command palette and menu panel; elevation is carried by
hairlines and luminance. On paper the panes become hairline boxes and the motion stops.


Every link on the site is relative to the directory that holds `index.html`. Artefact
links point at the real files beside the site, for example `../BLOCKCHAIN/bitcoin.pdf`,
so the tree can be moved and the links still resolve. The only exceptions are the three
contact links on the operator page, which are a `mailto:` address and two web profiles.

## Credential states

The credential ladder in each dossier uses five states, and the distinction matters:

| State | Meaning |
| --- | --- |
| held | A certificate, attestation or completion record exists on disk |
| coursework | The course material is on disk, but no completion record is |
| in progress | Started, and evidenced by a partial record such as a draft or a scored check |
| next | The next credential to pursue |
| target | The longer term goal |

A course without a certificate is never published as held.

## Files

```
index.html, domains.html, careers.html, operator.html, methodology.html
<domain>.html              12 domain pages
career-<slug>.html         14 career dossiers
style.css                  design system, fonts embedded as base64 data URIs
app.js                     shell: theme, navigation, command palette, status bar, shortcuts
pages.js                   renderers: field canvas, recent list, deep time strata, explorer,
                           sortable table controller
data.js                    the scan output (window.MACHINE_DATA)
site-index.js              the page index the palette reads (window.SITE_PAGES)
scan.py                    the filesystem scanner
build/                     content modules, the page generator and the QA suite
build/spec_sheet.py        renders the component spec sheet outside the site
build/overflow_probe.py    reports what overflows a page at a given width
build/print_sample.py      prints selected pages to PDF for visual review
build/ui_audit.py          display defects across every page, width and theme
build/css_audit.py         orphaned classes and dead rules
build/layout_probe.py      type floor, overlaps, column balance, table tracks
build/shot_page.py         screenshots any page at several sizes and themes
build/shot_element.py      screenshots one element at one viewport
build/viewport_shot.py     screenshots a page at a list of viewport widths
build/measure.py           measures a selector in a real browser
fonts/                     source .woff2 files, also embedded in style.css
favicon.svg
```

## Regenerating

Prerequisites: Python 3.8 or newer. No third party Python packages.

```bash
# 1. rescan the filesystem (slow, walks 52 roots)
python3 scan.py data.js

# 2. rebuild the 31 pages and the palette index
python3 build/generate.py

# 3. validate the content without writing anything, and confirm the published
#    pages still match the content
python3 build/generate.py --check

# 4. run the quality assurance suite against a headless Chrome
python3 build/qa.py
```

`build/generate.py` fails the build when any artefact path referenced by the content does
not exist on disk, when a dossier has fewer than eight evidence rows or more than twelve,
when a dossier has fewer than five plan blocks or more than six, when the work section
holds fewer than five items, when a credential claims a state the generator does not
recognise, or when the domain hue table in `app.js` drifts from the one in the
generator. In `--check` mode it also compares the published HTML with what the content
would produce now, so a stale page fails the check. The pages are plain static files: the
generator exists to keep the authored prose and the scan data in step, not because the
site needs a build step to run.

## Quality assurance

`build/qa.py` drives headless Chrome over the DevTools protocol and checks, for every
page: no console errors, no horizontal overflow at 1440 and 390, the command palette
keyboard flow, theme persistence across pages, the field canvas painting, the deep time
strata filter changing the explorer, the evidence matrix rendering, the printed PDF
output, and a crawl for dead relative links. It also asserts that the prose survives
with scripting disabled on every page, that every mount still carries its static twin
when scripting is off and that the live region takes over when scripting is on, that the
navigation marks the current page, that the slash key focuses the explorer filter, that
the domain index tables sort, that the focus ring is visible on the interactive elements,
that the readiness arc and its linear fallback agree with the evidence matrix row by row,
that the group gauges on the atlas close at one hundred and name their pooled rows, that
the command palette names its active option, that reduced motion stops the animations,
that no page carries an em dash, an en dash or an emoji, that no page publishes an
absolute file link, and that every per domain count on the domain index and on the domain
pages is the scan's own number.

```bash
python3 build/qa.py                    # everything, including the PDF pass
python3 build/qa.py --skip print       # skip the PDF pass
python3 build/qa.py --shots-only       # write full page screenshots
python3 build/qa.py --shots-only --mobile --pages index.html
python3 build/qa.py --shots-only --light --pages careers.html
python3 build/overflow_probe.py programming.html 390   # what overflows at 390
python3 build/print_sample.py index.html              # print pages to PDF
python3 build/css_audit.py             # classes with no rule, and rules with no user
python3 build/layout_probe.py --pages index.html     # type floor, overlaps, column balance
python3 build/ui_audit.py              # every page, every width, dark and light
python3 build/ui_audit.py --light --pages careers.html
python3 build/spec_sheet.py            # the component spec sheet, outside the site
python3 build/shot_page.py --url index.html --name home --sizes 1440x900,390x844 --themes dark,light
python3 build/shot_element.py --el .plate --out plate   # one component, one viewport
```

`build/spec_sheet.py` writes the component spec sheet to
`/tmp/opencode/mm-qa/spec-sheet.html`, outside the published site, and links the real
stylesheet, so the sheet cannot drift from what the reader gets. It shows every
primitive in every state, in both themes, at 1440 and 390.

## Production commands

Regenerate the site and run every gate in one command:

```bash
./bin/test
```

`bin/test` runs, in order: `build/generate.py --check` (content validation, 31 pages),
`build/css_audit.py` (stylesheet hygiene), `build/qa.py` (behaviour and accessibility,
866 checks), `build/ui_audit.py` (display defects, dark theme),
`build/ui_audit.py --light` (display defects, light theme),
`build/layout_probe.py --width 1440` (layout quality) and
`build/layout_probe.py --width 390` (layout quality). It exits non-zero on the first
failure, so it is the command CI runs on every change.

Individual gates:

```bash
python3 build/generate.py --check   # content validation, 31 pages
python3 build/css_audit.py          # stylesheet hygiene
python3 build/qa.py                 # behaviour & accessibility, 866 checks
python3 build/ui_audit.py           # display defects, dark theme
python3 build/ui_audit.py --light   # display defects, light theme
python3 build/layout_probe.py       # layout quality, 1440px
python3 build/layout_probe.py --width 390  # layout quality, 390px
```

CI runs `./bin/test` on every push and pull request and blocks merge on any failure.

`build/css_audit.py` reads the stylesheet in both directions. Forward, it reports a class
that the markup or the runtime names but the sheet never defines, which is how a
component silently loses its design. Backward, it reports a rule nothing uses, which is
how a sheet fills with dead code.

`build/layout_probe.py` opens each page in a headless browser and reports text below the
10.4 pixel legibility floor, blocks of text squeezed into a narrow column, panels
overlapping each other, columns whose heights differ by more than 260 pixels, and table
tracks that are far out of proportion. The canvas layer of the field is treated as the
backdrop it is, not as a panel, and a table cell is measured by the height of its text
rather than by the height of its row.

`build/ui_audit.py` sweeps every page at 1440, 1024, 768 and 390 pixels and reports the
defects a static screenshot hides: content that can never be scrolled out from under the
sticky bars, an in page jump that lands under the top bar, a page that scrolls sideways,
a control too small to hit on a phone, muted text under the 4.5:1 contrast floor, a
section the scroll reveal left invisible, and a mount that rendered nothing. It measures
the real painted colours, not the token names, and it ignores an element that is hidden
inside a closed overlay, an inline link inside a sentence, and a label that was
deliberately shortened with an ellipsis. A sticky bar only hides content for good at one
end of the scroll, so the audit reports a permanent hide separately from a passing
overlap. Use `--light` for the light theme, `--json` for the full machine readable
report, and `--full` to print every finding instead of the first twelve.

`build/shot_element.py` captures one element at one viewport, which is how a component
is compared against a reference image of the same component.

Screenshots and PDFs land in `/tmp/opencode/mm-qa/`.

## Notes

- Fonts (Space Grotesk, Inter, JetBrains Mono) are embedded in `style.css` as base64 data
  URIs because `file://` blocks cross origin font requests. The `fonts/` directory keeps
  the originals.
- Dark is the default theme. The toggle in the top bar switches to light and the choice
  persists in `localStorage`.
- Printing works from any page: the top bar, status bar, canvas and controls are dropped,
  the content reflows to white and black ink, every link prints its target, the arc
  prints as its linear track and the ribbon prints as its own sentence.
- The scan is a sample of fifty two selected roots, not a census of the filesystem. The
  methodology page states the caps and the limits in full.

## Multi-agent cooperation

The site is built so that multiple agents (Nemotron, DeepSeek, and others) can cooperate
on it without conflicting. The full specification lives in
`docs/superpowers/plans/2026-12-02-machine-map-agent-spec.md`. Key points:

**File responsibilities.** Every file has a clear owner. Generated files (`*.html`,
`data.js`, `site-index.js`) must never be hand-edited — regenerate them via
`python3 build/generate.py`. Hand-editable files are `style.css`, `app.js`, `pages.js`,
`build/domains.py`, `build/decision_tree.py`, `build/generate.py`, and the docs.

**Data contracts.** Decision tree nodes follow a fixed schema (id, title, description,
evidence, hours, difficulty, prereqs, unlocks, career, children). `localStorage` keys
(`mm-theme`, `mm-dt-wizard-<domain>`, `mm-dt-progress-<domain>`,
`mm-dt-career-done-<slug>`) are shared between `pages.js` (writer) and `app.js` (reader
on `careers.html`). CSS custom properties (`--d-<key>`, `--dur-1`..`--dur-5`,
`--ease-1`..`--ease-3`, `--ink-*`, `--hair-*`, `--p0`..`--p4`) live in one `:root` block
and are never hardcoded as hex.

**Gate commands.** `./bin/test` runs the full suite: `generate.py --check`,
`css_audit.py`, `qa.py`, `ui_audit.py` (dark + light), `layout_probe.py` (1440 + 390).
CI (`.github/workflows/ci.yml`) runs it on every push/PR to `main` and blocks merge on
failure. No change is merged unless all gates are green.

**Rollback.** Every commit is a complete, working state. Tags: `v1.0.0` (baseline),
`v1.1.0` (decision tree + motion + career links). To roll back: `git reset --hard
<tag>`.

**Onboarding.** Read this README and the agent spec, run `./bin/test` to confirm all
gates pass, pick a file from the ownership table, make a small change, run the gates,
commit.


## Release

v1.1.0 — production. The site is version-controlled, CI-gated on every change, and every
publishable figure traces to `data.js` or a named file on disk.

Phases shipped:
- v1.0.0: version-control foundation, reproducible build command, CI gating, stylesheet
  hygiene, field canvas pressability, root folder formatting
- v1.1.0: nested decision tree data model (12 domains), flowchart renderer with CSS
  connecting lines, glass-morphism UI, decision tree interactivity (hybrid trigger:
  one-time wizard + per-node prerequisite gates, mark-as-complete in localStorage),
  career dossier links from tree leaves, career atlas done / not-done status, dynamic
  motion (drift, pulse, wander, shimmer), window-pane divisions on domain pages

Run the full production gate suite before any release:

```bash
./bin/test
```

CI (`.github/workflows/ci.yml`) runs the same suite on every push and pull request to
`main` and blocks merge on any failure. No change is merged unless all gates are green.

