"""Compare two simple guesses with four real models.

Run after build_features.py. Saves results/model_scores.csv.
"""
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.compose import make_column_transformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from build_features import CALENDAR, DIARY, ITEM
from config import FEATURES, RESULTS, ROOT

CLUES = DIARY + CALENDAR + ITEM
SEED = 42
OWN_GROUPS = ["Gradient Boosting", "LightGBM"]
BASELINES = {
    "Same day last week": "sold_last_week",
    "7-day average": "avg_7_days",
}


def load_table():
    return pd.read_csv(FEATURES / "features.csv", parse_dates=["date"])


def fill_empty(rows, train):
    """Replace an empty clue with the item's average from the training part."""
    rows = rows.copy()
    for clue in DIARY:
        usual = train.groupby("item_code")[clue].mean()
        rows[clue] = rows[clue].fillna(rows["item_code"].map(usual))
    return rows


def labels(columns):
    """Turn names such as item codes into yes/no columns, and leave the other clues as they are."""
    return make_column_transformer((OneHotEncoder(handle_unknown="ignore", sparse_output=False), columns), remainder="passthrough")


def make_models():
    return {
        "Linear Regression": make_pipeline(labels(ITEM + ["weekday", "month"]), LinearRegression()),
        "Random Forest": make_pipeline(labels(ITEM), RandomForestRegressor(n_estimators=300, n_jobs=-1, random_state=SEED)),
        "Gradient Boosting": HistGradientBoostingRegressor(categorical_features="from_dtype", random_state=SEED),
        "LightGBM": LGBMRegressor(objective="mae", n_estimators=300, learning_rate=0.05,
                                  random_state=SEED, deterministic=True, force_row_wise=True, verbose=-1),
    }


def prepare(name, rows, train):
    """Both boosting models handle empty clues and item groups themselves. The other two need filled clues."""
    if name in OWN_GROUPS:
        groups = {clue: pd.CategoricalDtype(sorted(train[clue].unique())) for clue in ITEM}
        return rows[CLUES].astype(groups)
    return fill_empty(rows, train)[CLUES]


def average_error(guess, rows):
    """MAE: the average size of the mistake, in kg."""
    return (guess - rows["really_sold"]).abs().mean()


def main():
    table = load_table()
    train = table[table["part"] == "train"]
    train_app = train[train["in_app"] == 1]
    exam = table[(table["part"] == "validation") & (table["in_app"] == 1)]
    print(f"Learned from {len(train):,} rows, scored on {len(exam)} rows (our 8 vegetables, January to March 2023)\n")

    scores = []
    for name, clue in BASELINES.items():
        scores.append([name, average_error(fill_empty(train_app, train)[clue], train_app),
                       average_error(fill_empty(exam, train)[clue], exam)])

    for name, model in make_models().items():
        model.fit(prepare(name, train, train), train["target"])
        on_train = model.predict(prepare(name, train_app, train)).clip(min=0)
        on_exam = model.predict(prepare(name, exam, train)).clip(min=0)
        scores.append([name, average_error(on_train, train_app), average_error(on_exam, exam)])

    scores = pd.DataFrame(scores, columns=["model", "training_error_kg", "validation_error_kg"])
    to_beat = scores.loc[scores["model"].isin(BASELINES), "validation_error_kg"].min()
    scores["better_than_baseline"] = ((1 - scores["validation_error_kg"] / to_beat) * 100).round().astype(int).astype(str) + "%"
    scores = scores.round(2)

    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "model_scores.csv"
    scores.to_csv(path, index=False)
    print(scores.to_string(index=False))
    print(f"\nSaved in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
