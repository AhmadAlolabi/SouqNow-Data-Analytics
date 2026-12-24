# SouqNow Oman – Data Processing Engine

## Project Overview

A Python project developed for the Data Analytics Systems & Algorithms module at Middle East College.

The project uses an e-commerce dataset containing 10,000 order records to perform data cleaning, sales analysis and algorithm performance testing.

## Technologies Used

- Python
- Pandas
- Matplotlib
- Heapq
- Bisect
- OrderedDict

## Data Structures

- Dictionary (Hash-Based Index)
- Set
- Heap (Priority Queue)
- Sorted List
- LRU Cache

## Project Files

| File | Description |
|---|---|
| task2.py | Data cleaning and preparation |
| task4.py | Data structures implementation and testing |
| task5.py | Data analysis and visualisation |
| task6.py | Algorithm performance evaluation |

## Data Analysis

The project answers five analytical questions:

1. Top 10 products by total sales
2. Total sales by category
3. Top 10 cities by total sales
4. Orders taking more than seven days to be delivered
5. Order lines by unit price band

## Dataset

- Original records: 10,000
- Original columns: 21
- Cleaned columns: 22
- Source: Kaggle

[Download Dataset](https://www.kaggle.com/datasets/sharmajicoder/e-commerce-sales-dataset)

Place the original dataset in the project folder and name it `amazon_sales_dataset.csv`.

## Installation

Install the required libraries:

```bash
pip install pandas matplotlib
```

## How to Run

Run the Python files in the following order:

```bash
python task2.py
python task4.py
python task5.py
python task6.py
```

The cleaned dataset and charts will be generated automatically.

## Performance Evaluation

- Linear Search vs Hash Search
- Linear Range Search vs Binary Range Search

## Limitations

- 82.48% of the orders contained date issues.
- Some product names, categories and locations were inconsistent.
- Sample orders were used for priority queue testing.
- Sales hierarchy reporting and route planning were not implemented.

## Author

Ahmad Mahmoud Alolabi

Computer Science Student – Middle East College
