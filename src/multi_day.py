"""Forecasts for buying 1, 2 or 3 days at once.

Tomorrow uses our final model. Days 2 and 3 use the same kind of model, trained with clues that
stop 2 or 3 days earlier. The forecast for 3 days is the sum of the three days.
Run after order_logic.py. Saves results/multi_day_scores.csv and results/safety_extra_multi_day.csv.
"""
import pandas as pd

from build_features import DIARY, add_calendar_clues, add_diary_clues, add_part
from config import CLEAN, RESULTS, ROOT
from final_test import CHOSEN
from order_logic import ENOUGH_DAYS, QUARTERS
from train_models import make_models, prepare

MAX_DAYS = 3
KEYS = ["item_code", "today"]


def load_tables():
    """One table for each number of days ahead, with every item-day."""
    daily = pd.read_csv(CLEAN / "clean_daily_sales.csv", parse_dates=["date"])
    tables = {}
    for ahead in range(1, MAX_DAYS + 1):
        table = add_part(add_calendar_clues(add_diary_clues(daily, ahead)))
        table = table.rename(columns={"qty_kg_capped": "target", "qty_kg": "really_sold"})
        table[DIARY + ["target", "really_sold"]] = table[DIARY + ["target", "really_sold"]].round(3)
        table["today"] = table["date"] - pd.Timedelta(days=ahead)
        table["usable"] = table["status"].isin(["sold", "zero_sales"])
        tables[ahead] = table
    return tables


def forecast(tables, learn, predict):
    """Train one model for each day ahead. learn and predict choose the rows."""
    parts = []
    for ahead, table in tables.items():
        known, rows = table[learn(table)], table[predict(table)]
        model = make_models()[CHOSEN].fit(prepare(CHOSEN, known, known), known["target"])
        guess = model.predict(prepare(CHOSEN, rows, known)).clip(min=0)
        parts.append(rows[KEYS + ["item_name", "really_sold", "avg_7_days"]].assign(ahead=ahead, forecast=guess))
    return pd.concat(parts)


def add_up(forecasts, days):
    """Total of the next days. We keep only the cases where every one of these days is usable."""
    part = forecasts[forecasts["ahead"] <= days].sort_values("ahead")
    total = part.groupby(KEYS + ["item_name"]).agg(
        really_sold=("really_sold", "sum"), forecast=("forecast", "sum"),
        usual=("avg_7_days", "first"), found=("ahead", "size")).reset_index()
    total = total[total["found"] == days].copy()
    total["simple_guess"] = total["usual"] * days
    return total


def past_mistakes(tables):
    parts = []
    for quarter in QUARTERS:
        parts.append(forecast(
            tables,
            learn=lambda t: t["usable"] & (t["part"] != "unusual") & (t["date"] < quarter.start_time),
            predict=lambda t: t["usable"] & (t["part"] != "unusual") & (t["in_app"] == 1)
            & t["date"].between(quarter.start_time, quarter.end_time)))
    return pd.concat(parts)


def extras_for(mistakes, days):
    total = add_up(mistakes, days)
    missing = (total["really_sold"] - total["forecast"]) / total["forecast"].clip(lower=1)
    extra = missing.groupby([total["item_code"], total["item_name"]]).quantile(ENOUGH_DAYS).clip(lower=0)
    return extra.rename("extra_share").reset_index().assign(days=days)


def main():
    tables = load_tables()
    mistakes = past_mistakes(tables)
    extras = pd.concat([extras_for(mistakes, days) for days in range(1, MAX_DAYS + 1)])
    test = forecast(
        tables,
        learn=lambda t: t["usable"] & t["part"].isin(["train", "validation"]),
        predict=lambda t: t["usable"] & (t["part"] == "test") & (t["in_app"] == 1))

    rows = []
    for days in range(1, MAX_DAYS + 1):
        total = add_up(test, days).merge(extras[extras["days"] == days], on=["item_code", "item_name"])
        simple = total.dropna(subset=["simple_guess"])
        sold = total["really_sold"]
        prepared = total["forecast"] * (1 + total["extra_share"])
        rows.append({
            "days": days, "cases": len(total), "average_sold_kg": sold.mean(),
            "model_error_kg": (total["forecast"] - sold).abs().mean(),
            "model_share": (total["forecast"] - sold).abs().mean() / sold.mean() * 100,
            "simple_share": (simple["simple_guess"] - simple["really_sold"]).abs().mean() / simple["really_sold"].mean() * 100,
            "enough_without_extra": (total["forecast"] >= sold).mean() * 100,
            "enough_with_extra": (prepared >= sold).mean() * 100,
            "left_over_kg": (prepared - sold).clip(lower=0).mean(),
        })
    scores = pd.DataFrame(rows).round(1)
    scores.to_csv(RESULTS / "multi_day_scores.csv", index=False)
    extras.round(3).to_csv(RESULTS / "safety_extra_multi_day.csv", index=False)

    print("Test days, April to June 2023 (shares are % of sales, enough is % of cases):\n")
    print(scores.to_string(index=False))
    print("\nSafety extra for each vegetable and number of days:\n")
    print((extras.pivot(index="item_name", columns="days", values="extra_share") * 100).round().astype(int).to_string())
    print(f"\nSaved multi_day_scores.csv and safety_extra_multi_day.csv in {RESULTS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
