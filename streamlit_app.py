import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="SaaS Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("SaaS Business Dashboard")

st.markdown("""
Bienvenue dans le dashboard de pilotage SaaS.

👉 Utilise le menu à gauche pour naviguer :
- Overview
- Revenue
- Customers
- Retention & LTV
""")

# Load data with caching
@st.cache_data
def load_data():
    customers = pd.read_csv("customers.csv", parse_dates=[
        "signup_date", "churn_date"
    ])
    revenue = pd.read_csv("revenue.csv", parse_dates=["month"])
    subscriptions = pd.read_csv("subscriptions.csv", parse_dates=["month"])

    return customers, revenue, subscriptions

# Compute key metrics
def calculate_mrr(revenue_df):
    return revenue_df[revenue_df["revenue_type"] == "MRR"]["amount"].sum()

def calculate_arr(mrr):
    return mrr * 12

def active_customers(customers_df):
    return customers_df[customers_df["churn_date"].isna()].shape[0]

def churn_rate(customers_df):
    churned = customers_df["churn_date"].notna().sum()
    total = customers_df.shape[0]
    return churned / total if total > 0 else 0

customers, revenue, subscriptions = load_data()

def page_2():
    st.title("Page 2")

pg = st.navigation(["page_1.py"])
pg.run()

# ---------------------------
# OVERVIEW
# ---------------------------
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

# ---------------------------
# REVENUE
# ---------------------------
customers, revenue, subscriptions = load_data()
df_global = customers.merge(revenue, on="customer_id", how="inner")

st.title("Revenue")

st.subheader("MRR par plan")
mrr_plan = (
    df_global[df_global["revenue_type"] == "MRR"]
    .groupby("plan_type")["amount"]
    .sum()
)

st.bar_chart(mrr_plan)

# ---------------------------
# CUSTOMERS
# ---------------------------
customers, _, _ = load_data()

st.title("Customers")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Clients par plan")
    st.bar_chart(customers["plan_type"].value_counts())

with col2:
    st.subheader("Statut clients")
    status = customers["churn_date"].isna().map({
        True: "Actif",
        False: "Churn"
    }).value_counts()
    st.bar_chart(status)

st.subheader("Cohortes d'inscription")
customers["signup_month"] = customers["signup_date"].dt.to_period("M").astype(str)
st.bar_chart(customers["signup_month"].value_counts().sort_index())

# ---------------------------
# RETENTION & LTV
# ---------------------------

st.title("Retention & LTV")

st.subheader("Churn par plan")
churn_plan = (
    customers
    .groupby("plan_type")["churn_date"]
    .apply(lambda x: x.notna().mean())
)

st.bar_chart(churn_plan)

st.subheader("Lifetime moyenne (jours)")
customers["lifetime_days"] = (
    customers["churn_date"].fillna(pd.Timestamp.today()) 
    - customers["signup_date"]
).dt.days

st.bar_chart(customers.groupby("plan_type")["lifetime_days"].mean())