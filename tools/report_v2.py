"""Report layer v2: Omar's look (rail, drawn backgrounds, rounded cards, icon tiles, one accent) with varied charts.
Same pages and visuals for the slow and the fixed report; only the field names differ (bp.make_fields).
Reuses the powerbi-kit helpers (make_frames.py) for backgrounds, navigation buttons and text boxes.
"""
import copy
import json
import pathlib
import shutil
import sys

MF_DIR = r"C:\Users\DELL\.claude\plugins\cache\omar-powerbi\powerbi-kit\0.1.16\skills\powerbi-dashboard\scripts"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
sys.path.insert(0, MF_DIR)
import make_frames as mf  # noqa: E402
import build_pbip as bp  # noqa: E402

lit = bp.lit
C = bp.CFG["report"]["colours"]
BRAND = dict(accent=C["data"][0], dark=C["data"][1], soft=mf.mix(C["data"][0], "#FFFFFF", .86), page=C["page"],
             text=C["text"], muted=C["muted"])
P = mf.PRESETS["rail"]
H = P["head"]
NAV_BEFORE = [("overview", "Overview", "layout-dashboard"), ("products", "Products", "boxes")]
NAV_AFTER = NAV_BEFORE + [("where", "Where", "map-pin"), ("stores", "Stores", "store"), ("currency", "Currency", "coins")]  # the fixed report has three more pages
NAV = list(NAV_BEFORE)  # build_report sets it per report
BG = bp.PB / "backgrounds"
GOOD, BAD = "#15803D", C["danger"]  # green and red carry meaning only (look.md); theme `good` is blue
S = {"c": BRAND, "spec": {"client": "Store sales", "logo_icon": "chart-column", "report": "Sales report"}, "nav": NAV,
     "layout": "rail", "kpi_style": "tiles", "logo_b64": None, "schema_v": bp.V,
     "nav_tpl": json.load(open(pathlib.Path(MF_DIR) / "templates" / "nav_button.json", encoding="utf-8"))}


LIGHT = C["data"][2]
HEX = {0: C["data"][0], 1: C["text"], 2: LIGHT, 3: C["muted"]}  # theme values; ColorId 0-3 in PBIR are white, black and greys


def theme_colour(i, pct=0):
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{HEX[i]}'"}}}}}


def hexc(h):
    return {"solid": {"color": lit(f"'{h}'")}}


def vco(title=None, alt=None):
    d = {k: [{"properties": {"show": lit("false")}}] for k in ("background", "border", "dropShadow", "visualHeader")}
    d["title"] = [{"properties": {"show": lit("true"), "text": lit(f"'{title}'")}}] if title else \
        [{"properties": {"show": lit("false")}}]
    if alt:
        d["general"] = [{"properties": {"altText": lit(f"'{alt}'")}}]
    return d


def inset(rect, pad=10):
    x, y, w, h = rect
    return x + pad, y + pad - 2, w - 2 * pad, h - 2 * pad + 2


def sort_ok(F, key, direction):
    return bp.sort_c(F, key, direction)


# ---------------------------------------------------------------- visuals
def kpi_card(name, cell, measure, z, signed=False):
    x, y, w, h = cell
    value = {"fontSize": lit("16D"), "color": theme_colour(1)}
    if signed:  # red below zero, green from zero: the only place green and red appear
        m = bp.meas_field(measure)
        value["color"] = {"solid": {"color": {"expr": {"Conditional": {"Cases": [
            {"Condition": {"Comparison": {"ComparisonKind": 4, "Left": m, "Right": {"Literal": {"Value": "0D"}}}},
             "Value": {"Literal": {"Value": f"'{BAD}'"}}},
            {"Condition": {"Comparison": {"ComparisonKind": 2, "Left": m, "Right": {"Literal": {"Value": "0D"}}}},
             "Value": {"Literal": {"Value": f"'{GOOD}'"}}}]}}}}}
    value["labelDisplayUnits"] = lit("1D")
    return bp.container(name, x + 8, y + 22, w - 68, h - 34, z, {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [bp.proj_m(measure)]}}},
        "objects": {"labels": [{"properties": value}],
                    "categoryLabels": [{"properties": {"show": lit("true"), "fontSize": lit("9D"), "color": theme_colour(3)}}]},
        "visualContainerObjects": vco(alt=measure),
        "drillFilterOtherVisuals": True})


