# Fresh vegetable demand forecasting

University project combining Data Science, ML and HCI. Predicts daily sales of 8 vegetables and suggests how much to order, to reduce waste and stockouts. Group: 24-CS-405 (Ahmad, doing most of the work) and 448. Deadline: Wednesday 30 December 2026. The Data Science part is for Mam Tayabah. The ML and HCI parts are for Mam Natasha.

## How to work with me
- Go one step at a time. Explain the step first, and do not jump ahead to the next one until I say so.
- Use simple words. I want to learn and be able to explain everything in a viva.
- Keep code clean and minimal, without comments.
- Do not try to make the data perfect. Fix mistakes, keep real behaviour.

## Data
Kaggle "Supermarket Sales Data": one supermarket in China, 1 July 2020 to 30 June 2023, in `data/raw/`.
- `annex1.csv` items, `annex2.csv` 878,503 sales, `annex3.csv` wholesale price per day, `annex4.csv` loss rate per item
- Files join on Item Code. `annex3` also needs Date.
- It has no stock levels, shelf life, daily waste or holidays.

## Done
- Data Science report for Mam Tayabah in `reports/Data_Science_Report.docx` and `.md`
- Full documentation of the Data Science part, with how to rebuild it, in `docs/Project_Documentation.docx` and `.md`
- Cleaning in `src/clean_data.py`, with rules in `src/config.py`. It also saves 6 before and after charts to `results/charts/cleaning/`, made by `src/cleaning_charts.py`. Output: `data/clean/clean_daily_sales.csv`, 51,465 item-days for 47 items, 30,232 usable (`status` is `sold` or `zero_sales`). Our 8 app vegetables have 7,259 of the usable rows.
- Exploration in `notebooks/01_explore_data.ipynb`
- Pattern charts in `src/pattern_charts.py`: 6 charts in `results/charts/patterns/`, key numbers in `results/pattern_results.csv`

## Findings
- Weekends sell about 40% more
- Each vegetable has its own season
- Sales rise to almost 6 times normal 2 to 4 days before Chinese New Year (12 Feb 2021, 1 Feb 2022, 22 Jan 2023), then the shop closes
- Yesterday's sales are the strongest clue from the past, and the same day last week also helps
- Price has only a small effect
- Mid-Autumn, National Day and Dragon Boat sell about 1.6 to 1.7 times normal on the day
- Sales also stay above normal for about a week after New Year. `days_since_new_year` was added to test this.
- Late November 2022 is abnormal and the cause is unknown

## Season groups (discovery only, not a model feature)
- K-means on each item's typical (median) day per month, divided by its own average. A month never sold counts as 0.
- Groups: Summer 7 items (Amaranth, Zhuyecai, Huangbaicai), All year 31 (Broccoli, Eggplant, Shanghaiqing, Wuhu Green Pepper), Winter 9 (Net Lotus Root)
- 2 groups scored slightly higher than 3 (0.31 against 0.29), but 3 were clearly more stable when items were left out (0.78 against 0.53), so we chose 3. Report this openly.
- All scores are low, so seasons blend into each other and the groups are not sharply separate.
- The two Chinese Cabbage codes fall in opposite groups, which supports using item codes instead of names.

## Columns in clean_daily_sales.csv
- `date`, `item_code`, `item_name`, `category`. Always group by `item_code`: two items are both named Chinese Cabbage.
- `unit`: `kg` or `pack`. 11 items look counted in packs, so `qty_kg` means packs for them.
- `in_app`: 1 for the 8 vegetables shown in the app
- `status`: `sold`, `zero_sales`, `not_stocked` or `closed`. Only the first two are usable rows.
- `qty_kg`: real daily sales. `qty_kg_capped`: same, with unusually large single sales limited. `bulk_sale`: 1 if limited.
- `avg_price`, `wholesale_price`, `discount_share`, `loss_rate_pct`
- `weekday`, `is_weekend`, `month`

## Decisions
- Gaps of up to 3 open days count as zero sales, longer gaps are not stocked and are skipped. This is an assumption to state in the report. Tested, see the checklist.
- Holiday spikes stay in the data because they are real demand.
- Features may only use what the shop knows before the day being predicted: no same-day price or discount.
- Forecast the next day first. Add days 2 to 7 only if time allows.
- Train one model on all 47 items sold on at least 365 days, with the item as a feature. Score it and show it in the app only for the 8 `in_app` vegetables.
- Why 47: it uses 681,080 sales (78% of the file) instead of 29%. A quick validation test gave MAE 4.29 kg with 47 items, 4.36 with 8, 4.47 with 89 and 4.50 with 159, so adding rarely sold items did not help. These are not final scores.
- Never create fake rows to make the data look bigger.
- Order = forecast + safety extra - stock left, adjusted for loss rate and shelf life. Shelf life is our own stated assumption.

