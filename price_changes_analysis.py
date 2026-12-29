
import pandas as pd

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

# Сортируем историю
df = df.sort_values("checked_at")

# Первая цена каждого товара
first_prices = (
    df.groupby("name")
    .first()["price"]
)

# Последняя цена каждого товара
last_prices = (
    df.groupby("name")
    .last()["price"]
)

# Объединяем результаты
result = pd.DataFrame({
    "first_price": first_prices,
    "last_price": last_prices
})

# Рассчитываем изменение
result["difference"] = result["last_price"] - result["first_price"]

result["percent"] = (
    result["difference"] / result["first_price"] * 100
).round(2)


# Добавляем названия товаров
result["name"] = result.index

# Выводим все товары
print("\nВСЕ ТОВАРЫ:")
print(
    result[
        ["name", "first_price", "last_price", "difference", "percent"]
    ].to_string(index=False)
)

# Считаем количество изменений
print("\nСТАТИСТИКА:")
print("Всего товаров:", len(result))
print("Подорожало:", len(result[result["difference"] > 0]))
print("Подешевело:", len(result[result["difference"] < 0]))
print("Без изменений:", len(result[result["difference"] == 0]))


# Топ-5 подорожавших
print("\nТОП-5 ПОДОРОЖАВШИХ:")

increased = result[result["difference"] > 0]

print(
    increased.sort_values("difference", ascending=False)
    [["name", "difference", "percent"]]
    .head(5)
    .to_string(index=False)
)

# Топ-5 подешевевших
print("\nТОП-5 ПОДЕШЕВЕВШИХ:")

decreased = result[result["difference"] < 0]

print(
    decreased.sort_values("difference", ascending=True)
    [["name", "difference", "percent"]]
    .head(5)
    .to_string(index=False)
)
