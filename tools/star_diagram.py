"""docs/star-schema.drawio.svg (every column) and the compact picture for docs/data-model.svg (names and rows), both from the fixed model's
TMDL files and output/numbers.json: tables, columns, keys, hidden columns and one line per relationship (dashed when inactive).
One cell list drives both the visible SVG and the draw.io source (content=), so they match.
Layout in a grid, Model view style: the customer's place chain on the top left, Customer and Orders in the middle, Sales (the fact) below
Orders, the product chain to its right, Store Product (the bridge) below Sales, Date, Currency and the Exchange Rate fact beside Orders.
usage: python star_diagram.py <out.drawio.svg> [<compact.json>]
"""
import html
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEF = ROOT / "powerbi" / "sales-after.SemanticModel" / "definition"
OUT = sys.argv[1]
NUM = json.loads((ROOT / "output" / "numbers.json").read_text(encoding="utf-8"))
TYPE = {"int64": "Whole number", "double": "Decimal number", "decimal": "Decimal number", "dateTime": "Date", "string": "Text"}
unq = lambda s: s.strip().strip("'")


def parse_table(path):
    t = path.read_text(encoding="utf-8")
    name = unq(re.search(r"^table (.+)$", t, re.M).group(1))
    cols = []
    for m in re.finditer(r"^\tcolumn (.+?)(?: =.*)?\n((?:\t\t.*\n|\n)*)", t, re.M):
        cols.append(dict(name=unq(m.group(1)), type=TYPE[re.search(r"dataType: (\w+)", m.group(2)).group(1)], hidden="\t\tisHidden" in m.group(2)))
    meas = [(unq(m.group(1)), (re.search(r"displayFolder: (.+)", m.group(2)) or [0, ""])[1].strip() if re.search(r"displayFolder: (.+)", m.group(2)) else "")
            for m in re.finditer(r"^\tmeasure (.+?) =\n((?:\t\t.*\n)+)", t, re.M)]
    return name, cols, meas


TABLES, MEAS = {}, []
for f in sorted((DEF / "tables").glob("*.tmdl")):
    n, c, m = parse_table(f)
    if n == "_Measures":
        MEAS = m
    else:
        TABLES[n] = c
RELS = []  # (many table, many column, one table, one column, active)
for block in re.split(r"\n(?=relationship )", (DEF / "relationships.tmdl").read_text(encoding="utf-8").strip()):
    a, b = re.search(r"fromColumn: (.+)\n\ttoColumn: (.+)", block).groups()
    RELS.append((unq(a.split(".", 1)[0]), unq(a.split(".", 1)[1]), unq(b.split(".", 1)[0]), unq(b.split(".", 1)[1]), "isActive: false" not in block))
PK = {(t, c) for _, _, t, c, _ in RELS}
FK = {(t, c) for t, c, _, _, _ in RELS}
for t, cols in TABLES.items():
    for c in cols:
        c["mark"] = ", ".join(x for x, on in (("PK", (t, c["name"]) in PK), ("FK", (t, c["name"]) in FK)) if on)
ROWS = {t: NUM["rows_" + t.lower().replace(" ", "_")] for t in TABLES}
KIND = {"Sales": "fact", "Exchange Rate": "fact", "Orders": "header", "Store Product": "bridge"}

FAM = '"Segoe UI", -apple-system, Helvetica, Arial, sans-serif'
REG = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 100)
BOLD = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 100)
tw = lambda s, size, bold=False: (BOLD if bold else REG).getlength(s) * size / 100
INK, MUTED, EDGE = "#0B1220", "#475569", "#475569"
FILL = {"fact": ("#DAE8FC", "#6C8EBF"), "header": ("#DAE8FC", "#6C8EBF"), "bridge": ("#FFE6CC", "#D79B00"), "dim": ("#D5E8D4", "#82B366")}
MEASURE = ("#E1D5E7", "#9673A6")
# the compact picture (docs/data-model.svg) uses the brand colours: fact and header #2563EB with white text, dimensions teal (Semantic layer)
# #14B8A6 with dark text, the bridge a teal dashed outline, the measures purple (Analytical layer) #A855F7: (fill, stroke, text)
BRAND = {"fact": ("#2563EB", "#1D4FD7", "#FFFFFF"), "header": ("#2563EB", "#1D4FD7", "#FFFFFF"), "bridge": ("#FFFFFF", "#0F766E", "#0B1220"),
         "dim": ("#14B8A6", "#0F766E", "#0B1220")}
