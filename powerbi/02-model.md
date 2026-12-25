# 2. The model: a star with two facts, a bridge and five dimensions

The facts are **Sales** (order lines) and **Exchange Rate** (rates per day). The dimensions are **Customer**, **Store**, **Product**, **Currency** and **Date**. **Store Product** is a bridge of two hidden keys between stores and products. Every dimension is one hop from a fact, no dimension looks up another, the facts are not linked to each other, and every relationship is one-to-many with a single filter direction, from the one side to the many side. One of them (the delivery date) is inactive. There are 9 tables, `_Measures` included.

## Design decisions

| Step | Decision |
|---|---|
| M1, process and grain of each fact | **Sales**: selling; one row per order line (`Order Key` + `Line Number`), the finest grain the export has, so any total can be rebuilt from it. **Exchange Rate**: converting currencies; one row per currency per day that has an order in that currency. **Store Product** (bridge): the assortment; one row per store and product pair that has sold. |
| M3, header and line | The export already repeats an order's date, delivery date, customer, store and currency on each of its lines, so they stay on the line. There is no header table: a header related to its lines is a fact linked to a fact. The notebook stops if the lines of one order disagree on any of them. `Order Key` stays on Sales as a degenerate dimension, and `Orders` counts its distinct values. |
| M4, hierarchies | Each hierarchy is columns of one dimension: Continent, Country, State, City in Customer; Category, Subcategory and Manufacturer, Brand in Product. The drills are built in the visual (the geography matrix on page 3, the brand matrix on page 4). |
| M5, role-playing date | Date is one table. `Sales[Order Date]` is the active relationship, so every measure is about the day of the order; `Sales[Delivery Date]` is inactive and only `Avg Delivery Days` switches it on, with `USERELATIONSHIP`. `Exchange Rate[Date]` joins Date too. |
| M6, the bridge | The only many-to-many in the export: a store sells many products and a product is sold by many stores. The pairs are the ones that have sold (any time), <!--n:rows_store_product-->146,396<!--/n--> of them, so it measures coverage ("which products has this store never sold"). It is one-way: Store and Product filter the bridge, and the coverage measures count bridge rows, so it is not bidirectional. It holds sold pairs, not a real assortment list, and it ignores the Year slicer. |
| M7, small repeating attributes | Occupation, Age Band, Color, Store Country and the manufacturer, brand, category and subcategory levels are columns of their dimension, not tables of their own. |
| M8, keys | Customer, store, product and order keep the export's integer keys; `Currency Key` is a surrogate and `Age Band Key` is the sort order of `Age Band`. Every dimension has an **Unknown member** with key -1 and `Unknown` in its text, for a row whose key is missing. No row of the export points at one today: the notebook counts that (<!--n:unknown_used-->0<!--/n--> rows), and Date and the facts have no Unknown member. The members do appear in slicers. No null foreign keys, no null attribute text (a blank company is loaded as `Unknown`). |
| M9, paths | Every relationship starts at a fact or the bridge and ends at a dimension, so there is at most one filter path from any table to any other. |
| M10, every table is used | Customer on pages 1 and 3, Store on page 4, Product on pages 1, 2 and 4, Currency and Exchange Rate on page 5, Store Product in the coverage measures, Date everywhere. |
| Delivery days are per order | `Sales` has one row per line, so `Avg Delivery Days` first groups the lines into orders (`SUMMARIZE` on `Order Key` and the two dates); an order with many lines counts once. `REMOVEFILTERS ( Product )` keeps it unchanged by a product or category filter. Its speed has not been measured in Power BI Desktop. |
| Two countries | `Customer[Country]` is where the customer lives and `Store[Store Country]` where the store is (`Online` for the online store). A country slicer means the customer's country; store country is answered on page 4. |
| Exchange Rate is sparse | (Date, Currency) is unique in the export, so a fact is justified, but it has <!--n:rows_exchange_rate-->16,769<!--/n--> pairs, not one for every day (there is a rate only on days that have an order in that currency). Averages by month work; a daily lookup does not. The US dollar is 1. Currency names come from a static ISO list in the notebook; a code not in the list keeps the code as its name. |
| Age bands | Cut at the edges in `age_band_edges` of `config/client.yaml`: 25, 35, 45, 55, 65, so Under 25, 25-34, 35-44, 45-54, 55-64 and 65+ (a band starts at its edge: age 25 is 25-34). `Customer[Age Band Key]` is the sort order. |
| Number types | `Net Price`, `Unit Cost` and `Rate` stay **Decimal number**. Fixed decimal number keeps four decimals and the export has prices with more, so it would round them and move the totals the checks guard. |

