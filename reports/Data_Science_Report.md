# Understanding, Cleaning and Studying Vegetable Sales Data

**Project:** Inventory Demand Forecasting for Fresh Items  
**Submitted by:** 24-CS-405 and 448  
**Submitted to:** Mam Tayabah

## 1. Introduction

Fresh vegetables spoil quickly. If a shop orders too much, it throws food away. If it orders too little, customers leave without buying. Our project predicts how much of each vegetable will sell tomorrow and suggests how much to order.

This report covers the Data Science part of the project: understanding the data, cleaning it, finding patterns and testing them. The forecasting models come after this part. The main results are:

- 681,080 single sales became a clean daily table with **30,232 usable rows** for 47 vegetables.
- Weekends sell about **42% more** than weekdays, and a test shows that this is not luck.
- Sales reach almost **6 times normal** two days before Chinese New Year.
- Every vegetable has its own season, so one rule cannot fit all of them.

## 2. Data Overview

We used the Supermarket Sales Data from Kaggle. It contains the vegetable sales of one supermarket in China from 1 July 2020 to 30 June 2023. The information is divided into four files:

| File | Content | Size |
| --- | --- | --- |
| annex1.csv | Item names and categories | 251 items, 6 categories |
| annex2.csv | Every sale and return | 878,503 records |
| annex3.csv | Price the shop paid each day | 55,982 prices |
| annex4.csv | Usual share of each item that is lost | 251 items |

The item code connects all four files, like a key in a database. The buying prices also need the date, because they change from day to day. In the sales file, one row is one sale at the counter and not one day, which is important for the cleaning step.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Our first choice, the Favorita dataset, could not be downloaded. Kaggle asked for account verification, and the other available copy had no single items. | We chose the Supermarket Sales Data, which has separate vegetables and three full years. |
| Creating our own data was possible, but a model would only learn the rules we had written. | We used real sales only. |

## 3. Data Quality Assessment

At first the data looked clean, because the sales file has no blank cells and no repeated rows. When we looked closer, we saw that the problems were in the **meaning** of the rows. For example, 461 returns were saved as negative sales, and some buying prices were as low as 0.01 RMB per kg.

The items were also very different from each other. Of the 251 listed items, only 246 were ever sold, and 87 of those were sold on fewer than 30 days. Some items disappeared for weeks, and on 10 days the shop had no sales at all. We also found a few very large sales, up to 160 in a single sale, and 98 items that seem to be counted in packs instead of kg.

### Missing Information

Some facts that matter for ordering are not in the data:

- **Stock level:** we cannot see when an item sold out.
- **Shelf life:** we do not know how long an item stays fresh.
- **Daily waste:** there is only one fixed loss rate for each item.
- **Festivals:** they are not marked.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Festival days are not marked in the data. | We added the dates of Chinese New Year, Mid-Autumn, National Day and Dragon Boat ourselves. |
| Sell-outs cannot be seen. | This cannot be solved with this data. We state it as a limit, because real demand may be higher than recorded sales. |

## 4. Data Cleaning

We followed one rule: **fix mistakes, but keep real behaviour**. A price of 0.01 RMB is a mistake, so we corrected it. A rush before a festival is unusual but real, so we kept it.

### Selecting the Items

![Figure 1: Days sold for each of the 246 items. Blue items were kept.](../results/charts/cleaning/1_items_kept.png)

*Figure 1: Days sold for each of the 246 items. Blue items were kept.*

A model cannot learn from an item that was sold on only a few days. We kept the 47 items sold on at least 365 days. Together they hold 78% of all sales records. The models learn from all 47, and our app shows 8 of them.

### Creating Daily Totals

![Figure 2: One week of broccoli. 315 single sales become 7 daily totals.](../results/charts/cleaning/2_sales_to_daily.png)

*Figure 2: One week of broccoli. 315 single sales become 7 daily totals.*

A shop orders for a whole day and not for one customer, so we added up the sales of each item for each day. Returns were subtracted in the same step. The total quantity of the 47 items is exactly the same before and after, so nothing was lost.

### Handling Days Without Sales

![Figure 3: Share of open days in each month on which the vegetable was sold. Pale means rarely or never sold.](../results/charts/cleaning/4_stock_calendar.png)

