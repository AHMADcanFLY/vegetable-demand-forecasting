# Fresh vegetable demand forecasting

Predicts daily sales of 8 vegetables and suggests how much to order. The models learn from 47 items.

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
```

| Script | What it makes |
|---|---|
| `clean_data.py` | Clean table and 6 cleaning charts |
| `pattern_charts.py` | 6 pattern charts and the key numbers |
| `season_groups.py` | Items grouped by season |
| `check_gap_rule.py` | Test of our 3-day rule |
| `check_weekends.py` | Test of the weekend effect |
| `build_features.py` | Clues for the models |

The full explanation is in `docs/Project_Documentation.md`, and the report is in `reports/`.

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
