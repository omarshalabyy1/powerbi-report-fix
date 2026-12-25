# 1. Power Query: the files of the model

The fixed report reads seven files the notebook writes from the client's flat export (`python`: `analysis/analysis.ipynb`), one per table: the facts `sales.csv` (one row per order line, with its order's customer, store, currency and dates) and `exchange_rate.csv` (one row per currency per day), the bridge `store_product.csv`, and four dimensions: `customer.csv`, `store.csv`, `product.csv` and `currency.csv`. Each dimension has one row per key and carries all of its attributes, so every dimension is one hop from a fact. Uniqueness is checked in SQL. Power Query only connects, types and names: no `Table.Distinct` over two million rows. The attribute columns of each dimension are set under `dimensions` in `config/client.yaml`; the keys, dates, numbers, country, product name, category and subcategory come from `columns`; the age bands are cut at `age_band_edges`.

The notebook makes two keys, because the export has none: `Currency Key` and `Age Band Key` (1, 2, 3, the sort order of `Age Band`), the same on every run. Customer, store, product and order keep the export's key. Every dimension also has an **Unknown member** with key -1 (and `Unknown` in its text columns), for a row whose key is missing; nothing in the demo points at it, and the notebook counts that. A blank text value in the export (the demo has blank companies) is written as `Unknown`. The currency names come from a static ISO list in the notebook. The Date table is added in DAX in [02-model.md](02-model.md). Run the notebook first, then refresh.

**Before you load anything:** File > Options and settings > Options > Current File > Data Load > untick **Auto date/time**. Do it first, so Power BI never builds its hidden date tables.

For each query below: Home > Get data > Blank query, then Home > Advanced Editor, select everything, paste the code, Done. Rename the query (right-click > Rename) to the name in the heading.

| Query | Kind | What it is |
|---|---|---|
| `DataFolder` | Parameter | The repo's `output` folder, which holds the seven files |
| `Sales` | Fact | Fact table. |
| `Exchange Rate` | Fact | Fact table. |
| `Store Product` | Bridge | Bridge table. |
| `Customer` | Dimension | Dimension. |
| `Store` | Dimension | Dimension. |
| `Product` | Dimension | Dimension. |
| `Currency` | Dimension | Dimension. |

## DataFolder

This is the one place to change on another machine: Home > Transform data > the `DataFolder` query > Current Value (or Home > Manage Parameters). Replace the path with your clone's `output` folder and keep the backslash at the end. Every other query builds its file path from it. The saved project holds the path of the laptop it was built on.

```m
"C:\path\to\the\repo\output\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
```

Every query below has the same three steps: Source (read the CSV as UTF-8; **`Columns` is the number of columns in that file**, so change it if a file changes), Headers (first row becomes headers), Types (set each column's type with the en-US culture, so the dots in the prices read as decimals on any Windows locale). The keys of the export are whole numbers; if a client's keys are text, set them to `type text` here and in the queries below.

## Sales (loaded)

Fact table. One row per order line: the product, quantity, net price and unit cost, with the date, delivery date, customer, store and currency of its order. Every column is hidden; the amounts come from the measures.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "sales.csv"),
        [Delimiter = ",", Columns = 11, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Order Key", Int64.Type},
            {"Line Number", Int64.Type},
            {"Product Key", Int64.Type},
            {"Customer Key", Int64.Type},
            {"Store Key", Int64.Type},
            {"Currency Key", Int64.Type},
            {"Order Date", type date},
            {"Delivery Date", type date},
            {"Quantity", Int64.Type},
            {"Net Price", type number},
            {"Unit Cost", type number}
        },
        "en-US"
    )
in
    Types
```

Column types: Order Key, Line Number, Product Key, Customer Key, Store Key, Currency Key, Quantity: whole number; Order Date, Delivery Date: date; Net Price, Unit Cost: decimal number. File `output/sales.csv`, 11 columns.

## Exchange Rate (loaded)

Fact table. One row per currency per day that has an order in that currency: how many units of the currency one US dollar bought that day. Every column is hidden; Avg Exchange Rate averages it.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "exchange_rate.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Date", type date},
            {"Currency Key", Int64.Type},
            {"Rate", type number}
        },
        "en-US"
    )
in
    Types
```

Column types: Date: date; Currency Key: whole number; Rate: decimal number. File `output/exchange_rate.csv`, 3 columns.

## Store Product (loaded)

Bridge table. One row per store and product pair that has sold, at any time: the many-to-many between stores and products, used for coverage. It filters one way only: Store and Product filter it.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "store_product.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Store Key", Int64.Type},
            {"Product Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Store Key, Product Key: whole number. File `output/store_product.csv`, 2 columns.

## Customer (loaded)

Dimension. Who bought: one row per customer, with job, age group and the place they live (City, State, Country, Continent).

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "customer.csv"),
        [Delimiter = ",", Columns = 12, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Customer Key", Int64.Type},
            {"Customer Name", type text},
            {"Gender", type text},
            {"Age", Int64.Type},
            {"Company", type text},
            {"Occupation", type text},
            {"Age Band Key", Int64.Type},
            {"Age Band", type text},
            {"City", type text},
            {"State", type text},
            {"Country", type text},
            {"Continent", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Customer Key, Age, Age Band Key: whole number; Customer Name, Gender, Company, Occupation, Age Band, City, State, Country, Continent: text. File `output/customer.csv`, 12 columns.

## Store (loaded)

Dimension. Where it was sold: one row per store (the online store included).

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "store.csv"),
        [Delimiter = ",", Columns = 4, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Store Key", Int64.Type},
            {"Store", type text},
            {"Store State", type text},
            {"Store Country", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Store Key: whole number; Store, Store State, Store Country: text. File `output/store.csv`, 4 columns.

## Product (loaded)

Dimension. What was sold: one row per product, with its subcategory, category, brand, manufacturer and colour.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "product.csv"),
        [Delimiter = ",", Columns = 7, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Product Key", Int64.Type},
            {"Product Name", type text},
            {"Subcategory", type text},
            {"Category", type text},
            {"Brand", type text},
            {"Manufacturer", type text},
            {"Color", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Product Key: whole number; Product Name, Subcategory, Category, Brand, Manufacturer, Color: text. File `output/product.csv`, 7 columns.

## Currency (loaded)

Dimension. One row per currency an order can be placed in.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "currency.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Currency Key", Int64.Type},
            {"Currency Code", type text},
            {"Currency Name", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Currency Key: whole number; Currency Code, Currency Name: text. File `output/currency.csv`, 3 columns.

Then Home > Close & Apply. The first refresh reads the 2.1 million row `sales.csv` once and each other file once; Power BI Desktop loads the tables in parallel, so close other large programs before the first refresh.

**Check after loading** (Table view, row count at the bottom left; each dimension counts its Unknown member): Sales <!--n:rows_sales-->2,098,633<!--/n-->, Exchange Rate <!--n:rows_exchange_rate-->16,769<!--/n-->, Store Product <!--n:rows_store_product-->146,396<!--/n-->, Customer <!--n:rows_customer-->88,064<!--/n-->, Store <!--n:rows_store-->73<!--/n-->, Product <!--n:rows_product-->2,518<!--/n-->, Currency <!--n:rows_currency-->6<!--/n-->.
