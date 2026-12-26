# Fresh vegetable demand forecasting

Predicts daily sales of 8 vegetables and suggests how much to order. The models learn from 47 items.

**Result:** LightGBM has an average error of 3.52 kg on days it had never seen, 16% better than the best simple guess. With the safety extra, there was enough to sell in 82% of the cases.

## Setup

1. Install Python 3.13, the version we used. The library versions in `requirements.txt` need 3.12 or newer.
2. Put `annex1.csv` to `annex4.csv` in `data/raw/`.
3. Run these from the project folder:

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

Then start the app (needs Node.js 24):

```
cd frontend
npm install
npm run dev
```

| Script | What it makes |
|---|---|
| `clean_data.py` | Clean table and 6 cleaning charts |
| `pattern_charts.py` | 6 pattern charts and the key numbers |
| `season_groups.py` | Items grouped by season |
| `check_gap_rule.py` | Test of our 3-day rule |
| `check_weekends.py` | Test of the weekend effect |
| `build_features.py` | Clues for the models |
| `check_extra_clue.py` | Test of a 14th clue, which we did not use |
| `train_models.py` | 2 simple guesses and 4 models |
| `try_more_models.py` | CatBoost, XGBoost and a neural network |
| `evaluate_models.py` | All measures for all models |
| `final_test.py` | Final score on new days |
| `order_logic.py` | Safety extra and order amount |
| `multi_day.py` | Forecasts for buying 2 or 3 days at once |
| `model_charts.py`, `diagrams.py` | 8 charts and 2 diagrams |
| `make_forecasts.py` | The forecasts for the app |
| `make_about.py` | The numbers for the About page of the app |

## Order formula

`order = forecast x (1 + safety extra) / (1 - loss rate) - stock left`, never below 0

The full explanation is in `docs/Project_Documentation.md`, and the reports are in `reports/`.

## Cleaning rules

| Rule | Setting in `src/config.py` |
|---|---|
| Items sold on fewer than 365 days are left out | `MIN_DAYS_SOLD` |
| Gaps of up to 3 open days count as zero sales, longer gaps as not stocked | `MAX_ZERO_GAP` |
| A single sale over 4 times the item's normal maximum is limited | `BULK_FACTOR` |
| A buying price below 0.5 RMB/kg is replaced by the last normal price | `MIN_BUYING_PRICE` |

Normal maximum means the 99th percentile of the item's single sales.

## Data source

Supermarket Sales Data, Kaggle: https://www.kaggle.com/datasets/yapwh1208/supermarket-sales-data
