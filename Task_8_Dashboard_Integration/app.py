
import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="InvoiceIQ",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

@st.cache_data
def load_kpi_data():
    return pd.read_csv("data/week6_kpi_summary.csv")
@st.cache_data
def load_customer_risk_data():
    return pd.read_csv("data/customer_risk_table.csv")
@st.cache_data
def load_cash_flow_data():
    return pd.read_csv("data/cash_flow_forecast.csv")

df = load_kpi_data()
risk_df = load_customer_risk_data()
cashflow_df = load_cash_flow_data()

st.title("📊 InvoiceIQ")
st.write("Accounts Receivable Prediction System")

page = st.sidebar.radio(
    "Navigation",
[
    "Executive Dashboard",
    "Invoice Prediction",
    "Customer Risk Analysis",
    "Cash Flow Forecasting",
    "Explainable AI"

])



# PAGE 1: EXECUTIVE DASHBOARD
if page == "Executive Dashboard":

    st.header("Executive Dashboard")
    st.write("Overview of expected collections and customer risk.")

    try:
        with st.spinner("Loading dashboard data from API..."):

            cashflow_response = requests.get(
                f"{API_URL}/cashflow",
                timeout=30
            )

            risk_response = requests.get(
                f"{API_URL}/customers/risk",
                params={"skip": 0, "limit": 500},
                timeout=30
            )

            summary_response = requests.get(
                f"{API_URL}/customers/risk/summary",
                timeout=30
            )

        if (
            cashflow_response.status_code == 200
            and risk_response.status_code == 200
            and summary_response.status_code == 200
        ):

            dashboard_df = pd.DataFrame(cashflow_response.json())
            dashboard_risk_df = pd.DataFrame(risk_response.json())
            risk_summary = summary_response.json()

            if dashboard_df.empty or dashboard_risk_df.empty:
                st.warning("Dashboard data is currently unavailable.")

            else:
                st.success("Dashboard data loaded successfully from FastAPI!")

                currency = st.selectbox(
                    "Select Currency",
                    sorted(dashboard_df["currency"].unique()),
                    key="dashboard_currency"
                )

                selected_data = dashboard_df[
                    dashboard_df["currency"] == currency
                ].iloc[0]

                high_risk_count = risk_summary["high_risk"]
                total_records = risk_summary["total_records"]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "30-Day Expected Collections",
                    f'{selected_data["30_day_amount"]:,.2f} {currency}'
                )

                col2.metric(
                    "90-Day Expected Collections",
                    f'{selected_data["90_day_amount"]:,.2f} {currency}'
                )

                col3.metric(
                    "High-Risk Records (All Data)",
                    f"{high_risk_count:,}"
                )

                st.caption(
                    f"High-risk count is based on all "
                    f"{total_records:,} customer-currency records."
                )

                st.divider()

                st.subheader("Expected Collections by Currency")

                chart_data = dashboard_df.set_index("currency")[
                    ["30_day_amount", "90_day_amount"]
                ]

                st.bar_chart(chart_data)

                with st.expander("View Live Cash Flow Data"):
                    st.dataframe(
                        dashboard_df,
                        use_container_width=True
                    )

                with st.expander("View Loaded Customer Risk Data"):
                    st.dataframe(
                        dashboard_risk_df,
                        use_container_width=True
                    )

        else:
            st.error(
                "Could not load dashboard data. "
                f"Cash Flow API: {cashflow_response.status_code}, "
                f"Customer Risk API: {risk_response.status_code}, "
                f"Risk Summary API: {summary_response.status_code}"
            )

    except requests.exceptions.RequestException as error:
        st.error(f"Could not connect to FastAPI: {error}")



# PAGE 2: INVOICE PREDICTION
elif page == "Invoice Prediction":

    st.header("Invoice Payment Prediction")

    st.write(
        "Enter an Invoice ID to predict its payment time."
    )

    invoice_id = st.text_input(
        "Enter Invoice ID",
        placeholder="Example: 2500001"
    )

    if st.button("Predict Payment Time"):

        if not invoice_id.strip():
            st.warning("Please enter an Invoice ID.")

        else:
            try:
                response = requests.get(
                    f"{API_URL}/invoice/{invoice_id.strip()}",
                    timeout=30
                )

                if response.status_code == 200:

                    result = response.json()

                    st.success("Prediction generated successfully!")

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Predicted Days to Pay",
                        f'{result["predicted_days_to_pay"]} days'
                    )

                    col2.metric(
                        "Expected Payment Date",
                        result["expected_payment_date"]
                    )

                    st.write("Invoice ID:", result["invoice_id"])

                else:
                    st.error(
                        f"API returned an error: {response.status_code}"
                    )

            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to FastAPI. "
                    "Please make sure the API server is running."
                )

            except requests.exceptions.Timeout:
                st.error("The API took too long to respond. Try again.")

            except requests.exceptions.RequestException as error:
                st.error(f"Request failed: {error}")

            except (KeyError, ValueError):
                st.error("The API returned an unexpected response.")