*Figure 3: Share of open days in each month on which the vegetable was sold. Pale means rarely or never sold.*

This was the hardest problem, because the data does not say why an item has no sales on a day. We treat a gap of up to 3 open days as zero sales. A longer gap means the item was not stocked, so we skip those days. This limit is our assumption, and we test it in section 7.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| One row was one sale, not one day. | Added up the sales, so one row is one item on one day. |
| Returns were negative sales (356 in our 47 items). | Subtracted them from the day's total. |
| 199 items were rarely sold. | Left them out and kept the 47 items sold on at least 365 days. |
| Some items had days with no record. | Short gap = zero sales. Long gap = not stocked. |
| The shop was closed on 10 days. | Marked them as closed, not as zero demand. |
| A few single sales were very large. | Limited them in a separate column. This changed 56 item-days, and the original values are kept. |
| 109 buying prices were below 0.5 RMB per kg. | Replaced each one with the item's last normal price. |
| Our first price rule also removed real winter prices. | Checked which prices it had replaced, then changed to the simple 0.5 limit. |
| The large sales file ran out of memory on our laptop. | Read the file in small parts. |

## 5. Pattern Analysis

### Weekly Pattern

![Figure 4: Average sales on each day of the week. 100 is a usual day.](../results/charts/patterns/2_weekdays.png)

*Figure 4: Average sales on each day of the week. 100 is a usual day.*

Saturday and Sunday are far above the other days, while the five weekdays are close to each other. All 8 vegetables show this pattern, with increases from 36% to 50%.

### Seasonal Pattern

![Figure 5: Average kg per day in each month. The best month is blue.](../results/charts/patterns/3_seasons.png)

*Figure 5: Average kg per day in each month. The best month is blue.*

The vegetables do not follow the same calendar. Lotus root is best in October (44 kg a day) and lowest in June (5 kg). Zhuyecai is the opposite: it is best in June (20 kg) and lowest in November (less than 1 kg). A model therefore needs both the month and the item.

### Effect of Past Sales

