import requests
import os

TOKEN = "8513114141:AAFySuVo4UwtSTFvG0uHhUmC2iQj7A9NoGs"

def get_chat_id():
    url = f"https://api.telegram.org/bot8513114141:AAFySuVo4UwtSTFvG0uHhUmC2iQj7A9NoGs/getUpdates"
    response = requests.get(url)
    data = response.json()

    if "result" in data and len(data["result"]) > 0:
        chat_id = data["result"][0]["message"]["chat"]["id"]
        print(f"Ваш chat_id: {chat_id}")
    else:
        print("Нет сообщений. Напишите что-нибудь своему боту в Telegram и запустите скрипт снова.")

if __name__ == "__main__":
    get_chat_id()
