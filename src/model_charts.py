"""Draw the 8 charts of the ML part. Run after evaluate_models.py and order_logic.py."""
import numpy as np
import pandas as pd

from cleaning_charts import BLUE, INK, MID, plt
from config import RESULTS
from final_test import CHOSEN
from train_models import CLUES, average_error, load_table, make_models, prepare

CHARTS = RESULTS / "charts" / "models"
SHUFFLES = 10
CLUE_NAMES = {
    "sold_yesterday": "Sold yesterday", "sold_last_week": "Same day last week", "avg_7_days": "7-day average",
    "avg_4_weekdays": "Last 4 same weekdays", "last_price": "Last selling price", "last_cost": "Last buying price",
    "weekday": "Weekday", "is_weekend": "Weekend or not", "month": "Month", "days_to_new_year": "Days until New Year",
    "days_to_festival": "Days until festival", "item_code": "Which item", "category": "Category",
}


def save(fig, name):
    fig.savefig(CHARTS / name, bbox_inches="tight")
    plt.close(fig)


def flat(ax, title, xlabel=None):
    """Horizontal chart: guide lines go up and down."""
    ax.set(title=title, xlabel=xlabel)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)


def two_dots(ax, names, left, right, labels):
    """Two values per row, joined by a line."""
    rows = np.arange(len(names))
    ax.hlines(rows, left, right, color=MID, lw=2, zorder=1)
    ax.scatter(left, rows, s=60, color="white", edgecolor=INK, linewidth=1.5, zorder=2, label=labels[0])
    ax.scatter(right, rows, s=60, color=BLUE, zorder=2, label=labels[1])
    ax.set_yticks(rows, names)


