import csv
from collections import Counter

with open("price_history.csv", "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    history = list(reader)

checks = Counter(row["checked_at"] for row in history)

print("КОЛИЧЕСТВО ТОВАРОВ В КАЖДОЙ ПРОВЕРКЕ:\n")

for date, count in sorted(checks.items()):
    print(date, "-", count, "товаров")

print("\nПУСТЫЕ ССЫЛКИ:\n")

for row in history:
    if not row["url"]:
        print(row)