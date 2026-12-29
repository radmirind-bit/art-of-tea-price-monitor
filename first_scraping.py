
import csv
import os
import re
import time
import requests

from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin

from telegram_notify import send_telegram_message


# =================================
# НАСТРОЙКИ
# =================================

url = "https://artoftea.ru/"

tea_types = [
    "зеленый чай",
    "красный чай",
    "тайваньский габа улун",
    "улун",
    "хэй ча",
    "шу пуэр",
    "шэн пуэр"
]

checked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# =================================
# ПОЛУЧЕНИЕ СПИСКА ТОВАРОВ
# =================================

print("Открываем Art of Tea...")

response = requests.get(url, timeout=20)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

products = soup.select(".product-thumb")

tea_products = []
seen_urls = set()

for product in products:

    name = product.select_one(".product-thumb__name")
    tea_type = product.select_one(".product-thumb__model")

    if not name or not tea_type:
        continue

    product_name = name.text.strip()
    product_url = name.get("href")
    product_type = tea_type.text.strip()

    if product_type.lower() not in tea_types:
        continue

    if not product_url:
        continue

    product_url = urljoin(url, product_url).split("#")[0].rstrip("/")

    if product_url in seen_urls:
        continue

    seen_urls.add(product_url)

    tea_products.append({
        "name": product_name,
        "type": product_type,
        "url": product_url
    })


print("Найдено уникальных товаров:", len(tea_products))
print("Дата проверки:", checked_at)


# =================================
# ПОЛУЧЕНИЕ ЦЕН
# =================================

for tea in tea_products:

    try:

        product_response = requests.get(tea["url"], timeout=20)
        product_response.raise_for_status()

        product_soup = BeautifulSoup(
            product_response.text,
            "html.parser"
        )

        if product_soup.title:

            title = product_soup.title.text.strip()

            price_match = re.search(r"([\d\s]+)\s*₽", title)

            if price_match:
                price = price_match.group(1).strip()
            else:
                price = "Не найдена"

        else:
            price = "Не найдена"

        tea["price"] = price

        print("Название:", tea["name"])
        print("Тип:", tea["type"])
        print("Цена:", price, "руб.")
        print("-" * 40)

    except requests.RequestException as error:

        print("Ошибка загрузки:", tea["name"])
        print(error)

        tea["price"] = "Не найдена"

    time.sleep(1)


print("\nВсего обработано товаров:", len(tea_products))


# =================================
# ЧТЕНИЕ ПРЕДЫДУЩЕЙ ИСТОРИИ
# =================================

previous_snapshot = {}
history = []

if os.path.exists("price_history.csv"):

    with open(
        "price_history.csv",
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            # Пропускаем повреждённые записи
            if not all(
                row.get(column)
                for column in ["checked_at", "name", "type", "price", "url"]
            ):
                continue

            history.append(row)


# =================================
# ВЫБОР ПОСЛЕДНЕЙ ПРОВЕРКИ
# =================================

if history:

    last_check = max(
        row["checked_at"] for row in history
    )

    for row in history:

        if row["checked_at"] == last_check:

            product_url = row["url"].strip().rstrip("/")

            previous_snapshot[product_url] = row


# =================================
# СОЗДАНИЕ ТЕКУЩЕГО СНИМКА
# =================================

current_snapshot = {
    tea["url"]: tea
    for tea in tea_products
}


# =================================
# СРАВНЕНИЕ ТОВАРОВ
# =================================

new_products = []
removed_products = []
changed_prices = []


# Новые товары
for product_url, tea in current_snapshot.items():

    if product_url not in previous_snapshot:
        new_products.append(tea)


# Исчезнувшие товары
for product_url, tea in previous_snapshot.items():

    if product_url not in current_snapshot:
        removed_products.append(tea)


# Изменение цен
for product_url, tea in current_snapshot.items():

    if product_url in previous_snapshot:

        old_price = previous_snapshot[product_url]["price"]
        new_price = tea["price"]

        old_clean = re.sub(r"\D", "", old_price)
        new_clean = re.sub(r"\D", "", new_price)

        # Сравниваем только корректные числовые цены
        if old_clean and new_clean and old_clean != new_clean:

            old_value = int(old_clean)
            new_value = int(new_clean)

            # Защита от деления на ноль
            if old_value == 0:
                continue

            difference = new_value - old_value
            percent = (difference / old_value) * 100

            changed_prices.append({
                "name": tea["name"],
                "old_price": old_price,
                "new_price": new_price,
                "difference": difference,
                "percent": round(percent, 2)
            })


# =================================
# ВЫВОД РЕЗУЛЬТАТОВ СРАВНЕНИЯ
# =================================

print("\nРЕЗУЛЬТАТ СРАВНЕНИЯ:")

print("Предыдущих товаров:", len(previous_snapshot))
print("Текущих товаров:", len(current_snapshot))
print("Новых товаров:", len(new_products))
print("Исчезнувших товаров:", len(removed_products))
print("Изменивших цену:", len(changed_prices))


# =================================
# ФОРМИРОВАНИЕ TELEGRAM СООБЩЕНИЯ
# =================================

message_parts = []


# Изменение цен
if changed_prices:

    message_parts.append("💰 ИЗМЕНЕНИЕ ЦЕН:")

    for tea in changed_prices:

        if tea["difference"] > 0:
            direction = "📈 Подорожание"
        else:
            direction = "📉 Снижение цены"

        message_parts.append(
            f'{tea["name"]}\n'
            f'{direction}\n'
            f'Было: {tea["old_price"]} руб.\n'
            f'Стало: {tea["new_price"]} руб.\n'
            f'Изменение: {tea["difference"]:+} руб. '
            f'({tea["percent"]:+.2f}%)'
        )


# Новые товары
if new_products:

    message_parts.append("\n🆕 НОВЫЕ ТОВАРЫ:")

    for tea in new_products:
        message_parts.append(tea["name"])


# Исчезнувшие товары
if removed_products:

    message_parts.append("\n❌ ТОВАРЫ ИСЧЕЗЛИ:")

    for tea in removed_products:
        message_parts.append(tea["name"])


# =================================
# ОТПРАВКА УВЕДОМЛЕНИЯ
# =================================

if not history:

    print("\nПервая проверка. Создаём начальную историю.")

elif message_parts:

    message = "🔔 ART OF TEA — ИЗМЕНЕНИЯ\n\n"
    message += "\n\n".join(message_parts)

    send_telegram_message(message)

else:

    print("\nИзменений не обнаружено. Telegram не отправляем.")


# =================================
# СОХРАНЕНИЕ ИСТОРИИ ЦЕН
# =================================

with open(
    "price_history.csv",
    "a",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=["checked_at", "name", "type", "price", "url"]
    )

    if file.tell() == 0:
        writer.writeheader()

    for tea in tea_products:

        writer.writerow({
            "checked_at": checked_at,
            "name": tea["name"],
            "type": tea["type"],
            "price": tea["price"],
            "url": tea["url"]
        })


print("\nИстория цен сохранена!")


# =================================
# СОХРАНЕНИЕ ТЕКУЩЕГО СПИСКА
# =================================

with open(
    "tea_products.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=["name", "type", "price", "url"]
    )

    writer.writeheader()
    writer.writerows(tea_products)


print("Файл tea_products.csv успешно сохранён!")
print("\nПроверка завершена!")
