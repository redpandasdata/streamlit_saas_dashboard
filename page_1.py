import streamlit as st
import pandas as pd
from PROJECTS.Project_Streamlit.saas_subscription.streamlit_app import (
    load_data,
    calculate_mrr,
    calculate_arr,
    active_customers,
    churn_rate
)

customers, revenue, subscriptions = load_data()

st.title("Overview")

# KPI
col1, col2, col3, col4 = st.columns(4)

mrr = calculate_mrr(revenue)

col1.metric("MRR", f"{mrr:,.0f} €")
col2.metric("ARR", f"{calculate_arr(mrr):,.0f} €")
col3.metric("Clients actifs", active_customers(customers))
col4.metric("Churn rate", f"{churn_rate(customers)*100:.1f}%")

st.divider()

st.subheader("📈 MRR dans le temps")
mrr_time = (
    revenue[revenue["revenue_type"] == "MRR"]
    .groupby("month")["amount"]
    .sum()
)

st.line_chart(mrr_time)