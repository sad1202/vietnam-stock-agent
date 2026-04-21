from app.utils.validators import is_valid_ticker, normalize_company_name
from vnstock import Quote
import pandas as pd


def get_price_history(ticker: str, start=None, end=None, interval="1D", period=None):
    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")
    ticker = normalize_company_name(ticker)
    quote = Quote(symbol=ticker, random_agent=False, show_log=False)
    if period is not None:
        df = quote.history(length=period, interval=interval)
    else:
        if start:
            start = (pd.to_datetime(start) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        if end:
            end = (pd.to_datetime(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        df = quote.history(start=start, end=end, interval=interval)

    if df is None or df.empty:
        raise ValueError(f"No price data found for ticker: {ticker}")
    return df


def filter_price_data(df, start=None, end=None):
    if start > end:
        raise ValueError("Start date must be before end date")
    if df.empty or df is None:
        raise ValueError("Price data is empty or None")

    if "time" in df.columns:
        df["time"] = pd.to_datetime(df["time"])
        if start:
            start_date = pd.to_datetime(start)
            df = df[df["time"] >= start_date]

        if end:
            end_date = pd.to_datetime(end)
            df = df[df["time"] <= end_date]
    return df


# df1 = get_price_history("FPT", period="3M")
# print(df1.tail())