![Figure 6: Link between today's sales and earlier days. 1 would be a perfect link.](../results/charts/patterns/6_past_sales.png)

*Figure 6: Link between today's sales and earlier days. 1 would be a perfect link.*

Yesterday has the strongest link with today (0.63). The link becomes weaker after that, but rises again at 7 days (0.48), because the same weekday behaves in a similar way.

### Trend and Price

Sales do not steadily grow or fall over the three years. Price has only a small effect once we compare days inside the same month.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Price first looked very important for some vegetables. | Compared days inside the same month. Most of the effect came from the season, not the price. |
| Late November 2022 looks unusual, and the cause is unknown. | Kept the days in the clean table, but the models will not learn from 19 November to 5 December 2022. |
| Our first charts showed only one example item. | Replaced them with charts that use all the data. |

## 6. Festival Analysis

![Figure 7: Sales around Chinese New Year compared with a normal day.](../results/charts/patterns/4_new_year.png)

*Figure 7: Sales around Chinese New Year compared with a normal day.*

Chinese New Year has the strongest effect in the whole dataset. Sales rise for three days, the shop closes on the day before the festival, and sales stay above normal for about a week after it. The other festivals have a smaller effect on the day itself:

| Festival | Average | Single years |
| --- | --- | --- |
| Chinese New Year, 2 days before | 5.7 times normal | 2021: 8.5, 2022: 4.0, 2023: 4.8 |
| Mid-Autumn | 1.7 times normal | 2020: 1.8, 2021: 2.0, 2022: 1.4 |
| National Day | 1.7 times normal | 2020: 1.8, 2021: 2.4, 2022: 1.1 |
| Dragon Boat | 1.6 times normal | 2021: 1.5, 2022: 1.8, 2023: 1.5 |
| Christmas | No clear effect | - |

The effect changes a lot from year to year, so these averages are only a guide. In 2020, Mid-Autumn and National Day fell on the same day, so we cannot separate them for that year.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Chinese New Year falls on a different date every year, so the month cannot show it. | Built a countdown: the number of days until the festival. |
| Festival sales look like errors because they are so high. | Kept them, because they are real demand. |
| The data has only three New Years. | This cannot be solved. We state that the exact size is uncertain. |

## 7. Testing and Validation

A pattern in a chart can be an accident, and a cleaning rule can be a bad guess. We therefore ran three tests.

### Test 1: The 3-Day Rule

We cleaned the data with four different limits and trained the same simple model each time. The table shows the average error for our 8 vegetables from January to March 2023:

| Limit | Days set to zero | Average error |
| --- | --- | --- |
| 1 day | 744 | 4.32 kg |
| **3 days (ours)** | **1,341** | **4.31 kg** |
| 5 days | 1,733 | 4.43 kg |
| 7 days | 2,084 | 4.44 kg |

The results are almost the same, so the exact limit hardly matters, and we kept 3 days. The test shows which limit predicts well, not which one is true.

### Test 2: The Weekend Effect

![Figure 8: The weekend effect after mixing up the days 10,000 times, compared with our real result.](../results/charts/patterns/8_weekend_check.png)

*Figure 8: The weekend effect after mixing up the days 10,000 times, compared with our real result.*

If weekends were not special, it would not matter which two days we call the weekend. So we mixed up the days inside each week 10,000 times and measured the effect again. The best result by luck was about 10%, while our real result is 42%. Luck never reached it (p = 0.0001). The effect is real, although the test does not explain why it happens.

### Test 3: Seasonal Groups

![Figure 9: The 47 items in three groups, by the shape of their year.](../results/charts/patterns/7_season_groups.png)

*Figure 9: The 47 items in three groups, by the shape of their year.*

We used k-means clustering to put items with a similar yearly shape together. It found 7 summer items, 31 all-year items and 9 winter items. The groups are not sharply separate, because the score is only 0.29, where 1 is best. We use them to understand the data and not as a clue for the model.

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| Our first weekend test said that weekends sell 43% less. | It did not match our chart. We found a calculation mistake and corrected it, and the result now matches. |
| Two groups scored slightly higher than three (0.31 against 0.29). | Left some items out and grouped again. Three groups stayed more stable (0.78 against 0.53), so we chose three. |

## 8. Feature Engineering

A feature is a clue that the model receives. We turned the patterns above into 13 features:

| Group | Features |
| --- | --- |
| Past sales | Yesterday, same day last week, 7-day average, average of the last 4 same weekdays |
| Price | Last selling price, last buying price |
| Calendar | Weekday, weekend or not, month |
| Festivals | Days until New Year, days until the next festival |
| Item | Item code, category |

We divided the data by time and did not mix the days. A model is therefore always checked on days that come after the days it learned from:

![Figure 10: How the raw data is divided, from single sales to the final parts.](../results/charts/diagrams/2_data_division.png)

*Figure 10: How the raw data is divided, from single sales to the final parts.*

| Part | Dates | Rows | Use |
| --- | --- | --- | --- |
| Training | Up to 31 December 2022 | 25,362 | The model learns |
| Validation | January to March 2023 | 2,268 | Choose the best model |
| Test | April to June 2023 | 2,329 | Final score |
| Left out | 19 Nov to 5 Dec 2022 | 273 | Not used |

### Problems and Solutions

| Problem | Solution |
| --- | --- |
| A 14th feature, the days since New Year, was meant to show that sales stay high after the festival. | Tested it with a model. The error fell by only 0.08 kg, less than the 0.10 kg we had required, so we did not use it. |
| Our 8 vegetables gave only 7,259 rows. | Let the models learn from all 47 items, which gives 30,232 rows. |
| A feature could show the model the future by mistake. | Used only what the shop knows before the day begins. To test this, we changed all later sales and prices on 5 dates, and no feature changed. |
| We planned a feature that marks late November 2022, but no shop could know it in advance. | Removed the feature and left those days out of training. |

## 9. Limitations

- We cannot see when an item sold out, so real demand may be higher than the sales we see.
- The 3-day rule is an assumption. It hardly affects the error, but we cannot prove it.
- Only two Chinese New Years are in the training part, so that rush is hard to learn.
- The data is from one shop in China. The method can be reused in Pakistan, but the numbers cannot.

## 10. Conclusion

We started with 878,503 raw records and ended with a clean daily table, a clear picture of how demand behaves, and 13 features for the models. The strongest patterns are recent sales, weekends, seasons and festivals. We tested the weekend effect and our main cleaning assumption instead of trusting them.

In the next part, the Machine Learning report uses these features to train forecasting models and compares them with simple guesses.
