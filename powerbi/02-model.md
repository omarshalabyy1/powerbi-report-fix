# 2. The model: two facts, a header, a bridge and normalized dimensions

A designed constellation, not a flat star: the facts are **Sales** (order lines) and **Exchange Rate** (rates per day), **Orders** is the header of Sales, **Store Product** is a bridge between stores and products, and every hierarchy and every small repeating attribute is a table of its own. Every relationship is one-to-many with a single filter direction, from the one side to the many side. One of them (the delivery date) is inactive. There are 22 tables. Kimball prefers flat stars; this model is normalized on purpose, and every extra table is justified below.

## Design decisions

| Step | Decision |
|---|---|
| M1, process and grain of each fact | **Sales**: selling; one row per order line (`Order Key` + `Line Number`), the finest grain the export has, so any total can be rebuilt from it. **Exchange Rate**: converting currencies; one row per currency per day that has an order in that currency. **Orders** (header): placing an order; one row per order. **Store Product** (bridge): the assortment; one row per store and product pair that has sold. |
| M3, header and line | Orders holds what is the same on every line of an order (dates, customer, store, currency); Sales holds the lines. Orders filters Sales, never the other way, so a measure that counts something on Orders under a filter on Sales says so: `Customers` uses `CROSSFILTER` inside the measure (03-measures.dax). Nothing else is bidirectional. |
| M4, hierarchies as tables | Continent, Country, State, City (one table each, a chain of four); Category, Subcategory, Product; Manufacturer, Brand, Product. Keys hidden. A Power BI hierarchy lives in one table, so the drills are built in the visual (the geography matrix on page 3, the brand matrix on page 4), not as hierarchies. |
| M5, role-playing date | Date is one table. `Orders[Order Date]` is the active relationship, so every measure is about the day of the order; `Orders[Delivery Date]` is inactive and only `Avg Delivery Days` switches it on, with `USERELATIONSHIP`. `Exchange Rate[Date]` joins Date too. |
| M6, the bridge | The only many-to-many in the export: a store sells many products and a product is sold by many stores. The pairs are the ones that have sold (any time), <!--n:rows_store_product-->146,396<!--/n--> of them, so it measures coverage ("which products has this store never sold"). It is one-way: Store and Product filter the bridge, and the coverage measures count bridge rows, so it is not bidirectional. It holds sold pairs, not a real assortment list, and it ignores the Year slicer. |
| M7, small repeating attributes | Occupation, Age Band, Color, Currency, and the manufacturer, brand, category and subcategory levels are tables of their own with an integer surrogate key. Occupation has <!--n:rows_occupation-->2,572<!--/n--> rows (the Unknown member included), so it is not small; it is a table because it repeats (<!--n:customers_dim-->88,063<!--/n--> customers share them). Age Band is derived, see below. |
| M8, keys | Customer, store, product and order keep the export's integer keys; the rest get a surrogate key (1, 2, 3 in the order of the sorted values, the same on every run). Every dimension has an **Unknown member** with key -1 and `Unknown` in its text, for a row whose key is missing. No row of the export points at one today: the notebook counts that (<!--n:unknown_used-->0<!--/n--> rows), and the Unknown members of Date and the facts do not exist. The members do appear in slicers. No null foreign keys, no null attribute text (a blank company is loaded as `Unknown`). |
| M9, paths | At most one filter path from any table to any other. Checked by a script over `relationships.tmdl` when the model was written (the graph of the active relationships, one side to many side, has no table reachable by two paths); Power BI Desktop will confirm it when the model loads. |
| M10, every table is used | Each table is in a visual or a measure: Customer in the gender stack of page 3, Occupation and Age Band on page 3, Store, Brand and Manufacturer on page 4, Currency and Exchange Rate on page 5, Color in the products table of page 2, the rest on pages 1 and 2. |
| **Changed from the first plan: Store Country** | The plan used one Country table for both the customer's chain and the store. Then a filter on Country would reach Orders by two paths (through State, City, Customer and through Store), which Power BI refuses or deactivates. So the store has a table of its own, **Store Country** (the countries that have a store, and `Online` for the online store), and Country holds only the countries where customers live. A country slicer therefore means the customer's country; store country is a different question, answered on page 4. |
| Exchange Rate is sparse | (Date, Currency) is unique in the export, so a fact is justified, but it has 16,769 pairs, not one for every day (there is a rate only on days that have an order in that currency). Averages by month work; a daily lookup does not. The US dollar is 1. Currency names come from a static ISO list in the notebook; a code not in the list keeps the code as its name. |
| Age bands | Cut at the edges in `age_band_edges` of `config/client.yaml`: 25, 35, 45, 55, 65, so Under 25, 25-34, 35-44, 45-54, 55-64 and 65+ (a band starts at its edge: age 25 is 25-34). `Age Band Key` is the sort order. |
| Number types | `Net Price`, `Unit Cost` and `Rate` stay **Decimal number**. Fixed decimal number keeps four decimals and the export has prices with more, so it would round them and move the totals the checks guard. |
| Not kept | **Occupation hierarchy**, **Company**, **Customer Name** are columns, not tables. **Order Key** and **Line Number** are degenerate dimensions on the facts. |

