"""
Inventory Restock Alert System
Reads stock CSV, flags low items, generates reports and email alerts.
"""

import csv
from datetime import datetime


def load_inventory(filepath):
    inventory = []

    try:
        with open(filepath, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row_num, row in enumerate(reader, start=2):
                try:
                    item = {
                        "name": row["item_name"].strip(),
                        "quantity": int(row["current_quantity"]),
                        "threshold": int(row["reorder_threshold"])
                    }

                    if item["name"] == "":
                        print(f"⚠️ Row {row_num}: Missing item name")
                        continue

                    if item["quantity"] < 0 or item["threshold"] < 0:
                        print(f"⚠️ Row {row_num}: Negative values found")
                        continue

                    inventory.append(item)

                except (ValueError, KeyError):
                    print(f"⚠️ Row {row_num}: Invalid or malformed row")

    except FileNotFoundError:
        print("❌ inventory.csv not found.")
        return []

    return inventory


def analyze_stock(inventory):
    restock = []

    for item in inventory:

        qty = item["quantity"]
        threshold = item["threshold"]

        if qty >= threshold:
            continue

        if qty <= threshold * 0.25:
            priority = "CRITICAL"
        else:
            priority = "LOW"

        healthy_stock = int(threshold * 1.5)
        reorder_qty = healthy_stock - qty

        restock.append({
            "name": item["name"],
            "current_quantity": qty,
            "threshold": threshold,
            "priority": priority,
            "reorder_quantity": reorder_qty
        })

    restock.sort(key=lambda x: (x["priority"] != "CRITICAL", x["current_quantity"]))

    return restock


def generate_console_report(restock):

    if not restock:
        return "✅ All items are sufficiently stocked."

    report = []
    report.append("=" * 60)
    report.append("         INVENTORY RESTOCK REPORT")
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    report.append("=" * 60)
    report.append("")

    critical = [i for i in restock if i["priority"] == "CRITICAL"]
    low = [i for i in restock if i["priority"] == "LOW"]

    if critical:
        report.append("🔴 CRITICAL - Immediate attention required")
        report.append("-" * 40)

        for item in critical:
            report.append(f"Item          : {item['name']}")
            report.append(f"Current Stock : {item['current_quantity']}")
            report.append(f"Threshold     : {item['threshold']}")
            report.append(f"Priority      : {item['priority']}")
            report.append(f"Reorder Qty   : {item['reorder_quantity']} units")
            report.append("")

    if low:
        report.append("🟡 LOW - Restock Soon")
        report.append("-" * 40)

        for item in low:
            report.append(f"Item          : {item['name']}")
            report.append(f"Current Stock : {item['current_quantity']}")
            report.append(f"Threshold     : {item['threshold']}")
            report.append(f"Priority      : {item['priority']}")
            report.append(f"Reorder Qty   : {item['reorder_quantity']} units")
            report.append("")

    report.append("=" * 60)
    report.append(f"Total Items to Restock : {len(restock)}")
    report.append("=" * 60)

    return "\n".join(report)


def generate_email(restock):

    critical = sum(1 for item in restock if item["priority"] == "CRITICAL")

    if critical > 0:
        subject = f"🚨 Inventory Restock Alert ({len(restock)} Items)"
    else:
        subject = f"Inventory Restock Alert ({len(restock)} Items)"

    body = []
    body.append(f"Daily inventory scan completed at {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    body.append("")
    body.append(f"Items requiring restock : {len(restock)}")
    body.append(f"Critical : {critical}")
    body.append(f"Low      : {len(restock)-critical}")
    body.append("")
    body.append("Items:")

    for item in restock:
        symbol = "🔴" if item["priority"] == "CRITICAL" else "🟡"

        body.append(
            f"{symbol} {item['name']} | "
            f"Current={item['current_quantity']} | "
            f"Threshold={item['threshold']} | "
            f"Order={item['reorder_quantity']} units"
        )

    body.append("")
    body.append("Please process restock orders at your earliest convenience.")
    body.append("")
    body.append("— Inventory Management System")

    return subject, "\n".join(body)


def export_csv(restock, filename):

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "item_name",
                "current_quantity",
                "reorder_threshold",
                "priority",
                "suggested_reorder_quantity"
            ]
        )

        writer.writeheader()

        for item in restock:
            writer.writerow({
                "item_name": item["name"],
                "current_quantity": item["current_quantity"],
                "reorder_threshold": item["threshold"],
                "priority": item["priority"],
                "suggested_reorder_quantity": item["reorder_quantity"]
            })

    print(f"\n📄 Report exported to: {filename}")


def reflection():

    print("\nReflection:")
    print("- Schedule the script using Cron or Task Scheduler.")
    print("- Integrate supplier APIs for automatic ordering.")
    print("- Track inventory trends for forecasting.")
    print("- Replace simulated email with real email notifications.")


def main():

    INPUT_FILE = "inventory.csv"
    OUTPUT_FILE = "restock_report.csv"

    print("🔍 Loading inventory data...")

    inventory = load_inventory(INPUT_FILE)

    if not inventory:
        print("No valid inventory found.")
        return

    print(f"📦 Loaded {len(inventory)} items")
    print("🤖 Daily automated inventory check started...\n")

    restock = analyze_stock(inventory)

    print(generate_console_report(restock))

    subject, body = generate_email(restock)

    print("\n📧 SIMULATED EMAIL ALERT")
    print("-" * 40)
    print("Subject:", subject)
    print()
    print(body)
    print("-" * 40)

    export_csv(restock, OUTPUT_FILE)

    reflection()

    print("\n✅ Inventory monitoring completed successfully.")


if __name__ == "__main__":
    main()