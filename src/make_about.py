"""Save the numbers for the About page of the React app, so nobody has to type them by hand.

Everything comes from our own cleaned data and result files. Run it after all the other scripts.
Saves results/about.json, and a copy for the app if frontend/ exists.
"""
import json

import pandas as pd

from clean_data import clean, load_raw
from config import APP_ITEMS, FEATURES, FESTIVALS, NEW_YEAR, RESULTS, ROOT
from pattern_charts import DAYS, ONE_DAY

APP_FILE = ROOT / "frontend" / "src" / "data" / "about.json"
SHOWN_CLUES = 5


def rounded(values, digits=3):
    """Three digits, because the app rounds once more. 5.746 saved as 5.75 would show 5.8, not 5.7."""
    return [None if pd.isna(value) else round(float(value), digits) for value in values]


def data_facts():
    """How many rows we had, how many we used, and what we fixed."""
    items, all_sales, all_costs, loss = load_raw()
    daily, sales, _, wrong_prices, codes = clean(all_sales, items, all_costs, loss)
    status = daily["status"].value_counts()
    return daily, {
        "sales_in_file": len(all_sales),
        "sales_used": len(sales),
        "items_kept": len(codes),
        "daily_records": int(status["sold"] + status["zero_sales"]),
        "returns": int((sales["kg"] < 0).sum()),
        "large_totals": int(daily["bulk_sale"].sum()),
        "wrong_prices": int(wrong_prices.sum()),
        "closed_days": int(status["closed"] // len(codes)),
    }


def patterns(daily):
    """The same calculations as in pattern_charts.py, saved as numbers instead of pictures."""
    calendar = pd.DatetimeIndex(sorted(daily["date"].unique()))
    sales = daily[(daily["in_app"] == 1) & daily["status"].isin(["sold", "zero_sales"])]
    total = sales.groupby("date")["qty_kg"].sum().reindex(calendar)

    by_day = sales.pivot_table(index="item_code", columns="weekday", values="qty_kg")[DAYS]
    weekdays = by_day.div(by_day.mean(axis=1), axis=0).mean() * 100
    by_month = sales.pivot_table(index="month", columns="item_code", values="qty_kg").reindex(range(1, 13))

    before_after = range(-10, 8)
    rush = pd.DataFrame({
        day.year: [total.get(day + n * ONE_DAY) / total[day - 45 * ONE_DAY: day - 15 * ONE_DAY].median() for n in before_after]
        for day in pd.to_datetime(NEW_YEAR) if day in total.index
    }).mean(axis=1)

    festivals = []
    for name, dates in FESTIVALS.items():
        ratios = []
        for day in pd.to_datetime(dates):
            if day in total.index:
                nearby = pd.Series([total.get(day + 7 * w * ONE_DAY) for w in (-4, -3, -2, 2, 3, 4)], dtype=float)
                ratios.append(total[day] / nearby.median())
        festivals.append({"name": name, "times_normal": round(sum(ratios) / len(ratios), 2)})

    return {
        "weekdays": [{"day": day[:3], "index": round(value)} for day, value in weekdays.items()],
        "seasons": [{"item_code": code, "kg_per_month": rounded(by_month[code])} for code in APP_ITEMS],
        "new_year": [{"day": n, "times_normal": value} for n, value in zip(before_after, rounded(rush))],
        "festivals": festivals,
    }


def model_facts():
    def table(name):
        return pd.read_csv(RESULTS / f"{name}.csv")

    models = table("model_evaluation").sort_values("mae", ascending=False)
    runs = table("more_models_check").set_index("model")["average_error_kg"]
    final = table("final_scores").set_index("model")["test_error_kg"]
    order = table("order_check").set_index("method")["enough_days"].str.rstrip("%").astype(int)
    parts = pd.read_csv(FEATURES / "features.csv", usecols=["part"])["part"].value_counts()
    test = table("test_forecasts")
    test["error_kg"] = (test["really_sold"] - test["forecast"]).abs()
    items = test.groupby("item_code")[["error_kg", "really_sold"]].mean().sort_values("error_kg", ascending=False)
    broccoli = test.query("item_name == 'Broccoli' and date >= '2023-06-01'")

    return {
        "models": [{"name": row.model, "error_kg": round(row.mae, 2)} for row in models.itertuples()],
        "five_runs": {"LightGBM": float(runs["LightGBM"]), "CatBoost": float(runs["CatBoost"])},
        "test_error_kg": float(final["LightGBM"]),
        "simple_error_kg": float(final["7-day average"]),
        "items": [{"item_code": int(code), "error_kg": round(row.error_kg, 3), "sold_kg": round(row.really_sold, 3)}
                  for code, row in items.iterrows()],
        "clues": [{"name": row.clue, "error_grows_by_kg": row.error_grows_by_kg}
                  for row in table("clue_importance").head(SHOWN_CLUES).itertuples()],
        "enough_pct": {"forecast_only": int(order["Forecast only"]), "with_extra": int(order["Forecast + safety extra"])},
        "rows": {"train": int(parts["train"]), "validation": int(parts["validation"]), "test": int(parts["test"])},
        "broccoli": [{"date": row.date, "sold_kg": round(row.really_sold, 1), "forecast_kg": round(row.forecast, 1)}
                     for row in broccoli.itertuples()],
    }


def main():
    daily, facts = data_facts()
    about = {"data": facts, "patterns": patterns(daily), "model": model_facts()}

    text = json.dumps(about, indent=2)
    (RESULTS / "about.json").write_text(text, encoding="utf-8")
    if APP_FILE.parent.exists():
        APP_FILE.write_text(text, encoding="utf-8")

    print(f"Sales: {facts['sales_in_file']:,} in the file, {facts['sales_used']:,} used, {facts['daily_records']:,} daily records")
    print(f"Model: {about['model']['test_error_kg']} kg off, simple guess {about['model']['simple_error_kg']} kg off")
    print(f"Saved in {(RESULTS / 'about.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
