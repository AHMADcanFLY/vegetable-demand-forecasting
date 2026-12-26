"""Does "days since New Year" make the best model better?

We keep the clue only if the average error drops by at least 0.10 kg
and it is better in at least 4 of the 5 runs. Run after build_features.py.
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from build_features import CALENDAR, DIARY, ITEM, DROPPED
from config import RESULTS, ROOT
from train_models import average_error, load_table

RUNS = 5
MIN_DROP = 0.10
MIN_WINS = 4
CLUES = DIARY + CALENDAR + ITEM


def guess_sales(train, exam, clues, run):
    model = HistGradientBoostingRegressor(categorical_features="from_dtype", random_state=run)
    model.fit(train[clues], train["target"])
    return model.predict(exam[clues]).clip(min=0)


def main():
    table = load_table().astype({name: "category" for name in ITEM})
    train = table[table["part"] == "train"]
    exam = table[(table["part"] == "validation") & (table["in_app"] == 1)]
    week_after = exam["days_since_new_year"].between(1, 7)

    rows = []
    for run in range(RUNS):
        days = train["date"].drop_duplicates().sample(frac=0.8, random_state=run)
        some_days = train[train["date"].isin(days)]
        row = {"run": run + 1}
        for name, clues in {"without": CLUES, "with": CLUES + DROPPED}.items():
            guess = pd.Series(guess_sales(some_days, exam, clues, run), index=exam.index)
            row[f"{name}_clue"] = average_error(guess, exam)
            row[f"{name}_week_after"] = average_error(guess[week_after], exam[week_after])
        rows.append(row)

    result = pd.DataFrame(rows)
    drop = result["without_clue"].mean() - result["with_clue"].mean()
    wins = (result["with_clue"] < result["without_clue"]).sum()
    keep = drop >= MIN_DROP and wins >= MIN_WINS

    path = RESULTS / "extra_clue_check.csv"
    result.round(2).to_csv(path, index=False)
    print(result.round(2).to_string(index=False))
    print(f"\nAll {len(exam)} rows:           {result['without_clue'].mean():.2f} kg without, {result['with_clue'].mean():.2f} kg with")
    print(f"Week after New Year ({week_after.sum()}): {result['without_week_after'].mean():.2f} kg without, {result['with_week_after'].mean():.2f} kg with")
    print(f"\nError dropped by {drop:.2f} kg, better in {wins} of {RUNS} runs")
    print("Decision:", "KEEP the clue" if keep else "DROP the clue")
    print(f"\nSaved in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
