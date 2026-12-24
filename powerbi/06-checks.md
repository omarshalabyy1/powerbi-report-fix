# 6. Checks: the numbers each page must show (Sample store sales)

Written by [analysis/analysis.ipynb](../analysis/analysis.ipynb) from SQL on `data/input/sales_flat.csv`; do not edit by hand. **Both reports, the slow one and the fixed one, must show exactly these numbers.** If one differs, the build has a mistake; fix it before taking any timing.

Checked cells with no sales in the selected year: 0 (months 0, months in the second check 0, subcategories 0, products sold only the year before 0). The demo's slow `Sales PY` takes the year from the rows in each cell, so it matches the fixed report only where this count is 0.

Small rounding note: a value ending in exactly .5 can round one unit differently in Power BI than in Python. Anything else is a real difference.

## Model

| Table | Rows (Table view, bottom left) |
|---|---|
| Sales (both reports) | 2,098,633 |
| Orders (fixed report) | 875,901 |
| Exchange Rate (fixed report) | 16,769 |
| Store Product (fixed report) | 146,396 |
| Customer (fixed report) | 88,064 |
| Occupation (fixed report) | 2,572 |
| Age Band (fixed report) | 7 |
| City (fixed report) | 34,772 |
| State (fixed report) | 604 |
| Country (fixed report) | 9 |
| Continent (fixed report) | 4 |
| Store (fixed report) | 73 |
| Store Country (fixed report) | 10 |
| Product (fixed report) | 2,518 |
| Subcategory (fixed report) | 33 |
| Category (fixed report) | 9 |
| Brand (fixed report) | 16 |
| Manufacturer (fixed report) | 12 |
| Color (fixed report) | 18 |
| Currency (fixed report) | 6 |
| Date (fixed report) | 3,653 |

## Page 1: Overview, default state (Year 2023, all countries, all categories)

| Card | Shows |
|---|---|
| Sales Amount | $318,425,878 |
| Sales YoY % | -28.4% |
| Margin % | 56.0% |
| Orders | 159,695 |
| Avg Order Value | $1,993.96 |
| Customers | 62,337 |

Sales YoY % compares with Sales PY = $444,516,719 (2022).

**Sales and previous year by month** (hover a column to see both values):

| Month | Sales Amount | Sales PY |
|---|---|---|
| Jan | $34,197,837 | $36,052,336 |
| Feb | $40,800,178 | $49,140,854 |
| Mar | $22,604,720 | $29,700,003 |
| Apr | $11,939,474 | $19,221,969 |
| May | $28,979,019 | $44,587,592 |
| Jun | $27,454,645 | $46,105,321 |
| Jul | $23,332,124 | $34,978,428 |
| Aug | $24,849,603 | $35,682,325 |
| Sep | $25,110,286 | $36,801,749 |
| Oct | $25,116,723 | $36,552,588 |
| Nov | $25,131,066 | $34,153,406 |
| Dec | $28,910,204 | $41,540,147 |

**Sales by category** (bar order, top to bottom):

| Category | Sales Amount |
|---|---|
| Computers | $113,112,204 |
| Cell phones | $59,754,615 |
| Home Appliances | $54,115,079 |
| TV and Video | $41,323,827 |
| Music, Movies and Audio Books | $21,768,661 |
| Cameras and camcorders | $18,765,677 |
| Audio | $6,847,569 |
| Games and Toys | $2,738,246 |

**Sales by country** (bar order, top to bottom):

| Country | Sales Amount |
|---|---|
| United States | $156,132,838 |
| Germany | $41,279,015 |
| Canada | $37,241,921 |
| United Kingdom | $26,252,830 |
| Australia | $22,522,330 |
| Netherlands | $17,031,456 |
| France | $11,734,079 |
| Italy | $6,231,408 |

## Page 1: Overview, filtered (Year 2022, Country Germany, Category Computers)

Set these three slicers, check the cards, then set the slicers back to the default state.

| Card | Shows |
|---|---|
| Sales Amount | $19,645,197 |
| Sales YoY % | 93.5% |
| Margin % | 56.0% |
| Orders | 9,854 |
| Avg Order Value | $1,993.63 |
| Customers | 5,197 |

## Page 1: Overview, the last year, which is not complete (Year 2024, all countries, all categories)

The data ends on 2024-04-20. In the fixed report `Sales PY` stops at the same date of the year before, so the cards compare like with like: Sales Amount $83,795,462, Sales PY $102,956,876 (2023-01-01 to 2023-04-20), Sales YoY % -18.6%. The slow report's `Sales PY` takes the whole year before, so it will not match for Year 2024: this check is for the fixed report only. Months after April show no sales and no previous year.

## Page 2: Products, default state (Year 2023)

**Products by sales:** the table has 2,517 rows (every product sold in 2023). The top 10:

