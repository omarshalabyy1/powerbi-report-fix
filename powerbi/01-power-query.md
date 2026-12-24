# 1. Power Query: the files of the model

The fixed report reads twenty files the notebook writes from the client's flat export (`python`: `analysis/analysis.ipynb`), one per table: the facts `sales.csv` (one row per order line) and `exchange_rate.csv` (one row per currency per day), the header `orders.csv` (one row per order), the bridge `store_product.csv`, and sixteen dimensions. Every dimension has one row per key, built in SQL, uniqueness checked. Power Query only connects, types and names: no `Table.Distinct` over two million rows. The attribute columns of each dimension are set under `dimensions` in `config/client.yaml`; the keys, dates, numbers, country, product name, category and subcategory come from `columns`; the age bands are cut at `age_band_edges`.

The notebook makes the keys. Continent, country, state, city, occupation, age band, colour, manufacturer, brand, category, subcategory, currency and store country have no key in the export, so they get an integer surrogate key: 1, 2, 3 in the order of the sorted values, the same on every run. Customer, store, product and order keep the export's key. Every dimension also has an **Unknown member** with key -1 (and `Unknown` in its text columns), for a row whose key is missing; nothing in the demo points at it, and the notebook counts that. A blank text value in the export (the demo has blank companies) is written as `Unknown`. The currency names come from a static ISO list in the notebook. The Date table is added in DAX in [02-model.md](02-model.md). Run the notebook first, then refresh.

**Before you load anything:** File > Options and settings > Options > Current File > Data Load > untick **Auto date/time**. Do it first, so Power BI never builds its hidden date tables.

For each query below: Home > Get data > Blank query, then Home > Advanced Editor, select everything, paste the code, Done. Rename the query (right-click > Rename) to the name in the heading.

| Query | Kind | What it is |
|---|---|---|
| `DataFolder` | Parameter | The repo's `output` folder, which holds the twenty files |
| `Sales` | Fact | Fact table. |
| `Orders` | Header | Header table. |
| `Exchange Rate` | Fact | Fact table. |
| `Store Product` | Bridge | Bridge table. |
| `Customer` | Dimension | Dimension. |
| `Occupation` | Dimension | Dimension. |
| `Age Band` | Dimension | Dimension. |
| `City` | Dimension | Dimension, last level of the place chain Continent, Country, State, City: one row per city of a state. |
| `State` | Dimension | Dimension, third level of the place chain: one row per state or region of a country. |
| `Country` | Dimension | Dimension, second level of the place chain: one row per country where customers live. |
| `Continent` | Dimension | Dimension, top level of the place chain: one row per continent. |
| `Store` | Dimension | Dimension. |
| `Store Country` | Dimension | Dimension. |
| `Product` | Dimension | Dimension. |
| `Subcategory` | Dimension | Dimension, second level of the product chain Category, Subcategory, Product. |
| `Category` | Dimension | Dimension, top level of the product chain. |
| `Brand` | Dimension | Dimension, second level of the chain Manufacturer, Brand, Product. |
| `Manufacturer` | Dimension | Dimension, top level of the brand chain. |
| `Color` | Dimension | Dimension. |
| `Currency` | Dimension | Dimension. |

## DataFolder

This is the one place to change on another machine: Home > Transform data > the `DataFolder` query > Current Value (or Home > Manage Parameters). Replace the path with your clone's `output` folder and keep the backslash at the end. Every other query builds its file path from it. The saved project holds the path of the laptop it was built on.

```m
"C:\path\to\the\repo\output\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
```

Every query below has the same three steps: Source (read the CSV as UTF-8; **`Columns` is the number of columns in that file**, so change it if a file changes), Headers (first row becomes headers), Types (set each column's type with the en-US culture, so the dots in the prices read as decimals on any Windows locale). The keys of the export are whole numbers; if a client's keys are text, set them to `type text` here and in the queries below.

## Sales (loaded)

Fact table. One row per order line: the product, quantity, net price and unit cost. The order (date, customer, store, currency) is in Orders. Every column is hidden; the amounts come from the measures.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "sales.csv"),
        [Delimiter = ",", Columns = 6, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Order Key", Int64.Type},
            {"Line Number", Int64.Type},
            {"Product Key", Int64.Type},
            {"Quantity", Int64.Type},
            {"Net Price", type number},
            {"Unit Cost", type number}
        },
        "en-US"
    )
in
    Types
