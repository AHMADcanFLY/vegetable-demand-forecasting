# Forecasting Fresh Vegetable Demand with Machine Learning

**Project:** Inventory Demand Forecasting for Fresh Items  
**Submitted by:** 24-CS-405 and 448  
**Submitted to:** Mam Natasha

## 1. Introduction

A shop that sells fresh vegetables must decide every day how much to buy for tomorrow. If it buys too much, food spoils. If it buys too little, customers leave without buying. In this part of the project, a machine learning model predicts tomorrow's sales, and a formula turns that forecast into an order amount.

The main results are:

- The final model, **LightGBM**, has an average error of **3.52 kg** on days it had never seen.
- This is **16% better** than the best simple guess (4.18 kg), and it is better for all 8 vegetables.
- With our safety extra, there was enough to sell in **82%** of the cases, compared with 49% when ordering only the forecast.

## 2. Machine Learning Workflow

The work has two halves. First, we find the best model. Then we use its forecast to calculate an order.

![Figure 1: The steps from the data to the order.](../results/charts/diagrams/1_ml_workflow.png)

*Figure 1: The steps from the data to the order.*

We followed one rule through the whole process: every choice is made on the validation days, and the test days are only used to report the final score.

## 3. Data and Features

The data contains the sales of one supermarket in China from July 2020 to June 2023. The Data Science report explains how it was cleaned. The result is a table in which one row is one vegetable on one day. For each row, the model receives 13 features and learns to predict the quantity sold.

| Group | Features |
| --- | --- |
| Past sales (4) | Yesterday, same day last week, 7-day average, average of the last 4 same weekdays |
| Prices (2) | Last selling price, last buying price |
| Calendar (3) | Weekday, weekend or not, month |
| Festivals (2) | Days until Chinese New Year, days until the next festival |
| Item (2) | Item code, category |

### How the Data is Divided

![Figure 2: From the raw sales to the training, validation and test rows.](../results/charts/diagrams/2_data_division.png)

*Figure 2: From the raw sales to the training, validation and test rows.*

We divided the data by date and did not mix the days. In a real shop, a model must predict days that come after the ones it learned from, so we test it in the same way.

### Why 8 of the 47 Vegetables

The models learn from all 47 items, because more examples help them to learn general habits, such as weekends and festivals. Our app shows 8 of them, and we measure the error on these 8. This was a design decision and not a limit of the model. We wanted an app that is small enough to design, build and test well. The 8 vegetables still represent the shop:

- They make up **47% of all the kg** sold among the 36 items that are sold in kg.
- They come from 5 of the 6 categories. Only mushrooms are missing.
- All 8 are sold in kg. 11 of the 47 items seem to be sold in packs, and mixing two units would confuse the user.
- They include leafy vegetables, which spoil quickly, and stronger ones, such as lotus root.

Section 8 shows that the model works almost equally well for the other items.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Our 8 vegetables gave only 7,259 rows. | Let the models learn from all 47 vegetables, which gives 30,232 usable rows. |
| Some past values are empty, because the item was not stocked on that day. | Filled them with the item's average from the training part. Boosting models such as LightGBM can handle empty values themselves. |
| An item code is a name, not an amount. A model could think that a higher code means more sales. | Marked item codes as categories. |

## 4. Evaluation Method

Our models predict an amount in kg, so this is a **regression** problem. The main measure is the mean absolute error (MAE), the average size of the mistake:

```
MAE = average of | forecast - really sold |
```

We chose MAE because it is easy to understand: an MAE of 3.5 means that the forecast is wrong by 3.5 kg on average. We also report two other measures. **RMSE** gives more weight to big mistakes. **R²** shows how much of the variation in sales the model explains, where 1 is perfect.

Accuracy, precision, recall and F1 are made for yes/no questions, so they cannot measure an error in kg. We use them only for one extra question in section 6: will it be a busy day?

## 5. Baselines

A score means nothing until we know what a simple guess would achieve. We therefore made two baselines that need no machine learning, and measured them on the validation days (January to March 2023).

| Baseline | Guess for tomorrow | Average error |
| --- | --- | --- |
| Same day last week | What was sold 7 days earlier | 7.74 kg |
| **7-day average** | Average of the last 7 days | **6.14 kg** |

The 7-day average is better, because one strange day cannot ruin it. **The score to beat is 6.14 kg.** Both baselines fail around Chinese New Year, because they cannot know that a festival is coming.

## 6. Models and Comparison

We tried seven models, from simple to complex:

| Model | How it learns |
| --- | --- |
| Linear Regression | Gives each feature a weight and adds them up |
| Random Forest | Builds 300 decision trees separately and takes their average |
| Gradient Boosting | Builds trees one after another. Each new tree corrects the mistakes of the ones before it. |
| LightGBM, CatBoost, XGBoost | Newer and faster versions of the same boosting idea |
| Neural network | Two layers of connected units (64 and 32) |

![Figure 3: Average error of every model on the validation days.](../results/charts/models/1_model_errors.png)

*Figure 3: Average error of every model on the validation days.*

All seven models beat both baselines. The boosting models are the best group, and the differences between them are small. The neural network is weaker, probably because it usually needs more data than we have.

| Model | MAE (kg) | RMSE (kg) | R² |
| --- | --- | --- | --- |
| Same day last week | 7.74 | 14.68 | 0.20 |
| 7-day average | 6.14 | 11.24 | 0.53 |
| Linear Regression | 4.93 | 8.78 | 0.71 |
| Neural network | 4.78 | 8.59 | 0.73 |
| Random Forest | 4.61 | 7.86 | 0.77 |
| Gradient Boosting | 4.32 | 7.18 | 0.81 |
| XGBoost | 4.25 | 7.46 | 0.79 |
| **LightGBM (chosen)** | **4.17** | **7.08** | **0.81** |
| CatBoost | 4.13 | 6.71 | 0.83 |

### Overfitting

![Figure 4: Error on the training days and on the validation days.](../results/charts/models/2_training_and_validation.png)

*Figure 4: Error on the training days and on the validation days.*

Random Forest has an error of only 2.07 kg on the training days, but 4.61 kg on new days. It memorised much of the training data, which is called **overfitting**. This is why we never judge a model by its training score. For the other models, the validation error is even lower than the training error, because the training part contains more difficult periods.

### Predicting Busy Days

We also turned the forecasts into a yes/no answer. We call a day busy when a vegetable sells more than its average day in the training part. Only 20% of the validation rows are busy.

| Model | Accuracy | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| Same day last week | 74% | 39% | 51% | 0.44 |
| 7-day average | 81% | 52% | 46% | 0.49 |
| Linear Regression | 85% | 63% | 63% | 0.63 |
| Neural network | 85% | 70% | 46% | 0.56 |
| Random Forest | 87% | 68% | 64% | 0.66 |
| Gradient Boosting | 88% | 69% | 70% | 0.70 |
| XGBoost | 88% | 74% | 59% | 0.65 |
| **LightGBM (chosen)** | **88%** | **74%** | **59%** | **0.66** |
| CatBoost | 88% | 74% | 65% | 0.69 |

Accuracy alone is misleading here: a model that always answers "not busy" would already reach 80%. LightGBM is right in 74% of the cases when it says busy, but it finds only 59% of the busy days, because its forecasts are often a little low. The safety extra in section 10 corrects this.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Random Forest memorised the training data. | Judged every model on the validation days only. |
| The first training was very slow, because the item labels were stored in an unsuitable format. | Changed the format of the label columns. Training all models then took about 30 seconds. |
| With normal settings, the newer models were not better than Gradient Boosting. | Tried other settings on the validation days, mainly asking the models to reduce the MAE directly. |

## 7. Model Selection

One run can be lucky. We therefore trained the models 5 times, each time on a random 80% of the training days, and compared the averages. Before switching to a new model, we required two things: an error at least 0.10 kg lower than Gradient Boosting, and a better result in at least 4 of the 5 runs.

![Figure 5: Five runs for each model. The scale does not start at zero.](../results/charts/models/3_five_runs.png)

*Figure 5: Five runs for each model. The scale does not start at zero.*

LightGBM passed the rule (4.22 kg against 4.37 kg, better in 4 of 5 runs). It was also better in all four quarters of 2022, when we trained it only on the days before each quarter. CatBoost is practically equal: it was slightly better in the single run in section 6 and slightly worse on the average of 5 runs. We chose LightGBM because it had the lowest average and is a much smaller library.

### Testing an Extra Feature

Sales stay high for about a week after Chinese New Year, so we tested a 14th feature: days since New Year. We tested it with Gradient Boosting, our best model at that time. With the same rule, the error fell by only 0.08 kg, and the result was better in 3 of 5 runs. We did not use the feature. The training data has only two New Years, which is too few to learn a clear pattern.

### Which Features Matter

![Figure 6: How much the error grows when one feature is shuffled.](../results/charts/models/6_clue_importance.png)

*Figure 6: How much the error grows when one feature is shuffled.*

We shuffled one feature at a time and measured how much worse the model became. The 7-day average and yesterday's sales matter most, followed by the days until New Year and the weekday. The month adds almost nothing, because the 7-day average already shows whether a vegetable is in season. The other festivals show no effect here, because none of them falls between January and March.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| The extra feature looked useful, but it narrowly failed our rule. | Did not use it. We had set the rule before we saw the result, and we did not change it afterwards. |
| After the first final test, we found that LightGBM was better on the validation days. | Switched to LightGBM before looking at its test score, and decided to keep it whatever that score would be. |

## 8. Final Test

For the final test, the model learned from the training and validation days together (27,630 rows). It then predicted April to June 2023, which gives 671 rows for our 8 vegetables.

| Model | MAE | Share of sales | Better than the 7-day average |
| --- | --- | --- | --- |
| Same day last week | 4.91 kg | 41% | No |
| 7-day average | 4.18 kg | 35% | - |
| Gradient Boosting (first choice) | 3.62 kg | 30% | 13% |
| **LightGBM (final)** | **3.52 kg** | **30%** | **16%** |

LightGBM has an RMSE of 5.00 kg and an R² of 0.62, against 5.78 kg and 0.49 for the 7-day average. **We opened the test part twice**, once for each model we had chosen, and we report both scores.

![Figure 7: Forecast and real sales on the test days.](../results/charts/models/4_forecast_and_sales.png)

*Figure 7: Forecast and real sales on the test days.*

The forecast follows the weekly pattern well, but it does not reach the highest peaks. The test error is lower than the validation error (4.17 kg), but this does not mean that the model improved. The vegetables sold less in these months, and as a share of sales the error is almost the same (30% against 28%).

![Figure 8: Average error for each vegetable on the test days.](../results/charts/models/5_error_by_vegetable.png)

*Figure 8: Average error for each vegetable on the test days.*

The model beats the 7-day average for all 8 vegetables.

### Result for All Items

To check that our 8 vegetables were not simply easy ones, we also measured the same model on every item that was on sale in the test period (38 of the 47):

| Group | Items | Model error | 7-day average | Better by | Share of sales |
| --- | --- | --- | --- | --- | --- |
| Our 8 vegetables | 8 | 3.52 | 4.18 | 16% | 30% |
| The other items | 30 | 3.85 | 4.48 | 14% | 32% |
| **All items** | **38** | **3.75** | **4.39** | **15%** | **31%** |

The improvement is almost the same, so the model could be used for the other items too. The errors of the last two groups mix kg and packs, so the percentages are the fairer comparison. On the validation days, the difference was larger: 32% better for our 8 vegetables and 22% for all items.

## 9. Error Analysis

It is important to know when a model is wrong. We found three situations:

- **Weekends:** the average error is 4.71 kg at weekends and 3.04 kg on weekdays.
- **Festivals:** around Chinese New Year 2023, the validation error was 8.25 kg, against 3.20 kg on other days. The 7-day average had 13.92 kg on the same days, so the model still helps a lot.
- **Sudden peaks:** on some days, sales are far above anything that the features can explain.

### Example: Saturday 17 June 2023

On this day, 7 of the 8 vegetables sold more than the forecast. For four of them, even the full order would not have been enough:

| Vegetable | Forecast | Full order | Really sold |
| --- | --- | --- | --- |
| Zhuyecai | 17.3 kg | 30.8 kg | 34.1 kg |
| Eggplant (2) | 19.1 kg | 28.7 kg | 30.5 kg |
| Broccoli | 16.1 kg | 23.1 kg | 26.8 kg |
| Shanghaiqing | 6.4 kg | 10.9 kg | 12.4 kg |

The model knew that it was a weekend, but nothing in the data pointed to an unusually busy one. The reason could be the weather, an offer or a local event, and none of these is in our data.

The days around 1 May were also too low. On 1 May 2023 the shop sold 107 kg of our vegetables, and the forecast was 70 kg. This is the Labour Day holiday in China, which is not in our list of festivals. Adding it is a clear improvement for the future.

## 10. From Forecast to Order

Ordering exactly the forecast is risky, because sales are higher than the forecast about half of the time. Our app therefore uses this formula:

```
Order = forecast x (1 + safety extra) / (1 - loss rate) - stock left
```

If the result is below zero, the order is 0.

