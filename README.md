# BuySense
## Predicting Online Purchases from Browsing Behavior

[GitHub repository](https://github.com/attacherpeter/BuySense) · [Live model checks](results/PowerBI_checks.csv)

An e-commerce classification project. The unit of analysis is a visit. Of 12,330 visits, 1,908 ended with a purchase (15.47%). Returning visitors generated most purchases, while new visitors had a higher conversion rate. The business question is which audiences and browsing patterns warrant a controlled test.

[Read the report](docs/BuySense.pdf) · [Explore the data](notebooks/01_Explore.ipynb) · [Compare classifiers](notebooks/02_Predict.ipynb) · [Open the Power BI file](dashboard/BuySense.pbix)

![Power BI Desktop export showing all visits](dashboard/Preview.png)

## Reproduce the analysis

Use Python 3.12 in a fresh environment. From this folder, run the following commands.

```sh
python -m pip install -r requirements.txt
python -m pip install jupyterlab
python -m jupyterlab
```

1. Run all cells in 01_Explore. It audits the original file, creates data/sessions.csv and writes the segment comparisons and figures to results/.
2. Run all cells in 02_Predict. It uses seed 42, keeps duplicate predictor profiles together, fits encoders on training data and selects the model and threshold using validation F1. The complete held-out comparison is in [metrics.csv](results/metrics.csv).
3. Open dashboard/BuySense.pbix in Power BI Desktop. Select New under Visitor and check for 1,694 visits, 422 purchases and 24.91% conversion. Clear the filter to restore 12,330 visits. The text marked Full sample stays fixed. The embedded import contains six fields and four DAX measures. To rebuild the file after running the notebooks, install dashboard/requirements.txt and run `python dashboard/build_report.py` from this directory. This replaces the PBIX.
4. [View the full-resolution dashboard](dashboard/Preview.png). This PNG was rendered from the unfiltered PDF exported by Power BI Desktop. All four measures from its live DAX engine matched the session data across [26 groups](results/PowerBI_checks.csv), including every single and combined visitor and day filter.

## Results and limitations

The random forest led on validation F1 and achieved 0.406 test F1 at a 0.22 threshold. It flagged 604 visits, including 200 actual purchases. Predicting no purchases gives 84.55% accuracy yet detects none. The model uses complete session summaries. For live scoring, collect events up to a predefined cutoff and validate chronologically. No order amounts, named channels, dates or customer IDs are available.

## Model diagnostics

[Presentation](docs/BuySense.pptx) · [Confusion matrices](results/confusion_matrices.png) · [Class reports for all three models](results/classification_reports.csv) · [Feature ranking](results/permutation_importance.csv) · [Importance chart](results/permutation_importance.png)

The forest identified 200 of 381 purchases. Its purchase F1 was 0.406, compared with 0.852 for non-purchases. Macro F1 was 0.629 and weighted F1 was 0.783. Logistic regression missed only 93 purchases but flagged 851 visits incorrectly, compared with 404 for the forest.

We shuffled each of 14 inputs five times on the held-out visits, keeping the forest cutoff at 0.22. Month produced the largest mean decrease in purchase F1 (0.0492). Visitor type (0.0335) and time on product pages (0.0329) were close. These results describe model reliance and cannot establish cause.

## Discussion guides

[Team guide in Arabic](docs/BuySense-Team.pdf) · [Khaled: model interpretation](docs/5-Khaled.pdf) · [Ahmed: evaluation](docs/6-Ahmed.pdf)

## Suggested team review

| Part | Review focus | Evidence |
|---|---|---|
| 1 | Business objective, purchase definition and source | Report page 1 |
| 2 | Raw fields, missing values and duplicate profiles | First notebook, quality checks |
| 3 | Segment questions and visual findings | First notebook, charts and CSV tables |
| 4 | Interactive KPIs and filter checks | Power BI report |
| 5 | Data split, feature choices and model training and feature importance | Second notebook, pipelines and permutation analysis |
| 6 | Error costs, metrics and recommendations | Second notebook, test results and report pages 4–6 |

## Source and reuse

Sakar, C. & Kastro, Y. (2018). [Online Shoppers Purchasing Intention Dataset](https://doi.org/10.24432/C5F88Q). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Registered Kaggle listing](https://www.kaggle.com/datasets/henrysue/online-shoppers-intention).

The raw CSV comes from UCI. The prepared version adds month order, day and visitor labels, page and duration groups, a purchase flag and a period label. The dashboard further labels the page groups for sorting.
