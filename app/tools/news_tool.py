import pandas as pd
from vnstock import Company
from app.utils.validators import is_valid_ticker, normalize_company_name


def _to_dataframe(data) -> pd.DataFrame:
    if data is None:
        return pd.DataFrame()

    if isinstance(data, pd.DataFrame):
        return data

    if isinstance(data, pd.Series):
        return data.to_frame().T

    if isinstance(data, list):
        return pd.DataFrame(data)

    if isinstance(data, dict):
        return pd.DataFrame([data])

    return pd.DataFrame()


def _get_first_existing(row: dict, keys: list[str]):

    for key in keys:
        if key in row and pd.notna(row[key]):
            return row[key]
    return None


def _normalize_news_df(df: pd.DataFrame, ticker: str, limit: int = 10) -> list[dict]:

    if df is None or df.empty:
        return []

    df = df.copy()

    df.columns = [str(col).strip() for col in df.columns]

    records = []

    for _, row in df.head(limit).iterrows():
        row_dict = row.to_dict()

        title = _get_first_existing(
            row_dict,
            [
                "newsTitle",
                "title",
                "news_title",
                "eventTitle",
                "name",
            ],
        )

        summary = _get_first_existing(
            row_dict,
            [
                "newsShortContent",
                "newsSubTitle",
                "summary",
                "description",
                "friendlySubTitle",
            ],
        )

        published_at = _get_first_existing(
            row_dict,
            [
                "publicDate",
                "createdAt",
                "updatedAt",
                "date",
                "publish_date",
            ],
        )

        source_url = _get_first_existing(
            row_dict,
            [
                "newsSourceLink",
                "sourceUrl",
                "link",
                "url",
            ],
        )

        records.append(
            {
                "ticker": ticker,
                "title": title,
                "summary": summary,
                "published_at": str(published_at) if published_at is not None else None,
                "source_url": source_url,
            }
        )

    return records


def get_news_by_ticker(ticker: str, limit: int = 10) -> list[dict]:
    """
    Lấy tin tức theo mã chứng khoán.
    """
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Invalid ticker: {ticker}")

    # Thử nhiều source để tránh 1 source lỗi làm chết hệ thống
    sources = ["KBS", "TCBS", "VCI"]

    last_error = None

    for source in sources:
        try:
            company = Company(
                symbol=ticker,
                source=source,
                random_agent=False,
                show_log=False,
            )

            raw_news = company.news()
            df = _to_dataframe(raw_news)
            news_items = _normalize_news_df(df, ticker=ticker, limit=limit)

            if news_items:
                return news_items

        except Exception as e:
            last_error = e
            continue

    raise ValueError(f"Không lấy được tin tức cho mã {ticker}. Last error: {last_error}")


if __name__ == "__main__":
    news = get_news_by_ticker("FPT", limit=5)

    for item in news:
        print(item)
        print("-" * 80)