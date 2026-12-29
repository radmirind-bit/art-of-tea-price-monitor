
import pandas as pd
import matplotlib.pyplot as plt

# Загружаем историю цен
df = pd.read_csv("price_history.csv", encoding="utf-8-sig")

# Очищаем цены
df["price"] = (
    df["price"]
    .astype(str)
    .str.replace(r"\D", "", regex=True)
)

df["price"] = pd.to_numeric(df["price"], errors="coerce")

df = df.dropna(subset=["price", "type", "checked_at"])

# Преобразуем дату
df["checked_at"] = pd.to_datetime(df["checked_at"])

# Группируем по дате и категории
category_history = (
    df.groupby([
        df["checked_at"].dt.date,
        "type"
    ])["price"]
    .mean()
    .reset_index()
)

category_history.columns = ["date", "type", "average_price"]

print("\nСРЕДНЯЯ ЦЕНА ПО КАТЕГОРИЯМ И ДАТАМ:")
print(category_history.to_string(index=False))

# Строим график
pivot_data = category_history.pivot(
    index="date",
    columns="type",
    values="average_price"
)

pivot_data.plot(
    kind="line",
    marker="o",
    figsize=(12, 6)
)

plt.title("Динамика средней цены по категориям чая")
plt.xlabel("Дата проверки")
plt.ylabel("Средняя цена, руб.")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.show()
