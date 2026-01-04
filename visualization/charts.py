"""
Plotly visualizations
"""

import plotly.express as px
import pandas as pd


def apply_spend_view(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converts:
    - expenses → positive values
    - income → negative values

    For visualization ONLY.
    """
    df = df.copy()

    df["display_amount"] = df["amount"].apply(lambda x: abs(x) if x < 0 else -x)

    return df


def daily_time_series(df):
    """
    Expects columns: date, amount
    """
    df = apply_spend_view(df)
    return px.line(
        df,
        x="date",
        y="display_amount",
        markers=True,
        title="Daily Spending",
        labels={"display_amount": "Amount Spent", "date": "Date"},
    )


def daily_time_series_by_category(df):
    """
    Expects columns: date, category, amount
    """
    df = apply_spend_view(df)
    return px.line(
        df,
        x="date",
        y="display_amount",
        color="category",
        markers=True,
        title="Daily Spending by Category",
        labels={"display_amount": "Amount", "date": "Date"},
    )


def spend_by_category(df):
    """
    Expects columns: category, amount
    """
    df = apply_spend_view(df)
    return px.bar(
        df,
        x="category",
        y="display_amount",
        color="category",
        title="Total Spend by Category",
        labels={"display_amount": "Amount", "category": "Category"},
    )


def balance_over_time(df):
    """
    Expects columns: date, balance
    """
    return px.line(
        df,
        x="date",
        y="balance",
        title="Account Balance Over Time",
        markers=True,
    )