**The trade-off, stated plainly:** `sales.csv` repeats the order's keys and dates on every line, so the file is larger than a lines file and a header file together. The model has not been timed against the slow report, so nothing here claims it is faster.

## Tables

| Table | Kind | Grain (one row per) | Key | Rows |
|---|---|---|---|---|
| Sales | Fact | order line (Order Key + Line Number) | none kept (Order Key + Line Number is the grain) | <!--n:rows_sales-->2,098,633<!--/n--> |
| Exchange Rate | Fact | currency per day that has an order in it (Date + Currency Key) | none kept (Date + Currency Key is the grain) | <!--n:rows_exchange_rate-->16,769<!--/n--> |
| Store Product | Bridge | store and product pair that has sold | none kept (Store Key + Product Key is the grain) | <!--n:rows_store_product-->146,396<!--/n--> |
| Customer | Dimension | customer who bought | Customer Key (from the export) | <!--n:rows_customer-->88,064<!--/n--> |
| Store | Dimension | store (the online store included) | Store Key (from the export) | <!--n:rows_store-->73<!--/n--> |
| Product | Dimension | product | Product Key (from the export) | <!--n:rows_product-->2,518<!--/n--> |
| Currency | Dimension | currency | Currency Key (surrogate) | <!--n:rows_currency-->6<!--/n--> || Date | Dimension, role-playing | calendar day, `report.date_start` to `report.date_end` in `config/client.yaml` | Date | <!--n:rows_date-->3,653<!--/n--> |
| _Measures | Measures only | none | none | 1 |

Rows are what Table view shows, the Unknown member included.

| Choice | Why |
|---|---|
| Each fact keeps only keys, dates and numbers | Every description is stored once per dimension, in its dimension. |
| Tables come from files of their own | The notebook builds one row per key in SQL and checks it is unique, then reads the files back and checks that joining them gives the export's totals. |
| Auto date/time off | No hidden date tables; one Date table serves every visual. |
| No calculated columns | Amounts are computed by the measures when asked. The only calculated tables are Date and `_Measures`. |
| Implicit measures discouraged | A column dragged into a visual is not summed by accident; every number comes from a named measure. |
| One `_Measures` table | All seventeen measures in one place, in display folders. |

## The Date table

Modeling > New table, paste:

```dax
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2015, 1, 1 ), DATE ( 2024, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "mmm" ),
    "Year Month", FORMAT ( [Date], "yyyy-mm" )
)
```

Why: `SAMEPERIODLASTYEAR` needs every day of every year in one marked table. The two dates are `report.date_start` and `report.date_end` in `config/client.yaml`, typed here, never read from the facts. When the data reaches a new year, widen both places; the notebook stops if an order date, a delivery date or a rate date falls outside the range. The extra columns add no rows, so no number changes.

Then:

1. Select `Date[Date]`, Column tools > Data type: **Date**.
2. Select the Date table, Table tools > **Mark as date table** > Date column: `Date`. Power BI checks the dates are unique and have no gaps.
3. Select `Date[Month]`, Column tools > **Sort by column** > `Month Number`, so January comes first, not April. `Quarter` (Q1 to Q4) and `Year Month` (2023-01) sort correctly as text.
4. Select `Date[Year]`, Summarization: **Don't summarize**.
5. Create the hierarchy **Date Hierarchy**: Year, Quarter, Month, Date.

## Columns

Every column is Don't summarize. Hidden: every key and join column, and every column of a fact and the bridge. Each table, measure and column carries a description (Properties pane), written for the person reading the field list. Hidden columns that are not a sort key are set to **Available in MDX: off** (Properties > Advanced), so Excel does not build a hierarchy for each key, the largest being `Sales[Order Key]`.

