# 4. Pages and visuals

The fixed report has 5 pages. The slow report has the first two, the same in layout, so the timings compare like for like; its fields are the matching `Sales` columns (the mapping is in [before/README.md](before/README.md)), and the measures have the same names in both. This file is written from the fixed report's PBIR files by `tools/gen_pages_doc.py`, so positions, fields and titles are what the report holds; the formatting of each visual is in its `visual.json`.

Canvas: 1280 × 720, fit to page. Colours come from the theme [05-theme.json](05-theme.json), number formats from the measures ([03-measures.dax](03-measures.dax)); no visual overrides them except the display units (millions on the charts). Each page has a question as its header, a rail of page buttons on the left, and the slicers on the right of the header. Interactions are in [07-interactions.md](07-interactions.md).

## Page 1: Overview

Header: "How are sales doing?". Background `bg_after_overview.png` (the rail, the cards and the icons are drawn on it); the rail buttons `ff_nav00` to `ff_nav04` open the pages.

| Visual | Type | X | Y | W | H | Fields (role: field) | Title or setting |
|---|---|---|---|---|---|---|---|
| `p1-year` | slicer | 798 | 10 | 150 | 64 | Values: `Date[Year]` | single select, default 2023 |
| `p1-country` | slicer | 956 | 10 | 150 | 64 | Values: `Customer[Country]` | multi select |
| `p1-category` | slicer | 1114 | 10 | 150 | 64 | Values: `Product[Category]` | multi select |
| `p1-card-sales-amount` | card | 96 | 110 | 154 | 62 | Values: `[Sales Amount]` |  |
| `p1-card-sales-yoy` | card | 334 | 110 | 154 | 62 | Values: `[Sales YoY %]` |  |
| `p1-card-orders` | card | 572 | 110 | 154 | 62 | Values: `[Orders]` |  |
| `p1-card-avg-order-value` | card | 810 | 110 | 154 | 62 | Values: `[Avg Order Value]` |  |
| `p1-card-customers` | card | 1048 | 110 | 154 | 62 | Values: `[Customers]` |  |
| `p1-trend-chart` | areaChart | 98 | 204 | 753 | 222 | Category: `Date[Month]` · Y: `[Sales Amount]`, `[Sales PY]` | Are we selling more than last year? |
| `p1-category-treemap` | treemap | 887 | 204 | 367 | 222 | Group: `Product[Category]` · Values: `[Sales Amount]` | Where does the money come from? |
| `p1-country-bars` | lineClusteredColumnComboChart | 98 | 456 | 753 | 244 | Category: `Customer[Country]` · Y: `[Sales Amount]` · Y2: `[Sales YoY %]` | Which countries buy the most, and are they growing? |
| `p1-margin-card` | card | 887 | 456 | 367 | 244 | Values: `[Margin %]` | How much do we keep as margin? |

1 areaChart, 6 card, 1 lineClusteredColumnComboChart, 3 slicer, 1 treemap.

## Page 2: Products

Header: "Which products drive sales?". Background `bg_after_products.png` (the rail, the cards and the icons are drawn on it); the rail buttons `ff_nav00` to `ff_nav04` open the pages.

| Visual | Type | X | Y | W | H | Fields (role: field) | Title or setting |
|---|---|---|---|---|---|---|---|
| `p2-year` | slicer | 798 | 10 | 150 | 64 | Values: `Date[Year]` | single select, default 2023 |
| `p2-country` | slicer | 956 | 10 | 150 | 64 | Values: `Customer[Country]` | multi select |
| `p2-category` | slicer | 1114 | 10 | 150 | 64 | Values: `Product[Category]` | multi select |
| `p2-products-table` | tableEx | 98 | 96 | 660 | 604 | Values: `Product[Product Name]`, `Product[Color]`, `[Sales Amount]`, `[Sales YoY %]`, `[Margin %]`, `[Customers]`, `[Product Rank]` | Which products sell the most? |
| `p2-category-scatter` | scatterChart | 794 | 96 | 460 | 282 | Category: `Product[Category]` · X: `[Margin %]` · Y: `[Sales YoY %]` · Size: `[Sales Amount]` | Which categories grow and keep their margin? |
| `p2-category-matrix` | pivotTable | 794 | 412 | 460 | 288 | Rows: `Product[Category]`, `Product[Subcategory]` · Values: `[Sales Amount]`, `[Sales YoY %]`, `[Margin %]` | How does each category split? |

1 pivotTable, 1 scatterChart, 3 slicer, 1 tableEx.

## Page 3: Where

Header: "Where do customers buy?". Background `bg_after_where.png` (the rail, the cards and the icons are drawn on it); the rail buttons `ff_nav00` to `ff_nav04` open the pages.

