"""Save what the React app needs: forecasts for our 8 vegetables on four demo days.

The shopkeeper can buy for 1, 2 or 3 days. The app works out the order itself, because only he knows
the stock left: order = forecast x (1 + extra_share) / (1 - loss_rate_pct / 100) - stock left, never below 0.
Run after multi_day.py. Saves results/forecasts.json, and a copy for the app if frontend/ exists.
"""
import json

import pandas as pd

from config import APP_ITEMS, FESTIVALS, RESULTS, ROOT
from final_test import CHOSEN
from multi_day import MAX_DAYS, forecast, load_tables

DEMO_DAYS = {
    "2023-06-13": "Normal day",
    "2023-06-16": "Weekend coming",
    "2023-06-18": "Weekend ending",
    "2023-06-21": "Festival tomorrow",
}
HISTORY_DAYS = 14
ON_SALE_DAYS = 3
LEAFY = "Flower/Leaf Vegetables"
APP_FILE = ROOT / "frontend" / "public" / "forecasts.json"


def festival_on(day):
    return next((name for name, dates in FESTIVALS.items() if str(day.date()) in dates), None)


def reason_for(dates, total, usual):
    """A simple rule, not ML. We only say 'more' or 'less' when the forecast agrees."""
    festival = next((festival_on(day) for day in dates if festival_on(day)), None)
    if festival:
        return f"Tomorrow is {festival}" if len(dates) == 1 else f"Includes {festival}"
    weekend_days = sum(day.dayofweek >= 5 for day in dates)
    more, less = total > usual * 1.05, total < usual * 0.95
    if weekend_days and more:
        return "Weekends usually sell more" if len(dates) == 1 else "Includes the weekend"
    if not weekend_days and less:
        return "Weekdays usually sell less than weekends"
    if more:
        return "More than the last 7 days"
    if less:
        return "Less than the last 7 days"
    return "Close to the last 7 days"


def number(value):
    return None if pd.isna(value) else round(float(value), 1)


def main():
    tables = load_tables()
    todays = pd.to_datetime(list(DEMO_DAYS))
    guesses = forecast(
        tables,
        learn=lambda t: t["usable"] & t["part"].isin(["train", "validation"]),
        predict=lambda t: (t["in_app"] == 1) & t["today"].isin(todays)).set_index(["today", "item_code", "ahead"]).sort_index()
    extras = pd.read_csv(RESULTS / "safety_extra_multi_day.csv").set_index(["item_code", "days"])["extra_share"]
    daily = tables[1][tables[1]["in_app"] == 1].set_index("date")

    days = []
    for today, label in zip(todays, DEMO_DAYS.values()):
        dates = [today + pd.Timedelta(days=ahead) for ahead in range(1, MAX_DAYS + 1)]
        items = []
        for code, name in APP_ITEMS.items():
            rows = daily[daily["item_code"] == code]
            past = rows.loc[today - pd.Timedelta(days=HISTORY_DAYS - 1):today, "really_sold"]
            on_sale = bool(past.tail(ON_SALE_DAYS).notna().any())
            next_days = guesses.loc[(today, code)]
            usual = next_days["avg_7_days"].iloc[0]
            plans = [{
                "days": count,
                "forecast_kg": number(next_days["forecast"].iloc[:count].sum()),
                "extra_share": round(float(extras[code, count]), 3),
                "reason": reason_for(dates[:count], next_days["forecast"].iloc[:count].sum(), usual * count),
            } for count in range(1, MAX_DAYS + 1)]
            items.append({
                "item_code": code,
                "name": name,
                "leafy": bool(rows["category"].iloc[0] == LEAFY),
                "on_sale": on_sale,
                "loss_rate_pct": float(rows["loss_rate_pct"].iloc[0]),
                "plans": plans if on_sale else [],
                "next_days": [{"date": str(day.date()), "forecast_kg": number(row.forecast) if on_sale else None,
                               "really_sold_kg": number(row.really_sold)} for day, row in zip(dates, next_days.itertuples())],
                "history": [{"date": str(day.date()), "sold_kg": number(kg)} for day, kg in past.items()],
            })
        days.append({"today": str(today.date()), "label": label,
                     "festivals": [{"date": str(day.date()), "name": festival_on(day)} for day in dates if festival_on(day)],
                     "items": items})

    text = json.dumps({"model": CHOSEN, "days": days}, indent=2)
    (RESULTS / "forecasts.json").write_text(text, encoding="utf-8")
    if APP_FILE.parent.exists():
        APP_FILE.write_text(text, encoding="utf-8")

    for day in days:
        print(f"\nToday {day['today']} ({day['label']}), forecast in kg for the next 1, 2 and 3 days")
        for item in day["items"]:
            totals = "  ".join(f"{plan['forecast_kg']:>5}" for plan in item["plans"]) or "not on sale"
            print(f"  {item['name']:<22} {totals}   {item['plans'][-1]['reason'] if item['plans'] else ''}")
    print(f"\nSaved in {(RESULTS / 'forecasts.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