BRAND_MEASURE = ("#A855F7", "#7E22CE", "#0B1220")
HDR, ROW, MARK_W = 34, 22, 40

# grid position (column, row); the dy tweak keeps two lines from running at the same height in a gap
POS = {"Continent": (0, 0), "Country": (1, 0), "State": (2, 0), "City": (3, 0),
       "Occupation": (2, 1), "Customer": (3, 1),
       "Age Band": (2, 2), "Orders": (3, 2), "Date": (4, 2), "Exchange Rate": (5, 2),
       "Store Country": (1, 3), "Store": (2, 3), "Currency": (4, 3), "Subcategory": (5, 3), "Category": (6, 3),
       "Sales": (3, 4), "Product": (4, 4), "Brand": (5, 4), "Manufacturer": (6, 4),
       "Store Product": (3, 5), "Color": (5, 5)}
DY = {"Subcategory": 34, "Category": 34, "Age Band": 10}
assert set(POS) == set(TABLES), set(POS) ^ set(TABLES)
# (parent, parent side, child, child side, lane): the lane places the vertical run of a Z-shaped line inside the gap (0 to 1)
LINES = {("Continent", "R", "Country", "L"): .5, ("Country", "R", "State", "L"): .5, ("State", "R", "City", "L"): .5,
         ("City", "B", "Customer", "T"): .5, ("Occupation", "R", "Customer", "L"): .35, ("Age Band", "R", "Customer", "L"): .65,
         ("Customer", "B", "Orders", "T"): .5, ("Store", "R", "Orders", "L"): .5, ("Store Country", "R", "Store", "L"): .5,
         ("Date", "L", "Orders", "R"): .3, ("Currency", "L", "Orders", "R"): .8, ("Date", "R", "Exchange Rate", "L"): .5,
         ("Currency", "R", "Exchange Rate", "L"): .5, ("Orders", "B", "Sales", "T"): .5, ("Product", "L", "Sales", "R"): .5,
         ("Subcategory", "L", "Product", "R"): .85, ("Brand", "L", "Product", "R"): .6, ("Color", "L", "Product", "R"): .3,
         ("Category", "L", "Subcategory", "R"): .5, ("Manufacturer", "L", "Brand", "R"): .5, ("Store", "B", "Store Product", "L"): .5,
         ("Product", "B", "Store Product", "R"): .5}
DELIVERY_LANE = .55  # the dashed Delivery Date line, in the same gap as the Order Date line


def layout(compact):
    """Box rectangles per table for the detailed (every column) or compact (name and rows) picture."""
    if compact:
        W = {t: 150 for t in TABLES}
        H = {t: 52 for t in TABLES}
        gx, gy = 50, 44
    else:
        W = {t: int(math.ceil(max(MARK_W + max(tw(c["name"], 13, bool(c["mark"])) for c in cols) + 20 + max(tw(c["type"], 12) for c in cols) + 18,
                                   tw(f"{t}  ·  {ROWS[t]} rows", 15, True) + 28, 210))) for t, cols in TABLES.items()}
        H = {t: HDR + ROW * len(cols) for t, cols in TABLES.items()}
        gx, gy = 120, 66
    ncol, nrow = 7, 6
    colw = [max([W[t] for t in TABLES if POS[t][0] == c] or [0]) for c in range(ncol)]
    rowh = [max([H[t] for t in TABLES if POS[t][1] == r] or [0]) for r in range(nrow)]
    x0, y0 = 50, 112
    X = [x0 + sum(colw[:c]) + c * gx for c in range(ncol)]
    Y = [y0 + sum(rowh[:r]) + r * gy for r in range(nrow)]
    box = {t: (X[POS[t][0]], Y[POS[t][1]] + (0 if compact else DY.get(t, 0)), W[t], H[t]) for t in TABLES}
    return box, X, Y, colw, rowh, gx, gy