| Table | Visible columns | Hidden columns |
|---|---|---|
| Sales | none (every column is hidden) | Order Key, Line Number, Product Key, Customer Key, Store Key, Currency Key, Order Date, Delivery Date, Quantity, Net Price, Unit Cost |
| Exchange Rate | none (every column is hidden) | Date, Currency Key, Rate |
| Store Product | none (every column is hidden) | Store Key, Product Key |
| Customer | Customer Name, Gender, Age, Company, Occupation, Age Band, City, State, Country, Continent | Customer Key, Age Band Key |
| Store | Store, Store State, Store Country | Store Key |
| Product | Product Name, Subcategory, Category, Brand, Manufacturer, Color | Product Key |
| Currency | Currency Code, Currency Name | Currency Key |
| Date | Date, Year, Quarter, Month, Year Month | Month Number |

Data categories are set on Customer's Continent, Country, State, City (places) and on Store's Store Country (a country). `Age Band` sorts by `Age Band Key`, `Month` by `Month Number`. Keys are marked as the table's key where the table has one.

## Relationships

Model view: drag each column onto its key, then double-click the line to check the settings. 10 relationships:

| From (many) | To (one) | Cardinality | Cross-filter direction | Active |
|---|---|---|---|---|
| `Sales[Product Key]` | `Product[Product Key]` | Many to one (*:1) | Single | Yes |
| `Sales[Customer Key]` | `Customer[Customer Key]` | Many to one (*:1) | Single | Yes |
| `Sales[Store Key]` | `Store[Store Key]` | Many to one (*:1) | Single | Yes |
| `Sales[Currency Key]` | `Currency[Currency Key]` | Many to one (*:1) | Single | Yes |
| `Sales[Order Date]` | `Date[Date]` | Many to one (*:1) | Single | Yes |
| `Sales[Delivery Date]` | `Date[Date]` | Many to one (*:1) | Single | **No** (dashed) |
| `Exchange Rate[Date]` | `Date[Date]` | Many to one (*:1) | Single | Yes |
| `Exchange Rate[Currency Key]` | `Currency[Currency Key]` | Many to one (*:1) | Single | Yes |
| `Store Product[Store Key]` | `Store[Store Key]` | Many to one (*:1) | Single | Yes |
| `Store Product[Product Key]` | `Product[Product Key]` | Many to one (*:1) | Single | Yes |

Why single direction: filters flow from each dimension towards the facts only, so there is one path for every filter and no ambiguity. Why one inactive line: two active relationships between the same two tables are not allowed, and the delivery date is the second way from Sales into the same Date table. Delete any relationship Power BI created on its own that is not in this table.

![The model: a star with two facts, a bridge and five dimensions](../docs/data-model.svg)

The full diagram with every column is `docs/star-schema.drawio.svg`. In Model view, put the two facts in the middle (Sales, Exchange Rate), the dimensions around them, and the bridge between Store and Product.

## Measures and display folders

Create the table **_Measures** (Modeling > New table, `_Measures = { 1 }`, hide its one column), then create the measures from [03-measures.dax](03-measures.dax) on it. In Model view, select each measure and set **Display folder** in Properties:

| Display folder | Measures |
|---|---|
| Sales | Sales Amount, Total Cost, Margin, Margin % |
| Orders and customers | Orders, Customers, Avg Order Value |
| Time | Sales PY, Sales YoY % |
| Delivery | Avg Delivery Days |
| Rank | Product Rank |
| Coverage | All Products, Products Carried, Products Missing, Store Coverage %, Stores Carrying |
| Currency | Avg Exchange Rate |

`Sales PY` stops at the last date that has orders, so a year that is not complete (the demo's last year) is compared with the same dates of the year before; complete years are unchanged. The slow report keeps its simpler `Sales PY` on purpose. `Avg Delivery Days` averages days from order to delivery per **order**, over the orders **delivered** in the selected period, so Year 2023 means the orders delivered in 2023; it does not change with a product or category filter, because the measure removes the Product filters. The coverage measures count the bridge, so they ignore the Year slicer. `Avg Exchange Rate` is blank unless one currency is selected, because the average of different currencies means nothing. Names that are not unique merge in a visual: some store names appear on two stores with different keys (for example Delaware), customer names and city names repeat; the keys are what count.

Model settings: File > Options > Current File > Data Load: **Auto date/time** unticked; Model view > select the model: **Discourage implicit measures** on.

## Check

- Model view shows 9 tables and 10 relationships (one dashed), each with `1` on the one side and `*` on the many side; `_Measures` stands alone.
- Table view row counts match the table above.
- Auto date/time is unticked.
