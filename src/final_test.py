"""The final score of the chosen model on days it has never seen (April to June 2023).

LightGBM was chosen on the validation part (see try_more_models.py). This is the second time we
open the test part: the first time was with Gradient Boosting, shown here for comparison.
Do not change the model because of this result.
Run after train_models.py.
"""
import pandas as pd

from config import RESULTS, ROOT
from train_models import BASELINES, average_error, fill_empty, load_table, make_models, prepare

CHOSEN = "LightGBM"
FIRST_CHOICE = "Gradient Boosting"


def all_items(table, learn):
    """The same final model on every item on sale in the test period. For information only."""
    test = table[table["part"] == "test"]
    model = make_models()[CHOSEN].fit(prepare(CHOSEN, learn, learn), learn["target"])
    guess = pd.Series(model.predict(prepare(CHOSEN, test, learn)).clip(min=0), index=test.index)
    simple = fill_empty(test, learn)["avg_7_days"]
    groups = {"Our 8 vegetables": test["in_app"] == 1, "The other items": test["in_app"] == 0, "All items": test["in_app"] >= 0}
    rows = []
    for name, chosen in groups.items():
        part = test[chosen]
        ours, base = average_error(guess[chosen], part), average_error(simple[chosen], part)
        rows.append({"group": name, "items": part["item_code"].nunique(), "rows": len(part), "model_error": round(ours, 2),
                     "baseline_error": round(base, 2), "better_by": f"{1 - ours / base:.0%}",
                     "share_of_sales": f"{ours / part['really_sold'].mean():.0%}"})
    return pd.DataFrame(rows)


def main():
    table = load_table()
    learn = table[table["part"].isin(["train", "validation"])]
    test = table[(table["part"] == "test") & (table["in_app"] == 1)].copy()

    guesses = {name: fill_empty(test, learn)[clue] for name, clue in BASELINES.items()}
    for name in [FIRST_CHOICE, CHOSEN]:
        model = make_models()[name]
        model.fit(prepare(name, learn, learn), learn["target"])
        guesses[name] = pd.Series(model.predict(prepare(name, test, learn)).clip(min=0), index=test.index)

    scores = pd.DataFrame([[name, average_error(guess, test)] for name, guess in guesses.items()],
                          columns=["model", "test_error_kg"])
    scores["share_of_sales"] = (scores["test_error_kg"] / test["really_sold"].mean() * 100).round().astype(int).astype(str) + "%"

    test["forecast"] = guesses[CHOSEN].round(2)
    test["baseline"] = guesses["7-day average"].round(2)
    by_item = pd.DataFrame({
        "days": test.groupby("item_name").size(),
        "average_sold_kg": test.groupby("item_name")["really_sold"].mean(),
        "model_error_kg": (test["forecast"] - test["really_sold"]).abs().groupby(test["item_name"]).mean(),
        "baseline_error_kg": (test["baseline"] - test["really_sold"]).abs().groupby(test["item_name"]).mean(),
    }).sort_values("average_sold_kg", ascending=False)

    scores.round(2).to_csv(RESULTS / "final_scores.csv", index=False)
    by_item.round(2).to_csv(RESULTS / "final_scores_by_item.csv")
    test[["date", "item_code", "item_name", "really_sold", "forecast", "baseline"]].to_csv(RESULTS / "test_forecasts.csv", index=False)

    print(f"Learned from {len(learn):,} rows, tested on {len(test)} rows (April to June 2023)")
    print(f"These vegetables sold {test['really_sold'].mean():.1f} kg a day on average\n")
    print(scores.round(2).to_string(index=False))
    print("\n" + by_item.round(2).to_string())
    every_item = all_items(table, learn)
    every_item.to_csv(RESULTS / "final_scores_all_items.csv", index=False)
    print("\nFor information, all items on sale (kg and packs together):\n" + every_item.to_string(index=False))
    print(f"\nSaved 4 files in {RESULTS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
