# Retail Sales Dashboard

An interactive sales dashboard built with Streamlit and Plotly.

## Live demo

(https://bi-dashboard-fr7jsgtahburf5eas6dcis.streamlit.app)

## Features

- Sidebar filters for date range, product category, gender, and age, with empty-state handling
- KPI cards for revenue, transactions, units sold, average order value, and unique customers
- Interactive Plotly charts: revenue trend, revenue by category, and order value by customer age
- Automated insight callout on the top product category
- Download of the filtered data as CSV

## Dataset

Retail sales dataset (1,000 transactions) from Kaggle, saved as `data/retail_sales_dataset.csv`.

Columns: Transaction ID, Date, Customer ID, Gender, Age, Product Category, Quantity, Price per Unit, Total Amount.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```
├── app.py
├── data/
│   └── retail_sales_dataset.csv
├── requirements.txt
├── .gitignore
└── README.md
```
