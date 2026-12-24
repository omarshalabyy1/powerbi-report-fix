"""Writes powerbi/sales-after.SemanticModel (TMDL) for the 22-table model from spec22.py, the M blocks of powerbi/01-power-query.md,
the Date DAX of powerbi/02-model.md and the measures of powerbi/03-measures.dax. Replaces build_pbip.build_after_model."""
import shutil

import build_pbip as bp  # noqa: E402
import spec22 as S  # noqa: E402

T, q, w, gid = bp.T, bp.q, bp.w, bp.gid
DTYPE = {"i": "int64", "d": "dateTime", "t": "string", "n": "double"}
bp.SORT_KEYS = {("Date", "Month Number"), ("Age Band", "Age Band Key")}  # a sort-by column must stay available in MDX
PLACE_UNKNOWN = " It has an Unknown member (key -1) for a row whose key is missing."


def build_after_model(proj, sm):
    mq = bp.md_blocks(bp.PB / "01-power-query.md", "m")
    key = lambda start: next(k for k in mq if k.startswith(start))
    folder = str(bp.ROOT / "output") + "\\"
    param = mq[key("DataFolder")].replace(r"C:\path\to\the\repo\output" + "\\", folder)
    assert folder in param
    dax = bp.md_blocks(bp.PB / "02-model.md", "dax")
    date_expr = next(v for v in dax.values() if v.startswith("Date =")).split("=", 1)[1].strip("\n")
    _, measures = bp.parse_dax(bp.PB / "03-measures.dax")
    assert len(measures) == 17, len(measures)
    for m in measures:
        m["desc"] = m["desc"][:1].upper() + m["desc"][1:]
    loaded = [t[0] for t in S.T]
    d = sm / "definition"
    w(d / "database.tmdl", f"database\n{T}compatibilityLevel: 1600\n")
    w(d / "model.tmdl", bp.model_tmdl(loaded + ["Date", "_Measures"], ["DataFolder"], auto_date=False, queries=loaded, discourage=True))
    w(d / "expressions.tmdl", bp.tmdl_expression("DataFolder", param, proj, parameter=True))

    for name, kind, _, desc, cols in S.T:
        text = bp.table_head(proj, name, desc + (PLACE_UNKNOWN if kind == "Dimension" else ""))
        for i, (col, t, _d) in enumerate(cols):
            hidden = name in S.HIDE_ALL or col.endswith(" Key") or (name, col) in S.HIDE_EXTRA
            is_key = kind in ("Dimension", "Header") and i == 0
            fmt = S.FORMAT.get(col) or ("0" if col.endswith(" Key") else None)
            text += bp.tmdl_column(proj, name, col, DTYPE[t], fmt=fmt, hidden=hidden, summ="none", key=is_key,
                                   sort=S.SORT_BY.get((name, col)), desc=_d, category=S.CATEGORY.get((name, col))) + "\n"
        text += bp.tmdl_partition(name, mq[key(f"{name} (loaded)")]) + f"\n{T}annotation PBI_ResultType = Table\n"
        w(d / "tables" / f"{name}.tmdl", text)

    date = bp.table_head(proj, "Date", "Dimension. When: one row per calendar day, marked as the date table. Orders join on the order date "
                                       "(active) and on the delivery date (inactive, switched on by Avg Delivery Days); Exchange Rate joins on its date. "
                                       "All time comparisons (previous year) run on it.", category="Time")
    for col, dt, fmt, hid, desc, fo, cat, is_key in bp.DATE_COLS:
        date += bp.tmdl_column(proj, "Date", col, dt, fmt=fmt, hidden=hid, summ="none", key=is_key, calc_source=True, folder=fo,
                               sort="Month Number" if col == "Month" else None, desc=desc) + "\n"
    date += bp.tmdl_hierarchy(proj, "Date", "Date Hierarchy", ["Year", "Quarter", "Month", "Date"], "Calendar", "Drill from year to quarter, month and day.") + "\n"
    body = "\n".join(f"{T * 4}{l}" for l in date_expr.splitlines())
    date += f"{T}partition Date = calculated\n{T * 2}mode: import\n{T * 2}source =\n{body}\n"
    w(d / "tables" / "Date.tmdl", date)

    mt = bp.table_head(proj, "_Measures", "Holds every measure of the report, in display folders. It has no data: its one column is hidden.")
    mt += f"{T}column Value\n{T * 2}dataType: int64\n{T * 2}isHidden\n{T * 2}lineageTag: {gid(proj, '_Measures', 'col')}\n"
    mt += f"{T * 2}summarizeBy: none\n{T * 2}isNameInferred\n{T * 2}sourceColumn: [Value]\n\n{T * 2}annotation SummarizationSetBy = Automatic\n\n"
    for m in measures:
        mt += bp.tmdl_measure(proj, "_Measures", m) + "\n"
    mt += f"{T}partition _Measures = calculated\n{T * 2}mode: import\n{T * 2}source = {{ 1 }}\n"
    w(d / "tables" / "_Measures.tmdl", mt)

    rel = ""
    for ft, fcol, tt, tcol, active in S.RELS:  # one to many, single direction (the default): the one side filters the many side
        rel += (f"relationship {gid(proj, 'rel', ft, fcol, tt)}\n" + ("" if active else f"{T}isActive: false\n") +
                f"{T}fromColumn: {q(ft)}.{q(fcol)}\n{T}toColumn: {q(tt)}.{q(tcol)}\n\n")
    w(d / "relationships.tmdl", rel.rstrip("\n") + "\n")


if __name__ == "__main__":
    sm = bp.PB / "sales-after.SemanticModel"
    shutil.rmtree(sm / "definition")
    build_after_model("sales-after", sm)
    print("model written:", len(list((sm / "definition" / "tables").glob("*.tmdl"))), "tables,", len(S.RELS), "relationships")
