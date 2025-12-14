import requests

TOKEN = "8513114141:AAFySuVo4UwtSTFvG0uHhUmC2iQj7A9NoGs"   
CHAT_ID = 1398465445                

def send_test_message():
    url = f"https://api.telegram.org/bot8513114141:AAFySuVo4UwtSTFvG0uHhUmC2iQj7A9NoGs/sendMessage"
    data = {"chat_id": 1398465445, "text": "Привет, Евгений!"}
    response = requests.post(url, data=data)
    print(response.json())

if __name__ == "__main__":
    send_test_message()
