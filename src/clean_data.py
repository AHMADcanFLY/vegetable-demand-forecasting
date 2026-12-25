import pandas as pd

from cleaning_charts import make_charts
from config import APP_ITEMS, BULK_FACTOR, CHARTS, CLEAN, MAX_ZERO_GAP, MIN_BUYING_PRICE, MIN_DAYS_SOLD, RAW, ROOT


def load_sales():
    names = ["date", "time", "item_code", "kg", "price", "type", "discount"]
    wanted = ["date", "time", "item_code", "kg", "price", "discount"]
    parts = []
    for part in pd.read_csv(RAW / "annex2.csv", names=names, header=0, usecols=wanted, chunksize=50_000):
        part["date"] = pd.to_datetime(part["date"])
        part["time"] = pd.to_timedelta(part["time"])
        part["discount"] = part["discount"] == "Yes"
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def load_raw():
    items = pd.read_csv(RAW / "annex1.csv")
    sales = load_sales()
    costs = pd.read_csv(RAW / "annex3.csv", parse_dates=["Date"])
    loss = pd.read_csv(RAW / "annex4.csv", encoding="utf-8-sig")
    items.columns = ["item_code", "item_name", "category_code", "category"]
    costs.columns = ["date", "item_code", "wholesale_price"]
    loss.columns = ["item_code", "item_name", "loss_rate_pct"]
    items["category"] = items["category"].str.replace("\xa0", " ")
    return items, sales, costs, loss


def choose_items(sales):
    days_sold = sales.groupby("item_code")["date"].nunique()
    return days_sold[days_sold >= MIN_DAYS_SOLD].index


def find_units(sales):
    whole_numbers = (sales["kg"] % 1 == 0).groupby(sales["item_code"]).mean()
    return whole_numbers.gt(0.95).map({True: "pack", False: "kg"}).rename("unit")


def limit_bulk_sales(sales):
    sold = sales[sales["kg"] > 0]
    normal_max = sales["item_code"].map(sold.groupby("item_code")["kg"].quantile(0.99))
    sales["bulk_sale"] = sales["kg"] > BULK_FACTOR * normal_max
    sales["kg_capped"] = sales["kg"].mask(sales["bulk_sale"], normal_max)
    return sales


def fix_buying_prices(costs):
    costs = costs.sort_values(["item_code", "date"])
    wrong = costs["wholesale_price"] < MIN_BUYING_PRICE
    costs["wholesale_price"] = costs["wholesale_price"].mask(wrong)
    costs["wholesale_price"] = costs.groupby("item_code")["wholesale_price"].ffill()
    return costs, wrong


def add_up_per_day(sales):
    sales["value"] = sales["kg"] * sales["price"]
    sales["discount_kg"] = sales["kg"].where(sales["discount"], 0)
    daily = sales.groupby(["item_code", "date"]).agg(
        qty_kg=("kg", "sum"),
        qty_kg_capped=("kg_capped", "sum"),
        value=("value", "sum"),
        discount_kg=("discount_kg", "sum"),
        bulk_sale=("bulk_sale", "any"),
    )
    daily["avg_price"] = daily["value"] / daily["qty_kg"]
    daily["discount_share"] = daily["discount_kg"] / daily["qty_kg"]
    return daily.drop(columns=["value", "discount_kg"])


def label_missing_days(daily, open_days, max_zero_gap=MAX_ZERO_GAP):
    calendar = pd.date_range(open_days.min(), open_days.max(), name="date")
    tables = []
    for code in daily.index.unique("item_code"):
        item = daily.loc[code].reindex(calendar)
        sold = item["qty_kg"].notna()
        sold_open = sold[open_days]
        gap = (~sold_open).groupby(sold_open.cumsum()).transform("sum")
        short_gap = (~sold_open & (gap <= max_zero_gap)).reindex(calendar, fill_value=False)

        item["status"] = "not_stocked"
        item.loc[~calendar.isin(open_days), "status"] = "closed"
        item.loc[short_gap, "status"] = "zero_sales"
        item.loc[sold, "status"] = "sold"
        item.loc[short_gap, ["qty_kg", "qty_kg_capped", "discount_share"]] = 0
        item["bulk_sale"] = item["bulk_sale"].eq(True).astype(int)
        item["item_code"] = code
        tables.append(item.reset_index())
    return pd.concat(tables, ignore_index=True)


