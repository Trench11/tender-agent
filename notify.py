"""Отправка подборки в Telegram. Без TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID ничего не отправляет."""
import os

import requests


def send(text: str) -> bool:
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat:
        return False
    for i in range(0, len(text), 4000):
        try:
            r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=20,
                              json={"chat_id": chat, "text": text[i:i + 4000], "disable_web_page_preview": True})
        except requests.RequestException as e:
            raise RuntimeError(f"Telegram недоступен: {type(e).__name__}") from None   # в тексте ошибки был бы токен
        if not r.ok:
            raise RuntimeError(f"Telegram ответил {r.status_code}")
    return True