**The trade-off, stated plainly:** more tables mean more relationship hops. A filter on Continent travels through six relationships (Continent to Country, State, City, Customer, Orders and Sales) to reach Sales, where the flat model filters a text column. This model has not been timed against the slow report, so nothing here claims it is faster.

## Tables

| Table | Kind | Grain (one row per) | Key | Rows |
|---|---|---|---|---|
| Sales | Fact | order line (Order Key + Line Number) | none kept (Order Key + Line Number is the grain) | <!--n:rows_sales-->2,098,633<!--/n--> |
| Orders | Header | order | Order Key (from the export) | <!--n:rows_orders-->875,901<!--/n--> |
| Exchange Rate | Fact | currency per day that has an order in it (Date + Currency Key) | none kept (Date + Currency Key is the grain) | <!--n:rows_exchange_rate-->16,769<!--/n--> |
| Store Product | Bridge | store and product pair that has sold | none kept (Store Key + Product Key is the grain) | <!--n:rows_store_product-->146,396<!--/n--> |
| Customer | Dimension | customer who bought | Customer Key (from the export) | <!--n:rows_customer-->88,064<!--/n--> |
| Occupation | Dimension | job title | Occupation Key (surrogate) | <!--n:rows_occupation-->2,572<!--/n--> |
| Age Band | Dimension | age group | Age Band Key (surrogate) | <!--n:rows_age_band-->7<!--/n--> |
| City | Dimension | city of a state | City Key (surrogate) | <!--n:rows_city-->34,772<!--/n--> |
| State | Dimension | state or region of a country | State Key (surrogate) | <!--n:rows_state-->604<!--/n--> |
| Country | Dimension | country where customers live | Country Key (surrogate) | <!--n:rows_country-->9<!--/n--> |
| Continent | Dimension | continent | Continent Key (surrogate) | <!--n:rows_continent-->4<!--/n--> |
| Store | Dimension | store (the online store included) | Store Key (from the export) | <!--n:rows_store-->73<!--/n--> |
| Store Country | Dimension | country that has a store, plus Online | Store Country Key (surrogate) | <!--n:rows_store_country-->10<!--/n--> |
| Product | Dimension | product | Product Key (from the export) | <!--n:rows_product-->2,518<!--/n--> |
| Subcategory | Dimension | product subcategory | Subcategory Key (surrogate) | <!--n:rows_subcategory-->33<!--/n--> |
| Category | Dimension | product category | Category Key (surrogate) | <!--n:rows_category-->9<!--/n--> |
| Brand | Dimension | brand | Brand Key (surrogate) | <!--n:rows_brand-->16<!--/n--> |
| Manufacturer | Dimension | manufacturer | Manufacturer Key (surrogate) | <!--n:rows_manufacturer-->12<!--/n--> |
| Color | Dimension | colour | Color Key (surrogate) | <!--n:rows_color-->18<!--/n--> |
| Currency | Dimension | currency | Currency Key (surrogate) | <!--n:rows_currency-->6<!--/n--> || Date | Dimension, role-playing | calendar day, `report.date_start` to `report.date_end` in `config/client.yaml` | Date | <!--n:rows_date-->3,653<!--/n--> |
| _Measures | Measures only | none | none | 1 |

Rows are what Table view shows, the Unknown member included.

| Choice | Why |
|---|---|
| Each fact keeps only keys and numbers | Narrow whole-number and decimal columns compress well; every description is stored once, in its dimension. |
| Tables come from files of their own | The notebook builds one row per key in SQL and checks it is unique, then reads the files back and checks that joining all of them gives the export's totals. |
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

Every column is Don't summarize. Hidden: every key and join column, and every column of a fact, the header and the bridge. Each table, measure and column carries a description (Properties pane), written for the person reading the field list. Hidden columns that are not a sort key are set to **Available in MDX: off** (Properties > Advanced), so Excel does not build a hierarchy for each key, the largest being `Orders[Order Key]`.

| Table | Visible columns | Hidden columns |
|---|---|---|
| Sales | none (every column is hidden) | Order Key, Line Number, Product Key, Quantity, Net Price, Unit Cost |
| Orders | none (every column is hidden) | Order Key, Order Date, Delivery Date, Customer Key, Store Key, Currency Key |
| Exchange Rate | none (every column is hidden) | Date, Currency Key, Rate |
| Store Product | none (every column is hidden) | Store Key, Product Key |
| Customer | Customer Name, Gender, Age, Company | Customer Key, City Key, Occupation Key, Age Band Key |
| Occupation | Occupation | Occupation Key |
| Age Band | Age Band | Age Band Key, Age From |
| City | City | City Key, State Key |
| State | State | State Key, Country Key |
| Country | Country | Country Key, Continent Key |
| Continent | Continent | Continent Key |
| Store | Store, Store State | Store Key, Store Country Key |
| Store Country | Store Country | Store Country Key |
| Product | Product Name | Product Key, Subcategory Key, Brand Key, Color Key |
| Subcategory | Subcategory | Subcategory Key, Category Key |
| Category | Category | Category Key |
| Brand | Brand | Brand Key, Manufacturer Key |
| Manufacturer | Manufacturer | Manufacturer Key |
| Color | Color | Color Key |
| Currency | Currency Code, Currency Name | Currency Key |
| Date | Date, Year, Quarter, Month, Year Month | Month Number |

