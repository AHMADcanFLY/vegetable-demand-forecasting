import numpy as np
import pandas as pd

from cleaning_charts import BLUE, INK, MID, plt
from config import CLEAN, PATTERNS, RESULTS, ROOT

SHUFFLES = 10_000


def weekend_effect(is_weekend, sales):
    filled, known = np.nan_to_num(sales), (~np.isnan(sales)).astype(float)
    on, off = is_weekend.astype(float), (~is_weekend).astype(float)
    weekend = (on @ filled) / (on @ known)
    weekday = (off @ filled) / (off @ known)
    return (weekend / weekday - 1) * 100


def shuffle_inside_weeks(is_weekend, week, rng):
    mixed = np.empty((SHUFFLES, len(week)), dtype=bool)
    for i in range(SHUFFLES):
        order = np.lexsort((rng.random(len(week)), week))
        mixed[i, order] = is_weekend
    return mixed


def draw(luck, real):
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.hist(luck, bins=60, color=MID)
    ax.axvline(real, color=BLUE, lw=3)
    top = ax.get_ylim()[1]
    ax.text(real - 0.6, top * 0.9, f"Our real result: +{real:.0f}%", ha="right", color=INK)
    ax.text(luck.max() + 0.8, top * 0.12, f"Best by luck: +{luck.max():.0f}%", color=INK)
    ax.set(title=f"Weekend effect after mixing up the days {SHUFFLES:,} times", xlabel="Weekend sales compared with weekdays (%)", ylabel="Number of shuffles")
    fig.savefig(PATTERNS / "8_weekend_check.png", bbox_inches="tight")
    plt.close(fig)


def main():
    daily = pd.read_csv(CLEAN / "clean_daily_sales.csv", parse_dates=["date"])
    daily = daily[(daily["in_app"] == 1) & daily["status"].isin(["sold", "zero_sales"])]
    sales = daily.pivot(index="date", columns="item_name", values="qty_kg").sort_index()
    week = sales.index.to_period("W-SUN").asi8
    is_weekend = np.asarray(sales.index.dayofweek >= 5)

    real = weekend_effect(is_weekend[None, :], sales.to_numpy())[0]
    mixed = shuffle_inside_weeks(is_weekend, week, np.random.default_rng(0))
    luck = weekend_effect(mixed, sales.to_numpy())

    names = [*sales.columns, "All 8 together"]
    real = np.append(real, real.mean())
    luck = np.column_stack([luck, luck.mean(axis=1)])
    reached = (luck >= real).sum(axis=0)
    result = pd.DataFrame({
        "item": names,
        "real_effect_pct": real.round(1),
        "best_by_luck_pct": luck.max(axis=0).round(1),
        "times_luck_reached_it": reached,
        "p_value": ((reached + 1) / (SHUFFLES + 1)).round(4),
    })

    PATTERNS.mkdir(parents=True, exist_ok=True)
    draw(luck[:, -1], real[-1])
    result.to_csv(RESULTS / "weekend_check.csv", index=False)
    print(result.to_string(index=False))
    print(f"\nChart saved in {(PATTERNS / '8_weekend_check.png').relative_to(ROOT)}")
    print(f"Table saved in {(RESULTS / 'weekend_check.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
