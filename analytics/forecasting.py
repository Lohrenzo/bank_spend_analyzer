"""
Forecast future spending using Prophet
"""

from prophet import Prophet


def forecast(df, periods=90):
    model = Prophet()
    model.fit(df.rename(columns={"date": "ds", "amount": "y"}))
    future = model.make_future_dataframe(periods=periods)
    return model.predict(future)
