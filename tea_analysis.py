import pandas as pd

df = pd.read_csv("tea_products.csv")

# Убираем пробелы в ценах и преобразуем в числа
df["price"] = (
    df["price"]
    .astype(str)
    .str.replace(" ", "", regex=False)
    .astype(int)
)

print(df.head())
print("\nИнформация о таблице:")
print(df.info())

print("\nСредняя цена:", df["price"].mean())
print("Самый дорогой чай:")
print(df.loc[df["price"].idxmax()])

print("\nСамый дешёвый чай:")
print(df.loc[df["price"].idxmin()])

print("\nСредняя цена по категориям:")

category_average = df.groupby("type")["price"].mean()

print(category_average)

print("\nКоличество товаров по категориям:")

category_count = df.groupby("type")["name"].count()

print(category_count)

most_common = category_count.idxmax()
most_common_count = category_count.max()

print("\nСамая многочисленная категория:")
print(most_common, "-", most_common_count, "товаров")

print("\nОбщая стоимость товаров по категориям:")

category_sum = df.groupby("type")["price"].sum()

print(category_sum)

print("\nСамая дорогая категория по общей стоимости:")
print(category_sum.idxmax(), "-", category_sum.max(), "руб.")

category_sum_sorted = category_sum.sort_values(ascending=False)

print("\nКатегории от дорогой к дешёвой:")
print(category_sum_sorted)

print("\nТОП-10 самых дорогих чаёв:")

top_10 = df.sort_values(by="price", ascending=False).head(10)

print(top_10[["name", "type", "price"]].to_string(index=False))


import matplotlib.pyplot as plt

category_sum.plot(kind="bar")

plt.title("Общая стоимость чая по категориям")
plt.xlabel("Категория чая")
plt.ylabel("Стоимость, руб.")

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

print("\nТОП-10 самых дорогих чаёв:")

top_10 = df.sort_values(
    by="price",
    ascending=False
).head(10)

print(top_10[["name", "type", "price"]])


print("\nТОП-10 самых дорогих чаёв:")

top_10 = df.sort_values(
    by="price",
    ascending=False
).head(10)

print(top_10[["name", "type", "price"]].to_string(index=False))



top_10.to_csv(
    "top_10_tea.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nТОП-10 сохранён в файл top_10_tea.csv")