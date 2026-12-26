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
- Machine Learning report for Mam Natasha in `reports/Machine_Learning_Report.docx` and `.md`
- Full documentation of the Data Science and ML parts, with how to rebuild them, in `docs/Project_Documentation.docx` and `.md`
- ML part: training, model choice, final test, order amount and forecasts for the app. Charts in `results/charts/models/` and `results/charts/diagrams/`.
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
- Sales also stay above normal for about a week after New Year. `days_since_new_year` was tested for this and not used.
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
- The app forecasts 1, 2 or 3 days. See Buying for 2 or 3 days.
- Train one model on all 47 items sold on at least 365 days, with the item as a feature. Score it and show it in the app only for the 8 `in_app` vegetables.
- Why 47: it uses 681,080 sales (78% of the file) instead of 29%. A quick validation test gave MAE 4.29 kg with 47 items, 4.36 with 8, 4.47 with 89 and 4.50 with 159, so adding rarely sold items did not help. These are not final scores.
- Never create fake rows to make the data look bigger.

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
- Tested and not used: `days_since_new_year`. In `src/check_extra_clue.py` the error fell by only 0.08 kg and it was better in 3 of 5 runs, so it failed our rule. The column stays in the file so the test can be repeated.
- Item: `item_code`, `category`
- `target` is sales with huge single sales limited. `really_sold` is the original, used for scoring.
- `part` is train (25,362 rows), validation (2,268), test (2,329) or unusual (273). Unusual is 19 November to 5 December 2022 and is never used for training.
- Past values come from calendar days, so a day the item was not stocked stays empty. Linear Regression, Random Forest and the neural network get the item's training average instead.
- Leakage test passed: changing sales on or after a day changes none of that day's clues.
- Only 2 New Years are in the training data, so the size of that rush is uncertain. The app should show a warning near festivals.

## Models
Final model: **LightGBM** with 13 clues, in `src/train_models.py`. It learns to reduce the MAE (300 trees, learning rate 0.05, seed 42).

| Model | Validation MAE | Test MAE |
|---|---|---|
| Same day last week | 7.74 | 4.91 |
| 7-day average (score to beat) | 6.14 | 4.18 |
| Linear Regression | 4.93 | |
| Neural network | 4.78 | |
| Random Forest (overfits: 2.07 on training) | 4.61 | |
| Gradient Boosting (first choice) | 4.32 | 3.62 |
| XGBoost | 4.25 | |
| **LightGBM (final)** | **4.17** | **3.52** |
| CatBoost | 4.13 | |

- Rule for every change: the average of 5 runs on 80% of the training days must fall by at least 0.10 kg and be better in at least 4 runs.
- LightGBM passed it (4.22 against 4.37, 4 of 5 runs). CatBoost is practically equal (4.25), but LightGBM has the lowest average and is a much smaller library.
- The test was opened twice, once for each chosen model. We switched before seeing the LightGBM test score. Always say this openly.
- The model is fixed. Never change it because of the test score.
- On all 38 items on sale in the test period it is 15% better than the 7-day average, against 16% on our 8.
- MAE is the main measure, with RMSE and R2. Accuracy, precision, recall and F1 are only for the extra question "is it a busy day?" (`src/evaluate_models.py`).
- Weak spots: weekends, sudden peaks (Saturday 17 June 2023), and the days around 1 May. Labour Day is not in our festival list. We found this in the test days, so it is future work and was not added.

## Order amount (`src/order_logic.py`)
`order = forecast x (1 + safety extra) / (1 - loss rate) - stock left`, never below 0

- Safety extra per vegetable, from the model's mistakes in 5 quarters, so that there is enough in 8 of 10 cases: Zhuyecai 54%, Amaranth 50%, Huangbaicai 47%, Shanghaiqing 46%, Eggplant 41%, Lotus Root 39%, Green Pepper 31%, Broccoli 30%
- On the test days there was enough in 82% of the cases, against 49% with the forecast only.
- Shelf life is not used, because the data does not have it.

## Buying for 2 or 3 days (`src/multi_day.py`)
- One model for each day ahead, with past clues that stop 2 or 3 days earlier. The total is the sum of the days. Day 1 is exactly the final model.
- Test error as a share of sales: 30% for 1 day, 25% for 2, 23% for 3 (7-day average x days: 35%, 29%, 26%). Enough with the extra: 81 to 82%.
- The app offers 1, 2 or 3 days. Not 7, because fresh vegetables spoil and the data has no shelf life.
- Leafy vegetables get a warning for 2 or 3 days. Which ones are leafy comes from the category, our own assumption.

## Forecasts for the app (`src/make_forecasts.py`)
Writes `results/forecasts.json`, and a copy to `frontend/public/` if that folder exists. Four demo days, each with forecasts for the next 1, 2 and 3 days: 13 June 2023 (normal), 16 June (weekend coming), 18 June (weekend ending), 21 June (Dragon Boat tomorrow). For each vegetable: `on_sale`, `leafy`, `loss_rate_pct`, `plans` (for 1, 2 and 3 days: `forecast_kg`, `extra_share`, `reason`), `next_days` (forecast and real sales per day), `history` (14 days). The app calculates the order, because only the shopkeeper knows the stock left. The reasons are simple rules, not ML.

## Fair testing
Never shuffle. Split by date:

| Part | Dates | Use |
|---|---|---|
| Train | up to 31 Dec 2022 | models learn |
| Validation | 1 Jan to 31 Mar 2023 | choose the best model |
| Test | 1 Apr to 30 Jun 2023 | final score, opened twice, see Models |

- Train on `qty_kg_capped`, measure against `qty_kg`.
- Score with MAE in kg, overall and per vegetable, on the same `in_app` rows for every model.
- Huangbaicai has only 34 usable days in the test period, so its score is less reliable.

## Files still to make
| File | Job |
|---|---|
| `frontend/` | React app |
| `reports/` | HCI report for Mam Natasha, usability test notes |

## The app
- Name: Taza. React with Vite in `frontend/`, no backend. It reads `forecasts.json`. The About page uses `frontend/src/data/about.json`, made by `src/make_about.py`.
- The shopkeeper's stock, own amounts and sent orders are saved in the browser (localStorage).
- The data ends on 30 June 2023, so it is a demo that treats a day in June 2023 as today. Say this in the app.
- Pages: Home, Orders (list, details, change amount), Stock, Check and send (WhatsApp or copy), Sent, About (data and model), Need help?
- Tests: `npm test` in `frontend/`
- The order amount is the biggest thing on screen, with a short reason. The user can change it.
- Works on phones, contrast of at least 4.5:1, never colour alone, keyboard support, labelled inputs, clear saved and error messages

## The project is done when
- Models are compared fairly with the baseline
- Each vegetable gets a sensible order amount
- All pages work on phone and laptop and were tried by 2 or 3 people
- The final report explains choices, results and limits
- Ahmad can explain every step himself

## Start here
The Data Science part, the ML part, the app design and all app pages are done. Next: last checks on phone and keyboard, a test with 2 or 3 people, then the HCI report.

## Commands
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
python src/make_about.py
```
The app: `cd frontend`, then `npm run dev`.