def model_errors(scores):
    scores = scores.sort_values("mae", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(scores["model"], scores["mae"], height=0.6, color=[BLUE if m == CHOSEN else MID for m in scores["model"]])
    ax.bar_label(bars, fmt="%.2f", padding=4)
    flat(ax, "Average error of every model on the validation days (kg, lower is better)")
    ax.set_xlim(0, 8.7)
    save(fig, "1_model_errors.png")


def memorising(scores):
    scores = scores.dropna(subset=["training_mae"]).sort_values("mae", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    two_dots(ax, scores["model"], scores["training_mae"], scores["mae"], ["Training days", "Validation days"])
    flat(ax, "Random Forest memorises: tiny error on training days, much larger on new days", "Average error in kg")
    ax.set_xlim(0, 7)
    ax.legend(loc="upper left")
    save(fig, "2_training_and_validation.png")


def five_runs(runs):
    runs = runs.sort_values("average_error_kg", ascending=False)
    rows = np.arange(len(runs))
    colors = [BLUE if m == CHOSEN else INK for m in runs["model"]]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.hlines(rows, runs["best_run"], runs["worst_run"], color=MID, lw=7)
    ax.scatter(runs["average_error_kg"], rows, s=70, color=colors, zorder=3)
    for row, value, worst in zip(rows, runs["average_error_kg"], runs["worst_run"]):
        ax.text(worst + 0.03, row, f"{value:.2f}", va="center")
    ax.set_yticks(rows, runs["model"])
    flat(ax, "Newer models: average of 5 runs (dot), best to worst run (bar)", "Average error in kg (the scale starts at 4)")
    ax.set_xlim(4, 5.1)
    save(fig, "3_five_runs.png")


def forecast_and_sales(test):
    days = test.groupby("date")[["really_sold", "forecast"]].sum()
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.plot(days["really_sold"], color=INK, lw=1.3, label="Really sold")
    ax.plot(days["forecast"], color=BLUE, lw=2, label="Forecast")
    ax.set(title="Final test: all our vegetables together, day by day", ylabel="kg per day", ylim=0)
    ax.legend(ncols=2, loc="upper right")
    save(fig, "4_forecast_and_sales.png")


def error_by_item(items):
    items = items.sort_values("baseline_error_kg")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    two_dots(ax, items["item_name"], items["baseline_error_kg"], items["model_error_kg"], ["7-day average", CHOSEN])
    flat(ax, "Final test: the model beats the best simple guess for all 8 vegetables", "Average error in kg")
    ax.set_xlim(0, 7.5)
    ax.legend(loc="lower right")
    save(fig, "5_error_by_vegetable.png")


def clue_importance(table):
    """Shuffle one clue at a time. The more the error grows, the more the model needs that clue."""
    train = table[table["part"] == "train"]
    exam = table[(table["part"] == "validation") & (table["in_app"] == 1)]
    model = make_models()[CHOSEN].fit(prepare(CHOSEN, train, train), train["target"])
    ready = prepare(CHOSEN, exam, train)
    normal = average_error(model.predict(ready).clip(min=0), exam)
    luck = np.random.default_rng(42)
    growth = {}
    for clue in CLUES:
        errors = []
        for _ in range(SHUFFLES):
            mixed = ready.copy()
            mixed[clue] = mixed[clue].iloc[luck.permutation(len(mixed))].values
            errors.append(average_error(model.predict(mixed).clip(min=0), exam))
        growth[CLUE_NAMES[clue]] = np.mean(errors) - normal
    growth = pd.Series(growth).clip(lower=0).sort_values()
    growth.round(2).rename("error_grows_by_kg").iloc[::-1].to_csv(RESULTS / "clue_importance.csv", index_label="clue")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bars = ax.barh(growth.index, growth, height=0.6, color=BLUE)
    ax.bar_label(bars, fmt="%.2f", padding=4)
    flat(ax, "Which clues the model needs: how much the error grows when a clue is shuffled (kg)")
    ax.set_xlim(0, growth.max() * 1.15)
    save(fig, "6_clue_importance.png")


def enough_to_sell(test, extras):
    test = test.merge(extras[["item_code", "extra_share"]], on="item_code")
    test["without"] = (test["forecast"] >= test["really_sold"]) * 100
    test["with"] = (test["forecast"] * (1 + test["extra_share"]) >= test["really_sold"]) * 100
    share = test.groupby("item_name")[["without", "with"]].mean().sort_values("with")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    two_dots(ax, share.index, share["without"], share["with"], ["Forecast only", "With the safety extra"])
    ax.axvline(80, color=INK, lw=1, ls="--")
    ax.text(79, len(share) - 0.5, "goal 80%", ha="right", fontsize=9)
    flat(ax, "Final test: on how many days there was enough to sell", "% of days")
    ax.set(xlim=(0, 100), ylim=(-0.6, len(share) - 0.1))
    ax.legend(loc="lower left")
    save(fig, "7_enough_to_sell.png")


def busy_days(scores):
    scores = scores.sort_values("f1")
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(scores["model"], scores["f1"], height=0.6, color=[BLUE if m == CHOSEN else MID for m in scores["model"]])
    ax.bar_label(bars, fmt="%.2f", padding=4)
    flat(ax, "Predicting busy days: F1 score on the validation days (higher is better)")
    ax.set_xlim(0, 0.8)
    save(fig, "8_busy_days.png")


def main():
    CHARTS.mkdir(parents=True, exist_ok=True)
    scores = pd.read_csv(RESULTS / "model_evaluation.csv")
    test = pd.read_csv(RESULTS / "test_forecasts.csv", parse_dates=["date"])
    model_errors(scores)
    memorising(scores)
    five_runs(pd.read_csv(RESULTS / "more_models_check.csv"))
    forecast_and_sales(test)
    error_by_item(pd.read_csv(RESULTS / "final_scores_by_item.csv"))
    clue_importance(load_table())
    enough_to_sell(test, pd.read_csv(RESULTS / "safety_extra.csv"))
    busy_days(scores)
    print("Saved 8 charts in results/charts/models")


if __name__ == "__main__":
    main()
