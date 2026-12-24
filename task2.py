import pandas as pd

# Read and inspect the original dataset.
df = pd.read_csv("amazon_sales_dataset.csv")
print("Total Rows:", len(df))
print("Total Columns:", len(df.columns))
print("Duplicate Rows:", df.duplicated().sum())
print("Duplicate Order IDs:", df["order_id"].duplicated().sum())
missing_before = df.isna().sum().sum()
print("Missing Values:", missing_before)
print("Columns:", df.columns.tolist())

# Convert dates and numeric values. Invalid formats become missing values.
date_columns = ["order_date", "ship_date", "delivery_date"]
numeric_columns = ["quantity", "unit_price", "discount", "shipping_cost", "total_sales"]
for column in date_columns:
    df[column] = pd.to_datetime(df[column], errors="coerce")
for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Identify date problems before changing any dates.
bad_shipping = df["ship_date"] < df["order_date"]
before_order = df["delivery_date"] < df["order_date"]
before_shipping = df["delivery_date"] < df["ship_date"]
bad_delivery = before_order | before_shipping
invalid_dates = bad_shipping | bad_delivery | df[date_columns].isna().any(axis=1)
print("\n===== DATE QUALITY =====")
print("Shipping Before Order:", bad_shipping.sum())
print("Delivery Before Order:", before_order.sum())
print("Delivery Before Shipping:", before_shipping.sum())
print("Orders with Date Errors:", invalid_dates.sum())
print("Orders with Valid Dates:", (~invalid_dates).sum())

# Flag affected orders and blank out incorrect dates instead of guessing.
cleaned_df = df.copy()
cleaned_df["date_issue"] = invalid_dates
cleaned_df.loc[bad_shipping, "ship_date"] = pd.NaT
cleaned_df.loc[bad_delivery, "delivery_date"] = pd.NaT
print("Invalid Shipping Dates:", bad_shipping.sum())
print("Invalid Delivery Dates:", bad_delivery.sum())

# Check numeric values and sales calculations.
bad_price = cleaned_df["unit_price"] <= 0
bad_quantity = (cleaned_df["quantity"] <= 0) | (cleaned_df["quantity"] % 1 != 0)
bad_discount = (cleaned_df["discount"] < 0) | (cleaned_df["discount"] > 1)
bad_cost = cleaned_df["shipping_cost"] < 0
expected_sales = (cleaned_df["unit_price"] * cleaned_df["quantity"] *
                  (1 - cleaned_df["discount"]) + cleaned_df["shipping_cost"])
bad_sales = (cleaned_df["total_sales"] - expected_sales).abs() > 0.01
print("\n===== NUMERIC DATA CHECK =====")
print("Invalid Prices:", bad_price.sum())
print("Invalid Quantities:", bad_quantity.sum())
print("Invalid Discounts:", bad_discount.sum())
print("Invalid Shipping Costs:", bad_cost.sum())
print("Incorrect Total Sales:", bad_sales.sum())

# Inspect text values and remove unnecessary spaces.
print("\n===== TEXT DATA CHECK =====")
for column in ["country", "order_status", "category"]:
    print(column, ":\n", cleaned_df[column].value_counts())
print("Unique Cities:", cleaned_df["city"].nunique())
print("Cities with Extra Spaces:", (cleaned_df["city"] != cleaned_df["city"].str.strip()).sum())
product_names = df.groupby("product_id")["product_name"].nunique()
product_categories = df.groupby("product_id")["category"].nunique()
print("Product IDs with Multiple Names:", (product_names > 1).sum())
print("Product IDs with Multiple Categories:", (product_categories > 1).sum())
text_columns = ["order_id", "customer_id", "product_id", "order_status", "country",
                "state", "city", "category", "sub_category", "product_name",
                "customer_name", "brand", "payment_method"]
for column in text_columns:
    cleaned_df[column] = cleaned_df[column].str.strip().replace("", pd.NA)


# Filter invalid, cancelled and test records.
# Keep flagged shipping/delivery dates and optional descriptive fields missing.
required = ["order_id", "customer_id", "product_id", "order_date", "order_status",
            "product_name", "category", "city", "payment_method"] + numeric_columns
bad_status = cleaned_df["order_status"].str.lower().isin(["cancelled", "canceled", "test"])
bad_numeric = bad_price | bad_quantity | bad_discount | bad_cost | bad_sales
cleaned_df = cleaned_df[~(bad_status | bad_numeric)].dropna(subset=required).copy()

# Keep the first valid record for each order ID.
cleaned_df = cleaned_df.drop_duplicates(subset="order_id").copy()
cleaned_df["quantity"] = cleaned_df["quantity"].astype(int)

# Currency is not identified in the source, so keep the original units.
cleaned_df.to_csv("cleaned_amazon_sales.csv", index=False)

# Display the before-and-after summary.
remaining_errors = ((cleaned_df["ship_date"] < cleaned_df["order_date"]) |
                    (cleaned_df["delivery_date"] < cleaned_df["order_date"]) |
                    (cleaned_df["delivery_date"] < cleaned_df["ship_date"]))
print("\n===== BEFORE AND AFTER CLEANING =====")
print("Original Records:", len(df))
print("Final Records:", len(cleaned_df))
print("Removed Records:", len(df) - len(cleaned_df))
print("Missing Values Before:", missing_before)
print("Missing Values After:", cleaned_df.isna().sum().sum())
print("Date Errors Before:", invalid_dates.sum())
print("Remaining Date Errors:", remaining_errors.sum())
print("Original Columns:", len(df.columns))
print("Final Columns:", len(cleaned_df.columns))
print("Duplicate Order IDs After:", cleaned_df["order_id"].duplicated().sum())
print("\nOriginal Dataset:\n", df.dtypes)
print("\nCleaned Dataset:\n", cleaned_df.dtypes)
print("\n===== DATA CLEANING COMPLETED =====")