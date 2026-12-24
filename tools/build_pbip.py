"""Helpers shared by model22.py and report_v2.py: TMDL and PBIR writers. Measures, M queries and the Date table are parsed from
powerbi/*.md and *.dax, not retyped. Not run by itself."""
import json
import re
import shutil
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PB = ROOT / "powerbi"
CFG = yaml.safe_load((ROOT / "config" / "client.yaml").read_text(encoding="utf-8"))
CUR = CFG["client"]["currency"]
CHECK_YEAR = int(CFG["report"]["check_year"])
BASE_THEME = Path(r"C:\Users\DELL\.claude\plugins\cache\power-bi-agentic-development\pbip\26.40.4\skills\pbir-format"
                  r"\examples\K201-MonthSlicer.Report\StaticResources\SharedResources\BaseThemes\CY24SU10.json")
NS = uuid.UUID("5d1f6e0a-7c1b-4c3e-9a55-0b6d6f0a4a11")
T = "\t"


def gid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


# ---------------------------------------------------------------- parse the docs
def md_blocks(path, lang):
    """{heading: code} for every fenced block, keyed by the nearest preceding '## ' heading."""
    out, head, inside, buf = {}, None, False, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not inside and line.startswith("#"):
            head = line.lstrip("#").strip()
        if line.startswith("```"):
            if inside:
                out.setdefault(head, "\n".join(buf))
                buf = []
            inside = not inside and line.strip() == f"```{lang}"
            continue
        if inside:
            buf.append(line)
    return out


def parse_dax(path):
    cols, measures = [], []
    section, folder, comments, cur = None, None, [], None
    for s in path.read_text(encoding="utf-8").splitlines():
        if s.startswith("// ====="):
            m = re.match(r"// ===== Display folder: (.+?) =====", s)
            if m:
                folder = m.group(1)
            section = "cols" if "Calculated columns" in s else "measures" if "Measures on" in s else section
            if section is None:
                section = "measures"
            comments = []
            continue
        if cur is not None:
            if s.strip() == "":
                measures.append(cur)
                cur, comments = None, []
            else:
                cur["body"].append(s)
            continue
        if s.startswith("//"):
            comments.append(s[2:].strip())
            continue
        if s.strip() == "":
            comments = []
            continue
        if section == "cols":
            name, expr = s.split(" = ", 1)
            cols.append((name, expr))
        elif s.endswith(" ="):
            name = s[:-2]
            desc = next((c for c in comments if c.startswith(name + ":")), "")[len(name) + 1:].strip()
            fmt = next((c[len("Format:"):].strip() for c in comments if c.startswith("Format:")), None)
            cur = {"name": name, "desc": desc, "fmt": fmt, "folder": folder, "body": []}
    if cur:
        measures.append(cur)
    return cols, measures


def fmt_string(f):
    return f'"{CUR}"{f.split("+", 1)[1].strip()}' if f.startswith("client.currency") else f


# ---------------------------------------------------------------- TMDL
def q(name):
    return f"'{name}'" if re.search(r"[^A-Za-z0-9_]", name) else name


def tmdl_measure(proj, table, m):
    out = []
    if m["desc"]:
        out.append(f"{T}/// {m['desc']}")
    out.append(f"{T}measure {q(m['name'])} =")
    out += [f"{T * 3}{b}" for b in m["body"]]
    out.append(f"{T * 2}formatString: {fmt_string(m['fmt'])}")
    if m["folder"]:
        out.append(f"{T * 2}displayFolder: {m['folder']}")
    out.append(f"{T * 2}lineageTag: {gid(proj, table, m['name'])}")
    return "\n".join(out) + "\n"


SORT_KEYS = {"Month Number", "Age Band Sort"}


def tmdl_column(proj, table, name, dtype, fmt=None, hidden=False, summ=None, sort=None, key=False, src=None, expr=None,
                calc_source=None, desc=None, folder=None, category=None):
    out = [f"{T}/// {desc}"] if desc else []
    out.append(f"{T}column {q(name)}" + (f" = {expr}" if expr else ""))
    out.append(f"{T * 2}dataType: {dtype}")
    if fmt:
        out.append(f"{T * 2}formatString: {fmt}")
    if hidden:
        out.append(f"{T * 2}isHidden")
        if (table, name) not in SORT_KEYS:  # a sort-by column must stay available in MDX
            out.append(f"{T * 2}isAvailableInMdx: false")
    if key:
        out.append(f"{T * 2}isKey")
    if folder:
        out.append(f"{T * 2}displayFolder: {folder}")
    if category:
        out.append(f"{T * 2}dataCategory: {category}")
    out.append(f"{T * 2}lineageTag: {gid(proj, table, 'col', name)}")
    if summ:
        out.append(f"{T * 2}summarizeBy: {summ}")
    if calc_source:
        out.append(f"{T * 2}isNameInferred")
        out.append(f"{T * 2}sourceColumn: [{name}]")
    elif not expr:
        out.append(f"{T * 2}sourceColumn: {name}")
    if sort:
        out.append(f"{T * 2}sortByColumn: {q(sort)}")
    out += ["", f"{T * 2}annotation SummarizationSetBy = Automatic"]
    if dtype == "dateTime":  # date only, no time (Desktop writes the same annotation)
        out += ["", f"{T * 2}annotation UnderlyingDateTimeDataType = Date"]
    return "\n".join(out) + "\n"