# PAGE 3: CUSTOMER RISK ANALYSIS
elif page == "Customer Risk Analysis":

    st.header("Customer Risk Analysis")
    st.write("Analyze customer risk scores and outstanding amounts.")

    page_number = st.number_input(
        "Select Data Page",
        min_value=1,
        value=1,
        step=1
    )

    limit = 500
    skip = (page_number - 1) * limit

    try:
        with st.spinner("Loading customer risk data from API..."):

            response = requests.get(
                f"{API_URL}/customers/risk",
                params={"skip": skip, "limit": limit},
                timeout=30
            )

        if response.status_code == 200:

            risk_data = response.json()
            api_risk_df = pd.DataFrame(risk_data)

            if api_risk_df.empty:
                st.warning("No more customer records available.")

            else:
                st.success("Customer risk data loaded successfully!")

                st.caption(
                    f"Showing records {skip + 1} to "
                    f"{skip + len(api_risk_df)}"
                )

                currency = st.selectbox(
                    "Select Currency",
                    sorted(api_risk_df["currency"].unique()),
                    key="risk_currency"
                )

                filtered_df = api_risk_df[
                    api_risk_df["currency"] == currency
                ]

                st.metric(
                    "Customers in Current Page",
                    len(filtered_df)
                )

                low_count = (
                    filtered_df["risk_category"] == "LOW"
                ).sum()

                medium_count = (
                    filtered_df["risk_category"] == "MEDIUM"
                ).sum()

                high_count = (
                    filtered_df["risk_category"] == "HIGH"
                ).sum()

                col1, col2, col3 = st.columns(3)

                col1.metric("Low Risk", low_count)
                col2.metric("Medium Risk", medium_count)
                col3.metric("High Risk", high_count)

                st.subheader("Customer Risk Details")

                st.dataframe(
                    filtered_df[
                        [
                            "customer_id",
                            "customer_name",
                            "currency",
                            "unpaid_invoices",
                            "outstanding",
                            "risk_score",
                            "risk_category",
                            "average_days_to_pay",
                            "late_payment_percentage"
                        ]
                    ],
                    use_container_width=True
                )

                st.info(
                    "Late payment percentages are zero in this dataset "
                    "due to limitations in historical payment data."
                )

        else:
            st.error(
                f"API returned an error: {response.status_code}"
            )

    except requests.exceptions.RequestException as error:
        st.error(f"Could not connect to FastAPI: {error}")


# PAGE 4: CASH FLOW FORECASTING
elif page == "Cash Flow Forecasting":

    st.header("Cash Flow Forecasting")

    st.write(
        "View expected collections over the next 30, 60 and 90 days."
    )

    try:
        with st.spinner("Loading cash flow forecast from API..."):

            response = requests.get(
                f"{API_URL}/cashflow",
                timeout=30
            )

        if response.status_code == 200:

            cashflow_data = response.json()
            api_cashflow_df = pd.DataFrame(cashflow_data)

            if api_cashflow_df.empty:
                st.warning("No cash flow forecast data available.")

            else:
                st.success("Cash flow forecast loaded successfully!")

                currency = st.selectbox(
                    "Select Currency",
                    sorted(api_cashflow_df["currency"].unique()),
                    key="cashflow_currency"
                )

                selected_forecast = api_cashflow_df[
                    api_cashflow_df["currency"] == currency
                ].iloc[0]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "30-Day Forecast",
                    f'{selected_forecast["30_day_amount"]:,.2f} {currency}'
                )

                col2.metric(
                    "60-Day Forecast",
                    f'{selected_forecast["60_day_amount"]:,.2f} {currency}'
                )

                col3.metric(
                    "90-Day Forecast",
                    f'{selected_forecast["90_day_amount"]:,.2f} {currency}'
                )

                st.subheader("Cash Flow Forecast Comparison")

                chart_data = pd.DataFrame({
                    "Days": ["30 Days", "60 Days", "90 Days"],
                    "Expected Collections": [
                        selected_forecast["30_day_amount"],
                        selected_forecast["60_day_amount"],
                        selected_forecast["90_day_amount"]
                    ]
                })

                st.bar_chart(
                    chart_data.set_index("Days")
                )

                st.subheader("Complete Forecast Data")

                st.dataframe(
                    api_cashflow_df,
                    use_container_width=True
                )

                st.caption(
                    "Forecast values are cumulative expected collections, "
                    "not guaranteed payments."
                )

        else:
            st.error(
                f"API returned an error: {response.status_code}"
            )

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to FastAPI. "
            "Please make sure the API server is running."
        )

    except requests.exceptions.Timeout:
        st.error("The API took too long to respond. Try again.")

    except requests.exceptions.RequestException as error:
        st.error(f"Request failed: {error}")


# PAGE 5: EXPLAINABLE AI
elif page == "Explainable AI":
    st.header("Explainable AI")
    st.write("Understand which factors influence invoice payment predictions.")

    invoice_id = st.text_input(
        "Enter Invoice ID for Explanation",
        placeholder="Example: 2500001",
        key="explain_invoice_id"
    )

    if st.button("Generate Explanation"):
        if not invoice_id.strip():
            st.warning("Please enter an Invoice ID.")
        else:
            try:
                response = requests.get(
                    f"{API_URL}/explain/{invoice_id.strip()}",
                    timeout=30
                )

                if response.status_code == 200:
                    result = response.json()

                    st.success("Explanation generated successfully!")

                    st.write("Invoice ID:", result["invoice_id"])
                    st.write("Prediction Target:", result["prediction_target"])

                    explanation_df = pd.DataFrame(result["explanation"])

                    st.subheader("Feature Impact Analysis")
                    st.dataframe(explanation_df, use_container_width=True)

                    st.subheader("Impact Visualization")
                    chart_data = explanation_df.set_index("feature")["impact"]
                    st.bar_chart(chart_data)
                    st.info(
    """
    **How to read this chart:**

    - Positive impact: Increases the predicted payment time.
    - Negative impact: Decreases the predicted payment time.
    - Larger absolute impact: Stronger influence on the prediction.

    These impacts explain this individual invoice, not every invoice.
    """
)

                else:
                    st.error(f"API returned an error: {response.status_code}")

            except requests.exceptions.RequestException as error:
                st.error(f"Could not connect to FastAPI: {error}")
