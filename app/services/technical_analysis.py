import pandas as pd


def compute_sma(df: pd.DataFrame, window: int) -> pd.Series:
    if df is None or df.empty:
        raise ValueError("DataFrame is empty or None")
    if "close" not in df.columns:
        raise ValueError("DataFrame must contain 'close' column")
    if window <= 0:
        raise ValueError("Window size must be a positive integer")
    return df["close"].rolling(window=window).mean()


def compute_rsi(df: pd.DataFrame, window: int = 14) -> pd.Series:
    if df is None or df.empty:
        raise ValueError("DataFrame rỗng")

    if "close" not in df.columns:
        raise ValueError("DataFrame không có cột 'close'")

    if window <= 0:
        raise ValueError("window phải > 0")

    delta = df["close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    return rsi

