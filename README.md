<p align="center">
  <img width="100%" src="docs/header.svg" alt="Power BI report fix: a slow sales report rebuilt as a normalized data model with clean DAX, with the same numbers.">
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1200&color=2DD4BF&center=true&vCenter=true&width=760&lines=Slow+report+in.+Clean+model+out.;Measure.+Model.+DAX.+Check.+Hand+over.;One+set+of+check+numbers" alt="Slow report in. Clean model out.">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Power_BI-DAX_%26_Power_Query-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI, DAX and Power Query">
  <img src="https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python and pandas">
  <img src="https://img.shields.io/badge/DuckDB-Checks-FFF000?style=for-the-badge&logo=duckdb&logoColor=black" alt="DuckDB">
</p>

> 📖 **New to data?** [The project explained, from zero](docs/explained.md): every word, every number and the interview questions, in plain words.

<h3 align="center"><!--n:headline-->2,098,633 sales rows: a 35-column flat table rebuilt as a model of 22 tables, with the check numbers both reports must match.<!--/n--></h3>

## The problem

The sales report takes ages to open, so people stop using it and go back to Excel. Nobody trusts a number they can't get quickly, and nobody wants to touch a model they can't read.

Slow reports usually get that way for the same reasons: one wide table pulled straight from an export, Power BI's automatic date tables left on, calculated columns for every small sum, and measures that work row by row. The slow report here is built exactly that way on purpose (`powerbi/before/`), on <!--n:rows_million-->2.1 million<!--/n--> order lines, so the fix can be measured.

## 🛠️ The fix

<p align="center">
  <img width="100%" src="docs/how-it-works.svg" alt="How it works: 01 Measure, 02 Model, 03 DAX, 04 Check, 05 Hand over.">
</p>

<p align="center">
  <img width="100%" src="docs/before-after.svg" alt="Before: one flat table with hidden date tables and row-by-row DAX. After: a normalized model with facts, a header, a bridge and dimensions, a date table and simple DAX. Same numbers.">
</p>

- **Model.** The <!--n:flat_columns-->35<!--/n-->-column flat table becomes a normalized model of <!--n:model_tables-->22<!--/n--> tables: two facts (Sales, one row per order line with <!--n:fact_columns-->6<!--/n--> columns, and Exchange Rate), an Orders header, a Store Product bridge and <!--n:dimension_tables-->17<!--/n--> dimensions, with the place, product and brand hierarchies as chains of tables. Each product name is now stored once, not on every order line. Auto date/time is off, and one marked Date table drives all time logic. More tables mean more relationship hops, and the model has not been timed against the slow report yet.
- **DAX.** No calculated columns: amounts are computed inside the measures. `Avg Order Value` is one division instead of a loop over <!--n:orders_check-->159,695<!--/n--> orders in 2023; counts use `DISTINCTCOUNT` instead of building a table to count it; `Sales PY` uses `SAMEPERIODLASTYEAR` on the date table; results that are used twice are kept in variables. All <!--n:measure_count-->17<!--/n--> measures are in [`powerbi/03-measures.dax`](powerbi/03-measures.dax), next to the slow versions in [`powerbi/before/03-measures.dax`](powerbi/before/03-measures.dax).
- **Check.** Every card, chart and table is compared with numbers computed in SQL straight from the source ([`powerbi/06-checks.md`](powerbi/06-checks.md)). Both reports must show the same numbers, for example <!--n:sales_check-->$318,425,878<!--/n--> of sales in 2023, down <!--n:yoy_check_abs-->28.4%<!--/n--> on 2022, at a <!--n:margin_check-->56.0%<!--/n--> margin.

## 📈 The result

<p align="center">
  <img src="https://user-images.githubusercontent.com/74038190/221352987-68da234d-4d62-4e9d-9d7f-098dc657c2dc.gif" width="100" alt="Moving chart">
</p>

| | Before | After |
|---|---|---|
| Tables | 1 flat table | <!--n:model_tables-->22<!--/n-->: two facts, a header, a bridge and <!--n:dimension_tables-->17<!--/n--> dimensions |
| Columns in the biggest table | <!--n:slow_columns-->41<!--/n--> (<!--n:flat_columns-->35<!--/n--> + <!--n:calc_columns-->6<!--/n--> calculated) | <!--n:fact_columns-->6<!--/n--> (the Sales fact) |
| Calculated columns | <!--n:calc_columns-->6<!--/n--> | 0 |
| Hidden date tables | <!--n:slow_date_tables-->3<!--/n--> (auto date/time) | 0 |
| Numbers on the pages | as in [`06-checks.md`](powerbi/06-checks.md) | must match; checked once the reports are built |