def build(compact):
    box, X, Y, colw, rowh, gx, gy = layout(compact)
    cells, svg = [], []
    ids = [10]

    def nid():
        ids[0] += 1
        return f"c{ids[0]}"

    esc = lambda s: html.escape(s, quote=True)

    def text(x, y, w, h, s, size, color=INK, bold=False, align="left", italic=False):
        cells.append(f'<mxCell id="{nid()}" value="{esc(s)}" style="text;html=1;whiteSpace=wrap;align={align};verticalAlign=middle;'
                     f'fontFamily=Segoe UI;fontSize={size};fontColor={color};{"fontStyle=1;" if bold else ""}{"fontStyle=2;" if italic else ""}" '
                     f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
        ax = {"left": x, "center": x + w / 2, "right": x + w}[align]
        anchor = {"left": "start", "center": "middle", "right": "end"}[align]
        extra = (' font-weight="700"' if bold else "") + (' font-style="italic"' if italic else "")
        svg.append(f'<text x="{ax}" y="{y + h / 2}" font-family=\'{FAM}\' font-size="{size}" fill="{color}" text-anchor="{anchor}" '
                   f'dominant-baseline="central"{extra}>{esc(s)}</text>')

    def rect(x, y, w, h, fill, stroke, hdr_h=None, dashed=False):
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        cells.append(f'<mxCell id="{nid()}" value="" style="rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={stroke};'
                     f'strokeWidth=2;{"dashed=1;" if dashed else ""}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#FFFFFF" stroke="{stroke}" stroke-width="2"{dash}/>')
        if hdr_h:
            cells.append(f'<mxCell id="{nid()}" value="" style="rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};'
                         f'strokeWidth=2;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{hdr_h}" as="geometry" /></mxCell>')
            svg.append(f'<path d="M{x},{y + hdr_h} V{y + 8} a8,8 0 0 1 8,-8 H{x + w - 8} a8,8 0 0 1 8,8 V{y + hdr_h} Z" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')

    def draw_table(t):
        x, y, w, h = box[t]
        kind = KIND.get(t, "dim")
        fill, stroke = FILL[kind]
        if compact:
            fill, stroke, ink = BRAND[kind]
            rect(x, y, w, h, fill, stroke, None if kind == "bridge" else h, dashed=kind == "bridge")
            text(x + 4, y + 3, w - 8, 26, t, 15, ink, True, "center")
            text(x + 4, y + 27, w - 8, 22, f"{ROWS[t]} rows", 12, ink, False, "center")
            return
        rect(x, y, w, h, fill, stroke, HDR)
        text(x + 12, y + 2, w - 24, HDR - 4, f"{t}  ·  {ROWS[t]} rows", 15, INK, True)
        for i, c in enumerate(TABLES[t]):
            ry = y + HDR + i * ROW
            if c["mark"]:
                text(x + 8, ry, MARK_W - 8, ROW, c["mark"], 11, MUTED, True)
            text(x + MARK_W, ry, w - MARK_W - 100, ROW, c["name"], 13, MUTED if c["hidden"] else INK, bool(c["mark"]), italic=c["hidden"])
            text(x + w - 112, ry, 100, ROW, c["type"], 12, MUTED, align="right")

    # ports: where each line meets its box. A side shared by several lines is shared out evenly (compact), or each line meets its key row.
    ends = defaultdict(list)  # (table, side) -> list of line ids in drawing order
    spec = []
    for ft, fcol, tt, tcol, active in RELS:
        parent, child = tt, ft
        key = next(k for k in LINES if k[0] == parent and k[2] == child)
        lane = DELIVERY_LANE if not active else LINES[key]
        spec.append((parent, key[1], tcol, child, key[3], fcol, active, lane))
    for i, (p, ps, _, c, cs, _, _, _) in enumerate(spec):
        ends[(p, ps)].append(i)
        ends[(c, cs)].append(i)

    def port(table, side, col, line_id):
        x, y, w, h = box[table]
        group = ends[(table, side)]
        if side in "LR":
            if compact:
                py = y + h * (group.index(line_id) + 1) / (len(group) + 1)
            else:
                py = y + HDR + ROW * [c["name"] for c in TABLES[table]].index(col) + ROW // 2
                same = [j for j in group if spec[j][2 if spec[j][0] == table else 5] == col]
                if len(same) > 1:
                    py += (same.index(line_id) - (len(same) - 1) / 2) * 9  # two lines on one key row (Date): side by side
            return (x if side == "L" else x + w), py
        px = x + (w / 2 if compact else 36)
        return px, (y if side == "T" else y + h)

    def route(p1, s1, p2, s2, lane):
        (x1, y1), (x2, y2) = p1, p2
        if s1 in "LR" and s2 in "LR":
            if y1 == y2:
                return [p1, p2]
            mx = x1 + (x2 - x1) * lane
            return [p1, (mx, y1), (mx, y2), p2]
        if s1 in "TB" and s2 in "TB":
            if x1 == x2:
                return [p1, p2]
            my = y1 + (y2 - y1) * lane
            return [p1, (x1, my), (x2, my), p2]
        return [p1, (x1, y2), p2] if s1 in "TB" else [p1, (x2, y1), p2]

    def unit(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy)
        return dx / n, dy / n

    def line(points, active):
        points = [(round(a, 1), round(b, 1)) for a, b in points]
        dash = "" if active else ' stroke-dasharray="7 5"'
        svg.append(f'<polyline points="{" ".join(f"{a},{b}" for a, b in points)}" fill="none" stroke="{EDGE}" stroke-width="2"{dash}/>')
        (ox, oy), (mx, my) = points[0], points[-1]
        dx, dy = unit(points[0], points[1])
        px, py = -dy, dx
        svg.append(f'<line x1="{ox + dx * 12 - px * 8}" y1="{oy + dy * 12 - py * 8}" x2="{ox + dx * 12 + px * 8}" y2="{oy + dy * 12 + py * 8}" stroke="{EDGE}" stroke-width="2"/>')
        ex, ey = unit(points[-1], points[-2])
        qx, qy = -ey, ex
        for s in (-8, 0, 8):
            svg.append(f'<line x1="{mx + ex * 14 + qx * s}" y1="{my + ey * 14 + qy * s}" x2="{mx}" y2="{my}" stroke="{EDGE}" stroke-width="2"/>')
        wp = "".join(f'<mxPoint x="{a}" y="{b}" />' for a, b in points[1:-1])
        cells.append(f'<mxCell id="{nid()}" style="edgeStyle=none;rounded=0;html=1;strokeColor={EDGE};strokeWidth=2;{"" if active else "dashed=1;"}'
                     f'startArrow=ERmandOne;endArrow=ERmany;startSize=14;endSize=14;" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{ox}" y="{oy}" as="sourcePoint" /><mxPoint x="{mx}" y="{my}" as="targetPoint" /><Array as="points">{wp}</Array></mxGeometry></mxCell>')

    W_ = max(b[0] + b[2] for b in box.values()) + 50
    folders = {}
    for n, f in MEAS:
        folders.setdefault(f, []).append(n)
    meas_lines = [f"{folder}: " + ", ".join(names) for folder, names in folders.items()]
    if not compact:
        text(50, 24, 1200, 46, "Data model: facts, header, bridge and normalized dimensions", 30, INK, True)
        text(50, 66, W_ - 100, 24, "Blue: facts and the order header. Orange: bridge. Green: dimensions. PK key, FK foreign key, italic = hidden column. "
                                   "Every line is one to many, the one side filters the many side. Dashed: inactive.", 13, MUTED)
    start = len(svg)
    for t in TABLES:
        draw_table(t)
    for i, (p, ps, pcol, c, cs, ccol, active, lane) in enumerate(spec):
        line(route(port(p, ps, pcol, i), ps, port(c, cs, ccol, i), cs, lane), active)
    # measures box: bottom left, under the customer side, in the columns the lines do not use
    mx_, my_ = box["Store Country"][0] if False else X_left(box), box["Sales"][1]
    if compact:
        mw, mh = 150, 52
        rect(mx_, my_, mw, mh, BRAND_MEASURE[0], BRAND_MEASURE[1], mh)
        text(mx_ + 4, my_ + 3, mw - 8, 26, "_Measures", 15, BRAND_MEASURE[2], True, "center")
        text(mx_ + 4, my_ + 27, mw - 8, 22, f"{len(MEAS)} measures", 12, BRAND_MEASURE[2], False, "center")
        H_ = max(b[1] + b[3] for b in box.values()) + 40
    else:
        mw = int(math.ceil(max(tw(s, 11) for s in meas_lines) + 30))
        mh = HDR + 24 * len(folders) + 8
        rect(mx_, my_, mw, mh, MEASURE[0], MEASURE[1], HDR, dashed=True)
        text(mx_ + 12, my_ + 2, mw - 24, HDR - 4, f"_Measures  ·  {len(MEAS)} measures", 15, INK, True)
        for i, s in enumerate(meas_lines):
            text(mx_ + 12, my_ + HDR + 4 + i * 24, mw - 24, 24, s, 11, INK)
        assert mx_ + mw < box["Store"][0] - 20 or my_ + mh < box["Store"][1], "the measures box would touch the Store column"
        H_ = max(max(b[1] + b[3] for b in box.values()), my_ + mh) + 50
    return cells, svg, start, W_, H_


def X_left(box):
    return 50


compact_only = len(sys.argv) > 2
cells, svg, start, W_, H_ = build(False)
mx = ('<mxfile host="app.diagrams.net"><diagram id="model" name="Data model"><mxGraphModel grid="0" page="1" '
      f'pageWidth="{W_}" pageHeight="{H_}" background="#FFFFFF" math="0" shadow="0"><root><mxCell id="0" /><mxCell id="1" parent="0" />'
      + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
label = (f"Data model of the fixed report: the Sales fact ({ROWS['Sales']} rows) and its header Orders ({ROWS['Orders']}), a second fact Exchange Rate ({ROWS['Exchange Rate']}), "
         f"a Store Product bridge ({ROWS['Store Product']}) and {len(TABLES) - 4} normalized dimensions, one to many and single direction; Orders joins Date twice (order date active, "
         f"delivery date inactive); a _Measures table with {len(MEAS)} measures")
out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}" role="img" aria-label="{html.escape(label, quote=True)}" '
       f'content="{html.escape(mx, quote=True)}"><rect width="{W_}" height="{H_}" fill="#FFFFFF"/>' + "".join(svg) + "</svg>")
Path(OUT).write_text(out, encoding="utf-8")
print("wrote", OUT, W_, H_, "tables", len(TABLES), "relationships", len(RELS), "measures", len(MEAS))
if len(sys.argv) > 2:
    c2, s2, st2, w2, h2 = build(True)
    Path(sys.argv[2]).write_text(json.dumps({"w": w2, "h": h2, "body": "".join(s2[st2:]), "tables": len(TABLES) + 1, "rows": ROWS, "label": label,
                                             "measures": len(MEAS), "dims": len(TABLES) - len(KIND)}), encoding="utf-8")