def tmdl_partition(table, m_code, lines_prefix=4):
    body = "\n".join(f"{T * lines_prefix}{l}" for l in m_code.splitlines())
    return f"{T}partition {q(table)} = m\n{T * 2}mode: import\n{T * 2}source =\n{body}\n"


def tmdl_expression(name, code, proj, parameter=False):
    if parameter:
        head = f"expression {q(name)} = {code.strip()}"
        body = ""
    else:
        head = f"expression {q(name)} ="
        body = "\n" + "\n".join(f"{T * 2}{l}" for l in code.splitlines())
    res = "PBI_ResultType = Text" if parameter else "PBI_ResultType = Table"
    return (f"{head}{body}\n{T}lineageTag: {gid(proj, 'expr', name)}\n\n{T}annotation {res}\n")


# ---------------------------------------------------------------- semantic models
def model_tmdl(tables, expressions, auto_date, queries=None, discourage=False):
    qorder = json.dumps(expressions + (queries if queries is not None else tables))
    refs = "\n".join(f"ref table {q(t)}" for t in tables)
    if expressions:
        refs += "\n\n" + "\n".join(f"ref expression {q(e)}" for e in expressions)
    flag = f"{T}discourageImplicitMeasures\n" if discourage else ""
    return (f"model Model\n{T}culture: en-US\n{T}defaultPowerBIDataSourceVersion: powerBI_V3\n{flag}{T}sourceQueryCulture: en-US\n"
            f"{T}dataAccessOptions\n{T * 2}legacyRedirects\n{T * 2}returnErrorValuesAsNull\n\n"
            f"annotation __PBI_TimeIntelligenceEnabled = {1 if auto_date else 0}\n\n"
            f"annotation PBI_QueryOrder = {qorder}\n\n{refs}\n")


def tmdl_hierarchy(proj, table, name, levels, folder=None, desc=None):
    out = [f"{T}/// {desc}"] if desc else []
    out.append(f"{T}hierarchy {q(name)}")
    if folder:
        out.append(f"{T * 2}displayFolder: {folder}")
    out.append(f"{T * 2}lineageTag: {gid(proj, table, 'hier', name)}")
    for lv in levels:
        out += ["", f"{T * 2}level {q(lv)}", f"{T * 3}lineageTag: {gid(proj, table, 'hier', name, lv)}", f"{T * 3}column: {q(lv)}"]
    return "\n".join(out) + "\n"


def table_head(proj, name, desc, category=None):
    out = f"{T}".join([""]) if False else ""
    head = f"/// {desc}\ntable {q(name)}\n"
    if category:
        head += f"{T}dataCategory: {category}\n"
    return head + f"{T}lineageTag: {gid(proj, name)}\n\n"


DATE_COLS = [
    ("Date", "dateTime", "yyyy-mm-dd", False, "Calendar day. One row per day, marked as the date table.", "Calendar", None, True),
    ("Year", "int64", "0", False, "Calendar year.", "Calendar", None, False),
    ("Quarter", "string", None, False, "Calendar quarter: Q1 to Q4.", "Calendar", None, False),
    ("Month Number", "int64", "0", True, "Month of the year, 1 to 12: the sort order of Month.", None, None, False),
    ("Month", "string", None, False, "Month name, abbreviated (Jan to Dec); sorted by month number.", "Calendar", None, False),
    ("Year Month", "string", None, False, "Year and month as 2023-01; sorts in calendar order.", "Calendar", None, False)]


# ---------------------------------------------------------------- PBIR report
V = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def col_field(ent, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}}


MEAS_ENT = "Sales"  # the table that holds the measures; report_v2 sets "_Measures" for the fixed report