| Product Rank | Product Name | Sales Amount | Sales PY | Sales YoY % | Margin % | Customers |
|---|---|---|---|---|---|---|
| 1 | Adventure Works 52" LCD HDTV X590 White | $2,317,817 | $2,712,426 | -14.5% | 64.8% | 262 |
| 2 | Adventure Works 52" LCD HDTV X590 Brown | $2,264,428 | $2,867,452 | -21.0% | 64.7% | 270 |
| 3 | Adventure Works 52" LCD HDTV X590 Silver | $2,038,838 | $3,218,644 | -36.7% | 65.0% | 228 |
| 4 | Adventure Works 52" LCD HDTV X590 Black | $1,804,751 | $3,159,420 | -42.9% | 64.3% | 207 |
| 5 | Adventure Works Desktop PC2.33 XD233 White | $1,803,958 | $3,444,403 | -47.6% | 64.8% | 621 |
| 6 | Adventure Works Desktop PC2.33 XD233 Brown | $1,775,896 | $3,110,374 | -42.9% | 64.6% | 623 |
| 7 | WWI Desktop PC2.33 X2330 Silver | $1,733,712 | $3,152,473 | -45.0% | 65.0% | 607 |
| 8 | Adventure Works Desktop PC2.33 XD233 Silver | $1,712,446 | $3,158,969 | -45.8% | 64.9% | 634 |
| 9 | WWI Desktop PC2.33 X2330 Black | $1,678,976 | $3,077,120 | -45.4% | 64.9% | 627 |
| 10 | WWI Desktop PC2.33 X2330 Brown | $1,657,784 | $3,108,136 | -46.7% | 64.8% | 615 |

**Sales by category** matrix, collapsed to Category:

| Category | Sales Amount | Sales YoY % | Margin % |
|---|---|---|---|
| Computers | $113,112,204 | -36.1% | 56.2% |
| Cell phones | $59,754,615 | -27.7% | 54.0% |
| Home Appliances | $54,115,079 | -16.4% | 55.3% |
| TV and Video | $41,323,827 | -28.1% | 56.9% |
| Music, Movies and Audio Books | $21,768,661 | -22.3% | 58.6% |
| Cameras and camcorders | $18,765,677 | -21.1% | 58.2% |
| Audio | $6,847,569 | -10.4% | 55.1% |
| Games and Toys | $2,738,246 | -13.2% | 52.0% |
| Total | $318,425,878 | -28.4% | 56.0% |

## Page 3: Where, default state (Year 2023, fixed report only)

The slow report has only the first two pages.

**Sales by geography** matrix, collapsed to Continent (expand a continent for its countries, states and cities):

| Continent | Sales Amount | Sales YoY % | Customers |
|---|---|---|---|
| North America | $193,374,760 | -32.3% | 35,119 |
| Europe | $102,528,788 | -20.9% | 21,612 |
| Australia | $22,522,330 | -22.9% | 5,606 |

**Sales by age band** (bar order, youngest first):

| Age Band | Sales Amount |
|---|---|
| Under 25 | $28,941,928 |
| 25-34 | $46,544,734 |
| 35-44 | $48,077,864 |
| 45-54 | $47,686,107 |
| 55-64 | $47,763,915 |
| 65+ | $99,411,330 |

**Occupations** table, the top 10 of 2,571 by Sales Amount:

| Occupation | Sales Amount | Customers |
|---|---|---|
| Manufacturers | $289,370 | 51 |
| Diesel service technician | $288,243 | 38 |
| ATF agent | $275,257 | 43 |
| Crossing guard | $265,100 | 42 |
| Navy | $264,528 | 36 |
| Scrub | $258,278 | 42 |
| Hand typesetter | $250,251 | 35 |
| Staff assistant | $249,981 | 32 |
| University instructor | $248,410 | 42 |
| Songwriter | $246,137 | 32 |

## Page 4: Stores, default state (Year 2023, fixed report only)

**Avg Delivery Days** is the average over the orders delivered in 2023, one value per order. **Products Carried** and **Store Coverage %** count the store and product pairs that ever sold (the Store Product bridge), so the Year slicer does not change them; coverage is Products Carried over all 2,517 products.

**Stores** table, the top 10 by Sales Amount of 58 stores:

| Store | Sales Amount | Orders | Avg Delivery Days | Products Carried | Store Coverage % |
|---|---|---|---|---|---|
| Online store | $193,886,876 | 97,196 | 2.9 days | 2,517 | 100.0% |
| Contoso Store New Brunswick | $3,708,710 | 1,811 | 0.0 days | 2,364 | 93.9% |
| Contoso Store Newfoundland and Labrador | $3,688,830 | 1,813 | 0.0 days | 2,446 | 97.2% |
| Contoso Store Northwest Territories | $3,498,210 | 1,848 | 0.0 days | 2,459 | 97.7% |
| Contoso Store Nunavut | $3,471,978 | 1,833 | 0.0 days | 2,440 | 96.9% |
| Contoso Store Kansas | $3,442,595 | 1,721 | 0.0 days | 2,473 | 98.3% |
| Contoso Store Iowa | $3,428,274 | 1,684 | 0.0 days | 2,388 | 94.9% |
| Contoso Store South Carolina | $3,224,873 | 1,576 | 0.0 days | 2,444 | 97.1% |
| Contoso Store Arkansas | $3,214,806 | 1,684 | 0.0 days | 2,444 | 97.1% |
| Contoso Store Connecticut | $3,187,244 | 1,602 | 0.0 days | 2,449 | 97.3% |

**Sales by store country** (bar order, top to bottom):

| Store Country | Sales Amount |
|---|---|
| Online | $193,886,876 |
| United States | $61,334,749 |
| Germany | $15,747,846 |
| Canada | $14,367,729 |
| United Kingdom | $10,381,288 |
| Australia | $8,959,410 |
| Netherlands | $6,776,659 |
| France | $4,428,234 |
| Italy | $2,543,086 |

**Brands** matrix, collapsed to Manufacturer (expand for its brands, then its products, which each sell in only some of the stores):

| Manufacturer | Sales Amount | Stores Carrying |
|---|---|---|
| Contoso, Ltd | $64,270,380 | 72 |
| Adventure Works | $64,217,439 | 72 |
| The Phone Company | $53,166,288 | 72 |
| Wide World Importers | $40,939,449 | 72 |
| Proseware, Inc. | $26,052,005 | 72 |
| Fabrikam, Inc. | $24,573,085 | 72 |
| Southridge Video | $20,493,490 | 72 |
| Litware, Inc. | $13,028,824 | 72 |
| A. Datum Corporation | $4,663,384 | 72 |
| Northwind Traders | $4,528,355 | 72 |
| Tailspin Toys | $2,493,177 | 72 |

## Page 5: Currency, default state (Year 2023, fixed report only)

Avg Exchange Rate is the average of the daily rates of the year, in units of the currency per US dollar.

**Currency** table:

| Currency Code | Currency Name | Avg Exchange Rate | Orders | Sales Amount |
|---|---|---|---|---|
| AUD | Australian dollar | 1.5063 | 11,462 | $22,522,330 |
| CAD | Canadian dollar | 1.3499 | 18,748 | $37,241,921 |
| EUR | Euro | 0.9249 | 37,897 | $76,275,958 |
| GBP | Pound sterling | 0.8045 | 13,161 | $26,252,830 |
| USD | US dollar | 1.0000 | 78,427 | $156,132,838 |

**Exchange rate by month** (the line chart: one line per currency):

| Year Month | AUD | CAD | EUR | GBP | USD |
|---|---|---|---|---|---|
| 2023-01 | 1.4432 | 1.345 | 0.9294 | 0.8199 | 1.0 |
| 2023-02 | 1.4492 | 1.3451 | 0.9336 | 0.827 | 1.0 |
| 2023-03 | 1.4981 | 1.3697 | 0.9356 | 0.8248 | 1.0 |
| 2023-04 | 1.4946 | 1.3491 | 0.9123 | 0.8034 | 1.0 |
| 2023-05 | 1.5046 | 1.3521 | 0.92 | 0.801 | 1.0 |
| 2023-06 | 1.4895 | 1.3297 | 0.9224 | 0.7915 | 1.0 |
| 2023-07 | 1.4873 | 1.3224 | 0.9054 | 0.7771 | 1.0 |
| 2023-08 | 1.5424 | 1.3481 | 0.9168 | 0.7875 | 1.0 |
| 2023-09 | 1.5541 | 1.3529 | 0.9356 | 0.8058 | 1.0 |
| 2023-10 | 1.575 | 1.3701 | 0.9468 | 0.8217 | 1.0 |
| 2023-11 | 1.5402 | 1.3721 | 0.9257 | 0.806 | 1.0 |
| 2023-12 | 1.4937 | 1.342 | 0.9158 | 0.7895 | 1.0 |

## Known limits

**Store names that are not unique.** 5 store names belong to two stores each, with different keys. A visual grouped by `Store` (the Stores table on page 4) shows each pair as one row, and `Stores Carrying` and `Store Coverage %` count both stores on it. The keys are what count, and they are hidden.

| Store | Store Keys |
|---|---|
| Contoso Store Delaware | 460 and 465 |
| Contoso Store Mecklenburg-Vorpommern | 250 and 255 |
| Contoso Store New Brunswick | 72 and 74 |
| Contoso Store North Dakota | 580 and 585 |
| Contoso Store South Australia | 30 and 35 |
