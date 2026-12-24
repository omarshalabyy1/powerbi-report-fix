# 7. Interactions and filters

Written from the fixed report's PBIR files by `tools/gen_pages_doc.py`. Pages 1 and 2 are the same in the slow report. Timings are taken with nothing clicked, so these settings do not change the measurement.

## Edit interactions

On each page: select the **source** visual > **Format > Edit interactions** > on every other visual click the icon (**Filter** = funnel, **None** = circle with a line). Visual names are from [04-pages.md](04-pages.md).

Why Filter, not Highlight: the cards and percentages must recompute for the selection; a highlight would leave them at the page total. Why None on the slicers: a click on a chart should not change what the slicer lists offer. The cards are not sources: clicking a card does nothing.

### Page 1: Overview

| Source (click a bar, row or point) | Filters | Does not filter |
|---|---|---|
| `p1-trend-chart` | `p1-card-sales-amount`, `p1-card-sales-yoy`, `p1-card-orders`, `p1-card-avg-order-value`, `p1-card-customers`, `p1-category-treemap`, `p1-country-bars`, `p1-margin-card` | `p1-year`, `p1-country`, `p1-category` |
| `p1-category-treemap` | `p1-card-sales-amount`, `p1-card-sales-yoy`, `p1-card-orders`, `p1-card-avg-order-value`, `p1-card-customers`, `p1-trend-chart`, `p1-country-bars`, `p1-margin-card` | `p1-year`, `p1-country`, `p1-category` |
| `p1-country-bars` | `p1-card-sales-amount`, `p1-card-sales-yoy`, `p1-card-orders`, `p1-card-avg-order-value`, `p1-card-customers`, `p1-trend-chart`, `p1-category-treemap`, `p1-margin-card` | `p1-year`, `p1-country`, `p1-category` |

### Page 2: Products

| Source (click a bar, row or point) | Filters | Does not filter |
|---|---|---|
| `p2-products-table` | `p2-category-scatter`, `p2-category-matrix` | `p2-year`, `p2-country`, `p2-category` |
| `p2-category-scatter` | `p2-products-table`, `p2-category-matrix` | `p2-year`, `p2-country`, `p2-category` |
| `p2-category-matrix` | `p2-products-table`, `p2-category-scatter` | `p2-year`, `p2-country`, `p2-category` |

### Page 3: Where

| Source (click a bar, row or point) | Filters | Does not filter |
|---|---|---|
| `p3-geography-matrix` | `p3-ageband-bars`, `p3-occupation-table` | `p3-year`, `p3-country`, `p3-category` |
| `p3-ageband-bars` | `p3-geography-matrix`, `p3-occupation-table` | `p3-year`, `p3-country`, `p3-category` |
| `p3-occupation-table` | `p3-geography-matrix`, `p3-ageband-bars` | `p3-year`, `p3-country`, `p3-category` |

### Page 4: Stores

| Source (click a bar, row or point) | Filters | Does not filter |
|---|---|---|
| `p4-store-table` | `p4-store-country-bars`, `p4-brand-matrix` | `p4-year`, `p4-country`, `p4-category` |
| `p4-store-country-bars` | `p4-store-table`, `p4-brand-matrix` | `p4-year`, `p4-country`, `p4-category` |
| `p4-brand-matrix` | `p4-store-table`, `p4-store-country-bars` | `p4-year`, `p4-country`, `p4-category` |

### Page 5: Currency

| Source (click a bar, row or point) | Filters | Does not filter |
|---|---|---|
| `p5-rate-trend` | `p5-orders-bars`, `p5-currency-table` | `p5-year`, `p5-currency-code` |
| `p5-orders-bars` | `p5-rate-trend`, `p5-currency-table` | `p5-year`, `p5-currency-code` |
| `p5-currency-table` | `p5-rate-trend`, `p5-orders-bars` | `p5-year`, `p5-currency-code` |

Slicers are not sources in the table: each slicer filters every visual on its page, and is synced across pages (see [04-pages.md](04-pages.md)).

## Filters

| Level | Filter |
|---|---|
| Report (all pages) | None |
| Page | None on every page |
| Visual | None |

## Not used

- **Drill-through pages:** none. The matrices expand in place (page 3 and the brand matrix on page 4).
- **Bookmarks:** none. The rail buttons on each page open the pages.
- **Tooltip pages:** none. Every visual keeps the default tooltip (its own fields).