def slicer(F, name, rect, z, key, single, default=None):
    x, y, w, h = rect
    s = bp.slicer(F, name, x, y, z, key, key, single, default)
    s["position"].update({"x": x, "y": y, "width": w, "height": h})
    o = s["visual"]["objects"]
    o["header"] = [{"properties": {"show": lit("true"), "textSize": lit("9D"), "fontColor": theme_colour(3)}}]
    o["items"] = [{"properties": {"textSize": lit("10D"), "fontColor": theme_colour(1)}}]
    s["visual"]["visualContainerObjects"] = {
        "background": [{"properties": {"show": lit("true"), "color": hexc("#FFFFFF"), "transparency": lit("0D")}}],
        "border": [{"properties": {"show": lit("true"), "color": hexc("#E3E8EE"), "radius": lit("12D")}}],
        "title": [{"properties": {"show": lit("false")}}]}
    return s


def chart(name, rect, z, vtype, roles, title, alt, objects=None, sort=None):
    x, y, w, h = inset(rect)
    q = {"queryState": roles}
    if sort:
        q["sortDefinition"] = {"sort": sort}
    v = {"visualType": vtype, "query": q, "visualContainerObjects": vco(title, alt), "drillFilterOtherVisuals": True}
    if objects:
        v["objects"] = objects
    return bp.container(name, x, y, w, h, z, v)


def donut(name, rect, z, F, key, measure, title, alt):
    return chart(name, rect, z, "donutChart",
                 {"Category": {"projections": [bp.proj_col(F, key, True)]}, "Y": {"projections": [bp.proj_m(measure)]}}, title, alt,
                 objects={"legend": [{"properties": {"show": lit("true"), "position": lit("'Right'")}}],
                          "labels": [{"properties": {"show": lit("true")}}]},
                 sort=[bp.sort_m(measure, "Descending")])


def avg_line(measure, label):
    """Analytics pane line whose value is the measure over everything on the chart."""
    return [{"properties": {"show": lit("true"), "value": {"expr": bp.meas_field(measure)}, "lineColor": hexc(HEX[1]),
                            "style": lit("'dashed'"), "transparency": lit("30D"), "displayName": lit(f"'{label}'"),
                            "dataLabelShow": lit("true"), "dataLabelText": lit("'Name'")}, "selector": {"id": "1"}}]


