import pandas as pd
import plotly.express as px


# 1. Category-wise Spending
def category_chart(expenses):

    if not expenses:
        return None

    df = pd.DataFrame(
        expenses,
        columns=[
            "Transaction ID",
            "Category",
            "Amount",
            "Description",
            "Date"
        ]
    )

    category_data = df.groupby(
        "Category"
    )["Amount"].sum().reset_index()

    fig = px.pie(
        category_data,
        names="Category",
        values="Amount",
        title="Category-wise Spending",
        hole=0.4
    )

    return fig


# 2. Category-wise Bar Chart
def category_bar_chart(expenses):

    if not expenses:
        return None

    df = pd.DataFrame(
        expenses,
        columns=[
            "Transaction ID",
            "Category",
            "Amount",
            "Description",
            "Date"
        ]
    )

    category_data = df.groupby(
        "Category"
    )["Amount"].sum().reset_index()

    fig = px.bar(
        category_data,
        x="Category",
        y="Amount",
        title="Expenses by Category"
    )

    return fig


# 3. Monthly Spending Trend
def monthly_chart(expenses):

    if not expenses:
        return None

    df = pd.DataFrame(
        expenses,
        columns=[
            "Transaction ID",
            "Category",
            "Amount",
            "Description",
            "Date"
        ]
    )

    df["Date"] = pd.to_datetime(df["Date"])

    df["Month"] = df["Date"].dt.strftime("%Y-%m")

    monthly_data = df.groupby(
        "Month"
    )["Amount"].sum().reset_index()

    fig = px.line(
        monthly_data,
        x="Month",
        y="Amount",
        title="Monthly Spending Trend",
        markers=True
    )

    return fig