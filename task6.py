import pandas as pd
import bisect
import time
import matplotlib.pyplot as plt

# Use five dataset sizes and repeat each search 1000 times.
df = pd.read_csv("cleaned_amazon_sales.csv")
sizes = [1000, 2500, 5000, 7500, 10000]
repetitions = 1000


def linear_search(orders, target):
    for order_id in orders:
        if order_id == target:
            return order_id
    return None


def hash_search(index, target):
    return index.get(target)


def linear_range_search(prices, minimum, maximum):
    results = []
    for price in prices:
        if minimum <= price <= maximum:
            results.append(price)
    return results


def binary_range_search(sorted_prices, minimum, maximum):
    start = bisect.bisect_left(sorted_prices, minimum)
    end = bisect.bisect_right(sorted_prices, maximum)
    return sorted_prices[start:end]


# Measure total search time. The index is prepared before timing begins.
# *args allows the same function to receive different search arguments.
def measure_time(search, *args):
    times = []
    # Repeat the test 7 times and keep the fastest result.
    for attempt in range(7):
        start = time.perf_counter()
        for i in range(repetitions):
            result = search(*args)
        times.append(time.perf_counter() - start)
    return min(times), result


# Reuse one function to create both performance charts.
def draw_chart(first_times, second_times, first_label, second_label, title, filename):
    plt.figure(figsize=(9, 5))
    plt.plot(sizes, first_times, marker="o", label=first_label)
    plt.plot(sizes, second_times, marker="o", label=second_label)
    plt.title(title)
    plt.xlabel("Number of Records")
    plt.ylabel("Time in Seconds (1000 Searches)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()


# Comparison 1: Linear search vs hash search.
linear_times = []
hash_times = []
print("\n===== COMPARISON 1: LINEAR VS HASH SEARCH =====")
print("Size | Linear Time | Hash Time")
for size in sizes:
    order_list = df.head(size)["order_id"].tolist()
    order_dict = {}
    for order_id in order_list:
        order_dict[order_id] = order_id
    # Search for the last ID to test the worst case for linear search.
    target = order_list[-1]
    linear_time, linear_result = measure_time(linear_search, order_list, target)
    hash_time, hash_result = measure_time(hash_search, order_dict, target)
    assert linear_result == hash_result
    linear_times.append(linear_time)
    hash_times.append(hash_time)
    print(size, "|", round(linear_time, 6), "|", round(hash_time, 6))
draw_chart(linear_times, hash_times, "Linear Search", "Hash Search",
           "Linear Search vs Hash Search", "task6_comparison1.png")

# Comparison 2: Linear vs binary range search.
linear_range_times = []
binary_range_times = []
print("\n===== COMPARISON 2: LINEAR VS BINARY RANGE SEARCH =====")
print("Size | Linear Time | Binary Time | Matches")
for size in sizes:
    prices = df.head(size)["unit_price"].tolist()
    sorted_prices = sorted(prices)
    linear_time, linear_results = measure_time(linear_range_search, prices, 100, 500)
    binary_time, binary_results = measure_time(binary_range_search, sorted_prices, 100, 500)
    # The two methods must return the same matching prices.
    assert sorted(linear_results) == binary_results
    linear_range_times.append(linear_time)
    binary_range_times.append(binary_time)
    print(size, "|", round(linear_time, 6), "|", round(binary_time, 6), "|", len(binary_results))
draw_chart(linear_range_times, binary_range_times, "Linear Range Search", "Binary Range Search",
           "Linear vs Binary Range Search", "task6_comparison2.png")
print("\n===== TASK 6 PERFORMANCE TEST COMPLETED =====")
