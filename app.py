import requests
import pandas as pd
import os
import json

FAKE_URL = "https://fakestoreapi.com/products"
EXPORT_DIR = "./exported_results"


def main():
    # Завантажуємо дані з API
    resp = requests.get(FAKE_URL, timeout=10)
    resp.raise_for_status()
    products = resp.json()

    # 2️DataFrame
    df = pd.DataFrame(products)
    df = df[["id", "title", "price", "category", "description"]]

    # Округлення всіх цін
    df["price"] = df["price"].round(1)

    # Середня ціна і лічильник по категоріях
    summary = df.groupby("category").agg(
        avg_price=("price", "mean"),
        count=("price", "count")
    ).reset_index()
    summary["avg_price"] = summary["avg_price"].round(1)

    # Найдешевші та найдорожчі товари по категорії
    cheapest_per_cat = df.loc[df.groupby("category")["price"].idxmin()]
    mostexp_per_cat = df.loc[df.groupby("category")["price"].idxmax()]
    cheapest_per_cat["price"] = cheapest_per_cat["price"].round(1)
    mostexp_per_cat["price"] = mostexp_per_cat["price"].round(1)

    # Загальні найдешевший та найдорожчий
    overall_cheapest = df.loc[df["price"].idxmin()]
    overall_mostexp = df.loc[df["price"].idxmax()]
    overall_cheapest_price = round(overall_cheapest["price"], 1)
    overall_mostexp_price = round(overall_mostexp["price"], 1)

    # Вивід у консоль
    print("Average price by category:")
    print(summary.to_string(index=False))

    print("\nCheapest per category:")
    print(cheapest_per_cat[["category", "title", "price"]].to_string(index=False))

    print("\nMost expensive per category:")
    print(mostexp_per_cat[["category", "title", "price"]].to_string(index=False))

    print("\nOverall cheapest:", overall_cheapest["title"], overall_cheapest_price)
    print("Overall most expensive:", overall_mostexp["title"], overall_mostexp_price)

    #  Експорт
    os.makedirs(EXPORT_DIR, exist_ok=True)
    summary.to_csv(os.path.join(EXPORT_DIR, "summary_by_category.csv"), index=False)
    df.to_csv(os.path.join(EXPORT_DIR, "all_items.csv"), index=False)

    meta = {
        "cheapest": {"title": overall_cheapest["title"], "price": overall_cheapest_price},
        "mostexp": {"title": overall_mostexp["title"], "price": overall_mostexp_price}
    }
    with open(os.path.join(EXPORT_DIR, "meta_overall.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"\nSaved CSVs and JSON to {EXPORT_DIR}")


if __name__ == "__main__":
    main()