import numpy as np
import pandas as pd

from config import CLEAN, FAR_AWAY, FEATURES, NEW_YEAR, OTHER_FESTIVALS, ROOT, TRAIN_END, UNUSUAL_DAYS, VALIDATION_END

DIARY = ["sold_yesterday", "sold_last_week", "avg_7_days", "avg_4_weekdays", "last_price", "last_cost"]
CALENDAR = ["weekday", "is_weekend", "month", "days_to_new_year", "days_to_festival"]
ITEM = ["item_code", "category"]
DROPPED = ["days_since_new_year"]


def add_diary_clues(daily, days_ahead=1):
    """Clues from the past. With days_ahead=3, they stop 3 days before the day we predict."""
    daily = daily.sort_values(["item_code", "date"]).copy()
    sales = daily.groupby("item_code")["qty_kg_capped"]
    daily["sold_yesterday"] = sales.shift(days_ahead)
    daily["sold_last_week"] = sales.shift(7)
    daily["avg_7_days"] = sales.transform(lambda s: s.shift(days_ahead).rolling(7, min_periods=1).mean())
    same_weekday = pd.concat([sales.shift(7 * week) for week in range(1, 5)], axis=1)
    daily["avg_4_weekdays"] = same_weekday.mean(axis=1)
    daily["last_price"] = daily.groupby("item_code")["avg_price"].transform(lambda p: p.ffill().shift(days_ahead))
    daily["last_cost"] = daily.groupby("item_code")["wholesale_price"].transform(lambda p: p.ffill().shift(days_ahead))
    return daily


def days_until(dates, events):
    events = pd.to_datetime(sorted(events))
    next_event = events[np.searchsorted(events, dates)]
    days = pd.Series((next_event - pd.DatetimeIndex(dates)).days, index=dates.index)
    return days.clip(upper=FAR_AWAY)


def days_since(dates, events):
    events = pd.to_datetime(sorted(events))
    position = np.searchsorted(events, dates, side="right") - 1
    days = pd.Series((pd.DatetimeIndex(dates) - events[position]).days, index=dates.index)
    return days.where(position >= 0, FAR_AWAY).clip(upper=FAR_AWAY)


def add_calendar_clues(daily):
    daily["weekday"] = daily["date"].dt.dayofweek
    daily["is_weekend"] = (daily["weekday"] >= 5).astype(int)
    daily["month"] = daily["date"].dt.month
    daily["days_to_new_year"] = days_until(daily["date"], NEW_YEAR)
    daily["days_to_festival"] = days_until(daily["date"], OTHER_FESTIVALS)
    daily["days_since_new_year"] = days_since(daily["date"], NEW_YEAR)
    return daily


def add_part(daily):
    daily["part"] = "test"
    daily.loc[daily["date"] <= VALIDATION_END, "part"] = "validation"
    daily.loc[daily["date"] <= TRAIN_END, "part"] = "train"
    daily.loc[daily["date"].between(*UNUSUAL_DAYS), "part"] = "unusual"
    return daily


def build(daily):
    daily = add_part(add_calendar_clues(add_diary_clues(daily)))
    usable = daily[daily["status"].isin(["sold", "zero_sales"])]
    usable = usable.rename(columns={"qty_kg_capped": "target", "qty_kg": "really_sold"})
    columns = ["date", "item_name", "unit", "in_app", "part"] + ITEM + CALENDAR + DROPPED + DIARY + ["target", "really_sold"]
    usable[DIARY + ["target", "really_sold"]] = usable[DIARY + ["target", "really_sold"]].round(3)
    return usable[columns].reset_index(drop=True)


def main():
    daily = pd.read_csv(CLEAN / "clean_daily_sales.csv", parse_dates=["date"])
    table = build(daily)
    FEATURES.mkdir(parents=True, exist_ok=True)
    path = FEATURES / "features.csv"
    table.to_csv(path, index=False)

    print(f"Clues:  {len(DIARY)} diary + {len(CALENDAR)} calendar + {len(ITEM)} item + {len(DROPPED)} tested and not used = {len(DIARY + CALENDAR + ITEM + DROPPED)}")
    print(f"Rows:   {len(table):,}")
    for part in ["train", "validation", "test", "unusual"]:
        print(f"  {part:<12}{(table['part'] == part).sum():>7,}")
    print("Empty clues:")
    for name, share in table[DIARY].isna().mean().items():
        print(f"  {name:<18}{share:.1%}")
    print("\nExample, broccoli:")
    example = table[(table["item_name"] == "Broccoli") & (table["date"] == "2021-05-15")]
    print(example[CALENDAR + DROPPED + DIARY + ["target"]].T.to_string(header=False))
    print(f"\nSaved in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