```

Column types: Order Key, Line Number, Product Key, Quantity: whole number; Net Price, Unit Cost: decimal number. File `output/sales.csv`, 6 columns.

## Orders (loaded)

Header table. One row per order: when it was placed and delivered, by whom, in which store and currency. Sales holds its lines.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "orders.csv"),
        [Delimiter = ",", Columns = 6, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Order Key", Int64.Type},
            {"Order Date", type date},
            {"Delivery Date", type date},
            {"Customer Key", Int64.Type},
            {"Store Key", Int64.Type},
            {"Currency Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Order Key, Customer Key, Store Key, Currency Key: whole number; Order Date, Delivery Date: date. File `output/orders.csv`, 6 columns.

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

Dimension. Who bought: one row per customer. Where they live, their job and their age group are in City, Occupation and Age Band.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "customer.csv"),
        [Delimiter = ",", Columns = 8, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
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
            {"City Key", Int64.Type},
            {"Occupation Key", Int64.Type},
            {"Age Band Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Customer Key, Age, City Key, Occupation Key, Age Band Key: whole number; Customer Name, Gender, Company: text. File `output/customer.csv`, 8 columns.

## Occupation (loaded)

Dimension. One row per job title of a customer.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "occupation.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Occupation Key", Int64.Type},
            {"Occupation", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Occupation Key: whole number; Occupation: text. File `output/occupation.csv`, 2 columns.

## Age Band (loaded)

Dimension. One row per age group of customers, cut at the age_band_edges set in config/client.yaml.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "age_band.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Age Band Key", Int64.Type},
            {"Age Band", type text},
            {"Age From", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Age Band Key, Age From: whole number; Age Band: text. File `output/age_band.csv`, 3 columns.

## City (loaded)

Dimension, last level of the place chain Continent, Country, State, City: one row per city of a state.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "city.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"City Key", Int64.Type},
            {"City", type text},
            {"State Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: City Key, State Key: whole number; City: text. File `output/city.csv`, 3 columns.

## State (loaded)

Dimension, third level of the place chain: one row per state or region of a country.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "state.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"State Key", Int64.Type},
            {"State", type text},
            {"Country Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: State Key, Country Key: whole number; State: text. File `output/state.csv`, 3 columns.

## Country (loaded)

Dimension, second level of the place chain: one row per country where customers live.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "country.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Country Key", Int64.Type},
            {"Country", type text},
            {"Continent Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Country Key, Continent Key: whole number; Country: text. File `output/country.csv`, 3 columns.

## Continent (loaded)

Dimension, top level of the place chain: one row per continent.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "continent.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Continent Key", Int64.Type},
            {"Continent", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Continent Key: whole number; Continent: text. File `output/continent.csv`, 2 columns.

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
            {"Store Country Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Store Key, Store Country Key: whole number; Store, Store State: text. File `output/store.csv`, 4 columns.

## Store Country (loaded)

Dimension. The country of a store: one row per country that has a store, plus Online. A table of its own, not Country, so a country filter cannot reach Orders by two paths.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "store_country.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Store Country Key", Int64.Type},
            {"Store Country", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Store Country Key: whole number; Store Country: text. File `output/store_country.csv`, 2 columns.

## Product (loaded)

Dimension. What was sold: one row per product. Its subcategory, brand and colour are in tables of their own.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "product.csv"),
        [Delimiter = ",", Columns = 5, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Product Key", Int64.Type},
            {"Product Name", type text},
            {"Subcategory Key", Int64.Type},
            {"Brand Key", Int64.Type},
            {"Color Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Product Key, Subcategory Key, Brand Key, Color Key: whole number; Product Name: text. File `output/product.csv`, 5 columns.

## Subcategory (loaded)

Dimension, second level of the product chain Category, Subcategory, Product.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "subcategory.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Subcategory Key", Int64.Type},
            {"Subcategory", type text},
            {"Category Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Subcategory Key, Category Key: whole number; Subcategory: text. File `output/subcategory.csv`, 3 columns.

## Category (loaded)

Dimension, top level of the product chain.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "category.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Category Key", Int64.Type},
            {"Category", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Category Key: whole number; Category: text. File `output/category.csv`, 2 columns.

## Brand (loaded)

Dimension, second level of the chain Manufacturer, Brand, Product.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "brand.csv"),
        [Delimiter = ",", Columns = 3, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Brand Key", Int64.Type},
            {"Brand", type text},
            {"Manufacturer Key", Int64.Type}
        },
        "en-US"
    )
in
    Types
```

Column types: Brand Key, Manufacturer Key: whole number; Brand: text. File `output/brand.csv`, 3 columns.

## Manufacturer (loaded)

Dimension, top level of the brand chain.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "manufacturer.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Manufacturer Key", Int64.Type},
            {"Manufacturer", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Manufacturer Key: whole number; Manufacturer: text. File `output/manufacturer.csv`, 2 columns.

## Color (loaded)

Dimension. One row per product colour.

```m
let
    Source = Csv.Document(
        File.Contents(DataFolder & "color.csv"),
        [Delimiter = ",", Columns = 2, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(
        Headers,
        {
            {"Color Key", Int64.Type},
            {"Color", type text}
        },
        "en-US"
    )
in
    Types
```

Column types: Color Key: whole number; Color: text. File `output/color.csv`, 2 columns.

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

**Check after loading** (Table view, row count at the bottom left; each dimension counts its Unknown member): Sales <!--n:rows_sales-->2,098,633<!--/n-->, Orders <!--n:rows_orders-->875,901<!--/n-->, Exchange Rate <!--n:rows_exchange_rate-->16,769<!--/n-->, Store Product <!--n:rows_store_product-->146,396<!--/n-->, Customer <!--n:rows_customer-->88,064<!--/n-->, Occupation <!--n:rows_occupation-->2,572<!--/n-->, Age Band <!--n:rows_age_band-->7<!--/n-->, City <!--n:rows_city-->34,772<!--/n-->, State <!--n:rows_state-->604<!--/n-->, Country <!--n:rows_country-->9<!--/n-->, Continent <!--n:rows_continent-->4<!--/n-->, Store <!--n:rows_store-->73<!--/n-->, Store Country <!--n:rows_store_country-->10<!--/n-->, Product <!--n:rows_product-->2,518<!--/n-->, Subcategory <!--n:rows_subcategory-->33<!--/n-->, Category <!--n:rows_category-->9<!--/n-->, Brand <!--n:rows_brand-->16<!--/n-->, Manufacturer <!--n:rows_manufacturer-->12<!--/n-->, Color <!--n:rows_color-->18<!--/n-->, Currency <!--n:rows_currency-->6<!--/n-->.
