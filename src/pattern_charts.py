import pandas as pd

from cleaning_charts import BLUE, INK, MID, plt
from config import CLEAN, FESTIVALS, NEW_YEAR, PATTERNS, RESULTS, ROOT

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ONE_DAY = pd.Timedelta(days=1)


def save(fig, name):
    fig.savefig(PATTERNS / name, bbox_inches="tight")
    plt.close(fig)


def total_sales(total):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot(total, color=MID, lw=0.8, label="Each day")
    ax.plot(total.rolling(28, min_periods=14).mean(), color=BLUE, lw=2, label="Average of last 28 days")
    ax.set(title="Total sales of the 8 vegetables", ylabel="kg per day", ylim=0)
    ax.legend()
    save(fig, "1_total_sales.png")


def weekdays(sales):
    by_day = sales.pivot_table(index="item_name", columns="weekday", values="qty_kg")[DAYS]
    index = by_day.div(by_day.mean(axis=1), axis=0).mean() * 100
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    bars = ax.bar([d[:3] for d in DAYS], index, width=0.6, color=[MID] * 5 + [BLUE] * 2)
    ax.bar_label(bars, fmt="%.0f", padding=2)
    ax.set(title="Weekends sell more (100 = a usual day, average of the 8 vegetables)", ylim=(0, 145))
    save(fig, "2_weekdays.png")


def seasons(by_month):
    fig, axes = plt.subplots(2, 4, figsize=(11, 5), sharex=True, constrained_layout=True)
    for ax, name in zip(axes.flat, by_month):
        values = by_month[name]
        ax.bar(values.index, values, width=0.7, color=[BLUE if m == values.idxmax() else MID for m in values.index])
        ax.set(title=name, xticks=[1, 4, 7, 10], xticklabels=["Jan", "Apr", "Jul", "Oct"], ylim=0)
    fig.suptitle("Each vegetable has its season: kg per day in each month, best month in blue (scales differ)", x=0.01, ha="left")
    save(fig, "3_seasons.png")


def new_year(total):
    before_after = range(-10, 8)
    ratio = pd.DataFrame({
        day.year: [total.get(day + n * ONE_DAY) / total[day - 45 * ONE_DAY: day - 15 * ONE_DAY].median() for n in before_after]
        for day in pd.to_datetime(NEW_YEAR) if day in total.index
    }, index=before_after)
    average = ratio.mean(axis=1)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.bar(average.index, average, width=0.7, color=[BLUE if -4 <= n <= -2 else MID for n in average.index], label="Average")
    for i, year in enumerate(ratio):
        ax.scatter(ratio.index, ratio[year], s=16, color=INK, zorder=3, label="Each year" if i == 0 else None)
    ax.axhline(1, color=INK, lw=1, ls="--")
    ax.text(-1, 0.15, "closed", ha="center", fontsize=9)
    ax.set(title="Chinese New Year: sales compared with a normal day (1 = normal)", xlabel="Days from New Year's Day", xticks=range(-10, 8, 2))
    ax.legend()
    save(fig, "4_new_year.png")
    return average


def festivals(total):
    before_after = range(-3, 3)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True, constrained_layout=True)
    averages = {}
    for ax, (name, dates) in zip(axes, FESTIVALS.items()):
        ratio = {}
        for day in pd.to_datetime(dates):
            if day in total.index:
                ratio[day.year] = [
                    total.get(day + n * ONE_DAY) / pd.Series([total.get(day + (n + 7 * w) * ONE_DAY) for w in (-4, -3, -2, 2, 3, 4)], dtype=float).median()
                    for n in before_after
                ]
        ratio = pd.DataFrame(ratio, index=before_after)
        averages[name] = ratio.mean(axis=1)
        ax.bar(ratio.index, averages[name], width=0.7, color=[BLUE if n == 0 else MID for n in ratio.index])
        for year in ratio:
            ax.scatter(ratio.index, ratio[year], s=16, color=INK, zorder=3)
        ax.axhline(1, color=INK, lw=1, ls="--")
        ax.set(title=name, xlabel="Days from the festival", xticks=list(before_after))
    fig.suptitle("Smaller festivals: sales compared with the same weekday in nearby weeks (dots are single years)", x=0.01, ha="left")
    save(fig, "5_festivals.png")
    return averages


def past_sales(sales, calendar):
    wide = sales.pivot(index="date", columns="item_name", values="qty_kg_capped").reindex(calendar)
    link = pd.Series({n: wide.corrwith(wide.shift(n)).mean() for n in range(1, 15)})
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    bars = ax.bar(link.index, link, width=0.65, color=[BLUE if n in (1, 7, 14) else MID for n in link.index])
    ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8)
    ax.set(title="How strongly are today's sales linked to older days? (1 = perfectly)", xlabel="Days ago", xticks=link.index, ylim=(0, 0.8))
    save(fig, "6_past_sales.png")
    return link


def main():
    daily = pd.read_csv(CLEAN / "clean_daily_sales.csv", parse_dates=["date"])
    calendar = pd.DatetimeIndex(sorted(daily["date"].unique()))
    sales = daily[(daily["in_app"] == 1) & daily["status"].isin(["sold", "zero_sales"])]
    total = sales.groupby("date")["qty_kg"].sum().reindex(calendar)
    by_month = sales.pivot_table(index="month", columns="item_name", values="qty_kg").reindex(range(1, 13))
    by_weekend = sales.pivot_table(index="item_name", columns="is_weekend", values="qty_kg")

    PATTERNS.mkdir(parents=True, exist_ok=True)
    total_sales(total)
    weekdays(sales)
    seasons(by_month)
    rush = new_year(total)
    small_rush = festivals(total)
    link = past_sales(sales, calendar)

    table = pd.DataFrame({
        "weekday_kg": by_weekend[0].round(1),
        "weekend_kg": by_weekend[1].round(1),
        "weekend_more_pct": ((by_weekend[1] / by_weekend[0] - 1) * 100).round().astype(int),
        "best_month": by_month.idxmax().map(lambda m: MONTHS[m - 1]),
        "best_month_kg": by_month.max().round(1),
        "lowest_month": by_month.idxmin().map(lambda m: MONTHS[m - 1]),
        "lowest_month_kg": by_month.min().round(1),
    })
    table.to_csv(RESULTS / "pattern_results.csv")

    print(table.to_string())
    print(f"\nNew Year: {rush[-4]:.1f}, {rush[-3]:.1f} and {rush[-2]:.1f} times normal, 4, 3 and 2 days before")
    for name, average in small_rush.items():
        print(f"{name}: {average[0]:.1f} times normal on the day")
    print(f"Link with yesterday {link[1]:.2f}, 6 days ago {link[6]:.2f}, 7 days ago {link[7]:.2f}")
    print(f"\nCharts saved in {PATTERNS.relative_to(ROOT)}")
    print("Numbers saved in", (RESULTS / "pattern_results.csv").relative_to(ROOT))


if __name__ == "__main__":
    main()
