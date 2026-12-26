"""Save what the React app needs: tomorrow's forecast for our 8 vegetables, on four demo days.

The app works out the order itself, because only the shopkeeper knows the stock left:
order = forecast x (1 + extra_share) / (1 - loss_rate_pct / 100) - stock left, never below 0.
Run after order_logic.py. Saves results/forecasts.json, and a copy for the app if frontend/ exists.
"""
import json

import pandas as pd

from build_features import add_calendar_clues, add_diary_clues
from config import APP_ITEMS, CLEAN, FESTIVALS, RESULTS, ROOT
from final_test import CHOSEN
from train_models import load_table, make_models, prepare

DEMO_DAYS = {
    "2023-06-13": "Normal day",
    "2023-06-16": "Weekend coming",
    "2023-06-18": "Weekend ending",
    "2023-06-21": "Festival tomorrow",
}
HISTORY_DAYS = 14
ON_SALE_DAYS = 3
APP_FILE = ROOT / "frontend" / "public" / "forecasts.json"


def festival_on(day):
    return next((name for name, dates in FESTIVALS.items() if str(day.date()) in dates), None)


def reason_for(tomorrow, forecast, usual):
    """A simple rule, not ML. We only say 'more' or 'less' when the forecast agrees."""
    festival = festival_on(tomorrow)
    if festival:
        return f"Tomorrow is {festival}"
    weekend = tomorrow.dayofweek >= 5
    if weekend and forecast > usual * 1.05:
        return "Weekends usually sell more"
    if not weekend and forecast < usual * 0.95:
        return "Weekdays usually sell less than weekends"
    if forecast > usual * 1.05:
        return "More than the last 7 days"
    if forecast < usual * 0.95:
        return "Less than the last 7 days"
    return "Close to the last 7 days"


def number(value):
    return None if pd.isna(value) else round(float(value), 1)


def main():
    table = load_table()
    learn = table[table["part"].isin(["train", "validation"])]
    model = make_models()[CHOSEN].fit(prepare(CHOSEN, learn, learn), learn["target"])

    daily = pd.read_csv(CLEAN / "clean_daily_sales.csv", parse_dates=["date"])
    daily = daily[daily["in_app"] == 1]
    clues = add_calendar_clues(add_diary_clues(daily))
    clues["forecast"] = model.predict(prepare(CHOSEN, clues, learn)).clip(min=0)
    extras = pd.read_csv(RESULTS / "safety_extra.csv").set_index("item_code")

    days = []
    for today, label in DEMO_DAYS.items():
        today = pd.Timestamp(today)
        tomorrow = today + pd.Timedelta(days=1)
        items = []
        for code, name in APP_ITEMS.items():
            rows = clues[clues["item_code"] == code].set_index("date")
            past = rows.loc[today - pd.Timedelta(days=HISTORY_DAYS - 1):today, "qty_kg"]
            on_sale = bool(past.tail(ON_SALE_DAYS).notna().any())
            row = rows.loc[tomorrow]
            items.append({
                "item_code": code,
                "name": name,
                "on_sale": on_sale,
                "forecast_kg": number(row["forecast"]) if on_sale else None,
                "extra_share": round(float(extras.loc[code, "extra_share"]), 3),
                "loss_rate_pct": float(extras.loc[code, "loss_rate_pct"]),
                "reason": reason_for(tomorrow, row["forecast"], row["avg_7_days"]) if on_sale
                else f"Not sold in the last {ON_SALE_DAYS} days",
                "history": [{"date": str(day.date()), "sold_kg": number(kg)} for day, kg in past.items()],
                "really_sold_kg": number(row["qty_kg"]),
            })
        days.append({"today": str(today.date()), "tomorrow": str(tomorrow.date()), "label": label,
                     "festival": festival_on(tomorrow), "items": items})

    text = json.dumps({"model": CHOSEN, "days": days}, indent=2)
    (RESULTS / "forecasts.json").write_text(text, encoding="utf-8")
    if APP_FILE.parent.exists():
        APP_FILE.write_text(text, encoding="utf-8")

    for day in days:
        print(f"\nToday {day['today']} ({day['label']}), forecast for {day['tomorrow']}")
        for item in day["items"]:
            guess = f"{item['forecast_kg']:>5} kg" if item["on_sale"] else "       -"
            print(f"  {item['name']:<22} {guess}   {item['reason']}")
    print(f"\nSaved in {(RESULTS / 'forecasts.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
