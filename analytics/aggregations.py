"""
Aggregation utilities for spending analysis
"""

import pandas as pd


def daily_spend(df: pd.DataFrame) -> pd.DataFrame:
    """
    Daily spending using ONLY dates present in the data.
    No resampling, no artificial future dates.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    return df.groupby("date", as_index=False)["amount"].sum().sort_values("date")


def monthly_spend(df: pd.DataFrame) -> pd.DataFrame:
    """
    Monthly spending totals (calendar month).
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    return df.groupby(pd.Grouper(key="date", freq="M"))["amount"].sum().reset_index()


def daily_spend_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Daily spending broken down by category.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    return (
        df.groupby(["date", "category"], as_index=False)["amount"]
        .sum()
        .sort_values("date")
    )


def total_spend_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Total spending per category (no time dimension).
    """
    return (
        df.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )
