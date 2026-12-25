from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
FEATURES = ROOT / "data" / "features"
RESULTS = ROOT / "results"
CHARTS = RESULTS / "charts" / "cleaning"
PATTERNS = RESULTS / "charts" / "patterns"

APP_ITEMS = {
    102900005116714: "Broccoli",
    102900005116899: "Net Lotus Root (1)",
    102900005116257: "Eggplant (2)",
    102900011016701: "Wuhu Green Pepper (1)",
    102900005115823: "Shanghaiqing",
    102900005115786: "Zhuyecai",
    102900005115762: "Amaranth",
    102900051010455: "Huangbaicai (2)",
}

MIN_DAYS_SOLD = 365
MAX_ZERO_GAP = 3
BULK_FACTOR = 4
MIN_BUYING_PRICE = 0.5

NEW_YEAR = ["2021-02-12", "2022-02-01", "2023-01-22", "2024-02-10"]
FESTIVALS = {
    "Mid-Autumn": ["2020-10-01", "2021-09-21", "2022-09-10", "2023-09-29"],
    "National Day": ["2020-10-01", "2021-10-01", "2022-10-01", "2023-10-01"],
    "Dragon Boat": ["2021-06-14", "2022-06-03", "2023-06-22"],
}
OTHER_FESTIVALS = sorted({day for days in FESTIVALS.values() for day in days})
FAR_AWAY = 15
UNUSUAL_DAYS = ("2022-11-19", "2022-12-05")
TRAIN_END = "2022-12-31"
VALIDATION_END = "2023-03-31"