## Data Science checklist
1. Collect data: done
2. Understand data: done
3. Find problems: done
4. Clean data: done
5. Go through the exploration charts together: done
6. Three extra checks, one at a time, after the charts:
   - Test the 3-day gap rule: done in `src/check_gap_rule.py`. Validation MAE on days the item really sold: 4.32 kg for 1 day, 4.31 for 3, 4.43 for 5, 4.44 for 7. Runs overlap, so the rule hardly matters and 3 stays. This shows which predicts well, not which is true.
   - Weekend effect: real. Done in `src/check_weekends.py`. Days were mixed inside each week 10,000 times. Real effect +42% on average, the best by luck was +10%, so p = 0.0001. True for all 8 vegetables. It does not explain why.
   - Clustering: group the 47 items by season: done in `src/season_groups.py`
7. Build features: done
8. Write the Data Science report and documentation: done

## Features (built in `src/build_features.py`, saved to `data/features/features.csv`)
- Diary: `sold_yesterday`, `sold_last_week`, `avg_7_days`, `avg_4_weekdays` (Ahmad's idea: last 4 same weekdays), `last_price`, `last_cost`
- Calendar: `weekday`, `is_weekend`, `month`, `days_to_new_year`, `days_to_festival` (Mid-Autumn, National Day, Dragon Boat). Countdowns above 15 are written as 15.
- To be tested: `days_since_new_year`. Sales stay about 1.6 to 2.6 times normal for a week after New Year. Train with and without it, compare validation MAE, and remove it if it does not clearly help.
- Item: `item_code`, `category`
- `target` is sales with huge single sales limited. `really_sold` is the original, used for scoring.
- `part` is train (25,362 rows), validation (2,268), test (2,329) or unusual (273). Unusual is 19 November to 5 December 2022 and is never used for training.
- Past values come from calendar days, so a day the item was not stocked stays empty. Linear Regression and possibly Random Forest need these filled at training time.
- Leakage test passed: changing sales on or after a day changes none of that day's clues.
- Only 2 New Years are in the training data, so the size of that rush is uncertain. The app should show a warning near festivals.

## Models
1. Baseline: same weekday last week
2. Linear Regression
3. Random Forest (drop first if time is short)
4. Gradient Boosting

No deep learning: about 30,000 rows, little time, and hard to explain.

## Fair testing
Never shuffle. Split by date:

| Part | Dates | Use |
|---|---|---|
| Train | up to 31 Dec 2022 | models learn |
| Validation | 1 Jan to 31 Mar 2023 | choose the best model |
| Test | 1 Apr to 30 Jun 2023 | final score, used once |

- Train on `qty_kg_capped`, measure against `qty_kg`.
- Score with MAE in kg, overall and per vegetable, on the same `in_app` rows for every model.
- If no model beats the baseline, report that honestly.
- Huangbaicai has only 34 usable days in the test period, so its score is less reliable.

## Files still to make
| File | Job |
|---|---|
| `src/train_models.py` | trains, compares, writes `results/model_scores.csv` and charts |
| `src/order_logic.py` | turns a forecast into an order amount |
| `src/make_forecasts.py` | writes `frontend/public/forecasts.json` |
| `frontend/` | React app |
| `reports/` | ML and HCI report for Mam Natasha, usability test notes |

## The app
- React, no backend. It reads `forecasts.json`.
- The data ends on 30 June 2023, so it is a demo that treats a day in June 2023 as today. Say this in the app.
- Screens: today's orders, item details (chart, reason, edit), update stock
- The order amount is the biggest thing on screen, with a short reason. The user can change it.
- Works on phones, contrast of at least 4.5:1, never colour alone, keyboard support, labelled inputs, clear saved and error messages

## The project is done when
- Models are compared fairly with the baseline
- Each vegetable gets a sensible order amount
- The 3 screens work on phone and laptop and were tried by 2 or 3 people
- The final report explains choices, results and limits
- Ahmad can explain every step himself

## Start here
The Data Science part is done. Next: explain and build `src/train_models.py`. Do not write code until Ahmad says so.

## Commands
```
pip install -r requirements.txt
python src/clean_data.py
python src/pattern_charts.py
python src/season_groups.py
python src/check_gap_rule.py
python src/check_weekends.py
python src/build_features.py
```
