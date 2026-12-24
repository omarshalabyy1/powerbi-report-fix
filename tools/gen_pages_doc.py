"""Writes powerbi/04-pages.md and powerbi/07-interactions.md from the fixed report's PBIR files (positions, fields, titles, interactions,
slicer sync), so the two docs say what the report holds. Run: python tools/gen_pages_doc.py"""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT / "powerbi" / "sales-after.Report" / "definition"
ORDER = json.loads((RP / "pages" / "pages.json").read_text(encoding="utf-8"))["pageOrder"]
literal = lambda e: e["expr"]["Literal"]["Value"].strip("'")


def field_name(f):
    kind = "Column" if "Column" in f else "Measure"
    e = f[kind]
    return f"{e['Expression']['SourceRef']['Entity']}[{e['Property']}]" if kind == "Column" else f"[{e['Property']}]"


def load_page(slug):
    page = json.loads((RP / "pages" / slug / "page.json").read_text(encoding="utf-8"))
    visuals = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((RP / "pages" / slug / "visuals").glob("*/visual.json"))]
    return page, visuals


def default_of(v):
    try:
        where = v["visual"]["objects"]["general"][0]["properties"]["filter"]["filter"]["Where"][0]["Condition"]["In"]["Values"][0][0]["Literal"]["Value"]
        return f"default {where.rstrip('L')}"
    except KeyError:
        return ""


pages_md, counts = "", {}
inter_md = ""
sync = defaultdict(list)
filters = []
for n, slug in enumerate(ORDER, 1):
    page, visuals = load_page(slug)
    header = next(v for v in visuals if v["name"] == "ff_headerTitle")
    question = header["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"][0]["value"]
    rows, kinds = "", defaultdict(int)
    for v in sorted(visuals, key=lambda v: v["position"]["z"]):
        name, vis, pos = v["name"], v["visual"]["visualType"], v["position"]
        if name.startswith("ff_"):
            continue
        kinds[vis] += 1
        q = v["visual"].get("query", {}).get("queryState", {})
        fields = " · ".join(f"{role}: " + ", ".join(f"`{field_name(p['field'])}`" for p in q[role]["projections"]) for role in q)
        vco = v["visual"].get("visualContainerObjects", {})
        title = ""
        if vco.get("title") and vco["title"][0]["properties"].get("text"):
            title = literal(vco["title"][0]["properties"]["text"])
        note = default_of(v) if vis == "slicer" else ""
        if vis == "slicer":
            single = literal(v["visual"]["objects"]["selection"][0]["properties"]["singleSelect"]) == "true"
            note = ("single select" if single else "multi select") + (f", {note}" if note else "")
            sync[next(iter(q.values()))["projections"][0]["queryRef"]].append(slug)
        rows += f"| `{name}` | {vis} | {pos['x']} | {pos['y']} | {pos['width']} | {pos['height']} | {fields} | {title or note} |\n"
        if vis != "slicer" and "filterConfig" in v:
            filters.append(f"{slug}/{name}")
    if "filterConfig" in page:
        filters.append(slug)
    counts[slug] = dict(kinds)
    summary = ", ".join(f"{c} {k}" for k, c in sorted(kinds.items()))
    pages_md += (f"## Page {n}: {page['displayName']}\n\nHeader: \"{question}\". Background `bg_after_{slug}.png` (the rail, the cards and the icons are drawn on it); "
                 f"the rail buttons `ff_nav00` to `ff_nav{len(ORDER) - 1:02d}` open the pages.\n\n"
                 f"| Visual | Type | X | Y | W | H | Fields (role: field) | Title or setting |\n|---|---|---|---|---|---|---|---|\n{rows}\n{summary}.\n\n")
    # interactions of the page
    by_source = defaultdict(lambda: defaultdict(list))
    for it in page.get("visualInteractions", []):
        by_source[it["source"]][it["type"]].append(it["target"])
    inter_md += f"### Page {n}: {page['displayName']}\n\n| Source (click a bar, row or point) | Filters | Does not filter |\n|---|---|---|\n"
    for src, d in by_source.items():
        inter_md += f"| `{src}` | {', '.join(f'`{t}`' for t in d.get('DataFilter', [])) or 'nothing'} | {', '.join(f'`{t}`' for t in d.get('NoFilter', [])) or 'none'} |\n"
    inter_md += "\n"

sync_rows = "\n".join(f"| `{k.replace('.', '[', 1)}]` | {', '.join(v)} |" for k, v in sync.items())
doc = f'''# 4. Pages and visuals

The fixed report has {len(ORDER)} pages. The slow report has the first two, the same in layout, so the timings compare like for like; its fields are the matching `Sales` columns (the mapping is in [before/README.md](before/README.md)), and the measures have the same names in both. This file is written from the fixed report's PBIR files by `tools/gen_pages_doc.py`, so positions, fields and titles are what the report holds; the formatting of each visual is in its `visual.json`.

Canvas: 1280 × 720, fit to page. Colours come from the theme [05-theme.json](05-theme.json), number formats from the measures ([03-measures.dax](03-measures.dax)); no visual overrides them except the display units (millions on the charts). Each page has a question as its header, a rail of page buttons on the left, and the slicers on the right of the header. Interactions are in [07-interactions.md](07-interactions.md).

{pages_md}## Sync slicers

The slicers that share a field are synced across the pages that have them (View > Sync slicers: Sync and Visible ticked):

| Field | Pages |
|---|---|
{sync_rows}

## Before you take screenshots or timings

Set the slicers back to the default: Year <!--n:check_year-->2023<!--/n-->, Country, Category and Currency Code with nothing selected, nothing clicked. The numbers in [06-checks.md](06-checks.md) are for this state.
'''
(ROOT / "powerbi" / "04-pages.md").write_text(doc, encoding="utf-8")

inter = f'''# 7. Interactions and filters

Written from the fixed report's PBIR files by `tools/gen_pages_doc.py`. Pages 1 and 2 are the same in the slow report. Timings are taken with nothing clicked, so these settings do not change the measurement.

## Edit interactions

On each page: select the **source** visual > **Format > Edit interactions** > on every other visual click the icon (**Filter** = funnel, **None** = circle with a line). Visual names are from [04-pages.md](04-pages.md).

Why Filter, not Highlight: the cards and percentages must recompute for the selection; a highlight would leave them at the page total. Why None on the slicers: a click on a chart should not change what the slicer lists offer. The cards are not sources: clicking a card does nothing.

{inter_md}Slicers are not sources in the table: each slicer filters every visual on its page, and is synced across pages (see [04-pages.md](04-pages.md)).

## Filters

| Level | Filter |
|---|---|
| Report (all pages) | None |
| Page | {', '.join(filters) if any('/' not in f for f in filters) else 'None on every page'} |
| Visual | {', '.join(f for f in filters if '/' in f) or 'None'} |

## Not used

- **Drill-through pages:** none. The matrices expand in place (page 3 and the brand matrix on page 4).
- **Bookmarks:** none. The rail buttons on each page open the pages.
- **Tooltip pages:** none. Every visual keeps the default tooltip (its own fields).
'''
(ROOT / "powerbi" / "07-interactions.md").write_text(inter, encoding="utf-8")
print("wrote 04-pages.md and 07-interactions.md;", {s: sum(c.values()) for s, c in counts.items()})
