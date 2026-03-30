import pandas as pd
from prophet import Prophet

def forecast_data(df: pd.DataFrame, periods: int = 30) -> pd.DataFrame:
    """
    Trains a Facebook Prophet model and generates a forecast.

    Args:
        df (pd.DataFrame): Historical data with 'ds' (datestamp) and 'y' (metric value) columns.
        periods (int): Number of future periods (days) to forecast.

    Returns:
        pd.DataFrame: Forecasted data including 'ds', 'yhat', 'yhat_lower', 'yhat_upper'.
    """
    model = Prophet()
    model.fit(df)

    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)

    # Return only relevant columns for the frontend
    return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]