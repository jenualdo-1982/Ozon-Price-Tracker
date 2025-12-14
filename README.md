# Ozon Price Tracker

Скрипт для автоматического мониторинга цен на товары Ozon с уведомлениями в Telegram.  
Поддерживает:
- Автоматическую проверку цен по списку товаров (`products.json`)
- Отправку уведомлений в Telegram при падении цены ниже заданного порога
- Логирование в `price.log`
- Ротацию и проверку прокси (`proxies.json`)
- Автоматическое обновление списка прокси раз в сутки
- Имитацию действий пользователя для обхода антибот‑системы

---

## Установка

1. Клонируйте или скопируйте проект.
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
3. Убедитесь, что у вас установлен Google Chrome.

---

## Настройка

1. Telegram Bot через BotFather

    Для работы уведомлений необходимо создать собственного Telegram‑бота.
  1. Откройте Telegram и найдите бота BotFather (@BotFather).
  2. Начните диалог и введите команду:
    /start
  3. Создайте нового бота:
    /newbot
  4. Укажите:
    Имя бота (например, Ozon Price Tracker).
    Юзернейм бота (должен заканчиваться на bot, например ozon_price_bot).
  5. BotFather выдаст вам:
    HTTP API Token — это ваш TELEGRAM_TOKEN.
    Ссылку на бота.
  6. Сохраните токен и Chat ID в .env:  
    TELEGRAM_TOKEN=ваш_токен_от_BotFather
    TELEGRAM_CHAT_ID=ваш_chat_id
  7. Чтобы узнать свой Chat ID, используйте скрипт:
    python get_chat_id.py

2. Файл товаров products.json

    Пример:
[
  {
    "url": "https://www.ozon.ru/product/123456789/",
    "drop_percent": 10
  }
]

3. Файл прокси proxies.json

    Пример:
[
  "http://login:password@123.45.67.89:8080",
  "socks5://login:password@11.22.33.44:1080"
]

---

## Запуск мониторинга

Запустить скрипт можно напрямую:

python test_price.py

Или в фоне (например, на macOS/Linux):

nohup python test_price.py &

---

## Логирование

Все события пишутся в price.log:

- Найденные цены

- Отправленные уведомления

- Ошибки и предупреждения

- Используемые прокси

---

## Управление товарами

Для удобного добавления новых товаров используется скрипт add_product.py:

python add_product.py

---

## Получение Chat ID

Скрипт get_chat_id.py помогает определить ваш Chat ID:

python get_chat_id.py

---

## Проверка работы Telegram‑бота

Скрипт send_test.py отправляет тестовое сообщение:

python send_test.py

---

## Управление процессом

Просмотр логов в реальном времени:

tail -f price.log

---

## Остановка процесса

Если скрипт запущен в фоне через nohup, его можно остановить по PID:

kill #### - действующий идентификатор процесса.

Где #### — это идентификатор процесса. Узнать PID можно так:

ps aux | grep test_price.py
или
pgrep -f test_price.py

---

## Структура проекта

- test_price.py — основной мониторинг цен

- add_product.py — добавление новых товаров

- get_chat_id.py — получение Chat ID

- send_test.py — проверка работы Telegram‑бота

- products.json — список отслеживаемых товаров

- proxies.json — список прокси

- prices.json — сохранённые цены

- price.log — лог‑файл (игнорируется в git)

- .env — приватные данные (игнорируется в git)

- .env.example — пример конфигурации

- requirements.txt — зависимости

- .gitignore — игнорируемые файлы

- README.md — документация





