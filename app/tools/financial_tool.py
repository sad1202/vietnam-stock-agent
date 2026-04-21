import pandas as pd
import numpy as np
from vnstock import Finance

from app.utils.validators import is_valid_ticker, normalize_company_name


FINANCE_SOURCES = ["VCI", "KBS"]


def to_python_value(value):
    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.floating):
        return float(value)

    if pd.isna(value):
        return None

    return value


def dataframe_to_records(df: pd.DataFrame, limit: int = 5) -> list[dict]:
    if df is None or df.empty:
        return []

    df = df.copy()
    df = df.head(limit)

    records = df.to_dict(orient="records")

    cleaned = []
    for record in records:
        cleaned.append({key: to_python_value(value) for key, value in record.items()})

    return cleaned


def get_finance_client(ticker: str, source: str):
    return Finance(symbol=ticker, source=source)


def try_sources(ticker: str, fetch_func):
    last_error = None

    for source in FINANCE_SOURCES:
        try:
            finance = get_finance_client(ticker, source)
            df = fetch_func(finance)

            if df is not None and not df.empty:
                return df, source

        except Exception as e:
            last_error = e
            print(f"[WARN] Source {source} failed: {e}")

    raise ValueError(
        f"Không lấy được dữ liệu tài chính cho {ticker}. Last error: {last_error}"
    )


def get_income_statement(ticker: str, period: str = "year", limit: int = 5) -> dict:
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")

    def fetch(finance):
        return finance.income_statement(period=period)

    df, source = try_sources(ticker, fetch)

    return {"source": source, "data": dataframe_to_records(df, limit=limit)}


def get_balance_sheet(ticker: str, period: str = "year", limit: int = 5) -> dict:
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")

    def fetch(finance):
        return finance.balance_sheet(period=period)

    df, source = try_sources(ticker, fetch)

    return {"source": source, "data": dataframe_to_records(df, limit=limit)}


def get_cash_flow(ticker: str, period: str = "year", limit: int = 5) -> dict:
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")

    def fetch(finance):
        return finance.cash_flow(period=period)

    df, source = try_sources(ticker, fetch)

    return {"source": source, "data": dataframe_to_records(df, limit=limit)}


def get_financial_ratios(ticker: str, period: str = "year", limit: int = 5) -> dict:
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")

    def fetch(finance):
        try:
            return finance.ratio(period=period, lang="vi")
        except TypeError:
            return finance.ratio(period=period)

    df, source = try_sources(ticker, fetch)

    return {"source": source, "data": dataframe_to_records(df, limit=limit)}


def safe_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception as e:
        return {"source": None, "data": [], "error": str(e)}


def get_financial_summary(ticker: str, period: str = "year", limit: int = 5) -> dict:
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")

    income_statement = safe_call(
        get_income_statement, ticker, period=period, limit=limit
    )

    balance_sheet = safe_call(get_balance_sheet, ticker, period=period, limit=limit)

    cash_flow = safe_call(get_cash_flow, ticker, period=period, limit=limit)

    ratios = safe_call(get_financial_ratios, ticker, period=period, limit=limit)

    available = any(
        [
            income_statement.get("data"),
            balance_sheet.get("data"),
            cash_flow.get("data"),
            ratios.get("data"),
        ]
    )

    return {
        "ticker": ticker,
        "period": period,
        "available": available,
        "income_statement": income_statement,
        "balance_sheet": balance_sheet,
        "cash_flow": cash_flow,
        "ratios": ratios,
    }


if __name__ == "__main__":
    result = get_financial_summary("FPT", period="year", limit=3)

    print("INCOME STATEMENT")
    print(result["income_statement"])

    print("BALANCE SHEET")
    print(result["balance_sheet"])

    print("CASH FLOW")
    print(result["cash_flow"])

    print("RATIOS")
    print(result["ratios"])
