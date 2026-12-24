import pandas as pd
import heapq
import bisect
from collections import OrderedDict

# Component 1: Hash-based index
class HashIndex:
    def __init__(self):
        self.orders = {}
        self.products = {}
        self.duplicates = set()

    def add_order(self, order):
        order_id = order["order_id"]
        product_id = order["product_id"]
        # Keep the original order when a duplicate ID is found.
        if order_id in self.orders:
            self.duplicates.add(order_id)
            return
        self.orders[order_id] = order
        if product_id not in self.products:
            self.products[product_id] = []
        self.products[product_id].append(order)

    def search_order(self, order_id):
        return self.orders.get(order_id)

    def search_product(self, product_id):
        return self.products.get(product_id, [])

    def show_duplicates(self):
        return self.duplicates


# Component 2: Priority queue
class PriorityQueue:
    def __init__(self):
        self.orders = []

    def add_order(self, order_id, priority, order_time):
        # Smaller priority numbers come first, then earlier times (HH:MM).
        heapq.heappush(self.orders, (priority, order_time, order_id))

    def process_order(self):
        if self.orders:
            return heapq.heappop(self.orders)
        return None


# Component 3: Sorted index
class SortedIndex:
    def __init__(self):
        self.products = []
        self.prices = []

    def add_product(self, product_id, product_name, price):
        # Insert each record in its correct sorted position.
        position = bisect.bisect_right(self.prices, price)
        self.prices.insert(position, price)
        self.products.insert(position, (product_id, product_name, price))

    def search_range(self, minimum, maximum):
        if minimum > maximum:
            return []
        start = bisect.bisect_left(self.prices, minimum)
        end = bisect.bisect_right(self.prices, maximum)
        return self.products[start:end]

    def nearest_search(self, target):
        if not self.prices:
            return None
        position = bisect.bisect_left(self.prices, target)
        # Handle targets outside the price range.
        if position == 0:
            return self.products[0]
        if position == len(self.prices):
            return self.products[-1]
        # Compare the two neighbouring prices.
        before = self.products[position - 1]
        after = self.products[position]
        if abs(before[2] - target) <= abs(after[2] - target):
            return before
        return after


# Component 4: LRU cache
class LRUCache:
    def __init__(self, capacity):
        self.data = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        if self.capacity <= 0:
            return
        self.data[key] = value
        self.data.move_to_end(key)
        # Remove the least recently used result when the cache is full.
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)


# Run tests only when this file is executed directly.
if __name__ == "__main__":
    df = pd.read_csv("cleaned_amazon_sales.csv")
    records = df.to_dict("records")

    print("\n===== TEST 1: HASH-BASED INDEX =====")
    index = HashIndex()
    for order in records:
        index.add_order(order)
    print("Total Indexed Orders:", len(index.orders))
    print("Total Product IDs:", len(index.products))
    result = index.search_order("A10000")
    if result is not None:
        print("Order Found:", result["order_id"])
        print("Product:", result["product_name"])
    print("Missing Order:", index.search_order("A99999"))
    products = index.search_product("P327")
    print("Product P327 Records:", len(products))
    if products:
        print("Product Found:", products[0]["product_name"])
    print("Missing Product:", index.search_product("P99999"))
    # Insert a duplicate to check that the original is not overwritten.
    index.add_order({"order_id": "A10000", "product_id": "P999",
                     "product_name": "Test Product", "total_sales": 100})
    print("Duplicate Orders:", index.show_duplicates())
    print("Original Product:", index.search_order("A10000")["product_name"])

    print("\n===== TEST 2: PRIORITY QUEUE =====")
    queue = PriorityQueue()
    # Sample orders: 1 = Chilled/Frozen, 2 = Express, 3 = Normal.
    queue.add_order("A101", 3, "10:00")
    queue.add_order("A102", 2, "10:05")
    queue.add_order("A103", 1, "10:10")
    queue.add_order("A104", 2, "09:30")
    while queue.orders:
        print("Processed Order:", queue.process_order())
    print("Empty Queue:", queue.process_order())

    print("\n===== TEST 3: SORTED INDEX =====")
    sorted_index = SortedIndex()
    for order in records:
        sorted_index.add_product(order["product_id"], order["product_name"], order["unit_price"])
    print("Total Records:", len(sorted_index.products))
    results = sorted_index.search_range(100, 500)
    print("Price Range 100-500:", len(results))
    for product in results[:5]:
        print(product)
    print("Nearest Product to 300:", sorted_index.nearest_search(300))
    print("No Matches:", sorted_index.search_range(-100, -1))
    print("Invalid Range:", sorted_index.search_range(500, 100))
    print("Empty Index Nearest:", SortedIndex().nearest_search(300))

    print("\n===== TEST 4: LRU CACHE =====")
    cache = LRUCache(2)

    def category_sales(category):
        cached = cache.get(category)
        if cached is not None:
            print("Cache Hit:", category)
            return cached
        print("Cache Miss:", category)
        total = df.loc[df["category"] == category, "total_sales"].sum()
        cache.put(category, total)
        return total

    for category in ["Electronics", "Electronics", "Fashion", "Home"]:
        print(category + ":", category_sales(category))
    print("Current Cache:", list(cache.data.keys()))
    print("Electronics:", category_sales("Electronics"))
    print("Final Cache:", list(cache.data.keys()))
    print("\n===== TASK 4 COMPLETED =====")