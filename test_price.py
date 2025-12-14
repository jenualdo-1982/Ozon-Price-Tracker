import requests
import time
import json
import re
import logging
import random
import os
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchWindowException
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
load_dotenv()

logging.basicConfig(
    filename="price.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

# ✅ Данные для Telegram берём из окружения
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

PRODUCTS_FILE = "products.json"
PRICE_FILE = "prices.json"
PROXIES_FILE = "proxies.json"

LAST_PROXY_UPDATE = 0
PROXY_UPDATE_INTERVAL = 86400  # 24 часа

def load_products():
    try:
        with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
            products = json.load(f)
        random.shuffle(products)
        return products
    except FileNotFoundError:
        logging.error("Файл products.json не найден")
        return []

def load_prices():
    try:
        with open(PRICE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_prices(prices):
    with open(PRICE_FILE, "w", encoding="utf-8") as f:
        json.dump(prices, f, ensure_ascii=False, indent=2)

def check_proxy(proxy):
    try:
        resp = requests.get("https://www.google.com", proxies={"http": proxy, "https": proxy}, timeout=5)
        return resp.status_code == 200
    except Exception:
        return False

def load_proxies():
    try:
        with open(PROXIES_FILE, "r", encoding="utf-8") as f:
            proxies = json.load(f)
        valid = [p for p in proxies if check_proxy(p)]
        if not valid:
            logging.warning("⚠️ Все прокси недоступны, драйвер будет запускаться без них")
        else:
            logging.info(f"Загружено {len(valid)} рабочих прокси")
        return valid
    except Exception as e:
        logging.error(f"Ошибка загрузки прокси: {e}")
        return []

def get_proxies():
    global LAST_PROXY_UPDATE
    now = time.time()
    if now - LAST_PROXY_UPDATE > PROXY_UPDATE_INTERVAL or LAST_PROXY_UPDATE == 0:
        logging.info("Обновление списка прокси...")
        proxies = load_proxies()
        LAST_PROXY_UPDATE = now
        return proxies
    else:
        return load_proxies()

def create_driver(exclude_proxy=None):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/120.0.0.0 Safari/537.36")

    proxies = get_proxies()
    if proxies:
        available = [p for p in proxies if p != exclude_proxy]
        if available:
            proxy = random.choice(available)
            options.add_argument(f"--proxy-server={proxy}")
            logging.info(f"Используется новый прокси: {proxy}")
        else:
            logging.warning("⚠️ Нет доступных прокси кроме исключённого, драйвер запускается без них")
    else:
        logging.warning("⚠️ Прокси не загружены или недоступны, драйвер запускается без них")

    try:
        return uc.Chrome(options=options)
    except Exception as e:
        logging.error(f"Ошибка запуска Chrome: {e}", exc_info=True)
        time.sleep(5)
        return uc.Chrome(options=options)

def humanize_actions(driver):
    time.sleep(random.uniform(3, 7))
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(random.uniform(1, 3))
    driver.execute_script("window.scrollTo(0, 0);")
    actions = ActionChains(driver)
    actions.move_by_offset(random.randint(10, 200), random.randint(10, 200)).perform()
    time.sleep(random.uniform(1, 2))

def get_price(driver, url):
    try:
        driver.get(url)
        humanize_actions(driver)

        wait = WebDriverWait(driver, 30)

        try:
            price_tag = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//span[contains(@class,'tsHeadline600Large') and contains(text(),'₽')]")
                )
            )
            clean_price = price_tag.text.replace(" ", "").replace("\u2009", "").replace("₽", "").strip()
            logging.info(f"Найдена цена через XPath: {price_tag.text}")
            return int(clean_price)
        except Exception:
            if "captcha" in driver.page_source.lower() or "Введите символы" in driver.page_source:
                logging.warning(f"⚠️ Ozon включил капчу для {url}, пересоздаём драйвер...")
                raise NoSuchWindowException("Captcha triggered")
            html = driver.page_source
            match = re.search(r"\d[\d\s\u2009]*₽", html)
            if match:
                price_str = match.group()
                clean_price = price_str.replace(" ", "").replace("\u2009", "").replace("₽", "").strip()
                logging.info(f"Найдена цена через регулярку: {price_str}")
                return int(clean_price)

        return None
    except NoSuchWindowException:
        logging.warning("Окно браузера закрыто или капча, пересоздаём драйвер...")
        raise
    except Exception as e:
        logging.error(f"Ошибка при получении цены: {e}", exc_info=True)
        return None

def send_telegram(message):
    if not TOKEN or not CHAT_ID:
        logging.error("❌ TOKEN или CHAT_ID не заданы. Проверьте .env файл.")
        return
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        data = {"chat_id": CHAT_ID, "text": message}
        response = requests.post(url, data=data)
        if response.status_code != 200:
            logging.error(f"Ошибка отправки сообщения в Telegram: {response.text}")
        else:
            logging.info(f"Сообщение отправлено в Telegram: {message}")
    except Exception as e:
        logging.error(f"Ошибка при отправке в Telegram: {e}", exc_info=True)

def check_products(driver, current_proxy=None):
    products = load_products()
    prices = load_prices()

    for product in products:
        url = product["url"]
        drop_percent = product["drop_percent"]

        try:
            current_price = get_price(driver, url)
        except NoSuchWindowException:
            driver.quit()
            driver = create_driver(exclude_proxy=current_proxy)
            current_price = get_price(driver, url)

        if not current_price:
            logging.warning(f"⚠️ Не удалось получить цену для {url}")
            continue

        old_price = prices.get(url)
        if old_price:
            change = (old_price - current_price) / old_price * 100
            if change >= drop_percent:
                message = (
                    f"📉 Цена упала на {change:.1f}%!\n{url}\n"
                    f"Сейчас {current_price} ₽ (было {old_price} ₽)"
                )
                send_telegram(message)
                logging.info(message)

        prices[url] = current_price
        logging.info(f"Обновлена цена для {url}: {current_price} ₽")

    save_prices(prices)

if __name__ == "__main__":
    logging.info("Запуск мониторинга цен...")
    driver = create_driver()
    while True:
        try:
            check_products(driver)
        except NoSuchWindowException:
            logging.warning("Драйвер упал, пересоздаём...")
            driver.quit()
            driver = create_driver()
        logging.info("Завершена проверка, ожидание ~1 час...")
        time.sleep(random.uniform(3300, 3900))  # от 55 до 65 минут
