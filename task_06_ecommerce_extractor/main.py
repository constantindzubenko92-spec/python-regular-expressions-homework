"""Extract and summarize orders from a structured text sample."""

import json
import re
from pathlib import Path

DATA = """
Order #10001
Customer: John Smith
Email: john@gmail.com
Phone: +380501234567
Product: Laptop
Price: 35000 UAH
Discount: 10%
Order #10002
Customer: Mike Johnson
Email: mike@example.com
Phone: 0671234567
Product: Smartphone
Price: 18000 UAH
Discount: 5%
Order #10003
Customer: Alice Brown
Email: alice@gmail.com
Phone: 0509876543
Product: Monitor
Price: 12000 UAH
Discount: 15%
"""

ORDER_PATTERN = re.compile(
    r"^Order[ \t]+#(?P<order_id>[0-9]+)[ \t]*\r?\n"
    r"Customer:[ \t]*(?P<customer>[^\r\n]+)\r?\n"
    r"Email:[ \t]*(?P<email>[^\s@]+@[^\s@]+)[ \t]*\r?\n"
    r"Phone:[ \t]*(?P<phone>(?:\+?380|0)[0-9]{9})[ \t]*\r?\n"
    r"Product:[ \t]*(?P<product>[^\r\n]+)\r?\n"
    r"Price:[ \t]*(?P<price>[0-9]+)[ \t]+UAH[ \t]*\r?\n"
    r"Discount:[ \t]*(?P<discount>100|[0-9]{1,2})%[ \t]*\r?$",
    re.MULTILINE,
)


def parse_orders(text: str) -> list[dict]:
    orders = []
    for match in ORDER_PATTERN.finditer(text):
        order = {field: value.strip() for field, value in match.groupdict().items()}
        if not order["customer"] or not order["product"]:
            raise ValueError(f"Замовлення #{order['order_id']} має порожнє поле.")
        for field in ("order_id", "price", "discount"):
            order[field] = int(order[field])
        orders.append(order)

    if ORDER_PATTERN.sub("", text).strip():
        raise ValueError("Текст містить дані з неповним або некоректним форматом.")
    return orders


def summarize_orders(orders: list[dict]) -> dict:
    total_price = sum(order["price"] for order in orders)
    discount_kopecks = sum(order["price"] * order["discount"] for order in orders)
    return {
        "order_count": len(orders),
        "most_expensive_order": max(orders, key=lambda order: order["price"], default=None),
        "average_price_uah": round(total_price / len(orders), 2) if orders else None,
        "total_discount_uah": discount_kopecks / 100,
        "gmail_customers": list(dict.fromkeys(
            order["customer"]
            for order in orders
            if order["email"].rsplit("@", 1)[-1].lower() == "gmail.com"
        )),
    }


def main() -> None:
    orders = parse_orders(DATA)
    summary = summarize_orders(orders)
    output = Path(__file__).with_name("orders.json")
    output.write_text(
        json.dumps({"orders": orders, "summary": summary}, ensure_ascii=False, indent=4) + "\n",
        encoding="utf-8",
    )
    print(f"Кількість замовлень: {summary['order_count']}")
    if highest := summary["most_expensive_order"]:
        print(f"Найдорожче замовлення: #{highest['order_id']} — {highest['price']} UAH")
        print(f"Середня ціна: {summary['average_price_uah']:.2f} UAH")
    print(f"Загальна сума знижок: {summary['total_discount_uah']:.2f} UAH")
    print("Клієнти Gmail:", ", ".join(summary["gmail_customers"]))
    print(f"Звіт збережено: {output.name}")


if __name__ == "__main__":
    main()
