"""Draw the two diagrams used in the reports: the ML workflow and how the data is divided."""
from cleaning_charts import BLUE, INK, MID, plt
from config import RESULTS

FOLDER = RESULTS / "charts" / "diagrams"
LIGHT_BLUE = "#dce9f9"
LIGHT_GRAY = "#eeeeea"


def box(ax, x, y, w, h, title, text="", kind="keep"):
    face, edge = {"keep": (LIGHT_BLUE, BLUE), "out": (LIGHT_GRAY, MID), "main": (BLUE, BLUE)}[kind]
    color = "white" if kind == "main" else INK
    ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=1.4))
    middle = x + w / 2
    if text:
        lines = text.count("\n") + 1
        ax.text(middle, y + h / 2 + 0.115 * lines, title, ha="center", va="center", weight="bold", fontsize=11, color=color)
        ax.text(middle, y + h / 2 - 0.15, text, ha="center", va="center", fontsize=10, color=color, linespacing=1.3)
    else:
        ax.text(middle, y + h / 2, title, ha="center", va="center", weight="bold", fontsize=11, color=color)


def arrow(ax, start, end):
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.3, "shrinkA": 0, "shrinkB": 0})


def canvas(width, height):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set(xlim=(0, width), ylim=(0, height))
    ax.axis("off")
    return fig, ax


def save(fig, name):
    FOLDER.mkdir(parents=True, exist_ok=True)
    fig.savefig(FOLDER / name, bbox_inches="tight")
    plt.close(fig)


def workflow():
    fig, ax = canvas(10.4, 4.5)
    top = [("Features", "13 clues for each\nitem and day"), ("Baselines", "2 simple guesses\nto beat"),
           ("Training", "7 models learn from\npast days"), ("Validation", "Compare them and\nchoose one"),
           ("Final test", "Score on days it\nhas never seen")]
    for i, (title, text) in enumerate(top):
        box(ax, i * 2.1, 2.9, 1.9, 1.2, title, text)
        if i:
            arrow(ax, (i * 2.1 - 0.2, 3.5), (i * 2.1, 3.5))
    ax.text(0, 4.25, "Find the best model", weight="bold", fontsize=11)
    bottom = [("Forecast", "Sales expected\ntomorrow", "keep"), ("Safety extra", "In case the forecast\nis too low", "keep"),
              ("Loss rate", "Some of it spoils", "keep"), ("Stock left", "Typed in by the\nshopkeeper", "keep"),
              ("Order", "Kg to buy", "main")]
    for i, (title, text, kind) in enumerate(bottom):
        box(ax, i * 2.1, 0.2, 1.9, 1.2, title, text, kind)
        if i:
            arrow(ax, (i * 2.1 - 0.2, 0.8), (i * 2.1, 0.8))
    ax.text(0, 1.55, "Use it in the shop", weight="bold", fontsize=11)
    ax.plot([9.35, 9.35, 0.95], [2.9, 2.15, 2.15], color=INK, lw=1.3)
    ax.plot([0.95, 0.95], [2.15, 1.9], color=INK, lw=1.3)
    arrow(ax, (0.95, 1.85), (0.95, 1.8))
    save(fig, "1_ml_workflow.png")


def data_division():
    fig, ax = canvas(10.4, 6.9)
    box(ax, 2.6, 6.0, 3.2, 0.8, "Raw sales file", "878,503 records, 246 items")
    box(ax, 2.6, 4.7, 3.2, 0.8, "Kept: 47 items", "681,080 records (78%)")
    box(ax, 6.6, 4.7, 3.7, 0.8, "Left out: 199 items", "197,423 records, sold on few days", "out")
    box(ax, 2.6, 3.4, 3.2, 0.8, "Daily table: 51,465 rows", "47 items x 1,095 days")
    box(ax, 2.6, 2.1, 3.2, 0.8, "Usable: 30,232 rows", "28,891 sold + 1,341 zero sales")
    box(ax, 6.2, 2.1, 2.1, 0.8, "Not stocked: 20,763", "Long gaps", "out")
    box(ax, 8.5, 2.1, 1.8, 0.8, "Closed: 470", "10 days", "out")
    parts = [("Training: 25,362", "July 2020 to Dec 2022", "keep"), ("Validation: 2,268", "Jan to March 2023", "keep"),
             ("Test: 2,329", "April to June 2023", "keep"), ("Unusual: 273", "19 Nov to 5 Dec 2022", "out")]
    for i, (title, text, kind) in enumerate(parts):
        box(ax, i * 2.65, 0.3, 2.4, 0.9, title, text, kind)
        arrow(ax, (4.2, 2.1), (i * 2.65 + 1.2, 1.2))
    for start, end in [((4.2, 6.0), (4.2, 5.5)), ((4.2, 4.7), (4.2, 4.2)), ((4.2, 3.4), (4.2, 2.9)),
                       ((5.8, 6.2), (8.45, 5.5)), ((5.8, 3.6), (7.25, 2.9)), ((5.8, 3.8), (9.4, 2.9))]:
        arrow(ax, start, end)
    save(fig, "2_data_division.png")


if __name__ == "__main__":
    workflow()
    data_division()
    print("Saved 2 diagrams in results/charts/diagrams")
