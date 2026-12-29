
import pandas as pd
import matplotlib.pyplot as plt

# Загружаем историю цен
df = pd.read_csv("price_history.csv", encoding="utf-8-sig")

# Удаляем записи без цены
df = df.dropna(subset=["price", "type"])

# Очищаем цены от пробелов и лишних символов
df["price"] = (
    df["price"]
    .astype(str)
    .str.replace(r"\D", "", regex=True)
)

# Преобразуем цены в числа
df["price"] = pd.to_numeric(df["price"], errors="coerce")

# Удаляем строки, где цена не распозналась
df = df.dropna(subset=["price"])

# Проверяем данные
df["price"] = df["price"].astype(int)

print("Количество записей:", len(df))

# Средняя цена по категориям
category_average = df.groupby("type")["price"].mean()

print("\nСредняя цена по категориям:")
print(category_average.round(0).sort_values(ascending=False))

# Строим график
category_average.sort_values().plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("Средняя цена чая по категориям")
plt.xlabel("Категория")
plt.ylabel("Цена, руб.")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.show()