Data categories are set on Continent, Country, State, City (places) and on Store Country (a country). `Age Band` sorts by `Age Band Key`, `Month` by `Month Number`. Keys are marked as the table's key where the table has one.

## Relationships

Model view: drag each column onto its key, then double-click the line to check the settings. 23 relationships:

| From (many) | To (one) | Cardinality | Cross-filter direction | Active |
|---|---|---|---|---|
| `Sales[Order Key]` | `Orders[Order Key]` | Many to one (*:1) | Single | Yes |
| `Sales[Product Key]` | `Product[Product Key]` | Many to one (*:1) | Single | Yes |
| `Orders[Order Date]` | `Date[Date]` | Many to one (*:1) | Single | Yes |
| `Orders[Delivery Date]` | `Date[Date]` | Many to one (*:1) | Single | **No** (dashed) |
| `Orders[Customer Key]` | `Customer[Customer Key]` | Many to one (*:1) | Single | Yes |
| `Orders[Store Key]` | `Store[Store Key]` | Many to one (*:1) | Single | Yes |
| `Orders[Currency Key]` | `Currency[Currency Key]` | Many to one (*:1) | Single | Yes |
| `Exchange Rate[Date]` | `Date[Date]` | Many to one (*:1) | Single | Yes |
| `Exchange Rate[Currency Key]` | `Currency[Currency Key]` | Many to one (*:1) | Single | Yes |
| `Customer[Occupation Key]` | `Occupation[Occupation Key]` | Many to one (*:1) | Single | Yes |
| `Customer[Age Band Key]` | `Age Band[Age Band Key]` | Many to one (*:1) | Single | Yes |
| `Customer[City Key]` | `City[City Key]` | Many to one (*:1) | Single | Yes |
| `City[State Key]` | `State[State Key]` | Many to one (*:1) | Single | Yes |
| `State[Country Key]` | `Country[Country Key]` | Many to one (*:1) | Single | Yes |
| `Country[Continent Key]` | `Continent[Continent Key]` | Many to one (*:1) | Single | Yes |
| `Store[Store Country Key]` | `Store Country[Store Country Key]` | Many to one (*:1) | Single | Yes |
| `Product[Subcategory Key]` | `Subcategory[Subcategory Key]` | Many to one (*:1) | Single | Yes |
| `Product[Brand Key]` | `Brand[Brand Key]` | Many to one (*:1) | Single | Yes |
| `Product[Color Key]` | `Color[Color Key]` | Many to one (*:1) | Single | Yes |
| `Subcategory[Category Key]` | `Category[Category Key]` | Many to one (*:1) | Single | Yes |
| `Brand[Manufacturer Key]` | `Manufacturer[Manufacturer Key]` | Many to one (*:1) | Single | Yes |
| `Store Product[Store Key]` | `Store[Store Key]` | Many to one (*:1) | Single | Yes |
| `Store Product[Product Key]` | `Product[Product Key]` | Many to one (*:1) | Single | Yes |

Why single direction: filters flow from each dimension towards the facts only, so there is one path for every filter and no ambiguity. Why one inactive line: two active relationships between the same two tables are not allowed, and the delivery date is the second way from Orders into the same Date table. Delete any relationship Power BI created on its own that is not in this table.

![The model: two facts, a header, a bridge and normalized dimensions](../docs/data-model.svg)

The full diagram with every column is `docs/star-schema.drawio.svg`. In Model view, put the facts and the header in the middle (Sales, Orders, Exchange Rate), the dimensions around them, and the bridge between Store and Product.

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

`Sales PY` stops at the last date that has orders, so a year that is not complete (the demo's last year) is compared with the same dates of the year before; complete years are unchanged. The slow report keeps its simpler `Sales PY` on purpose. `Avg Delivery Days` averages days from order to delivery per **order** (the header), over the orders **delivered** in the selected period, so Year 2023 means the orders delivered in 2023; it does not change with a product or category filter, because Orders is not filtered by Sales. The coverage measures count the bridge, so they ignore the Year slicer. `Avg Exchange Rate` is blank unless one currency is selected, because the average of different currencies means nothing. Names that are not unique merge in a visual: some store names appear on two stores with different keys (for example Delaware), customer names and city names repeat; the keys are what count.

Model settings: File > Options > Current File > Data Load: **Auto date/time** unticked; Model view > select the model: **Discourage implicit measures** on.

## Check

- Model view shows 22 tables and 23 relationships (one dashed), each with `1` on the one side and `*` on the many side; `_Measures` stands alone.
- Table view row counts match the table above.
- Auto date/time is unticked.