| Part | Meaning | Source |
| --- | --- | --- |
| Forecast | Expected sales tomorrow | LightGBM |
| Safety extra | Protects against a forecast that is too low | The model's past mistakes |
| Loss rate | Share of the vegetable that spoils | The dataset |
| Stock left | What the shop still has | Typed in by the shopkeeper |

Machine learning is used only for the forecast. The rest is simple arithmetic, so the shopkeeper can follow every step.

### The Safety Extra

We collected the model's mistakes over five quarters, from January 2022 to March 2023. Each quarter was predicted by a model that knew only the days before it. For each vegetable, we chose the extra that would have been enough in 8 of 10 cases. We used a percentage instead of a fixed number of kg, because sales change a lot with the season.

| Vegetable | Safety extra | Loss rate | Order for a forecast of 10 kg and 2 kg left |
| --- | --- | --- | --- |
| Zhuyecai | 54% | 13.6% | 15.8 kg |
| Amaranth | 50% | 18.5% | 16.5 kg |
| Huangbaicai (2) | 47% | 15.6% | 15.4 kg |
| Shanghaiqing | 46% | 14.4% | 15.1 kg |
| Eggplant (2) | 41% | 6.1% | 13.0 kg |
| Net Lotus Root (1) | 39% | 5.5% | 12.7 kg |
| Wuhu Green Pepper (1) | 31% | 5.7% | 11.9 kg |
| Broccoli | 30% | 9.3% | 12.3 kg |

### Example

The forecast for broccoli is 12 kg, and the shop has 5 kg left:

1. Add the safety extra: 12 x 1.30 = 15.6 kg
2. Allow for loss: 15.6 / (1 - 0.0926) = 17.2 kg
3. Subtract the stock: 17.2 - 5 = **12.2 kg to order**

### Result on the Test Days

![Figure 9: Share of days with enough to sell, before the loss correction.](../results/charts/models/7_enough_to_sell.png)

*Figure 9: Share of days with enough to sell, before the loss correction.*

| Method | Enough to sell | Short on average | Left over on average |
| --- | --- | --- | --- |
| Forecast only | 49% | 1.94 kg | 1.58 kg |
| **Forecast + safety extra** | **82%** | **0.56 kg** | **4.73 kg** |

The goal of 80% is reached overall. The price is more stock left over, but much of it can be sold the next day, and it is subtracted from the next order.

### Buying for 2 or 3 Days

A shopkeeper does not always go to the market every day. We therefore trained the same kind of model for the second and the third day ahead. These models use only what is known 2 or 3 days earlier. The forecast for 3 days is the sum of the three days, and each number of days has its own safety extra.

The table shows the test days. The errors are given as a share of the total sales:

| Buying for | Sold on average | Model error | 7-day average x days | Enough with the extra |
| --- | --- | --- | --- | --- |
| 1 day | 11.9 kg | 30% | 35% | 82% |
| 2 days | 23.8 kg | 25% | 29% | 81% |
| 3 days | 35.7 kg | 23% | 26% | 82% |

The share falls because a day that is too high and a day that is too low partly cancel out. The model also worked for 7 days on the validation data, but we limited the app to 3 days. Leafy vegetables spoil quickly, and our data has no shelf life. The app therefore warns the user when he buys leafy vegetables for more than one day.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| The model's forecasts are too low about half of the time. | Added a safety extra, calculated for each vegetable. |
| Mistakes from January to March alone would give summer vegetables a wrong extra. | Used the mistakes of five quarters, which cover all seasons. |

## 11. Limitations and Future Work

- Three vegetables stay below the goal of 80%: lotus root (70%), eggplant (74%) and Shanghaiqing (74%).
- The loss correction could not be tested, because the data has no daily waste. For 2 or 3 days, the real loss may be higher than the loss rate we use.
- We cannot see when an item sold out, so real demand may be higher than recorded sales.
- The test part was opened twice, and the settings of the newer models were chosen by trying only a few.
- The data is from one shop in China. For a shop in Pakistan, the model must be trained again with local sales and festivals.

In the future, we would add Labour Day and the weather as features, test the days since New Year again with more years of data, and check the model on new sales that nobody has seen.

## 12. Conclusion

We compared two simple guesses and seven machine learning models. LightGBM was chosen on the validation days with a rule set in advance, and it reached an average error of 3.52 kg on the test days, 16% better than the best simple guess. The most useful information was what had been sold in the last few days.

A forecast alone is not enough for a shop. We therefore add a safety extra, which gave enough to sell in 82% of the cases, and a correction for the share that spoils. The next part of the project shows these orders to the shopkeeper in a simple app.
