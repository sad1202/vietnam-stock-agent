from vnstock import Company
from app.utils.validators import is_valid_ticker, normalize_company_name


def get_company_info(ticker: str) -> dict:
    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")
    ticker = normalize_company_name(ticker)
    company = Company(symbol=ticker, random_agent=False, show_log=False)
    df_ov = company.overview()
    if df_ov.empty:
        raise ValueError(f"No data found for ticker: {ticker}")
    info = df_ov.iloc[0]
    # print(info)
    return {
        "ticker": info.get("symbol"),
        "company_type": info.get("company_type"),
        "exchange": info.get("exchange"),
        "website": info.get("website"),
        "address": info.get("address"),
        "phone": info.get("phone"),
        "email": info.get("email"),
        "founded_date": info.get("founded_date"),
        "listing_date": info.get("listing_date"),
        "charter_capital": info.get("charter_capital"),
        "number_of_employees": info.get("number_of_employees"),
        "ceo_name": info.get("ceo_name"),
        "business_model": info.get("business_model"),
        "history": info.get("history"),
    }