def add_details(daily, items, costs, loss, units):
    daily = daily.merge(items[["item_code", "item_name", "category"]], on="item_code")
    daily = daily.merge(units, on="item_code")
    daily["in_app"] = daily["item_code"].isin(APP_ITEMS).astype(int)
    daily = daily.merge(costs, on=["date", "item_code"], how="left")
    daily = daily.merge(loss[["item_code", "loss_rate_pct"]], on="item_code")
    prices = ["avg_price", "wholesale_price"]
    usable = daily["status"].isin(["sold", "zero_sales"])
    daily[prices] = daily.groupby("item_code")[prices].ffill().where(usable)
    daily["weekday"] = daily["date"].dt.day_name()
    daily["is_weekend"] = (daily["date"].dt.dayofweek >= 5).astype(int)
    daily["month"] = daily["date"].dt.month
    return daily[[
        "date", "item_code", "item_name", "category", "unit", "in_app", "status", "qty_kg", "qty_kg_capped",
        "bulk_sale", "avg_price", "wholesale_price", "discount_share", "loss_rate_pct",
        "weekday", "is_weekend", "month",
    ]]


def clean(all_sales, items, all_costs, loss, max_zero_gap=MAX_ZERO_GAP):
    open_days = pd.DatetimeIndex(sorted(all_sales["date"].unique()))
    codes = choose_items(all_sales)
    sales = all_sales[all_sales["item_code"].isin(codes)].copy()
    raw_costs = all_costs[all_costs["item_code"].isin(codes)]

    units = find_units(sales)
    sales = limit_bulk_sales(sales)
    costs, wrong_prices = fix_buying_prices(raw_costs)
    daily = label_missing_days(add_up_per_day(sales), open_days, max_zero_gap)
    daily = add_details(daily, items, costs, loss, units)
    return daily, sales, raw_costs, wrong_prices, codes


def main():
    items, all_sales, all_costs, loss = load_raw()
    daily, sales, raw_costs, wrong_prices, codes = clean(all_sales, items, all_costs, loss)

    number_columns = ["qty_kg", "qty_kg_capped", "avg_price", "wholesale_price", "discount_share"]
    daily[number_columns] = daily[number_columns].round(3)
    CLEAN.mkdir(parents=True, exist_ok=True)
    daily.to_csv(CLEAN / "clean_daily_sales.csv", index=False)
    make_charts(all_sales, daily, raw_costs)

    status = daily["status"].value_counts()
    usable = status["sold"] + status["zero_sales"]
    print(f"1. Rows:            {len(sales):,} sales added up into {len(daily):,} item-days")
    print(f"2. Returns:         {(sales['kg'] < 0).sum()} subtracted from daily totals")
    print(f"3. Items:           {all_sales['item_code'].nunique()} sold -> {len(codes)} kept, {len(APP_ITEMS)} shown in the app")
    print(f"                    {len(sales) / len(all_sales):.0%} of all sales used")
    print(f"4. Missing days:    {status['zero_sales']:,} set to zero, {status['not_stocked']:,} marked not stocked")
    print(f"5. Closed days:     {status['closed'] // len(codes)} marked closed")
    print(f"6. Bulk sales:      {daily['bulk_sale'].sum()} item-days limited")
    print(f"7. Buying prices:   {wrong_prices.sum()} wrong values replaced")
    print(f"Ready for the model: {usable:,} item-days")
    print(f"Charts saved in {CHARTS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