<!--n:timings-->

Page load times and model size are measured next, in Power BI Desktop, from a cold cache, with the method in [`docs/measuring.md`](docs/measuring.md). The notebook reads the exports and works out the before and after numbers, and they are written here.

<!--/n-->

## 📸 Screenshots

Added once the reports are built.

## ▶️ Run it

<p align="center">
  <img src="https://user-images.githubusercontent.com/74038190/212284087-bbe7e430-757e-4901-90bf-4cd2ce3e1852.gif" width="100" alt="Code">
</p>

```bash
pip install -r requirements.txt
python data/demo/prepare_data.py
python config.py
jupyter nbconvert --to notebook --execute --inplace analysis/analysis.ipynb
python theme.py
python data/demo/publish.py
```

1. `data/demo/prepare_data.py` downloads the demo data (<!--n:archive_mb-->42 MB<!--/n-->), unpacks it and writes `data/input/sales_flat.csv` (<!--n:rows_million-->2.1 million<!--/n--> rows, <!--n:flat_mb-->801 MB<!--/n-->), the flat export the slow report reads. A client's export goes there instead ([input guide](data/input/README.md)).
2. `config.py` checks `config/client.yaml` and the export; the notebook computes every check number, writes the <!--n:table_files-->20<!--/n--> CSV files in `output/` (one per table of the fixed model), `powerbi/06-checks.md` and `output/numbers.json`; `theme.py` writes the Power BI theme from the config; `data/demo/publish.py` (demo only) writes the numbers into this README, the diagrams and the portfolio site's card.
3. Build and time both reports in Power BI Desktop with [`powerbi/08-build-checklist.md`](powerbi/08-build-checklist.md): click by click, with the numbers to check at each step, ending with the timing exports in `data/input/` ([method](docs/measuring.md)). Then rerun the notebook and `data/demo/publish.py`.

## 🏗️ For engineers

Every file the scripts and the notebook read and write, stage by stage: CSV files (`data/input/sales_flat.csv`, the export as received), the notebook (one CSV file per table in `output/`, plus the check numbers), Power Query (one query per file, typing it), the data model (the normalized model, [`powerbi/02-model.md`](powerbi/02-model.md)), the <!--n:measure_count-->17<!--/n--> DAX measures and the report pages (Overview, Products, Where, Stores and Currency; the slow report has the first two). The slow report loads the flat CSV straight into its pages, which is what makes it slow:

![High level architecture by tool: Source files, sales_flat.csv (2,098,633 rows, 35 columns); Python + DuckDB, config.py checks the mapped columns and analysis.ipynb writes one CSV file per table of the model and the check numbers; Power BI Desktop, Power Query reading each file, a normalized data model with two facts, a header, a bridge and the dimensions, the DAX measures; Report, the fixed report and the slow report reading sales_flat.csv as is](docs/architecture.drawio.svg)

The same steps in run order, from the flat export to the two reports:

![Data flow in five steps: 1 flat export sales_flat.csv (2,098,633 rows, 35 columns), 2 the notebook writes one CSV file per table and 06-checks.md, 3 Power Query reads each file into the model, 4 the DAX measures, 5 the fixed report, checked against 06-checks.md; branch: the slow report loads sales_flat.csv as is, with 35 + 6 calculated columns](docs/data-flow.drawio.svg)

The data model, with every column: facts, a header, a bridge and normalized dimensions:

![Data model: the Sales fact joined to its Orders header, a second fact Exchange Rate, a Store Product bridge, and normalized chains of dimensions for places, products, brands, stores and currencies, all one-to-many and single direction, with an inactive relationship for the delivery date](docs/star-schema.drawio.svg)

## 🗂️ Data

Contoso sales data made with SQLBI's [Contoso Data Generator V2](https://github.com/sql-bi/Contoso-Data-Generator-V2) (the ready-made 1M set, MIT licence): generated, not real, with <!--n:sales_rows-->2,098,633<!--/n--> order lines from <!--n:orders-->875,901<!--/n--> orders between <!--n:first_month-->January 2015<!--/n--> and <!--n:last_month-->April 2024<!--/n-->. `data/demo/prepare_data.py` joins its sales, customer, product and store tables into the one flat export the slow report is built on.

<p align="center">
  <img width="100%" src="docs/footer.svg" alt="The same numbers, in a report people open again.">
</p>
