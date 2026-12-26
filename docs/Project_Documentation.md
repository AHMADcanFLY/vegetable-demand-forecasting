# Data Science and Machine Learning: How It Was Built and How to Rebuild It

**Project:** Inventory Demand Forecasting for Fresh Items  
**Group:** 24-CS-405 and 448  
**Covers:** from choosing the dataset to the forecasts for the app. The app itself comes later.

## Contents

- [1. Start here](#1-start-here)
- [2. Rebuild it step by step](#2-rebuild-it-step-by-step)
- [3. The folder](#3-the-folder)
- [4. Choosing the dataset](#4-choosing-the-dataset)
- [5. Understanding the raw data](#5-understanding-the-raw-data)
- [6. Cleaning](#6-cleaning)
- [7. The clean table](#7-the-clean-table)
- [8. Patterns](#8-patterns)
- [9. The three checks](#9-the-three-checks)
- [10. The clues (features)](#10-the-clues-features)
- [11. No looking into the future](#11-no-looking-into-the-future)
- [12. Baselines and evaluation](#12-baselines-and-evaluation)
- [13. Training the models](#13-training-the-models)
- [14. Choosing the model](#14-choosing-the-model)
- [15. The final test](#15-the-final-test)
- [16. The order amount](#16-the-order-amount)
- [17. The file for the app](#17-the-file-for-the-app)
- [18. Mistakes we made](#18-mistakes-we-made)
- [19. If something fails](#19-if-something-fails)
- [20. Limits and next steps](#20-limits-and-next-steps)

## 1. Start here

This document explains everything we did in the Data Science and Machine Learning parts, why we did it, and how to get the same results. It is written for someone who has never seen the project.

**The goal of the project:** predict how much of each fresh vegetable a shop will sell tomorrow, so that it can order the right amount and waste less.

**What these parts produce:** a clean daily sales table, a table of clues, a tested forecasting model, an order formula, and one file with forecasts for the app.

### The path of the data

| Stage | Script | Output |
| --- | --- | --- |
| 1. Clean | `clean_data.py` | `data/clean/clean_daily_sales.csv` and 6 charts |
| 2. Find patterns | `pattern_charts.py` | 6 charts and `results/pattern_results.csv` |
| 3. Group by season | `season_groups.py` | 1 chart and `results/season_groups.csv` |
| 4. Test the gap rule | `check_gap_rule.py` | `results/gap_rule_check.csv` |
| 5. Test weekends | `check_weekends.py` | 1 chart and `results/weekend_check.csv` |
| 6. Build clues | `build_features.py` | `data/features/features.csv` |
| 7. Test the extra clue | `check_extra_clue.py` | `results/extra_clue_check.csv` |
| 8. Train | `train_models.py` | `results/model_scores.csv` |
| 9. Try newer models | `try_more_models.py` | `results/more_models_check.csv` |
| 10. Evaluate all | `evaluate_models.py` | `results/model_evaluation.csv` |
| 11. Final test | `final_test.py` | 3 score tables and `results/test_forecasts.csv` |
| 12. Order amount | `order_logic.py` | `safety_extra.csv` and `order_check.csv` |
| 13. Buying for 2 or 3 days | `multi_day.py` | `multi_day_scores.csv` and `safety_extra_multi_day.csv` |
| 14. Charts | `model_charts.py`, `diagrams.py` | 8 charts, 2 diagrams and `clue_importance.csv` |
| 15. File for the app | `make_forecasts.py` | `results/forecasts.json` |

### Words used in this document

| Word | Meaning |
| --- | --- |
| Item-day | One item on one day. This is one row of our clean table. |
| Usable row | An item-day on which the item was on sale, so the sales number means something |
| Feature or clue | A column the model uses to make its prediction |
| Target | The value the model tries to predict: the quantity sold that day |
| MAE | Mean absolute error: the average size of the mistake, in kg |
| Leakage | Giving the model information that nobody would have on the day of the prediction |
| Baseline | A very simple forecast that a real model must beat |

## 2. Rebuild it step by step

### What you need

- Python 3.13 is the version we used. The library versions below need 3.12 or newer.
- About 500 MB of free memory. Cleaning needs roughly 380 MB at its highest point.
- About 100 MB of free disk space for the data and results. The libraries need more.

| Library | Version | Used for |
| --- | --- | --- |
| pandas | 3.0.5 | Tables |
| numpy | 2.5.3 | Fast number work |
| matplotlib | 3.11.2 | Charts |
| scikit-learn | 1.9.1 | K-means and the test model |
| lightgbm | 4.7.0 | The final model |
| catboost, xgboost | 1.2.10, 3.5.0 | The comparison only |
| jupyter | 1.1.1 | The exploration notebook only |

### Steps

1. Download the dataset from https://www.kaggle.com/datasets/yapwh1208/supermarket-sales-data and unzip it.
2. Copy `annex1.csv`, `annex2.csv`, `annex3.csv` and `annex4.csv` into `data/raw/`. Do not open and save them in Excel, because Excel can change long item codes.
3. Open a terminal in the main project folder, not inside `src`.
4. Run the commands below in this order.

```
pip install -r requirements.txt
python src/clean_data.py
python src/pattern_charts.py
python src/season_groups.py
python src/check_gap_rule.py
python src/check_weekends.py
python src/build_features.py
python src/check_extra_clue.py
python src/train_models.py
python src/try_more_models.py
python src/evaluate_models.py
python src/final_test.py
python src/order_logic.py
python src/multi_day.py
python src/model_charts.py
python src/diagrams.py
python src/make_forecasts.py
```

`clean_data.py` must run first, because every other script needs its output or its functions. The scripts do not change the raw files, and you can run them again at any time.

### Check that it worked

`clean_data.py` should print these lines:

```
1. Rows:            681,080 sales added up into 51,465 item-days
2. Returns:         356 subtracted from daily totals
3. Items:           246 sold -> 47 kept, 8 shown in the app
                    78% of all sales used
4. Missing days:    1,341 set to zero, 20,763 marked not stocked
5. Closed days:     10 marked closed
6. Bulk sales:      56 item-days limited
7. Buying prices:   109 wrong values replaced
Ready for the model: 30,232 item-days
```

`build_features.py` should print 14 clues (13 used and 1 tested and not used), 30,232 rows, and these parts: train 25,362, validation 2,268, test 2,329, unusual 273.

The errors from `check_gap_rule.py` may differ by about 0.02 kg between computers. The model scores may also differ by a few hundredths. All other results should be the same.

`final_test.py` should print a test error of 3.52 kg for LightGBM, and `order_logic.py` should print 82% for the forecast with the safety extra.

## 3. The folder

```
project folder
|-- data
|   |-- raw          the 4 original files, never changed
|   |-- clean        clean_daily_sales.csv
|   |-- features     features.csv
|-- src              all code
|-- notebooks        01_explore_data.ipynb, our first look at the data
|-- results          result tables and forecasts.json
|   |-- charts
|       |-- cleaning 6 charts
|       |-- patterns 8 charts
|       |-- models   8 charts
|       |-- diagrams 2 diagrams
|-- reports          reports
|-- docs             this document
|-- requirements.txt library versions
|-- README.md        short start guide
|-- CLAUDE.md        project notes for the AI assistant
```

`src/config.py` holds all settings in one place: folder paths, the 8 app vegetables, cleaning limits, festival dates and the dates that divide the data. **To change a rule, change it there and run the scripts again.**

## 4. Choosing the dataset

### What we were looking for

- Real sales, not made-up numbers
- Separate records for each item, because a shop orders item by item
- More than one year of data, so that seasons can be seen
- Fresh items that spoil
- Raw enough to show real Data Science work

### What we compared

| Option | Decision | Reason |
| --- | --- | --- |
| Supermarket Sales Data (Kaggle) | **Chosen** | Real, raw, three years, separate vegetables, buying prices and loss rates included |
| Favorita (Kaggle) | Not used | We could not download it because Kaggle asked for account verification. The copy on Hugging Face only has product groups, not single items. |
| FreshRetailNet-50K | Not used | Only 90 days, so no yearly seasons, and the sales numbers are scaled instead of real kg |
| Data we create ourselves | Not used | The model would only learn the rules we wrote, so a good score would prove nothing |

### Weak points of our choice

The data is from one shop in China. It has no stock levels, shelf life, daily waste or festival marks. We accepted this and state it as a limit.

## 5. Understanding the raw data

The data covers 1 July 2020 to 30 June 2023, which is 1,095 days. **Item Code** links all four files. The buying price also needs the **Date**.

### annex1.csv: items (251 rows)

| Column | Meaning |
| --- | --- |
| Item Code | Unique number of the item, 15 digits |
| Item Name | Name of the item |
| Category Code | Number of its category |
| Category Name | One of 6 categories: Flower/Leaf Vegetables, Cabbage, Aquatic Tuberous Vegetables, Solanum, Capsicum, Edible Mushroom |

### annex2.csv: sales (878,503 rows)

| Column | Meaning |
| --- | --- |
| Date, Time | When the sale happened |
| Item Code | What was sold |
| Quantity Sold (kilo) | Amount. Negative when it is a return. |
| Unit Selling Price (RMB/kg) | Price paid for 1 kg |
| Sale or Return | Whether it was a sale or a return |
| Discount (Yes/No) | Whether it was discounted |

### annex3.csv: buying prices (55,982 rows)

Date, Item Code and Wholesale Price (RMB/kg): what the shop paid for the item on that day.

### annex4.csv: loss rates (251 rows)

Item Code, Item Name and Loss Rate (%): the usual share of the item that is lost. It is one fixed number per item. 85 items share the same value, 9.43%, so it may be a filled-in average rather than a measurement.

### What we found when we first looked

| Check | Result |
| --- | --- |
| Blank cells and repeated rows in the sales | None |
| Returns | 461 |
| Items that were ever sold | 246 of 251 |
| Items sold on fewer than 30 days | 87 |
| Days with no sales at all | 10 |
| Sales at a discount | 5.4% |
| Items that seem to be counted in packs | 98 |
| Largest single sale | 160 |
| Item names used by two different codes | 4 |

**Lesson:** a file without blanks is not the same as a clean file. The problems here are in the meaning of the rows.

## 6. Cleaning

We followed one rule: **fix mistakes, but keep real behaviour.** A price of 0.01 RMB is a mistake. A rush before a festival is real.

All cleaning is in `src/clean_data.py`. The function `clean()` runs the steps in the order below.

### 6.1 Load the files: load_sales() and load_raw()

The sales file is read in parts of 50,000 rows, because reading it at once used too much memory on our laptop. Only the needed columns are kept. A special space character in the category names is replaced with a normal one.

### 6.2 Choose the items: choose_items()

We count the days on which each item was sold and keep those with at least 365 (`MIN_DAYS_SOLD`). This leaves **47 of 246 items** and 681,080 of 878,503 sales records (78%).

![Figure 1: Days sold for each of the 246 items. Blue items were kept.](../results/charts/cleaning/1_items_kept.png)

*Figure 1: Days sold for each of the 246 items. Blue items were kept.*

We first planned to use only our 8 app vegetables, but that gave just 7,259 rows. So we compared four choices, using the average error for the same 8 vegetables from January to March 2023:

| Items used for training | Items | Usable rows | Average error |
| --- | --- | --- | --- |
| Only our 8 vegetables | 8 | 7,259 | 4.36 kg |
| **Sold on at least 365 days** | **47** | **30,232** | **4.29 kg** |
| Sold on at least 180 days | 89 | 42,484 | 4.47 kg |
| Sold on at least 30 days | 159 | 49,407 | 4.50 kg |

The differences are small. More items did not keep helping, because rarely sold items add noise. This was a quick test and its script was not kept. To repeat the idea, change `MIN_DAYS_SOLD` and compare the errors on the same 8 vegetables.

### 6.3 Find the unit: find_units()

If more than 95% of an item's sales are whole numbers, it is probably sold in packs. 11 of the 47 items are marked `pack`, and for them `qty_kg` really means packs. All 8 app vegetables are sold in kg.

### 6.4 Limit very large sales: limit_bulk_sales()

For each item we find its normal maximum: the size that 99% of its single sales stay below. A sale larger than 4 times this (`BULK_FACTOR`) is cut down to the normal maximum.

The result goes into a separate column, `qty_kg_capped`. The original stays in `qty_kg`. Only 56 of 28,891 item-days with sales changed. Models learn from the limited value, so that one unusual customer does not confuse them, but they are scored against the original.

![Figure 2: Every item-day with sales. Points on the line did not change.](../results/charts/cleaning/5_bulk_sales.png)

*Figure 2: Every item-day with sales. Points on the line did not change.*

### 6.5 Fix buying prices: fix_buying_prices()

Every buying price below 0.5 RMB per kg (`MIN_BUYING_PRICE`) is replaced by the last normal price of the same item. This changed 109 of 32,959 prices. 102 of them are between August 2022 and February 2023, so the shop may have had a recording problem then.

11 of the replaced prices were between 0.4 and 0.5 and could be real. We accept this because price is only a small clue.

![Figure 3: Every buying price. The dashed line is the 0.5 limit.](../results/charts/cleaning/6_buying_prices.png)

*Figure 3: Every buying price. The dashed line is the 0.5 limit.*

### 6.6 Add up each day: add_up_per_day()

All sales of one item on one day become one row. Returns are negative, so they are subtracted without any extra step. We also calculate the average selling price (total money divided by total kg) and the share sold at a discount.

**Check:** the total of the 47 items is 352,152.12 both before and after, so nothing was lost.

![Figure 4: One week of broccoli. 315 single sales become 7 daily totals.](../results/charts/cleaning/2_sales_to_daily.png)

*Figure 4: One week of broccoli. 315 single sales become 7 daily totals.*

![Figure 5: Size of single sales before, and of daily totals after, for the 36 items sold in kg.](../results/charts/cleaning/3_distribution.png)

*Figure 5: Size of single sales before, and of daily totals after, for the 36 items sold in kg.*

### 6.7 Label days without sales: label_missing_days()

This is the most important decision in the cleaning. When an item has no record on a day, the data does not say why. Each item-day gets one of four labels:

| Status | Meaning | Rows |
| --- | --- | --- |
| `sold` | The item was sold | 28,891 |
| `zero_sales` | Gap of 1 to 3 open days: on sale, but nobody bought it | 1,341 |
| `not_stocked` | Longer gap: the item was not on sale | 20,763 |
| `closed` | No item was sold that day, so the shop was closed | 470 (10 days x 47 items) |

Only `sold` and `zero_sales` are usable rows, 30,232 in total. Closed days are skipped when a gap is counted, so a closed day does not make a gap longer. The limit is `MAX_ZERO_GAP`.

**Why not write zero everywhere?** The model would learn that nobody wants lotus root in summer, when the shop simply did not sell it. **Why not skip every gap?** Then the model would never see a real day with zero sales.

![Figure 6: Share of open days in each month on which the vegetable was sold.](../results/charts/cleaning/4_stock_calendar.png)

*Figure 6: Share of open days in each month on which the vegetable was sold.*

Zhuyecai and Amaranth disappear every winter, which looks seasonal. Eggplant (2), Shanghaiqing and Huangbaicai (2) only have long gaps from August 2022, so the season does not explain them. The reason is not in the data.

### 6.8 Add details: add_details()

This step joins the name, category, unit, buying price and loss rate, and adds the weekday, weekend and month. If a price is missing on a usable day, the last known price is used.

### 6.9 What we did not change

| What we saw | Why we left it |
| --- | --- |
| Sales jump before Chinese New Year | This is real demand |
| Some items sold below their buying price | Most were discounted, so it is probably old stock being cleared |
| Two of the 47 items are both named Chinese Cabbage | They have different codes. Always group by `item_code`, never by name. |
| Late November 2022 is unusual, and the cause is unknown | The rows stay in the clean table, but 19 November to 5 December 2022 is not used for training |

## 7. The clean table

`data/clean/clean_daily_sales.csv` has 51,465 rows: 47 items x 1,095 days.

| Column | Meaning |
| --- | --- |
| `date`, `item_code`, `item_name`, `category` | Which item, on which day |
| `unit` | `kg` or `pack` |
| `in_app` | 1 for the 8 vegetables shown in the app |
| `status` | `sold`, `zero_sales`, `not_stocked` or `closed` |
| `qty_kg` | Real quantity sold |
| `qty_kg_capped` | The same, with very large single sales limited |
| `bulk_sale` | 1 if a sale was limited that day |
| `avg_price` | Average selling price per kg |
| `wholesale_price` | Buying price per kg |
| `discount_share` | Share of the quantity sold at a discount, from 0 to 1 |
| `loss_rate_pct` | Usual loss of the item, in percent |
| `weekday`, `is_weekend`, `month` | Calendar details |

### The 8 app vegetables

| Vegetable | Days sold | Zero days | Not stocked | Average kg per day |
| --- | --- | --- | --- | --- |
| Broccoli | 1,076 | 4 | 5 | 25.5 |
| Net Lotus Root (1) | 1,057 | 7 | 21 | 25.5 |
| Eggplant (2) | 1,022 | 3 | 60 | 13.3 |
| Wuhu Green Pepper (1) | 858 | 6 | 221 | 32.6 |
| Shanghaiqing | 919 | 15 | 151 | 8.1 |
| Zhuyecai | 667 | 24 | 394 | 10.5 |
| Amaranth | 635 | 44 | 406 | 7.5 |
| Huangbaicai (2) | 904 | 18 | 163 | 8.7 |

Each vegetable also has the 10 closed days. The average is over usable days only.

## 8. Patterns

`src/pattern_charts.py` draws the charts in this section for the 8 app vegetables. The notebook `01_explore_data.ipynb` is our earlier first look and also covers price.

### 8.1 No long-term trend

![Figure 7: Total sales of the 8 vegetables.](../results/charts/patterns/1_total_sales.png)

*Figure 7: Total sales of the 8 vegetables.*

The average moves in waves but does not steadily rise or fall, so we did not add a trend clue. The tall spikes are mostly the days before Chinese New Year. The one in November 2022 is the unusual period.

### 8.2 Weekends

![Figure 8: Average sales by day. 100 is a usual day.](../results/charts/patterns/2_weekdays.png)

*Figure 8: Average sales by day. 100 is a usual day.*

| Vegetable | Weekday kg | Weekend kg | Increase | Best month |
| --- | --- | --- | --- | --- |
| Amaranth | 6.7 | 9.4 | 40% | April |
| Broccoli | 22.4 | 33.3 | 49% | August |
| Eggplant (2) | 11.8 | 16.9 | 43% | May |
| Huangbaicai (2) | 7.7 | 11.0 | 42% | August |
| Net Lotus Root (1) | 22.3 | 33.4 | 50% | October |
| Shanghaiqing | 7.3 | 10.2 | 39% | August |
| Wuhu Green Pepper (1) | 29.2 | 41.0 | 40% | January |
| Zhuyecai | 9.5 | 12.9 | 36% | June |

### 8.3 Seasons

![Figure 9: Average kg per day in each month. The best month is blue.](../results/charts/patterns/3_seasons.png)

*Figure 9: Average kg per day in each month. The best month is blue.*

Every vegetable has its own calendar, so the model needs the month **and** the item.

### 8.4 Chinese New Year

![Figure 10: Sales around New Year. Normal is the middle value of the days from 45 to 15 days before it.](../results/charts/patterns/4_new_year.png)

*Figure 10: Sales around New Year. Normal is the middle value of the days from 45 to 15 days before it.*

Sales average 3.1, 4.3 and 5.7 times normal at 4, 3 and 2 days before. The shop is closed the day before. For about a week afterwards, sales are 1.6 to 2.6 times normal. New Year moves every year, so the month alone cannot show it. The dates are typed into `config.py`.

### 8.5 Smaller festivals

![Figure 11: Sales around three festivals, compared with the same weekday in nearby weeks.](../results/charts/patterns/5_festivals.png)

*Figure 11: Sales around three festivals, compared with the same weekday in nearby weeks.*

On the day itself, Mid-Autumn and National Day sell about 1.7 times normal, and Dragon Boat about 1.6 times. We looked for a Christmas or December effect and found none.

### 8.6 Link with earlier days

![Figure 12: Link between today and earlier days. 1 is a perfect link.](../results/charts/patterns/6_past_sales.png)

*Figure 12: Link between today and earlier days. 1 is a perfect link.*

The link is 0.63 for yesterday, falls to 0.39 at 4 days, and rises again to 0.48 at 7 days, because the same weekday behaves in a similar way.

### 8.7 Price

Price looked important at first. For Zhuyecai the link was -0.68 over the whole period. Inside a single month it was only -0.25, because season changes both price and sales. **Price is a small clue.**

## 9. The three checks

### 9.1 The 3-day gap rule: check_gap_rule.py

**Question:** we guessed the 3-day limit. Would another limit be better?

**Method:**

1. Clean the data again with limits of 1, 3, 5 and 7 days.
2. Build the clues and train the same model each time, a gradient boosting model from scikit-learn.
3. Repeat 5 times, each time with a random 80% of the training days.
4. Measure the error for the 8 app vegetables from January to March 2023, only on the 552 item-days on which they really sold. This gives every limit the same exam.

| Limit | Zero rows | Average error | Best run | Worst run |
| --- | --- | --- | --- | --- |
| 1 day | 744 | 4.32 kg | 4.14 | 4.44 |
| **3 days** | **1,341** | **4.31 kg** | **4.29** | **4.36** |
| 5 days | 1,733 | 4.43 kg | 4.32 | 4.48 |
| 7 days | 2,084 | 4.44 kg | 4.35 | 4.54 |

**Answer:** the runs overlap, so the limit hardly matters. We kept 3 days. The test shows which limit predicts well, not which one is true.

### 9.2 Groups by season: season_groups.py

**Question:** do vegetables fall into natural season groups?

**Method:**

1. For each item, take the middle (median) sales of each month. A month in which it was never sold counts as 0.
2. Divide by the item's own average. Now only the **shape** of the year matters, not how much the item sells.
3. Run k-means for 2 to 6 groups.
4. Measure two things. The **score** (silhouette) shows how separate the groups are. The **stability** shows how similar the groups stay when a random 20% of the items are left out, repeated 30 times. For both, 1 is best.

| Groups | Score | Stability |
| --- | --- | --- |
| 2 | 0.31 | 0.53 |
| **3** | **0.29** | **0.78** |
| 4 | 0.26 | 0.83 |
| 5 | 0.22 | 0.88 |
| 6 | 0.18 | 0.65 |

**Answer:** no number of groups wins on both. We chose 3 as a balance, and because the groups are easy to explain. This is our judgement, not a proof. All scores are low, so the seasons blend into each other.

![Figure 13: The three groups. The blue line is the average of the group.](../results/charts/patterns/7_season_groups.png)

*Figure 13: The three groups. The blue line is the average of the group.*

| Group | Items | Our vegetables |
| --- | --- | --- |
| Summer | 7 | Amaranth, Zhuyecai, Huangbaicai (2) |
| All year | 31 | Broccoli, Eggplant (2), Shanghaiqing, Wuhu Green Pepper (1) |
| Winter | 9 | Net Lotus Root (1) |

The two items named Chinese Cabbage fall into opposite groups, summer and winter. This supports using item codes. The groups are a discovery only and are **not** given to the model.

### 9.3 The weekend effect: check_weekends.py

**Question:** are weekend sales really higher, or could it be luck?

**Method:**

1. Measure the real effect: weekend average compared with weekday average, for each of the 8 vegetables.
2. Mix up the weekend labels inside each week, so that any two days can become the weekend. Mixing inside the week keeps seasons and festivals where they are.
3. Measure the effect again. Repeat 10,000 times.
4. Count how often luck reached the real result.

![Figure 14: The results of 10,000 shuffles compared with the real result.](../results/charts/patterns/8_weekend_check.png)

*Figure 14: The results of 10,000 shuffles compared with the real result.*

**Answer:** the real effect is +42.3% on average. The best by luck was +9.6%, and luck never reached the real result. This is true for all 8 vegetables.

The p-value is (0 + 1) / (10,000 + 1) = 0.0001. It is the chance of seeing a result this strong if weekends were not special. The usual limit is 0.05, so ours is far below it. We add 1 because we can never claim that the chance is exactly zero.

The test shows that the effect is real. It does not show why it happens.

## 10. The clues (features)

`src/build_features.py` turns the clean table into `data/features/features.csv`, one row for each usable item-day.

### From the past

| Clue | How it is built |
| --- | --- |
| `sold_yesterday` | Sales 1 calendar day ago |
| `sold_last_week` | Sales 7 calendar days ago |
| `avg_7_days` | Average of the last 7 days, not including today |
| `avg_4_weekdays` | Average of the last 4 same weekdays, for example the last 4 Mondays |
| `last_price` | Last known selling price before today |
| `last_cost` | Last known buying price before today |

### From the calendar

| Clue | How it is built |
| --- | --- |
| `weekday` | 0 is Monday, 6 is Sunday |
| `is_weekend` | 1 for Saturday and Sunday |
| `month` | 1 to 12 |
| `days_to_new_year` | Days until the next Chinese New Year |
| `days_to_festival` | Days until the next Mid-Autumn, National Day or Dragon Boat |
| `days_since_new_year` | Days since the last New Year. **Tested and not used,** see section 14. |

Any festival distance above 15 is written as 15, which means far away. Without this limit, the model could mistake a large number for a hidden season.

### About the item

`item_code` and `category`. One model learns from all 47 items, so it must know which item it is looking at. An item code is a label and not an amount, so the models must treat it as a category.

### Other columns

| Column | Use |
| --- | --- |
| `target` | Sales with very large single sales limited. The model learns from this. |
| `really_sold` | Original sales. Used to measure the error. |
| `part` | `train`, `validation`, `test` or `unusual` |
| `date`, `item_name`, `unit`, `in_app` | For reading and filtering. Not clues. |

### How useful is each past clue alone?

We used each clue directly as the forecast on 5,707 training rows of the 8 app vegetables:

| Clue used as the forecast | Average error |
| --- | --- |
| Average of the last 7 days | 6.65 kg |
| Yesterday | 6.94 kg |
| Average of the last 4 same weekdays | 7.71 kg |
| Same day last week | 8.07 kg |

These are training rows, so do not compare them with the errors in section 9.

### Empty clues

If an item was not stocked on a past day, the clue stays empty. We do not invent a value. Between 0.2% and 6.9% of each past clue is empty. Gradient boosting accepts this, but Linear Regression needs the empty places filled during training.

## 11. No looking into the future

If a model sees something it could not know on the day, it scores well in the test and fails in a real shop. This is called **leakage**. It is different from **overfitting**, where a model memorises its training data.

We prevent it in three ways:

- Past clues are always moved by at least one day.
- Today's price and discount are never clues.
- The data is divided by date and never mixed.

| Part | Dates | Rows | Use |
| --- | --- | --- | --- |
| `train` | 1 July 2020 to 31 December 2022 | 25,362 | Models learn |
| `validation` | 1 January to 31 March 2023 | 2,268 | Choose the best model |
| `test` | 1 April to 30 June 2023 | 2,329 | Final score |
| `unusual` | 19 November to 5 December 2022 | 273 | Not used |

![Figure 15: How the raw data is divided, from single sales to the final parts.](../results/charts/diagrams/2_data_division.png)

*Figure 15: How the raw data is divided, from single sales to the final parts.*

### The leakage test

We multiply all sales and prices from a chosen day onwards by 1,000 and build the clues again. If any clue for that day or an earlier day changes, it has seen the future.

To repeat it, save this as `leak.py` in the main project folder and run `python leak.py`:

```
import sys
sys.path.insert(0, "src")
import pandas as pd
from build_features import CALENDAR, DIARY, DROPPED, build

daily = pd.read_csv("data/clean/clean_daily_sales.csv", parse_dates=["date"])
clues = DIARY + CALENDAR + DROPPED
before = build(daily)
for day in ["2021-02-10", "2021-08-15", "2022-06-03", "2023-01-20", "2023-05-01"]:
    fake = daily.copy()
    later = fake["date"] >= day
    fake.loc[later, ["qty_kg", "qty_kg_capped", "avg_price", "wholesale_price"]] *= 1000
    after = build(fake)
    known = before["date"] <= day
    old = before.loc[known, clues].fillna(-1)
    new = after.loc[known, clues].fillna(-1)
    print(day, "clues changed:", (old != new).sum().sum())
```

**Result:** 0 clues changed on all five dates.

### What this test does not cover

Some cleaning rules look at the full three years: the choice of 47 items, the normal maximum of each item, and the length of a gap. A gap can only be measured after it ends. In a real shop, the owner knows whether an item is on the shelf, so this would not be a problem there.

## 12. Baselines and evaluation

From here on, the documentation covers the machine learning part. The Machine Learning report explains the results with more charts. This part explains how to repeat them.

### How a model is scored

- **Main measure:** MAE, the average size of the mistake in kg. We also report RMSE and R².
- **Scored on:** the 8 app vegetables only. On the validation days, this is 571 rows.
- **Compared with:** `really_sold`, although the models learn from `target`.
- **Negative forecasts** are changed to 0.
- **Empty past clues** are filled with the item's average from the training part. Gradient Boosting, LightGBM, CatBoost and XGBoost handle empty values themselves.

### The two baselines

| Baseline | Validation error | Test error |
| --- | --- | --- |
| Same day last week | 7.74 kg | 4.91 kg |
| **7-day average** | **6.14 kg** | **4.18 kg** |

The 7-day average is the score to beat. We first planned only the first baseline. We added the second one because a stronger opponent makes a fairer test.

### Accuracy, precision, recall and F1

These measures are for yes/no questions, so they are not our main result. `src/evaluate_models.py` uses them for one question: will it be a busy day? Busy means that the vegetable sells more than its average day in the training part. Only 20% of the validation rows are busy, so a model that always says no would already have an accuracy of 80%.

## 13. Training the models

| Model | Settings |
| --- | --- |
| Linear Regression | Item, category, weekday and month as yes/no columns |
| Random Forest | 300 trees, item and category as yes/no columns |
| Gradient Boosting | `HistGradientBoostingRegressor` from scikit-learn with normal settings |
| LightGBM | Learns to reduce the MAE, 300 trees, learning rate 0.05 |
| CatBoost | Learns to reduce the MAE, 600 trees, learning rate 0.08 |
| XGBoost | Learns to reduce the MAE, 400 trees, learning rate 0.05, depth 6 |
| Neural network | Two layers (64 and 32), learns the logarithm of the sales |

The first four are in `src/train_models.py`, the others in `src/try_more_models.py`. The random seed is 42, so every run gives the same result. The settings of the newer models were chosen by trying a few by hand on the validation days.

### Expected results

`src/evaluate_models.py` should print these numbers for the validation days:

| Model | MAE | RMSE | R² | MAE on training | F1 |
| --- | --- | --- | --- | --- | --- |
| Same day last week | 7.74 | 14.68 | 0.20 | 8.21 | 0.44 |
| 7-day average | 6.14 | 11.24 | 0.53 | 6.75 | 0.49 |
| Linear Regression | 4.93 | 8.78 | 0.71 | 5.84 | 0.63 |
| Neural network | 4.78 | 8.59 | 0.73 | 5.51 | 0.56 |
| Random Forest | 4.61 | 7.86 | 0.77 | 2.07 | 0.66 |
| Gradient Boosting | 4.32 | 7.18 | 0.81 | 4.97 | 0.70 |
| XGBoost | 4.25 | 7.46 | 0.79 | 4.80 | 0.65 |
| **LightGBM** | **4.17** | **7.08** | **0.81** | **4.80** | **0.66** |
| CatBoost | 4.13 | 6.71 | 0.83 | 4.70 | 0.69 |

![Figure 16: Average error of every model on the validation days.](../results/charts/models/1_model_errors.png)

*Figure 16: Average error of every model on the validation days.*

Random Forest shows **overfitting**: 2.07 kg on the training days, but 4.61 kg on new days.

## 14. Choosing the model

### Our rule for every change

We train 5 times, each time on a random 80% of the training days. A change is accepted only if the average error falls by at least **0.10 kg** and the result is better in at least **4 of 5 runs**. We set this rule before the first test that used it.

### The extra clue: check_extra_clue.py

We tested `days_since_new_year` as a 14th clue with Gradient Boosting. The error fell from 4.37 to 4.29 kg (0.08 kg), and it was better in 3 of 5 runs. **It failed the rule, so it is not used.** The column is still in `features.csv`, so that the test can be repeated.

### Newer models: try_more_models.py

| Model | Average | Best run | Worst run | Better than Gradient Boosting |
| --- | --- | --- | --- | --- |
| **LightGBM** | **4.22 kg** | **4.08** | **4.28** | **4 of 5** |
| CatBoost | 4.25 kg | 4.14 | 4.35 | 4 of 5 |
| XGBoost | 4.30 kg | 4.25 | 4.36 | 4 of 5 |
| Gradient Boosting | 4.37 kg | 4.17 | 4.50 | - |
| Neural network | 4.79 kg | 4.60 | 4.97 | 0 of 5 |

LightGBM passed the rule and became our model. It was also better in all four quarters of 2022 (5.64 against 5.79 kg on average), in a separate quick test whose script was not kept. CatBoost is practically equal. We chose LightGBM because it has the lowest average here and is a much smaller library.

### Which clues matter: model_charts.py

![Figure 17: How much the error grows when one clue is shuffled.](../results/charts/models/6_clue_importance.png)

*Figure 17: How much the error grows when one clue is shuffled.*

The clues that show 0 are not proven useless. No Mid-Autumn, National Day or Dragon Boat falls between January and March, and the 7-day average already contains the season.

## 15. The final test

`src/final_test.py` trains the chosen model on the training and validation rows together (27,630) and scores it on the 671 test rows of our 8 vegetables.

| Model | Error | Share of sales | Better than 4.18 |
| --- | --- | --- | --- |
| Same day last week | 4.91 kg | 41% | No |
| 7-day average | 4.18 kg | 35% | - |
| Gradient Boosting (first choice) | 3.62 kg | 30% | 13% |
| **LightGBM (final)** | **3.52 kg** | **30%** | **16%** |

**The test part was opened twice.** The first time was with Gradient Boosting. We then found on the validation days that LightGBM was better, and decided to switch before looking at its test score. Always report this.

On all 38 items that were on sale in these months, the error is 3.75 against 4.39 kg, which is 15% better. The model is therefore not limited to our 8 vegetables.

![Figure 18: Forecast and real sales on the test days.](../results/charts/models/4_forecast_and_sales.png)

*Figure 18: Forecast and real sales on the test days.*

**Where it is weak:** weekends (4.71 kg against 3.04 kg on weekdays), sudden peaks such as 17 June 2023, and the days around 1 May. Labour Day is not in our festival list. We found this by looking at the test days, so we did not add it. It is a good first improvement for a new version.

## 16. The order amount

```
order = forecast x (1 + safety extra) / (1 - loss rate) - stock left
```

The order is never below 0. The function is `order_amount()` in `src/order_logic.py`.

### How the safety extra is calculated

1. Predict each quarter from January 2022 to March 2023 with a model that learned only from the days before it.
2. Calculate how much was missing, as a share of the forecast.
3. For each vegetable, take the extra that would have been enough in 8 of 10 cases (`ENOUGH_DAYS`).

| Vegetable | Safety extra | Loss rate | Enough on the test days |
| --- | --- | --- | --- |
| Zhuyecai | 54% | 13.6% | 80% |
| Amaranth | 50% | 18.5% | 88% |
| Huangbaicai (2) | 47% | 15.6% | 82% |
| Shanghaiqing | 46% | 14.4% | 74% |
| Eggplant (2) | 41% | 6.1% | 74% |
| Net Lotus Root (1) | 39% | 5.5% | 70% |
| Wuhu Green Pepper (1) | 31% | 5.7% | 92% |
| Broccoli | 30% | 9.3% | 92% |

Overall, there was enough on 82% of the test rows, compared with 49% for the forecast alone. The stock left over grew from 1.58 to 4.73 kg on average. The loss correction is not included in this check, because the data has no daily waste.

We use a percentage and not a fixed number of kg, because sales change with the season. In a comparison, both gave almost the same result.

### Buying for 2 or 3 days: multi_day.py

A shopkeeper may buy for more than one day. `src/multi_day.py` trains one model for each day ahead. `add_diary_clues(daily, days_ahead)` moves the past clues, so that a forecast for the third day uses only what was known 3 days before. The total is the sum of the days. The model for tomorrow is exactly our final model.

| Days | Sold on average | Model error | 7-day average x days | Enough with the extra |
| --- | --- | --- | --- | --- |
| 1 | 11.9 kg | 3.5 kg (29.6%) | 35.1% | 81.5% |
| 2 | 23.8 kg | 5.9 kg (24.7%) | 29.3% | 81.4% |
| 3 | 35.7 kg | 8.1 kg (22.8%) | 26.0% | 81.6% |

Only cases in which every day is usable are counted. We decided on 1, 2 or 3 days after a test on the validation data, before looking at these numbers. That test also worked for 7 days, but we limit the app to 3 because fresh vegetables spoil and the data has no shelf life.

## 17. The file for the app

`src/make_forecasts.py` saves `results/forecasts.json`. If the folder `frontend/public/` exists, it saves a copy there. The app has no Python. It reads this file and calculates the order itself, because only the shopkeeper knows the stock left.

| Today | Case | Forecast is for |
| --- | --- | --- |
| 13 June 2023 | Normal day | Wednesday 14 June |
| 16 June 2023 | Weekend coming | Saturday 17 June |
| 18 June 2023 | Weekend ending | Monday 19 June |
| 21 June 2023 | Festival tomorrow | Thursday 22 June, Dragon Boat |

| Field of each vegetable | Meaning |
| --- | --- |
| `on_sale` | False if it was not sold in the last 3 days. Then there is no forecast. |
| `leafy` | True for leafy vegetables, which spoil fast. This is our own assumption, based on the category. |
| `loss_rate_pct` | Loss rate in percent |
| `plans` | One entry for 1, 2 and 3 days, each with `forecast_kg` (total), `extra_share` (0.3 means 30%) and `reason` |
| `reason` | A short sentence made by simple rules, not by the model |
| `next_days` | The forecast and the real sales of each of the next 3 days, for the demo |
| `history` | Sales of the last 14 days |

## 18. Mistakes we made

We write these down so that nobody has to repeat them.

| What went wrong | How we noticed | What we did |
| --- | --- | --- |
| Our first price rule compared each price with its recent average and removed real, higher winter prices | We looked at which prices had been replaced | Changed to one simple limit of 0.5 RMB |
| `annex2.csv` changed to about 100 MB. We do not know why. | The file size was wrong | Restored it from the original download. It must be 51,794,172 bytes. |
| The gap check stopped with `out of memory` on a laptop | The error message | Read the sales file in parts of 50,000 rows |
| The first weekend check said weekends sell 43% **less** | It disagreed with our chart | A calculation used true/false values instead of numbers. Fixed, and it now matches the chart. |
| We planned a clue that marks late November 2022 | We asked whether the shop could have known it in advance. It could not. | Left those days out of training instead |
| Our first charts showed only one example item | They did not prove anything about the full data | Replaced them with charts of all the data |
| The first training took minutes instead of seconds | We stopped it and looked for the reason | The label columns were stored in a format that is slow for trees. Changed to normal columns. |
| We used only one, weaker baseline in our first plan | The 7-day average alone was better on the training rows | Used both baselines |
| We chose Gradient Boosting before trying newer models, so the test was opened twice | We tried more models after the first test | Switched before seeing the new test score, and we report both scores |

## 19. If something fails

| Problem | What to do |
| --- | --- |
| `FileNotFoundError` for an annex file | Check that all four files are in `data/raw/` with exactly these names |
| `FileNotFoundError` for `clean_daily_sales.csv` | Run `python src/clean_data.py` first |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| `can't open file` | Open the terminal in the main project folder |
| `out of memory` | Close other programs. If needed, lower `chunksize` in `load_sales()`. |
| `FileNotFoundError` for a file in `results/` | Run the scripts in the order of section 2 |
| `PermissionError` | Close the CSV in Excel, then run the script again |
| Different totals | Check that `annex2.csv` is 51,794,172 bytes and `config.py` was not changed |

### Using this method for another shop

1. Give your files the same columns as the four annex files, or change `load_raw()`.
2. Replace the 8 codes in `APP_ITEMS`.
3. Replace the festival dates. For a shop in Pakistan, these could be Ramadan, Eid and other local days. If your festivals are different, also change the clue names.
4. Review `MIN_BUYING_PRICE`, because 0.5 only makes sense for these prices in RMB.
5. Change the dates that divide the data, and remove `UNUSUAL_DAYS` or set your own.
6. Study the patterns again. Do not assume that our results are true for another shop.

## 20. Limits and next steps

- We cannot see sell-outs, so real demand may be higher than recorded sales.
- The 3-day rule is an assumption, and the data is from one shop in China.
- Only two Chinese New Years are in the training part.
- The test part was opened twice.
- Lotus root, eggplant and Shanghaiqing had enough stock on only 70% to 74% of the test days.
- Huangbaicai (2) has only 34 usable test days, so its score is less reliable.

**Next:** build the React app that reads `forecasts.json`, and test it with real users.
