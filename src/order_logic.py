"""Turn a forecast into an order amount.

order = (forecast + safety extra) / (1 - loss rate) - stock left

The safety extra is a share of the forecast. Each vegetable has its own, taken from the
model's past mistakes, so that there is enough on about 8 of 10 days.
Run after final_test.py. Saves results/safety_extra.csv and results/order_check.csv.
"""
import pandas as pd

from config import CLEAN, RESULTS, ROOT
from final_test import CHOSEN
from train_models import load_table, make_models, prepare

ENOUGH_DAYS = 0.8
QUARTERS = pd.period_range("2022Q1", "2023Q1", freq="Q")


def order_amount(forecast, extra_share, loss_rate_pct, stock_left):
    """Kg to order. Never below 0."""
    needed = forecast * (1 + extra_share)
    before_loss = needed / (1 - loss_rate_pct / 100)
    return max(round(before_loss - stock_left, 1), 0)


def past_mistakes(table):
    """Forecast each quarter with a model that learned only from the days before it."""
    known = table[table["part"].isin(["train", "validation"])]
    parts = []
    for quarter in QUARTERS:
        before = known[known["date"] < quarter.start_time]
        now = known[known["date"].between(quarter.start_time, quarter.end_time) & (known["in_app"] == 1)]
        model = make_models()[CHOSEN]
        model.fit(prepare(CHOSEN, before, before), before["target"])
        guess = model.predict(prepare(CHOSEN, now, before)).clip(min=0)
        parts.append(now[["date", "item_code", "item_name", "really_sold"]].assign(forecast=guess))
    return pd.concat(parts)


def safety_extras(mistakes):
    """The extra share that would have been enough on 8 of 10 past days, for each vegetable."""
    missing = (mistakes["really_sold"] - mistakes["forecast"]) / mistakes["forecast"].clip(lower=1)
    extra = missing.groupby([mistakes["item_code"], mistakes["item_name"]]).quantile(ENOUGH_DAYS).clip(lower=0)
    return extra.rename("extra_share").reset_index()


def check(test, prepared):
    """What would have happened on the test days, before the loss correction."""
    over = prepared - test["really_sold"]
    return {"enough_days": f"{(over >= 0).mean():.0%}",
            "left_over_kg": round(over.clip(lower=0).mean(), 2),
            "short_kg": round((-over).clip(lower=0).mean(), 2)}


def main():
    extras = safety_extras(past_mistakes(load_table()))
    loss = pd.read_csv(CLEAN / "clean_daily_sales.csv", usecols=["item_code", "loss_rate_pct"]).drop_duplicates()
    extras = extras.merge(loss, on="item_code")

    test = pd.read_csv(RESULTS / "test_forecasts.csv").merge(extras[["item_code", "extra_share"]], on="item_code")
    result = pd.DataFrame({
        "Forecast only": check(test, test["forecast"]),
        "Forecast + safety extra": check(test, test["forecast"] * (1 + test["extra_share"])),
    }).T

    example = extras.assign(order=[order_amount(10, row.extra_share, row.loss_rate_pct, 2) for row in extras.itertuples()])
    example["extra_share"] = example["extra_share"].map("{:.0%}".format)
    print("Order if the forecast is 10 kg and 2 kg are left:\n")
    print(example.drop(columns="item_code").rename(columns={"order": "order_kg"}).to_string(index=False))
    print(f"\nChecked on {len(test)} test rows, average per vegetable and day:\n")
    print(result.to_string())

    extras.round(3).to_csv(RESULTS / "safety_extra.csv", index=False)
    result.to_csv(RESULTS / "order_check.csv", index_label="method")
    print(f"\nSaved safety_extra.csv and order_check.csv in {RESULTS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
