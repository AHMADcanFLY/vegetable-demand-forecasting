import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from build_features import CALENDAR, DIARY, ITEM, build
from clean_data import clean, load_raw
from config import MAX_ZERO_GAP, RESULTS, ROOT

LIMITS = [1, 3, 5, 7]
RUNS = 5
CLUES = DIARY + CALENDAR + ITEM


def average_mistake(table, sold_days, run):
    table = table.astype({name: "category" for name in ITEM})
    train = table[table["part"] == "train"]
    days = train["date"].drop_duplicates().sample(frac=0.8, random_state=run)
    train = train[train["date"].isin(days)]
    model = HistGradientBoostingRegressor(loss="absolute_error", categorical_features="from_dtype", random_state=run)
    model.fit(train[CLUES], train["target"])

    check = table[(table["part"] == "validation") & (table["in_app"] == 1)]
    check = check.merge(sold_days, on=["date", "item_name"])
    check = check.astype({name: table[name].dtype for name in ITEM})
    return (model.predict(check[CLUES]) - check["really_sold"]).abs().mean(), len(check)


def main():
    items, sales, costs, loss = load_raw()
    rows = []
    for limit in LIMITS:
        daily = clean(sales, items, costs, loss, max_zero_gap=limit)[0]
        sold_days = daily.loc[daily["status"] == "sold", ["date", "item_name"]].drop_duplicates()
        table = build(daily)
        mistakes = pd.Series([average_mistake(table, sold_days, run)[0] for run in range(RUNS)])
        rows.append({
            "limit_days": limit,
            "zero_rows": (daily["status"] == "zero_sales").sum(),
            "usable_rows": len(table),
            "average_mistake_kg": round(mistakes.mean(), 2),
            "best_run": round(mistakes.min(), 2),
            "worst_run": round(mistakes.max(), 2),
            "days_checked": average_mistake(table, sold_days, 0)[1],
        })
    result = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "gap_rule_check.csv"
    result.to_csv(path, index=False)

    print(f"Our rule is {MAX_ZERO_GAP} days. All limits are checked on the same days, when the item really sold.\n")
    print(result.to_string(index=False))
    print(f"\nSaved in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
