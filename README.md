# Zippto Night Owl — Business Analytics

## Project Overview

An end-to-end data analytics project developed for
India AI Open 2026, Round 2 — Data Analyst.

The project evaluates the financial sustainability,
customer behaviour and operational performance of
late-night quick-commerce delivery.

## Business Objective

Determine whether Zippto should expand, modify or
restrict its night delivery operations based on
profitability, customer demand and experiment results.

## Key Findings

- Analysed 340,249 raw order records.
- Identified 316,981 delivered orders after cleaning.
- Examined 173,726 post-launch delivered orders.
- Night orders accounted for 16.89% of post-launch demand.
- Night contribution margin was negative at INR 21.52 per order.
- Night customer repeat rate was 85.72%.
- Free delivery increased night orders per assigned user by 14.85%.
- Free delivery reduced contribution per assigned user by INR 19.17.

## Tools and Technologies

- Python
- Jupyter Notebook
- Pandas and NumPy
- SciPy
- Matplotlib and Seaborn
- Plotly
- Streamlit
- Git and GitHub

## Project Features

- Data cleaning and quality validation
- Financial and operational analysis
- City and hour-band profitability
- Answers to all 12 business questions
- A/B testing and confidence intervals
- Interactive dashboard with filters and drill-down
- Customer behaviour analysis
- Four-week demand forecasting
- Rule-based natural-language business queries

## Run the Dashboard Locally

Install dependencies:

    pip install -r requirements.txt

Launch the application:

    python -m streamlit run app.py

## Project Deliverables

- Zippto_Night_Owl_Analysis.ipynb
- app.py
- dashboard_data/
- business_answers.csv
- Zippto_Night_Owl_Final_Report.pdf
- Zippto_CFO_Memo.pdf
- Zippto_AI_Judgment.pdf
- DATASET_README.md

## Business Recommendation

Continue night delivery as a controlled, city-specific
pilot rather than expanding immediately. Prioritise
operational efficiency and targeted incentives.

## Limitations and AI Transparency

The analysis uses the supplied challenge dataset and
cost assumptions. Forecasts are conditional on similar
operating conditions. The natural-language query
feature is rule-based.

AI assistance was used for development, debugging
and documentation, with validation against notebook
outputs.

## Author

Bhoomi Sail

Computer Engineering | Data Analytics


## Dataset Access

The original dataset was supplied by India AI Open.
To reproduce the notebook, obtain the original dataset
from the challenge portal and place the extracted
files in the project directory.

Dashboard-ready analytical data is included separately
in dashboard_data/.