| Visual | Type | X | Y | W | H | Fields (role: field) | Title or setting |
|---|---|---|---|---|---|---|---|
| `p3-year` | slicer | 798 | 10 | 150 | 64 | Values: `Date[Year]` | single select, default 2023 |
| `p3-country` | slicer | 956 | 10 | 150 | 64 | Values: `Customer[Country]` | multi select |
| `p3-category` | slicer | 1114 | 10 | 150 | 64 | Values: `Product[Category]` | multi select |
| `p3-geography-matrix` | pivotTable | 98 | 96 | 660 | 604 | Rows: `Customer[Continent]`, `Customer[Country]`, `Customer[State]`, `Customer[City]` · Values: `[Sales Amount]`, `[Sales YoY %]`, `[Customers]` | Where do customers live and buy? |
| `p3-ageband-bars` | stackedAreaChart | 794 | 96 | 460 | 282 | Category: `Customer[Age Band]` · Series: `Customer[Gender]` · Y: `[Sales Amount]` | Which age groups spend the most? |
| `p3-occupation-table` | tableEx | 794 | 412 | 460 | 288 | Values: `Customer[Occupation]`, `[Sales Amount]`, `[Customers]` | Which jobs spend the most? |

1 pivotTable, 3 slicer, 1 stackedAreaChart, 1 tableEx.

## Page 4: Stores

Header: "Which stores reach every product?". Background `bg_after_stores.png` (the rail, the cards and the icons are drawn on it); the rail buttons `ff_nav00` to `ff_nav04` open the pages.

| Visual | Type | X | Y | W | H | Fields (role: field) | Title or setting |
|---|---|---|---|---|---|---|---|
| `p4-year` | slicer | 798 | 10 | 150 | 64 | Values: `Date[Year]` | single select, default 2023 |
| `p4-country` | slicer | 956 | 10 | 150 | 64 | Values: `Customer[Country]` | multi select |
| `p4-category` | slicer | 1114 | 10 | 150 | 64 | Values: `Product[Category]` | multi select |
| `p4-store-table` | tableEx | 98 | 96 | 660 | 604 | Values: `Store[Store]`, `[Sales Amount]`, `[Orders]`, `[Avg Delivery Days]`, `[Products Carried]`, `[Store Coverage %]` | Which stores sell the most and carry the most products? |
| `p4-store-country-bars` | treemap | 794 | 96 | 460 | 282 | Group: `Store[Store Country]` · Values: `[Sales Amount]` | Which store countries sell the most? |
| `p4-brand-matrix` | pivotTable | 794 | 412 | 460 | 288 | Rows: `Product[Manufacturer]`, `Product[Brand]`, `Product[Product Name]` · Values: `[Sales Amount]`, `[Stores Carrying]` | Which brands reach the most stores? |

1 pivotTable, 3 slicer, 1 tableEx, 1 treemap.

## Page 5: Currency

Header: "How have exchange rates moved?". Background `bg_after_currency.png` (the rail, the cards and the icons are drawn on it); the rail buttons `ff_nav00` to `ff_nav04` open the pages.

| Visual | Type | X | Y | W | H | Fields (role: field) | Title or setting |
|---|---|---|---|---|---|---|---|
| `p5-year` | slicer | 956 | 10 | 150 | 64 | Values: `Date[Year]` | multi select, default 2023 |
| `p5-currency-code` | slicer | 1114 | 10 | 150 | 64 | Values: `Currency[Currency Code]` | multi select |
| `p5-rate-trend` | lineChart | 98 | 96 | 660 | 604 | Category: `Date[Year Month]` · Series: `Currency[Currency Code]` · Y: `[Avg Exchange Rate]` | How have exchange rates moved? |
| `p5-orders-bars` | donutChart | 794 | 96 | 460 | 282 | Category: `Currency[Currency Name]` · Y: `[Orders]` | Which currencies do customers pay in? |
| `p5-currency-table` | tableEx | 794 | 412 | 460 | 288 | Values: `Currency[Currency Code]`, `Currency[Currency Name]`, `[Avg Exchange Rate]`, `[Orders]`, `[Sales Amount]` | What is each currency worth? |

1 donutChart, 1 lineChart, 2 slicer, 1 tableEx.

## Sync slicers

The slicers that share a field are synced across the pages that have them (View > Sync slicers: Sync and Visible ticked):

| Field | Pages |
|---|---|
| `Date[Year]` | overview, products, where, stores, currency |
| `Customer[Country]` | overview, products, where, stores |
| `Product[Category]` | overview, products, where, stores |
| `Currency[Currency Code]` | currency |

## Before you take screenshots or timings

Set the slicers back to the default: Year <!--n:check_year-->2023<!--/n-->, Country, Category and Currency Code with nothing selected, nothing clicked. The numbers in [06-checks.md](06-checks.md) are for this state.
