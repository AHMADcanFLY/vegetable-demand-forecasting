import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

from cleaning_charts import BLUE, INK, MID, plt
from config import CLEAN, PATTERNS, RESULTS, ROOT, UNUSUAL_DAYS

GROUPS = 3


def year_shapes(sales):
    typical = sales.pivot_table(index="item_code", columns="month", values="qty_kg", aggfunc="median")
    typical = typical.reindex(columns=range(1, 13)).fillna(0)
    return typical.div(typical.mean(axis=1), axis=0)


def group(shapes, k, seed=0):
    return KMeans(k, n_init=50, random_state=seed).fit_predict(shapes)


def compare_group_counts(shapes):
    rows = []
    for k in range(2, 7):
        labels = group(shapes, k)
        agreement = []
        for seed in range(30):
            part = shapes.sample(frac=0.8, random_state=seed)
            old = pd.Series(labels, index=shapes.index)[part.index]
            agreement.append(adjusted_rand_score(old, group(part, k, seed)))
        rows.append({"groups": k, "score": silhouette_score(shapes, labels), "stability": sum(agreement) / len(agreement)})
    return pd.DataFrame(rows).round(2)


def name_groups(shapes, labels):
    centres = shapes.groupby(labels).mean()
    flattest = centres.std(axis=1).idxmin()
    names = {}
    for label, year in centres.iterrows():
        summer = year[[6, 7, 8]].mean() > year[[12, 1, 2]].mean()
        names[label] = "All year" if label == flattest else "Summer" if summer else "Winter"
    return pd.Series(labels, index=shapes.index).map(names)


def draw(shapes, names, items):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True, constrained_layout=True)
    for ax, name in zip(axes, ["Summer", "All year", "Winter"]):
        members = shapes[names == name]
        ax.plot(members.columns, members.T, color=MID, lw=0.8)
        ax.plot(members.columns, members.mean(), color=BLUE, lw=3)
        ax.axhline(1, color=INK, lw=1, ls="--")
        ours = items.loc[members.index].query("in_app == 1")["item_name"].str.replace(r" \(\d\)", "", regex=True)
        ax.set(title=f"{name}: {len(members)} items", xticks=[1, 4, 7, 10], xticklabels=["Jan", "Apr", "Jul", "Oct"], ylim=(0, shapes.max().max() * 1.05))
        ax.set_xlabel("Ours: " + ", ".join(ours), fontsize=9)
    axes[0].set_ylabel("1 = the item's usual month")
    fig.suptitle("Items grouped by the shape of their year (blue = average of the group)", x=0.01, ha="left")
    fig.savefig(PATTERNS / "7_season_groups.png", bbox_inches="tight")
    plt.close(fig)


def main():
    daily = pd.read_csv(CLEAN / "clean_daily_sales.csv", parse_dates=["date"])
    sales = daily[daily["status"].isin(["sold", "zero_sales"]) & ~daily["date"].between(*UNUSUAL_DAYS)]
    items = daily.drop_duplicates("item_code").set_index("item_code")[["item_name", "category", "in_app"]]
    shapes = year_shapes(sales)
    names = name_groups(shapes, group(shapes, GROUPS))

    PATTERNS.mkdir(parents=True, exist_ok=True)
    draw(shapes, names, items)
    table = items.join(names.rename("season_group")).sort_values(["season_group", "in_app"], ascending=[True, False])
    table.to_csv(RESULTS / "season_groups.csv")

    print("How many groups? (1 is best for both)")
    print(compare_group_counts(shapes).to_string(index=False))
    print(f"\nWe use {GROUPS} groups:")
    for name, members in table.groupby("season_group"):
        ours = ", ".join(members.loc[members["in_app"] == 1, "item_name"])
        print(f"  {name:<9}{len(members):>3} items. Ours: {ours}")
    print(f"\nChart saved in {(PATTERNS / '7_season_groups.png').relative_to(ROOT)}")
    print(f"Table saved in {(RESULTS / 'season_groups.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
