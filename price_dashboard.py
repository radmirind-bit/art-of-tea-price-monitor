

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

# =================================
# 1. ЗАГРУЗКА И ПОДГОТОВКА ДАННЫХ
# =================================

df = pd.read_csv(
    "price_history.csv",
    encoding="utf-8-sig"
)

# Удаляем записи без необходимых данных
df = df.dropna(
    subset=["checked_at", "name", "type", "price", "url"]
)

# Очищаем цены
df["price"] = (
    df["price"]
    .astype(str)
    .str.replace(r"\D", "", regex=True)
)

df["price"] = pd.to_numeric(
    df["price"],
    errors="coerce"
)

df = df.dropna(subset=["price"])

df["price"] = df["price"].astype(int)

# Преобразуем дату
df["checked_at"] = pd.to_datetime(
    df["checked_at"],
    errors="coerce"
)

df = df.dropna(subset=["checked_at"])

# =================================
# 2. ПОСЛЕДНЯЯ ПРОВЕРКА
# =================================

last_check = df["checked_at"].max()

latest = df[
    df["checked_at"] == last_check
].copy()

# Убираем возможные дубли товаров
latest = latest.drop_duplicates(
    subset=["url"],
    keep="last"
)

# =================================
# 3. ОБЩАЯ СТАТИСТИКА
# =================================

summary = pd.DataFrame({
    "Показатель": [
        "Дата последней проверки",
        "Количество товаров",
        "Средняя цена",
        "Самая высокая цена",
        "Самая низкая цена",
        "Общая стоимость всех товаров"
    ],
    "Значение": [
        last_check.strftime("%Y-%m-%d %H:%M:%S"),
        latest["name"].nunique(),
        round(latest["price"].mean(), 2),
        latest["price"].max(),
        latest["price"].min(),
        latest["price"].sum()
    ]
})

# =================================
# 4. СРЕДНЯЯ ЦЕНА ПО КАТЕГОРИЯМ
# =================================

categories = (
    latest.groupby("type")
    .agg(
        Количество_товаров=("name", "nunique"),
        Средняя_цена=("price", "mean"),
        Минимальная_цена=("price", "min"),
        Максимальная_цена=("price", "max")
    )
    .round(2)
    .reset_index()
)

categories = categories.sort_values(
    "Средняя_цена",
    ascending=False
)

# =================================
# 5. САМЫЕ ДОРОГИЕ ТОВАРЫ
# =================================

expensive = (
    latest.sort_values(
        "price",
        ascending=False
    )
    [["name", "type", "price"]]
    .head(10)
)

# =================================
# 6. ИСТОРИЯ ЦЕН
# =================================

history = df[
    ["checked_at", "name", "type", "price"]
].sort_values("checked_at")

# =================================
# 7. СОЗДАНИЕ EXCEL-ФАЙЛА
# =================================

filename = "price_dashboard.xlsx"

with pd.ExcelWriter(
    filename,
    engine="openpyxl"
) as writer:

    summary.to_excel(
        writer,
        sheet_name="Общая статистика",
        index=False
    )

    categories.to_excel(
        writer,
        sheet_name="Категории",
        index=False
    )

    expensive.to_excel(
        writer,
        sheet_name="Топ дорогих",
        index=False
    )

    history.to_excel(
        writer,
        sheet_name="История цен",
        index=False
    )

# =================================
# 8. ОФОРМЛЕНИЕ EXCEL
# =================================

wb = load_workbook(filename)

for ws in wb.worksheets:

    # Оформление заголовков
    for cell in ws[1]:

        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="366092"
        )

        cell.alignment = Alignment(
            horizontal="center"
        )

    # Автоматическая ширина столбцов
    for column in ws.columns:

        max_length = 0
        column_letter = get_column_letter(
            column[0].column
        )

        for cell in column:

            if cell.value is not None:
                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[
            column_letter
        ].width = min(max_length + 3, 45)

    # Закрепляем первую строку
    ws.freeze_panes = "A2"


# =================================
# 9. СОЗДАНИЕ ДИАГРАММ
# =================================

ws = wb["Категории"]

# Диаграмма средней цены
chart_price = BarChart()
chart_price.title = "Средняя цена по категориям"
chart_price.y_axis.title = "Цена, руб."
chart_price.x_axis.title = "Категория"

data = Reference(
    ws,
    min_col=3,
    min_row=1,
    max_row=ws.max_row
)

categories_ref = Reference(
    ws,
    min_col=1,
    min_row=2,
    max_row=ws.max_row
)

chart_price.add_data(data, titles_from_data=True)
chart_price.set_categories(categories_ref)

chart_price.height = 9
chart_price.width = 18

ws.add_chart(chart_price, "G2")


