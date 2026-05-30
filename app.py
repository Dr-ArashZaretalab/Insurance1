import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Insurance BI Dashboard", layout="wide")

# =====================
# LOAD DATA
# =====================
@st.cache_data
def load_data():
    df = pd.read_excel("sherkatreshteh12.404_20260509_084438.xlsx")
    df.columns = [str(c).strip() for c in df.columns]
    return df

df = load_data()

# =====================
# AUTO DETECT COLUMNS
# =====================
def find_col(keywords):
    for col in df.columns:
        if any(k in col for k in keywords):
            return col
    return None

company_col = find_col(["شرکت"])
field_col = find_col(["رشته"])
premium_col = find_col(["حق"])
loss_col = find_col(["خسارت"])
policy_col = find_col(["بیمه"])
claim_col = find_col(["تعداد"])

# =====================
# SIDEBAR FILTERS
# =====================
st.sidebar.title("فیلترها")

companies = st.sidebar.multiselect(
    "انتخاب شرکت",
    df[company_col].dropna().unique(),
    default=df[company_col].dropna().unique()[:5]
)

fields = st.sidebar.multiselect(
    "انتخاب رشته",
    df[field_col].dropna().unique(),
    default=df[field_col].dropna().unique()
)

df_filtered = df[
    (df[company_col].isin(companies)) &
    (df[field_col].isin(fields))
].copy()

# =====================
# KPI
# =====================
st.title("📊 داشبورد عملکرد صنعت بیمه")

col1, col2, col3, col4 = st.columns(4)

total_premium = df_filtered[premium_col].sum()
total_loss = df_filtered[loss_col].sum()
loss_ratio = total_loss / total_premium if total_premium != 0 else 0

col1.metric("💰 حق بیمه کل", f"{total_premium:,.0f}")
col2.metric("💸 خسارت کل", f"{total_loss:,.0f}")
col3.metric("📉 نسبت خسارت", f"{loss_ratio:.2%}")

if policy_col:
    col4.metric("📄 تعداد بیمه‌نامه", f"{df_filtered[policy_col].sum():,.0f}")

# =====================
# TAB VIEW
# =====================
tab1, tab2, tab3 = st.tabs(["📊 تحلیل شرکت", "⚖️ مقایسه شرکت‌ها", "🌍 بازار"])

# =====================
# TAB 1: COMPANY VIEW
# =====================
with tab1:
    st.subheader("عملکرد شرکت در رشته‌ها")

    selected_company = st.selectbox(
        "انتخاب شرکت",
        df_filtered[company_col].unique()
    )

    df_company = df_filtered[df_filtered[company_col] == selected_company]

    fig1 = px.bar(
        df_company,
        x=field_col,
        y=premium_col,
        title="حق بیمه در رشته‌ها",
        color=field_col
    )
    st.plotly_chart(fig1, use_container_width=True)

    df_company["Loss Ratio"] = df_company[loss_col] / df_company[premium_col]

    fig2 = px.bar(
        df_company,
        x=field_col,
        y="Loss Ratio",
        title="نسبت خسارت",
        color=field_col
    )
    st.plotly_chart(fig2, use_container_width=True)

# =====================
# TAB 2: COMPARISON
# =====================
with tab2:
    st.subheader("مقایسه شرکت‌ها")

    fig3 = px.bar(
        df_filtered,
        x=company_col,
        y=premium_col,
        color=field_col,
        barmode="group",
        title="مقایسه حق بیمه شرکت‌ها"
    )
    st.plotly_chart(fig3, use_container_width=True)

    df_filtered["Loss Ratio"] = df_filtered[loss_col] / df_filtered[premium_col]

    fig4 = px.bar(
        df_filtered,
        x=company_col,
        y="Loss Ratio",
        color=field_col,
        barmode="group",
        title="مقایسه نسبت خسارت"
    )
    st.plotly_chart(fig4, use_container_width=True)

# =====================
# TAB 3: MARKET
# =====================
with tab3:
    st.subheader("تحلیل بازار")

    market = df.groupby(company_col)[premium_col].sum().reset_index()

    fig5 = px.pie(
        market,
        names=company_col,
        values=premium_col,
        title="سهم بازار شرکت‌ها"
    )
    st.plotly_chart(fig5, use_container_width=True)

    ranking = market.sort_values(by=premium_col, ascending=False)

    st.dataframe(ranking)