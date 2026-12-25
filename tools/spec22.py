"""One description of the fixed model's tables (a star): used for the Power Query doc, the TMDL files, the checks and the diagrams.
types: i whole number, d date, t text, n decimal number. A column ending ' Key' is a key (hidden)."""

CUR = "$"
# (table, kind, rows key in numbers.json, description, [(column, type, description)])
T = [
    ("Sales", "Fact", "rows_sales",
     "Fact table. One row per order line: the product, quantity, net price and unit cost, with the date, delivery date, customer, store and currency of its order. Every column is hidden; the amounts come from the measures.",
     [("Order Key", "i", "Order the line belongs to. The Orders measure counts it."),
      ("Line Number", "i", "Line within the order. With Order Key it identifies one row of this table (the grain)."),
      ("Product Key", "i", "Product sold. Joins to Product[Product Key]."),
      ("Customer Key", "i", "Customer who bought. Joins to Customer[Customer Key]."),
      ("Store Key", "i", "Store that sold the order. Joins to Store[Store Key]."),
      ("Currency Key", "i", "Currency the order was placed in. Joins to Currency[Currency Key]."),
      ("Order Date", "d", "Day the order was placed. Joins to Date[Date]: the active relationship."),
      ("Delivery Date", "d", "Day the order was delivered. Joins to Date[Date] through an inactive relationship that Avg Delivery Days switches on."),
      ("Quantity", "i", "Units sold on the line."),
      ("Net Price", "n", "Price of one unit after discount, in US dollars."),
      ("Unit Cost", "n", "Cost of one unit, in US dollars.")]),
    ("Exchange Rate", "Fact", "rows_exchange_rate",
     "Fact table. One row per currency per day that has an order in that currency: how many units of the currency one US dollar bought that day. Every column is hidden; Avg Exchange Rate averages it.",
     [("Date", "d", "Day of the rate. Joins to Date[Date]."),
      ("Currency Key", "i", "Currency of the rate. Joins to Currency[Currency Key]."),
      ("Rate", "n", "Units of the currency per US dollar (the US dollar is 1).")]),
    ("Store Product", "Bridge", "rows_store_product",
     "Bridge table. One row per store and product pair that has sold, at any time: the many-to-many between stores and products, used for coverage. It filters one way only: Store and Product filter it.",
     [("Store Key", "i", "Store of the pair. Joins to Store[Store Key]."),
      ("Product Key", "i", "Product of the pair. Joins to Product[Product Key].")]),
    ("Customer", "Dimension", "rows_customer",
     "Dimension. Who bought: one row per customer, with job, age group and the place they live (City, State, Country, Continent).",
     [("Customer Key", "i", "Customer: one row per key. Sales joins to it."),
      ("Customer Name", "t", "Full name of the customer."),
      ("Gender", "t", "Gender of the customer: female or male."),
      ("Age", "i", "Age of the customer in years."),
      ("Company", "t", "Company the customer works for; Unknown where the export has none."),
      ("Occupation", "t", "Job title of the customer, such as Teacher."),
      ("Age Band Key", "i", "Age band (made by the notebook), 1 for the youngest. The sort order of Age Band."),
      ("Age Band", "t", "Age group: Under 25, 25-34, 35-44, 45-54, 55-64 or 65+ (the edges are set in config/client.yaml)."),
      ("City", "t", "City where the customer lives."),
      ("State", "t", "State or region where the customer lives."),
      ("Country", "t", "Country where the customer lives."),
      ("Continent", "t", "Continent where the customer lives.")]),
    ("Store", "Dimension", "rows_store", "Dimension. Where it was sold: one row per store (the online store included).",
     [("Store Key", "i", "Store: one row per key. Sales and Store Product join to it."),
      ("Store", "t", "Name of the store."),
      ("Store State", "t", "State or region where the store is."),
      ("Store Country", "t", "Country where the store is; Online for the online store.")]),
    ("Product", "Dimension", "rows_product",
     "Dimension. What was sold: one row per product, with its subcategory, category, brand, manufacturer and colour.",
     [("Product Key", "i", "Product: one row per key. Sales and Store Product join to it."),
      ("Product Name", "t", "Full name of the product, with brand, model and colour."),
      ("Subcategory", "t", "Product subcategory, such as Desktops."),
      ("Category", "t", "Product category, such as Computers."),
      ("Brand", "t", "Brand of the product."),
      ("Manufacturer", "t", "Company that makes the brand."),
      ("Color", "t", "Colour of the product.")]),
    ("Currency", "Dimension", "rows_currency", "Dimension. One row per currency an order can be placed in.",
     [("Currency Key", "i", "Currency (made by the notebook). Sales and Exchange Rate join to it."),
      ("Currency Code", "t", "ISO code of the currency, such as EUR."),
      ("Currency Name", "t", "Name of the currency, such as Euro.")]),
]
# Date (calculated in DAX) and _Measures are added by the model builder; they have no file.
FILE = lambda table: table.lower().replace(" ", "_")
COLS = {t[0]: [(c[0], c[1]) for c in t[4]] for t in T}

# (many table, column, one table, column, active)
RELS = [
    ("Sales", "Product Key", "Product", "Product Key", True),
    ("Sales", "Customer Key", "Customer", "Customer Key", True),
    ("Sales", "Store Key", "Store", "Store Key", True),
    ("Sales", "Currency Key", "Currency", "Currency Key", True),
    ("Sales", "Order Date", "Date", "Date", True),
    ("Sales", "Delivery Date", "Date", "Date", False),
    ("Exchange Rate", "Date", "Date", "Date", True),
    ("Exchange Rate", "Currency Key", "Currency", "Currency Key", True),
    ("Store Product", "Store Key", "Store", "Store Key", True),
    ("Store Product", "Product Key", "Product", "Product Key", True),
]
CATEGORY = {("Customer", "Continent"): "Continent", ("Customer", "Country"): "Country", ("Customer", "State"): "StateOrProvince",
            ("Customer", "City"): "City", ("Store", "Store Country"): "Country"}
FORMAT = {"Quantity": "#,0", "Net Price": f'"{CUR}"#,0.00', "Unit Cost": f'"{CUR}"#,0.00', "Rate": "0.0000", "Age": "0",
          "Order Date": "yyyy-mm-dd", "Delivery Date": "yyyy-mm-dd", "Date": "yyyy-mm-dd"}
SORT_BY = {("Customer", "Age Band"): "Age Band Key"}
# columns of a fact or bridge are hidden, like every key
HIDE_ALL = {"Sales", "Exchange Rate", "Store Product"}