def page_one(F, cells, cards):
    m = bp.proj_m
    out = []
    kpis = [("Sales Amount", False), ("Sales YoY %", True), ("Orders", False), ("Avg Order Value", False), ("Customers", False)]
    names = ["sales-amount", "sales-yoy", "orders", "avg-order-value", "customers"]
    for i, (cell, (meas, signed), nm) in enumerate(zip(cells, kpis, names)):
        out.append(kpi_card(f"p1-card-{nm}", cell, meas, 10 + i, signed))
    out.append(chart("p1-trend-chart", cards[0], 20, "areaChart",
                     {"Category": {"projections": [bp.proj_col(F, "Month", True)]},
                      "Y": {"projections": [m("Sales Amount"), m("Sales PY")]}},
                     "Are we selling more than last year?", "Sales and previous year by month",
                     objects={"legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
                              "lineStyles": [
                                  {"properties": {"lineChartType": lit("'smooth'"), "showMarker": lit("false")}},
                                  {"properties": {"lineStyle": lit("'dashed'")}, "selector": {"metadata": f"{bp.MEAS_ENT}.Sales PY"}}],
                              "labels": [{"properties": {"show": lit("false")}}],
                              "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}],
                              "valueAxis": [{"properties": {"showAxisTitle": lit("false"),
                                                            "labelDisplayUnits": lit("1000000D")}}],
                              "dataPoint": [
                                  {"properties": {"transparency": lit("75D")}},
                                  {"properties": {"fill": theme_colour(0), "transparency": lit("55D")},
                                   "selector": {"metadata": f"{bp.MEAS_ENT}.Sales Amount"}},
                                  {"properties": {"fill": theme_colour(2)}, "selector": {"metadata": f"{bp.MEAS_ENT}.Sales PY"}}]},
                     sort=[sort_ok(F, "Month", "Ascending")]))
    out.append(chart("p1-category-treemap", cards[1], 21, "treemap",
                     {"Group": {"projections": [bp.proj_col(F, "Category", True)]},
                      "Values": {"projections": [m("Sales Amount")]}},
                     "Where does the money come from?", "Sales amount by category",
                     objects={"legend": [{"properties": {"show": lit("false")}}],
                              "labels": [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1000000D")}}]},
                     sort=[bp.sort_m("Sales Amount", "Descending")]))
    out.append(chart("p1-country-bars", cards[2], 22, "lineClusteredColumnComboChart",
                     {"Category": {"projections": [bp.proj_col(F, "Country", True)]},
                      "Y": {"projections": [m("Sales Amount")]}, "Y2": {"projections": [m("Sales YoY %")]}},
                     "Which countries buy the most, and are they growing?", "Sales amount by country, largest first, with the change against last year",
                     objects={"legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
                              "labels": [{"properties": {"show": lit("true")}}],  # auto units: one setting serves money and percent
                              "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}],
                              "valueAxis": [{"properties": {"show": lit("false"), "showAxisTitle": lit("false"),
                                                            "gridlineShow": lit("false")}}]},
                     sort=[bp.sort_m("Sales Amount", "Descending")]))
    out.append(chart("p1-margin-card", cards[3], 23, "card",
                     {"Values": {"projections": [m("Margin %")]}},
                     "How much do we keep as margin?", "Margin percent of sales",
                     objects={"labels": [{"properties": {"fontSize": lit("40D"), "color": theme_colour(0),
                                                         "labelDisplayUnits": lit("1D")}}],
                              "categoryLabels": [{"properties": {"show": lit("true"), "fontSize": lit("11D"),
                                                                 "color": theme_colour(3)}}]}))
    return out


def page_two(F, cards):
    m = bp.proj_m
    out = [chart("p2-products-table", cards[0], 20, "tableEx",
                 {"Values": {"projections": [bp.proj_col(F, "Product Name")] + ([bp.proj_col(F, "Color")] if "Color" in F else []) +
                             [m(x) for x in ("Sales Amount", "Sales YoY %", "Margin %", "Customers", "Product Rank")]}},
                 "Which products sell the most?", "Products ranked by sales amount",
                 objects={"total": [{"properties": {"totals": lit("false")}}],
                          "values": [{"properties": {"fontSize": lit("9D")}}],
                          "columnHeaders": [{"properties": {"fontSize": lit("9D")}}],
                          "columnWidth": [{"properties": {"value": lit("200D")},
                                           "selector": {"metadata": f"{F['Product Name'][0]}.Product Name"}}]
                          + ([{"properties": {"value": lit("70D")}, "selector": {"metadata": f"{F['Color'][0]}.Color"}}] if "Color" in F else [])
                          + [{"properties": {"value": lit("76D")}, "selector": {"metadata": f"{bp.MEAS_ENT}.{x}"}}
                             for x in ("Sales Amount", "Sales YoY %", "Margin %", "Customers", "Product Rank")]},
                 sort=[bp.sort_m("Sales Amount", "Descending")])]
    out.append(chart("p2-category-scatter", cards[1], 21, "scatterChart",
                     {"Category": {"projections": [bp.proj_col(F, "Category", True)]},
                      "X": {"projections": [m("Margin %")]}, "Y": {"projections": [m("Sales YoY %")]},
                      "Size": {"projections": [m("Sales Amount")]}},
                     "Which categories grow and keep their margin?", "Margin percent against sales growth by category",
                     objects={"legend": [{"properties": {"show": lit("false")}}],
                              "categoryLabels": [{"properties": {"show": lit("true")}}],
                              "trend": [{"properties": {"show": lit("true"), "lineColor": hexc(HEX[1]), "style": lit("'dashed'"), "transparency": lit("0D")}}],
                              "y1AxisReferenceLine": avg_line("Sales YoY %", "Overall growth"),
                              "xAxisReferenceLine": avg_line("Margin %", "Overall margin")}))
    out.append(chart("p2-category-matrix", cards[2], 22, "pivotTable",
                     {"Rows": {"projections": [bp.proj_col(F, "Category", True), bp.proj_col(F, "Subcategory", False)]},
                      "Values": {"projections": [m(x) for x in ("Sales Amount", "Sales YoY %", "Margin %")]}},
                     "How does each category split?", "Sales, growth and margin by category and subcategory",
                     objects={"values": [{"properties": {"fontSize": lit("9D")}}],
                              "columnHeaders": [{"properties": {"fontSize": lit("9D")}}],
                              "rowHeaders": [{"properties": {"fontSize": lit("9D")}}]},
                     sort=[bp.sort_m("Sales Amount", "Descending")]))
    return out


def table_visual(name, rect, z, F, columns, measures, title, alt, sort_measure="Sales Amount"):
    m = bp.proj_m
    cw = [{"properties": {"value": lit(f"{w_}D")}, "selector": {"metadata": f"{F[k][0]}.{F[k][1]}"}} for k, w_ in columns] + \
         [{"properties": {"value": lit(f"{w_}D")}, "selector": {"metadata": f"{bp.MEAS_ENT}.{x}"}} for x, w_ in measures]
    return chart(name, rect, z, "tableEx",
                 {"Values": {"projections": [bp.proj_col(F, k) for k, _ in columns] + [m(x) for x, _ in measures]}}, title, alt,
                 objects={"total": [{"properties": {"totals": lit("false")}}], "values": [{"properties": {"fontSize": lit("9D")}}],
                          "columnHeaders": [{"properties": {"fontSize": lit("9D")}}], "columnWidth": cw},
                 sort=[bp.sort_m(sort_measure, "Descending")])


def matrix_visual(name, rect, z, F, rows, measures, title, alt):
    return chart(name, rect, z, "pivotTable",
                 {"Rows": {"projections": [bp.proj_col(F, k, i == 0) for i, k in enumerate(rows)]},
                  "Values": {"projections": [bp.proj_m(x) for x in measures]}}, title, alt,
                 objects={"values": [{"properties": {"fontSize": lit("9D")}}], "columnHeaders": [{"properties": {"fontSize": lit("9D")}}],
                          "rowHeaders": [{"properties": {"fontSize": lit("9D")}}]},
                 sort=[bp.sort_m("Sales Amount", "Descending")])


def big_number(name, rect, z, measure, title, alt):
    return chart(name, rect, z, "card", {"Values": {"projections": [bp.proj_m(measure)]}}, title, alt,
                 objects={"labels": [{"properties": {"fontSize": lit("40D"), "color": theme_colour(0), "labelDisplayUnits": lit("1D")}}],
                          "categoryLabels": [{"properties": {"show": lit("true"), "fontSize": lit("11D"), "color": theme_colour(3)}}]})


def page_three(F, c):  # Where: the place chain, the age bands, the occupations
    return [matrix_visual("p3-geography-matrix", c[0], 20, F, ("Continent", "Country", "State", "City"), ("Sales Amount", "Sales YoY %", "Customers"),
                          "Where do customers live and buy?", "Sales, growth and customers by continent, country, state and city; expand a row to drill down"),
            chart("p3-ageband-bars", c[1], 21, "stackedAreaChart",
                  {"Category": {"projections": [bp.proj_col(F, "Age Band", True)]}, "Series": {"projections": [bp.proj_col(F, "Gender")]},
                   "Y": {"projections": [bp.proj_m("Sales Amount")]}},
                  "Which age groups spend the most?", "Sales amount by age band and gender, youngest first",
                  objects={"legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
                           "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}],
                           "valueAxis": [{"properties": {"showAxisTitle": lit("false"), "labelDisplayUnits": lit("1000000D")}}]},
                  sort=[sort_ok(F, "Age Band", "Ascending")]),
            table_visual("p3-occupation-table", c[2], 22, F, [("Occupation", 190)], [("Sales Amount", 90), ("Customers", 70)],
                         "Which jobs spend the most?", "Occupations ranked by sales amount")]


def page_four(F, c):  # Stores: delivery, coverage through the bridge, brands
    stores = table_visual("p4-store-table", c[0], 20, F, [("Store", 230)],
                          [("Sales Amount", 80), ("Orders", 60), ("Avg Delivery Days", 80), ("Products Carried", 80), ("Store Coverage %", 80)],
                          "Which stores sell the most and carry the most products?", "Stores ranked by sales amount, with delivery days and product coverage")
    stores["visual"]["objects"]["columnFormatting"] = [{"properties": {"dataBars": {
        "positiveColor": theme_colour(2), "negativeColor": theme_colour(2), "axisColor": hexc("#E3E8EE"),
        "reverseDirection": lit("false"), "hideText": lit("false")}}, "selector": {"metadata": f"{bp.MEAS_ENT}.Store Coverage %"}}]
    return [stores,
            chart("p4-store-country-bars", c[1], 21, "treemap",
                  {"Group": {"projections": [bp.proj_col(F, "Store Country", True)]}, "Values": {"projections": [bp.proj_m("Sales Amount")]}},
                  "Which store countries sell the most?", "Sales amount by the country of the store",
                  objects={"legend": [{"properties": {"show": lit("false")}}],
                           "categoryLabels": [{"properties": {"show": lit("true")}}],
                           "labels": [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1000000D")}}]},
                  sort=[bp.sort_m("Sales Amount", "Descending")]),
            matrix_visual("p4-brand-matrix", c[2], 22, F, ("Manufacturer", "Brand", "Product Name"), ("Sales Amount", "Stores Carrying"),
                          "Which brands reach the most stores?", "Sales and stores carrying by manufacturer, brand and product; expand a row to drill down")]


def page_five(F, c):  # Currency: the rate trend
    m = bp.proj_m
    return [chart("p5-rate-trend", c[0], 20, "lineChart",
                  {"Category": {"projections": [bp.proj_col(F, "Year Month", True)]}, "Series": {"projections": [bp.proj_col(F, "Currency Code")]},
                   "Y": {"projections": [m("Avg Exchange Rate")]}},
                  "How have exchange rates moved?", "Average exchange rate by month, one line per currency, in units of the currency per US dollar",
                  objects={"legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
                           "lineStyles": [{"properties": {"lineChartType": lit("'smooth'"), "showMarker": lit("false")}}],
                           "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}],
                           "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}]},
                  sort=[sort_ok(F, "Year Month", "Ascending")]),
            donut("p5-orders-bars", c[1], 21, F, "Currency Name", "Orders", "Which currencies do customers pay in?", "Share of orders by currency"),
            table_visual("p5-currency-table", c[2], 22, F, [("Currency Code", 60), ("Currency Name", 120)],
                         [("Avg Exchange Rate", 90), ("Orders", 60), ("Sales Amount", 90)],
                         "What is each currency worth?", "Average exchange rate, orders and sales amount by currency", sort_measure="Orders")]


# ---------------------------------------------------------------- shell of each page
def nav_rects_rail(S):
    return [(8, 90 + 66 * i, 56, 58) for i in range(len(S["nav"]))]


def chrome_rail(S, active):
    c, dim = S["c"], mf.mix(S["c"]["dark"], "#FFFFFF", .65)
    out = (f'<rect width="72" height="720" fill="url(#sb)"/>{mf.mark(S, 16, 18, 40)}'
           f'<rect x="14" y="72" width="44" height="1" fill="{mf.mix(c["dark"], "#FFFFFF", .15)}"/>')
    for (pid, label, ic), (x, y, w, h) in zip(S["nav"], nav_rects_rail(S)):
        on = pid == active
        col = "#FFFFFF" if on else dim
        if on:
            out += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{c["accent"]}"/>'
        out += (mf.icon(ic, x + w // 2 - 11, y + 8, 22, col) +
                f'<text x="{x + w // 2}" y="{y + h - 9}" text-anchor="middle" {mf.FONT} font-size="10" font-weight="600" fill="{col}">{label}</text>')
    return out


mf.chrome, mf.nav_rects = chrome_rail, nav_rects_rail


def header(title, sub, z0=500):
    sl = []
    x = P["x0"] + P["cw"]
    for wd in reversed([150, 150, 150]):
        x -= wd
        sl.append((x, H["ly"], wd, H["lh"]))
        x -= 8
    sl.reverse()
    tw_ = min(500, sl[0][0] - P["x0"] - 12)
    boxes = [mf.textbox(S, "ff_headerTitle", title, P["x0"], H["ty"], tw_, H["th"], z0, 15, True, BRAND["text"]),
             mf.textbox(S, "ff_headerSub", sub, P["x0"], H["sy"], tw_, H["sh"], z0 + 1, 9, False, BRAND["muted"])]
    return sl, boxes


def nav_buttons(active):
    out = []
    for i, ((pid, label, _), (rx, ry, rw, rh)) in enumerate(zip(NAV, mf.nav_rects(S))):
        out.append(mf.nav_button(S, f"ff_nav{i:02d}", label, pid, rx, ry, rw, rh, 450 + i, None, "Open " + label))
    return out


def backgrounds(prefix, pages):
    cells, shapes = mf.kpi_rects(5, P, "tiles")
    body = mf.card_rects([[2, 1], [2, 1]], P)
    kicons = ["money", "calendar", "cart", "coin", "clients"]
    x0, xe = P["x0"], P["x0"] + P["cw"]
    left = 680
    prod = [(x0, 88, left, 622), (x0 + left + mf.G, 88, xe - x0 - left - mf.G, 300),
            (x0 + left + mf.G, 88 + 300 + mf.G, xe - x0 - left - mf.G, 622 - 300 - mf.G)]
    BG.mkdir(parents=True, exist_ok=True)
    (BG / "tmp").mkdir(exist_ok=True)
    svgs = {"overview": mf.page_svg(S, "overview", shapes + body, list(zip(cells, kicons))),
            "products": mf.page_svg(S, "products", prod, []),
            "where": mf.page_svg(S, "where", prod, []), "stores": mf.page_svg(S, "stores", prod, []),
            "currency": mf.page_svg(S, "currency", prod, [])}
    for pid, svg in svgs.items():
        if pid not in pages:
            continue
        (BG / f"{prefix}{pid}.svg").write_text(svg, encoding="utf-8")
        size = mf.render_png(CHROME, BG / f"{prefix}{pid}.svg", BG / f"{prefix}{pid}.png")
        assert size == (2560, 1440), size
    shutil.rmtree(BG / "tmp")
    return cells, body, prod


GEOM = {}


def build_report(kind, proj, rp):
    bp.MEAS_ENT = "_Measures" if kind == "after" else "Sales"  # where each model keeps its measures
    NAV[:] = NAV_AFTER if kind == "after" else NAV_BEFORE
    S["nav"] = NAV
    prefix = "bg_after_" if kind == "after" else "bg_"  # the slow report keeps its own backgrounds
    if kind not in GEOM:
        GEOM[kind] = backgrounds(prefix, [n[0] for n in NAV])
    cells, body, prod = GEOM[kind]
    F = bp.make_fields(kind)
    d = rp / "definition"
    # shell files (definition.pbir, .platform, version, report, themes) come from the v1 builder, pages are replaced
    bp.build_report_shell(kind, proj, rp)
    pages = []
    sl, boxes = header("How are sales doing?", "Sales, margin and customers for the selected period", 500)
    vis = boxes + nav_buttons("overview") + [
        slicer(F, "p1-year", sl[0], 1, "Year", True, bp.CHECK_YEAR), slicer(F, "p1-country", sl[1], 2, "Country", False),
        slicer(F, "p1-category", sl[2], 3, "Category", False)] + page_one(F, cells, body)
    cards = [v["name"] for v in vis if v["name"].startswith("p1-card")]
    charts = [v["name"] for v in vis if v["name"] in ("p1-trend-chart", "p1-category-treemap", "p1-country-bars")]
    pages.append(("overview", "Overview", vis, bp.interactions(
        charts, cards + charts + ["p1-margin-card"], ["p1-year", "p1-country", "p1-category"])))
    sl, boxes = header("Which products drive sales?", "Products, categories and how they change against last year", 500)
    vis = boxes + nav_buttons("products") + [
        slicer(F, "p2-year", sl[0], 1, "Year", True, bp.CHECK_YEAR), slicer(F, "p2-country", sl[1], 2, "Country", False),
        slicer(F, "p2-category", sl[2], 3, "Category", False)] + page_two(F, prod)
    p2 = ["p2-products-table", "p2-category-scatter", "p2-category-matrix"]
    pages.append(("products", "Products", vis, bp.interactions(p2, p2, ["p2-year", "p2-country", "p2-category"])))
    if kind == "after":
        extra = [("where", "Where", "Where do customers buy?", "Sales by place, age group and job", page_three, ("p3-geography-matrix", "p3-ageband-bars", "p3-occupation-table"),
                  [("Year", True, bp.CHECK_YEAR), ("Country", False, None), ("Category", False, None)]),
                 ("stores", "Stores", "Which stores reach every product?", "Sales, delivery time and product coverage by store", page_four,
                  ("p4-store-table", "p4-store-country-bars", "p4-brand-matrix"), [("Year", True, bp.CHECK_YEAR), ("Country", False, None), ("Category", False, None)]),
                 ("currency", "Currency", "How have exchange rates moved?", "Daily exchange rates by currency, and the orders paid in each",
                  page_five, ("p5-rate-trend", "p5-orders-bars", "p5-currency-table"), [("Year", False, bp.CHECK_YEAR), ("Currency Code", False, None)])]
        for slug, label, head, sub_, builder, names, slicers in extra:
            sl, boxes = header(head, sub_, 500)
            rects = sl[-len(slicers):]
            num = {"where": "p3", "stores": "p4", "currency": "p5"}[slug]
            vis = boxes + nav_buttons(slug) + [slicer(F, f"{num}-{k.lower().replace(' ', '-')}", r, i + 1, k, single, default)
                                               for i, (r, (k, single, default)) in enumerate(zip(rects, slicers))] + builder(F, prod)
            pages.append((slug, label, vis, bp.interactions(list(names), list(names), [v["name"] for v in vis if v["name"].startswith(num + "-") and v["visual"]["visualType"] == "slicer"])))
        bp.w(d / "pages" / "pages.json", json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p[0] for p in pages], "activePageName": "overview"}, indent=2))
    for slug, title, visuals, inter in pages:
        pdir = d / "pages" / slug
        bp.w(pdir / "page.json", json.dumps({"$schema": bp.PAGE, "name": slug, "displayName": title,
                                             "displayOption": "FitToPage", "height": 720, "width": 1280,
                                             "visualInteractions": inter}, indent=2))
        for v in visuals:
            bp.w(pdir / "visuals" / v["name"] / "visual.json", json.dumps(v, indent=2))
        png = f"{prefix}{slug}.png"
        shutil.copyfile(BG / png, rp / "StaticResources" / "RegisteredResources" / png)
        mf.register(d, png)
        mf.set_page(pdir, slug, title, png, BRAND)


if __name__ == "__main__":  # the fixed report's layer only: the slow report and both semantic models are left exactly as they are
    for kind in ("after",):
        proj = f"sales-{kind}"
        rp = (bp.PB / "before" if kind == "before" else bp.PB) / f"{proj}.Report"
        shutil.rmtree(rp, ignore_errors=True)
        build_report(kind, proj, rp)
        print("report rebuilt:", proj)
