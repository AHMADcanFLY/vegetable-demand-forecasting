"""Every model on the validation part, with all the usual measures.

Main measures (we predict kg): MAE, RMSE, R2. The yes/no measures ask a different question:
"Will this be a busy day?" Busy = the vegetable sells more than its average day in the training part.
Run after try_more_models.py. Saves results/model_evaluation.csv.
"""
import pandas as pd
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error, precision_score, r2_score,
                             recall_score, root_mean_squared_error)

from build_features import ITEM
from config import RESULTS, ROOT
from train_models import BASELINES, CLUES, SEED, fill_empty, load_table, make_models, prepare
from try_more_models import candidates


def all_guesses(table):
    """The forecasts of the 2 baselines and 7 models for the validation rows."""
    train = table[table["part"] == "train"]
    exam = table[(table["part"] == "validation") & (table["in_app"] == 1)]
    guesses = {name: fill_empty(exam, train)[clue] for name, clue in BASELINES.items()}
    on_train = {}
    train_app = train[train["in_app"] == 1]
    for name, model in make_models().items():
        model.fit(prepare(name, train, train), train["target"])
        guesses[name] = model.predict(prepare(name, exam, train)).clip(min=0)
        on_train[name] = mean_absolute_error(train_app["really_sold"], model.predict(prepare(name, train_app, train)).clip(min=0))

    tables = {"groups": table.astype({name: "category" for name in ITEM}),
              "text": table.astype({name: str for name in ITEM}), "filled": fill_empty(table, train)}
    for name, (model, form) in candidates(SEED, tables).items():
        if name not in guesses:
            model.fit(form.loc[train.index, CLUES], train["target"])
            guesses[name] = model.predict(form.loc[exam.index, CLUES]).clip(min=0)
            on_train[name] = mean_absolute_error(train_app["really_sold"], model.predict(form.loc[train_app.index, CLUES]).clip(min=0))
    return train, exam, pd.DataFrame(guesses, index=exam.index), on_train


def measure(train, exam, guesses, on_train):
    sold = exam["really_sold"]
    usual = exam["item_code"].map(train.groupby("item_code")["really_sold"].mean())
    busy = sold > usual
    rows = []
    for name, guess in guesses.items():
        said_busy = guess > usual
        rows.append({
            "model": name,
            "training_mae": on_train.get(name),
            "mae": mean_absolute_error(sold, guess),
            "rmse": root_mean_squared_error(sold, guess),
            "r2": r2_score(sold, guess),
            "accuracy": accuracy_score(busy, said_busy),
            "precision": precision_score(busy, said_busy),
            "recall": recall_score(busy, said_busy),
            "f1": f1_score(busy, said_busy),
        })
    return pd.DataFrame(rows).round(4), busy.mean()


def main():
    scores, busy_share = measure(*all_guesses(load_table()))
    path = RESULTS / "model_evaluation.csv"
    scores.to_csv(path, index=False)
    print(scores.round(2).to_string(index=False))
    print(f"\nBusy rows: {busy_share:.0%}. Always answering 'not busy' would already have an accuracy of {1 - busy_share:.0%}.")
    print(f"Saved in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
