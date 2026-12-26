
# InvoiceIQ – Dashboard Integration

## Overview
InvoiceIQ is an Accounts Receivable (AR) Prediction System built using Machine Learning, FastAPI, and Streamlit.

It helps analyze invoice payment behavior, predict payment time, identify customer risk, forecast expected collections, and explain model predictions.

## Dashboard Pages
1. Executive Dashboard
2. Invoice Prediction
3. Customer Risk Analysis
4. Cash Flow Forecasting
5. Explainable AI

## Technologies Used
- Python
- Pandas
- Scikit-learn
- Streamlit
- FastAPI
- SHAP
- Requests

## Project Structure
```text
Task_8_Dashboard_Integration/
├── app.py
├── requirements.txt
├── README.md
└── data/
    ├── week6_kpi_summary.csv
    ├── customer_risk_table.csv
    ├── cash_flow_forecast.csv
    └── best_worst_case_forecast.csv
```

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the FastAPI server
Navigate to the Week 7 project folder and run:
```bash
uvicorn app.main:app --reload
```

### 3. Start the Streamlit dashboard
Navigate to the Week 8 project folder and run:
```bash
streamlit run app.py
```

## API Connection
The Streamlit dashboard communicates with FastAPI through HTTP requests.

API URL:
`http://127.0.0.1:8000`

## Important Note
The cash flow figures are expected collections, not guaranteed payments. Customer risk metrics are based on customer-currency records.
