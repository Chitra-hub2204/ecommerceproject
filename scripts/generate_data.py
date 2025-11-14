from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(42)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def daterange(days_back: int = 120) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=random.randint(0, days_back))


def write_csv(filename: str, fieldnames: list[str], rows: list[dict]) -> None:
    path = DATA_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows -> {path}")


def generate_users(count: int = 12) -> list[dict]:
    first_names = [
        "Ava",
        "Benjamin",
        "Chloe",
        "Daniel",
        "Evelyn",
        "Finn",
        "Grace",
        "Hannah",
        "Isaac",
        "Jade",
        "Kai",
        "Liam",
    ]
    last_names = [
        "Nguyen",
        "Smith",
        "Patel",
        "Garcia",
        "Lee",
        "Johnson",
        "Ibrahim",
        "Davis",
        "Khan",
        "Martin",
        "Brown",
        "Rivera",
    ]
    tiers = ["Bronze", "Silver", "Gold", "Platinum"]

    users: list[dict] = []
    for user_id in range(1, count + 1):
        first = random.choice(first_names)
        last = random.choice(last_names)
        signup = daterange(365)
        users.append(
            {
                "user_id": user_id,
                "first_name": first,
                "last_name": last,
                "email": f"{first.lower()}.{last.lower()}{user_id}@example.com",
                "signup_date": signup.strftime("%Y-%m-%d"),
                "loyalty_tier": random.choices(tiers, weights=[0.45, 0.3, 0.2, 0.05])[0],
            }
        )
    return users


def generate_products() -> list[dict]:
    products = [
        ("Aurora Lamp", "Home Decor", 59.0),
        ("Breeze Fan", "Home Appliances", 120.0),
        ("Cloud Pillow", "Bedding", 35.0),
        ("Delta Sneakers", "Footwear", 95.0),
        ("Echo Earbuds", "Electronics", 150.0),
        ("Flux Smartwatch", "Electronics", 220.0),
        ("Glide Backpack", "Accessories", 70.0),
        ("Horizon Jacket", "Apparel", 140.0),
        ("Ion Blender", "Kitchen", 88.0),
        ("Jolt Powerbank", "Electronics", 45.0),
    ]
    inventory = [random.randint(25, 200) for _ in products]

    return [
        {
            "product_id": idx + 1,
            "name": name,
            "category": category,
            "price": price,
            "inventory_count": inventory[idx],
        }
        for idx, (name, category, price) in enumerate(products)
    ]


def generate_orders(
    users: list[dict], products: list[dict], order_count: int = 24
) -> tuple[list[dict], list[dict], list[dict]]:
    statuses = ["placed", "fulfilled", "shipped", "cancelled"]
    payment_methods = ["card", "paypal", "upi", "wallet"]
    payment_statuses = ["paid", "pending", "refunded"]

    orders: list[dict] = []
    order_items: list[dict] = []
    payments: list[dict] = []

    for order_id in range(1, order_count + 1):
        user = random.choice(users)
        order_date = daterange(90)
        status = random.choices(statuses, weights=[0.4, 0.3, 0.25, 0.05])[0]
        orders.append(
            {
                "order_id": order_id,
                "user_id": user["user_id"],
                "order_date": order_date.strftime("%Y-%m-%d"),
                "order_status": status,
                "order_total": 0.0,  # placeholder
            }
        )

        product_choices = random.sample(products, k=random.randint(1, 4))
        order_total = 0.0
        line_number = 1
        for product in product_choices:
            quantity = random.randint(1, 3)
            line_total = round(product["price"] * quantity, 2)
            order_total += line_total
            order_items.append(
                {
                    "order_item_id": len(order_items) + 1,
                    "order_id": order_id,
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": product["price"],
                    "line_total": line_total,
                    "line_number": line_number,
                }
            )
            line_number += 1

        orders[-1]["order_total"] = round(order_total, 2)

        payment_status = (
            "refunded" if status == "cancelled" else random.choices(payment_statuses, [0.75, 0.2, 0.05])[0]
        )
        amount = orders[-1]["order_total"] if payment_status != "refunded" else 0.0
        payments.append(
            {
                "payment_id": order_id,
                "order_id": order_id,
                "payment_method": random.choice(payment_methods),
                "payment_status": payment_status,
                "payment_date": order_date.strftime("%Y-%m-%d"),
                "amount": round(amount, 2),
            }
        )

    return orders, order_items, payments


def main() -> None:
    users = generate_users()
    products = generate_products()
    orders, order_items, payments = generate_orders(users, products)

    write_csv(
        "users.csv",
        ["user_id", "first_name", "last_name", "email", "signup_date", "loyalty_tier"],
        users,
    )
    write_csv(
        "products.csv",
        ["product_id", "name", "category", "price", "inventory_count"],
        products,
    )
    write_csv(
        "orders.csv",
        ["order_id", "user_id", "order_date", "order_status", "order_total"],
        orders,
    )
    write_csv(
        "order_items.csv",
        [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price",
            "line_total",
            "line_number",
        ],
        order_items,
    )
    write_csv(
        "payments.csv",
        ["payment_id", "order_id", "payment_method", "payment_status", "payment_date", "amount"],
        payments,
    )


if __name__ == "__main__":
    main()

