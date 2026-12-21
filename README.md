# Retail Customer Analytics

An end-to-end Python portfolio project covering data cleaning, exploratory sales analysis, international market comparison, RFM customer segmentation, and monthly cohort retention.

## What it demonstrates

- Removes duplicate rows, missing customer identifiers, zero/negative prices, canceled invoices and nonpositive quantities.
- Calculates eligible-invoice cancellation rates and order counts by weekday; analyzes monthly revenue.
- Compares non-UK markets using sales and unique-customer counts against 75th-percentile benchmarks.
- Computes recency, frequency and monetary value, assigns quartile scores and customer segments.
- Builds monthly retention matrices with future months left unobserved.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
python -m unittest -v
```

The default input, `data/demo.csv`, is synthetic. The committed demo outputs illustrate the analysis, not real commercial findings.

![Synthetic monthly retention](outputs/retention.png)

![Synthetic sales patterns](outputs/sales_patterns.png)

![Synthetic market comparison](outputs/market_study.png)

## Use an authorized dataset

The expected fields are `InvoiceNumber`, `CustomerId`, `Quantity`, `UnitPrice`, `InvoiceDate`, and `Country`. Additional fields are allowed. CSV and Excel inputs are supported.

```bash
python analysis.py --input data/sales.xlsx --output outputs-private
```

Currency is inherited from the source. RFM uses the day after the final observed purchase as a reference. The segment rules retain the course exercise's quartile direction (low recency, high frequency and high monetary value); tied values may produce uneven quartile groups. Retention means the proportion of each month's first-purchase cohort that returns in a given elapsed month, not consecutive monthly activity.

## Provenance

Adapted from Neda Esfandiari's Quera College Data Analysis with Python coursework (June 2025); subsequently adapted into a standalone portfolio pipeline with refactoring, input validation, documentation and tests. Original course materials, datasets, notebook outputs and individual customer records are not included. Demo data and charts are synthetic. This is an educational project, not production analytics.
