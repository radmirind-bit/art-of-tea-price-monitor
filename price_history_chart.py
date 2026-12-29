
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

df = df.dropna(subset=["price", "name", "checked_at"])

# Преобразуем дату
df["checked_at"] = pd.to_datetime(df["checked_at"])

# Выбираем товар
product_name = "Цяо Му Ван «Старый пень», 2013 г."

product = df[df["name"] == product_name].copy()

# Сортируем проверки по времени
product = product.sort_values("checked_at")

print("История цены:")
print(product[["checked_at", "price"]])

# Строим график
plt.plot(
    product["checked_at"],
    product["price"],
    marker="o"
)

plt.title(f"Изменение цены: {product_name}")
plt.xlabel("Дата проверки")
plt.ylabel("Цена, руб.")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.show()