def meas_field(prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": MEAS_ENT}}, "Property": prop}}


def make_fields(kind):
    if kind == "before":
        pick = lambda ent, prop: ("Sales", prop)
    else:  # the fixed report: each field from its own table
        pick = lambda ent, prop: (ent, prop)
    f = {"Year": pick("Date", "Year"), "Month": pick("Date", "Month"), "Country": pick("Customer", "Country"),
         "Category": pick("Product", "Category"), "Subcategory": pick("Product", "Subcategory"),
         "Product Name": pick("Product", "Product Name")}
    if kind == "after":  # the normalized tables of the fixed model
        f.update({"Country": ("Country", "Country"), "Category": ("Category", "Category"),
                  "Subcategory": ("Subcategory", "Subcategory"), "Continent": ("Continent", "Continent"),
                  "State": ("State", "State"), "City": ("City", "City"), "Store Country": ("Store Country", "Store Country"),
                  "Age Band": ("Age Band", "Age Band"), "Occupation": ("Occupation", "Occupation"), "Store": ("Store", "Store"),
                  "Manufacturer": ("Manufacturer", "Manufacturer"), "Brand": ("Brand", "Brand"), "Color": ("Color", "Color"),
                  "Currency Code": ("Currency", "Currency Code"), "Currency Name": ("Currency", "Currency Name"),
                  "Year Month": ("Date", "Year Month"), "Gender": ("Customer", "Gender")})
    return f


def fld(F, key):
    e, p = F[key]
    return col_field(e, p)


def proj_col(F, key, active=None):
    e, p = F[key]
    d = {"field": col_field(e, p), "queryRef": f"{e}.{p}", "nativeQueryRef": p}
    if active is not None:
        d["active"] = active
    return d


def proj_m(name):
    return {"field": meas_field(name), "queryRef": f"{MEAS_ENT}.{name}", "nativeQueryRef": name}


def sort_m(name, direction):
    return {"field": meas_field(name), "direction": direction}


def sort_c(F, key, direction):
    return {"field": fld(F, key), "direction": direction}


def container(name, x, y, w_, h, z, visual):
    return {"$schema": V, "name": name, "position": {"x": x, "y": y, "z": z, "height": h, "width": w_, "tabOrder": z},
            "visual": visual}


def vco_title(show, text=None):
    p = {"show": lit("true" if show else "false")}
    if text:
        p["text"] = lit(f"'{text}'")
    return {"title": [{"properties": p}]}


def slicer(F, name, x, y, z, key, group, single, default=None):
    sel = {"singleSelect": lit("true" if single else "false")}
    if not single:
        sel["selectAllCheckboxEnabled"] = lit("false")
    objects = {"data": [{"properties": {"mode": lit("'Dropdown'")}}], "selection": [{"properties": sel}],
               "header": [{"properties": {"show": lit("true")}}]}
    e, p = F[key]
    if default is not None:
        objects["general"] = [{"properties": {"filter": {"filter": {
            "Version": 2, "From": [{"Name": "d", "Entity": e, "Type": 0}],
            "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}},
                                                                        "Property": p}}],
                                            "Values": [[{"Literal": {"Value": f"{default}L"}}]]}}}]}}}}]
    return container(name, x, y, 180 if key != "Category" and key != "Country" else 180, 60, z, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proj_col(F, key, True)]}}},
        "objects": objects,
        "syncGroup": {"groupName": group, "fieldChanges": True, "filterChanges": True},
        "drillFilterOtherVisuals": True})


def interactions(sources, targets, none_targets):
    out = []
    for s_ in sources:
        out += [{"source": s_, "target": t, "type": "DataFilter"} for t in targets if t != s_]
        out += [{"source": s_, "target": t, "type": "NoFilter"} for t in none_targets]
    return out


PAGE = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json"


def build_report_shell(kind, proj, rp):
    d = rp / "definition"
    w(rp / "definition.pbir", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{proj}.SemanticModel"}}}, indent=2))
    w(rp / ".platform", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": proj}, "config": {"version": "2.0", "logicalId": gid(proj, "report")}},
        indent=2))
    w(d / "version.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0"}, indent=2))
    theme_name = "ReportFixTheme.json"
    w(d / "report.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"},
                          "type": "SharedResources"},
            "customTheme": {"name": theme_name, "reportVersionAtImport": {"visual": "2.1.0", "report": "2.1.0", "page": "2.0.0"},
                            "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": theme_name, "path": theme_name, "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "useEnhancedTooltips": True}}, indent=2))
    (rp / "StaticResources" / "SharedResources" / "BaseThemes").mkdir(parents=True, exist_ok=True)
    (rp / "StaticResources" / "RegisteredResources").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BASE_THEME, rp / "StaticResources" / "SharedResources" / "BaseThemes" / "CY24SU10.json")
    shutil.copyfile(PB / "05-theme.json", rp / "StaticResources" / "RegisteredResources" / theme_name)

    w(d / "pages" / "pages.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": ["overview", "products"], "activePageName": "overview"}, indent=2))


# ---------------------------------------------------------------- project shell
def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text if text.endswith("\n") else text + "\n").encode("utf-8"))
