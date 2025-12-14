import json

PRODUCTS_FILE = "products.json"

def add_product(url, drop_percent):
    try:
        with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        products = []

    new_product = {
        "url": url,
        "drop_percent": drop_percent
    }

    products.append(new_product)

    with open(PRODUCTS_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"✅ Товар добавлен: {url} (порог {drop_percent}% )")

if __name__ == "__main__":
    url = input("Введите URL товара: ").strip()
    drop_percent = int(input("Введите процент падения цены для уведомления: ").strip())
    add_product(url, drop_percent)