# Диаграмма количества товаров
chart_count = BarChart()
chart_count.title = "Количество товаров по категориям"
chart_count.y_axis.title = "Количество"
chart_count.x_axis.title = "Категория"

data = Reference(
    ws,
    min_col=2,
    min_row=1,
    max_row=ws.max_row
)

chart_count.add_data(data, titles_from_data=True)
chart_count.set_categories(categories_ref)

chart_count.height = 9
chart_count.width = 18

ws.add_chart(chart_count, "G20")


# =================================
# 10. СОЗДАНИЕ ГЛАВНОГО DASHBOARD
# =================================

from openpyxl.chart import BarChart, Reference

# Создаём новый лист
if "Dashboard" in wb.sheetnames:
    del wb["Dashboard"]

dashboard = wb.create_sheet("Dashboard", 0)

# Заголовок
dashboard["A1"] = "ART OF TEA — АНАЛИТИЧЕСКИЙ DASHBOARD"
dashboard["A1"].font = Font(
    bold=True,
    size=16,
    color="FFFFFF"
)
dashboard["A1"].fill = PatternFill(
    fill_type="solid",
    fgColor="1F4E78"
)

dashboard.merge_cells("A1:F1")

# Дата последней проверки
dashboard["A3"] = "Последняя проверка"
dashboard["B3"] = "='Общая статистика'!B2"

# Основные показатели
dashboard["A5"] = "Количество товаров"
dashboard["B5"] = "='Общая статистика'!B3"

dashboard["C5"] = "Средняя цена"
dashboard["D5"] = "='Общая статистика'!B4"

dashboard["E5"] = "Максимальная цена"
dashboard["F5"] = "='Общая статистика'!B5"

dashboard["A7"] = "Минимальная цена"
dashboard["B7"] = "='Общая статистика'!B6"

# Оформление показателей
for cell in ["A5", "C5", "E5", "A7"]:
    dashboard[cell].font = Font(bold=True, color="FFFFFF")
    dashboard[cell].fill = PatternFill(
        fill_type="solid",
        fgColor="366092"
    )

for cell in ["B5", "D5", "F5", "B7"]:
    dashboard[cell].font = Font(bold=True, size=12)

# =================================
# ДИАГРАММА СРЕДНЕЙ ЦЕНЫ
# =================================

ws_categories = wb["Категории"]

chart_price = BarChart()
chart_price.type = "bar"
chart_price.title = "Средняя цена по категориям"
chart_price.x_axis.title = "Цена, руб."
chart_price.y_axis.title = "Категория"

data = Reference(
    ws_categories,
    min_col=3,
    min_row=1,
    max_row=ws_categories.max_row
)

cats = Reference(
    ws_categories,
    min_col=1,
    min_row=2,
    max_row=ws_categories.max_row
)

chart_price.add_data(data, titles_from_data=True)
chart_price.set_categories(cats)

chart_price.height = 9
chart_price.width = 16

dashboard.add_chart(chart_price, "A10")

# =================================
# ДИАГРАММА КОЛИЧЕСТВА ТОВАРОВ
# =================================

chart_count = BarChart()
chart_count.type = "col"
chart_count.title = "Количество товаров по категориям"
chart_count.y_axis.title = "Количество"
chart_count.x_axis.title = "Категория"

data = Reference(
    ws_categories,
    min_col=2,
    min_row=1,
    max_row=ws_categories.max_row
)

chart_count.add_data(data, titles_from_data=True)
chart_count.set_categories(cats)

chart_count.height = 9
chart_count.width = 16

dashboard.add_chart(chart_count, "J10")

# =================================
# ДИАГРАММА САМЫХ ДОРОГИХ ТОВАРОВ
# =================================

ws_expensive = wb["Топ дорогих"]

chart_top = BarChart()
chart_top.type = "bar"
chart_top.title = "Топ-10 самых дорогих товаров"
chart_top.x_axis.title = "Цена, руб."
chart_top.y_axis.title = "Товар"

data = Reference(
    ws_expensive,
    min_col=3,
    min_row=1,
    max_row=ws_expensive.max_row
)

cats_top = Reference(
    ws_expensive,
    min_col=1,
    min_row=2,
    max_row=ws_expensive.max_row
)

chart_top.add_data(data, titles_from_data=True)
chart_top.set_categories(cats_top)

chart_top.height = 11
chart_top.width = 20

dashboard.add_chart(chart_top, "A28")

# Ширина столбцов
for column in ["A", "B", "C", "D", "E", "F"]:
    dashboard.column_dimensions[column].width = 22

# Сохраняем файл
wb.save(filename)

print("\nГлавный Dashboard создан!")
print("Excel-файл:", filename)


print("\nДиаграммы добавлены!")


print("\nExcel-отчёт успешно создан!")
print("Файл:", filename)
print("Товаров в последней проверке:", len(latest))
print("Дата проверки:", last_check)
