import heapq
import pandas as pd
import matplotlib.pyplot as plt
from task4 import HashIndex, SortedIndex, LRUCache

# Build the data structures using the cleaned dataset.
df = pd.read_csv("cleaned_amazon_sales.csv",
                 parse_dates=["order_date", "delivery_date"])
index = HashIndex()
sorted_index = SortedIndex()
cache = LRUCache(3)
for order in df.to_dict("records"):
    index.add_order(order)
    sorted_index.add_product(order["product_id"], order["product_name"], order["unit_price"])

# Reuse one function to draw and save all five bar charts.
def draw_chart(data, title, xlabel, ylabel, filename, size, rotation=0):
    plt.figure(figsize=size)
    plt.bar(list(data.keys()), list(data.values()))
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    if rotation:
        plt.xticks(rotation=rotation, ha="right")
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()


# Question 1: Top 10 product IDs by total sales.
print("\n===== QUESTION 1: TOP 10 PRODUCTS =====")
product_sales = {}
for product_id, orders in index.products.items():
    product_sales[product_id] = sum(order["total_sales"] for order in orders)

top_products = heapq.nlargest(10, product_sales.items(), key=lambda item: item[1])
for product_id, sales in top_products:
    print(product_id, round(sales, 2))
draw_chart(dict(top_products), "Top 10 Products by Total Sales", "Product ID",
           "Total Sales (Dataset Units)", "task5_top_products.png", (10, 5), 45)

# Question 2: Category sales using the LRU cache.
print("\n===== QUESTION 2: SALES BY CATEGORY =====")


def category_sales(category):
    cached = cache.get(category)
    if cached is not None:
        print("Cache Hit:", category)
        return cached
    print("Cache Miss:", category)
    total = 0
    for order in index.orders.values():
        if order["category"] == category:
            total += order["total_sales"]
    cache.put(category, total)
    return total


sales_results = {}
for category in ["Electronics", "Home", "Fashion"]:
    sales_results[category] = category_sales(category)
print("Repeated Request:", category_sales("Electronics"))
for category, sales in sales_results.items():
    print(category, round(sales, 2))
draw_chart(sales_results, "Total Sales by Category", "Category",
           "Total Sales (Dataset Units)", "task5_category_sales.png", (8, 5))

# Question 3: Top 10 cities by sales.
print("\n===== QUESTION 3: TOP 10 CITIES =====")
city_sales = {}
for order in index.orders.values():
    city = order["city"]
    city_sales[city] = city_sales.get(city, 0) + order["total_sales"]
top_cities = sorted(city_sales.items(), key=lambda item: item[1], reverse=True)[:10]
for city, sales in top_cities:
    print(city, round(sales, 2))
draw_chart(dict(top_cities), "Top 10 Cities by Total Sales", "City",
           "Total Sales (Dataset Units)", "task5_city_sales.png", (10, 5), 45)

# Question 4: Orders taking more than 7 days to be delivered.
print("\n===== QUESTION 4: DELIVERY TIME =====")
LATE_DAYS = 7  # Assumed limit, not an actual delivery target.
late_orders = set()
checked = 0

for order in index.orders.values():
    if pd.isna(order["order_date"]) or pd.isna(order["delivery_date"]):
        continue
    checked += 1
    if (order["delivery_date"] - order["order_date"]).days > LATE_DAYS:
        late_orders.add(order["order_id"])

on_time = checked - len(late_orders)
print("Orders Checked:", checked)
print("Late Orders:", len(late_orders))
print("Late Percentage:",
      round(len(late_orders) / checked * 100, 2) if checked else 0, "%")
draw_chart({"7 days or less": on_time, "More than 7 days": len(late_orders)},
           "Order-to-Delivery Time", "Delivery Time", "Number of Orders",
           "task5_late_deliveries.png", (8, 5))

# Question 5: Order lines by unit price band.
print("\n===== QUESTION 5: PRICE BANDS =====")
bands = {
    "0-10k": (0, 9999.99),
    "10k-20k": (10000, 19999.99),
    "20k-30k": (20000, 29999.99),
    "30k-40k": (30000, 39999.99),
    "40k-50k": (40000, 50000)
}
band_counts = {}
for name, (low, high) in bands.items():
    band_counts[name] = len(sorted_index.search_range(low, high))
    print(name, band_counts[name])
draw_chart(band_counts, "Order Lines by Unit Price Band", "Unit Price (Dataset Units)",
           "Number of Order Lines", "task5_price_bands.png", (9, 5))
print("\n===== TASK 5 COMPLETED =====")
