import requests
from config import BOT_TOKEN, CHAT_ID


def send_telegram_message(message):

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        print("Ошибка отправки сообщения:", result)
    else:
        print("Уведомление отправлено в Telegram!")