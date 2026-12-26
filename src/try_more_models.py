"""Can a newer model beat Gradient Boosting? Tried on the validation part only.

We switch only if the average error drops by at least 0.10 kg and it is better in at least
4 of 5 runs. The settings of the new models were chosen by trying a few by hand.
Run after train_models.py. Saves results/more_models_check.csv.
"""
import warnings

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.compose import TransformedTargetRegressor, make_column_transformer
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

from build_features import ITEM
from config import RESULTS, ROOT
from train_models import CLUES, average_error, fill_empty, load_table, make_models

warnings.filterwarnings("ignore")
RUNS = 5
OURS = "Gradient Boosting"
LABELS = ITEM + ["weekday", "month"]
NUMBERS = [clue for clue in CLUES if clue not in LABELS]


def neural_network(run):
    """Needs yes/no labels, clues on the same scale, and works better on the log of the sales."""
    columns = make_column_transformer(
        (OneHotEncoder(handle_unknown="ignore", sparse_output=False), LABELS), (StandardScaler(), NUMBERS))
    network = MLPRegressor(hidden_layer_sizes=(64, 32), early_stopping=True, random_state=run)
    return TransformedTargetRegressor(make_pipeline(columns, network), check_inverse=False,
                                      func=lambda kg: np.log1p(kg.clip(min=0)), inverse_func=np.expm1)


def candidates(run, tables):
    """Each model with the form of the table it needs."""
    known = make_models()
    return {
        OURS: (known[OURS].set_params(random_state=run), tables["groups"]),
        "LightGBM": (known["LightGBM"].set_params(random_state=run), tables["groups"]),
        "CatBoost": (CatBoostRegressor(loss_function="MAE", iterations=600, learning_rate=0.08, cat_features=ITEM,
                                       random_seed=run, verbose=0, allow_writing_files=False), tables["text"]),
        "XGBoost": (XGBRegressor(objective="reg:absoluteerror", n_estimators=400, learning_rate=0.05, max_depth=6,
                                 min_child_weight=10, subsample=0.8, colsample_bytree=0.8, enable_categorical=True,
                                 random_state=run), tables["groups"]),
        "Neural network": (neural_network(run), tables["filled"]),
    }


def main():
    table = load_table()
    train = table[table["part"] == "train"]
    exam = table[(table["part"] == "validation") & (table["in_app"] == 1)]
    tables = {
        "groups": table.astype({name: "category" for name in ITEM}),
        "text": table.astype({name: str for name in ITEM}),
        "filled": fill_empty(table, train),
    }

    rows = []
    for run in range(RUNS):
        days = train["date"].drop_duplicates().sample(frac=0.8, random_state=run)
        some_days = train.index[train["date"].isin(days)]
        row = {}
        for name, (model, form) in candidates(run, tables).items():
            model.fit(form.loc[some_days, CLUES], table.loc[some_days, "target"])
            row[name] = average_error(model.predict(form.loc[exam.index, CLUES]).clip(min=0), exam)
        rows.append(row)
        print(f"Run {run + 1} of {RUNS} done")

    runs = pd.DataFrame(rows)
    result = pd.DataFrame({"average_error_kg": runs.mean().round(2), "best_run": runs.min().round(2),
                           "worst_run": runs.max().round(2), "better_than_ours_in": runs.lt(runs[OURS], axis=0).sum()})
    result = result.sort_values("average_error_kg")
    path = RESULTS / "more_models_check.csv"
    result.to_csv(path, index_label="model")
    print("\n" + result.to_string())
    print(f"\nSaved in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
