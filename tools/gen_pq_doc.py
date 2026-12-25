"""Writes powerbi/01-power-query.md from spec22.py: one Power Query block per table, so the doc, the TMDL partitions and the checks agree."""
from pathlib import Path

import spec22 as S

OUT = Path(__file__).resolve().parents[1] / "powerbi" / "01-power-query.md"
M_TYPE = {"i": "Int64.Type", "d": "type date", "t": "type text", "n": "type number"}
PLAIN = {"i": "whole number", "d": "date", "t": "text", "n": "decimal number"}


def m_code(table):
    cols = S.COLS[table]
    types = ",\n".join(f'            {{"{c}", {M_TYPE[t]}}}' for c, t in cols)
    return (f'let\n    Source = Csv.Document(\n        File.Contents(DataFolder & "{S.FILE(table)}.csv"),\n'
            f'        [Delimiter = ",", Columns = {len(cols)}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]\n    ),\n'
            f'    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),\n'
            f'    Types = Table.TransformColumnTypes(\n        Headers,\n        {{\n{types}\n        }},\n        "en-US"\n    )\nin\n    Types')


def type_line(table):
    groups = {}
    for c, t in S.COLS[table]:
        groups.setdefault(PLAIN[t], []).append(c)
    return "; ".join(f"{', '.join(v)}: {k}" for k, v in groups.items())


def first_sentence(text):
    return text.split(". ")[0].rstrip(".") + "."


rows = "\n".join(f"| `{t[0]}` | {t[1]} | {first_sentence(t[3])} |" for t in S.T)
blocks = ""
for t in S.T:
    blocks += (f"## {t[0]} (loaded)\n\n{t[3]}\n\n```m\n{m_code(t[0])}\n```\n\n"
               f"Column types: {type_line(t[0])}. File `output/{S.FILE(t[0])}.csv`, {len(S.COLS[t[0]])} columns.\n\n")
counts = ", ".join(f"{t[0]} <!--n:{t[2]}-->0<!--/n-->" for t in S.T)
doc = f'''# 1. Power Query: the files of the model

The fixed report reads seven files the notebook writes from the client's flat export (`python`: `analysis/analysis.ipynb`), one per table: the facts `sales.csv` (one row per order line, with its order's customer, store, currency and dates) and `exchange_rate.csv` (one row per currency per day), the bridge `store_product.csv`, and four dimensions: `customer.csv`, `store.csv`, `product.csv` and `currency.csv`. Each dimension has one row per key and carries all of its attributes, so every dimension is one hop from a fact. Uniqueness is checked in SQL. Power Query only connects, types and names: no `Table.Distinct` over two million rows. The attribute columns of each dimension are set under `dimensions` in `config/client.yaml`; the keys, dates, numbers, country, product name, category and subcategory come from `columns`; the age bands are cut at `age_band_edges`.

The notebook makes two keys, because the export has none: `Currency Key` and `Age Band Key` (1, 2, 3, the sort order of `Age Band`), the same on every run. Customer, store, product and order keep the export's key. Every dimension also has an **Unknown member** with key -1 (and `Unknown` in its text columns), for a row whose key is missing; nothing in the demo points at it, and the notebook counts that. A blank text value in the export (the demo has blank companies) is written as `Unknown`. The currency names come from a static ISO list in the notebook. The Date table is added in DAX in [02-model.md](02-model.md). Run the notebook first, then refresh.

**Before you load anything:** File > Options and settings > Options > Current File > Data Load > untick **Auto date/time**. Do it first, so Power BI never builds its hidden date tables.

For each query below: Home > Get data > Blank query, then Home > Advanced Editor, select everything, paste the code, Done. Rename the query (right-click > Rename) to the name in the heading.

| Query | Kind | What it is |
|---|---|---|
| `DataFolder` | Parameter | The repo's `output` folder, which holds the seven files |
{rows}

## DataFolder

This is the one place to change on another machine: Home > Transform data > the `DataFolder` query > Current Value (or Home > Manage Parameters). Replace the path with your clone's `output` folder and keep the backslash at the end. Every other query builds its file path from it. The saved project holds the path of the laptop it was built on.

```m
"C:\\path\\to\\the\\repo\\output\\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
```

Every query below has the same three steps: Source (read the CSV as UTF-8; **`Columns` is the number of columns in that file**, so change it if a file changes), Headers (first row becomes headers), Types (set each column's type with the en-US culture, so the dots in the prices read as decimals on any Windows locale). The keys of the export are whole numbers; if a client's keys are text, set them to `type text` here and in the queries below.

{blocks}Then Home > Close & Apply. The first refresh reads the 2.1 million row `sales.csv` once and each other file once; Power BI Desktop loads the tables in parallel, so close other large programs before the first refresh.

**Check after loading** (Table view, row count at the bottom left; each dimension counts its Unknown member): {counts}.
'''
OUT.write_text(doc, encoding="utf-8")
print("wrote", OUT, len(doc))
