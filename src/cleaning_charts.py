import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import CHARTS, MIN_BUYING_PRICE, MIN_DAYS_SOLD

BLUE, ORANGE, LIGHT, MID, DARK, INK = "#2a78d6", "#eb6834", "#d9d8d2", "#bdbcb5", "#8a8983", "#52514e"
plt.rcParams.update({
    "figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": LIGHT, "axes.titlelocation": "left", "axes.titlesize": 11,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#ebeae5", "axes.axisbelow": True,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "legend.frameon": False,
})

BROCCOLI = 102900005116714


def save(fig, name):
    fig.savefig(CHARTS / name, bbox_inches="tight")
    plt.close(fig)


def items_kept(sales):
    days = sales.groupby("item_code")["date"].nunique().sort_values(ascending=False)
    kept = days >= MIN_DAYS_SOLD
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(range(len(days)), days, width=1, color=kept.map({True: BLUE, False: LIGHT}))
    ax.axhline(MIN_DAYS_SOLD, color=INK, lw=1, ls="--")
    ax.text(len(days), MIN_DAYS_SOLD + 15, f"{MIN_DAYS_SOLD} days", ha="right")
    ax.text(kept.sum() + 3, 700, f"{kept.sum()} items kept (blue)\n{(~kept).sum()} items left out (gray)")
    ax.set(title="Which items did we keep?", xlabel="Items, from most to least often sold", ylabel="Days sold", xticks=[])
    save(fig, "1_items_kept.png")


def sales_to_daily(sales, daily):
    start, end = pd.Timestamp("2021-05-10"), pd.Timestamp("2021-05-17")
    raw = sales[(sales["item_code"] == BROCCOLI) & sales["date"].between(start, end, inclusive="left")]
    clean = daily[(daily["item_code"] == BROCCOLI) & daily["date"].between(start, end, inclusive="left")]
    moment = raw["date"] + raw["time"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.6), constrained_layout=True)
    left.scatter((moment - start).dt.total_seconds() / 86400, raw["kg"], s=14, color=DARK, alpha=0.6, linewidths=0)
    left.set(title=f"Before: {len(raw)} single sales", ylabel="kg in one sale")
    left.set_xticks([d + 0.5 for d in range(7)], clean["date"].dt.day_name().str[:3])
    bars = right.bar(clean["date"].dt.day_name().str[:3], clean["qty_kg"], width=0.6, color=BLUE)
    right.bar_label(bars, fmt="%.0f", padding=2)
    right.set(title="After: 7 daily totals", ylabel="kg in one day")
    fig.suptitle("Broccoli, one week in May 2021", x=0.01, ha="left")
    save(fig, "2_sales_to_daily.png")


def distribution(sales, daily):
    kg_items = daily.loc[daily["unit"] == "kg", "item_code"].unique()
    single = sales[sales["item_code"].isin(kg_items) & (sales["kg"] > 0)]["kg"]
    total = daily[(daily["unit"] == "kg") & (daily["status"] == "sold")]["qty_kg"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), constrained_layout=True)
    for ax, values, limit, color, title, unit in [
        (axes[0], single, 2, DARK, "Before: size of a single sale", "kg in one sale"),
        (axes[1], total, 60, BLUE, "After: size of a daily total", "kg in one day"),
    ]:
        ax.hist(values[values <= limit], bins=40, weights=[100 / len(values)] * (values <= limit).sum(), color=color, edgecolor="white", linewidth=0.5)
        ax.axvline(values.median(), color=INK, lw=1, ls="--")
        ax.text(values.median() + limit * 0.02, ax.get_ylim()[1] * 0.95, f"Middle value: {values.median():.1f} kg", va="top")
        ax.set(title=title, xlabel=f"{unit} ({(values > limit).mean():.1%} above {limit} not shown)", ylabel="% of rows")
    save(fig, "3_distribution.png")


def stock_calendar(daily):
    app = daily[(daily["in_app"] == 1) & (daily["status"] != "closed")]
    share = app["status"].eq("sold").groupby([app["item_name"], app["date"].dt.to_period("M")]).mean().unstack() * 100
    share = share.loc[share.mean(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    colors = matplotlib.colors.LinearSegmentedColormap.from_list("blue", ["#f3f2ee", "#a9cbf2", BLUE, "#123f78"])
    image = ax.pcolormesh(share.to_numpy(), cmap=colors, vmin=0, vmax=100, edgecolors="white", linewidth=1.5)
    ax.invert_yaxis()
    ax.grid(visible=False)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    ax.set_yticks([i + 0.5 for i in range(len(share))], share.index)
    ticks = range(0, share.shape[1], 3)
    ax.set_xticks([t + 0.5 for t in ticks], [share.columns[t].strftime("%b\n%Y") for t in ticks])
    ax.set_title("When was each vegetable sold?")
    fig.colorbar(image, ax=ax, label="% of open days with sales", pad=0.02).outline.set_visible(False)
    save(fig, "4_stock_calendar.png")


def bulk_sales(daily):
    sold = daily[(daily["status"] == "sold") & (daily["qty_kg"] > 0) & (daily["qty_kg_capped"] > 0)]
    changed = sold[sold["bulk_sale"] == 1]
    same = sold[sold["bulk_sale"] == 0]
    fig, ax = plt.subplots(figsize=(6.4, 5))
    ax.scatter(same["qty_kg"], same["qty_kg_capped"], s=8, color=MID, linewidths=0, label=f"Unchanged: {len(same):,} item-days")
    ax.scatter(changed["qty_kg"], changed["qty_kg_capped"], s=22, color=ORANGE, edgecolor="white", linewidth=0.5, label=f"Limited: {len(changed)} item-days")
    ax.set(title="Every item-day, before and after limiting bulk sales", xscale="log", yscale="log", xlabel="Before (kg or packs)", ylabel="After (kg or packs)")
    ax.grid(axis="x", color="#ebeae5")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
    ax.legend(loc="upper left")
    save(fig, "5_bulk_sales.png")


def buying_prices(costs):
    wrong = costs["wholesale_price"] < MIN_BUYING_PRICE
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.scatter(costs.loc[~wrong, "date"], costs.loc[~wrong, "wholesale_price"], s=4, color=MID, linewidths=0, label=f"Kept: {(~wrong).sum():,} prices")
    ax.scatter(costs.loc[wrong, "date"], costs.loc[wrong, "wholesale_price"], s=18, color=ORANGE, edgecolor="white", linewidth=0.4, label=f"Replaced: {wrong.sum()} prices")
    ax.axhline(MIN_BUYING_PRICE, color=INK, lw=1, ls="--")
    ax.set(yscale="log", ylabel="RMB per kg (log scale)")
    ax.set_title("Every buying price of the 47 items", pad=28)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
    ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, 1))
    save(fig, "6_buying_prices.png")


def make_charts(sales, daily, costs):
    CHARTS.mkdir(parents=True, exist_ok=True)
    for old_chart in CHARTS.glob("*.png"):
        old_chart.unlink()
    items_kept(sales)
    sales_to_daily(sales, daily)
    distribution(sales, daily)
    stock_calendar(daily)
    bulk_sales(daily)
    buying_prices(costs)
