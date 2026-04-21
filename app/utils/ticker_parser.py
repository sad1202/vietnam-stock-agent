import re
from app.utils.validators import is_valid_ticker, normalize_company_name


VIETNAMESE_STOCK_STOPWORDS = {
    "toi",
    "cho",
    "thong",
    "tin",
    "doanh",
    "nghiep",
    "cua",
    "va",
    "gia",
    "ma",
    "co",
    "phieu",
    "hay",
    "la",
    "giup",
    "xem",
    "tra",
    "cuu",
}


def extract_tickers(text: str) -> list[str]:
    if not text or not isinstance(text, str):
        return []

    candidates = re.findall(r"\b[a-zA-Z]{3,5}\b", text)

    tickers = []
    for candidate in candidates:
        if candidate.lower() in VIETNAMESE_STOCK_STOPWORDS:
            continue

        normalized = normalize_company_name(candidate)

        if is_valid_ticker(normalized) and normalized not in tickers:
            tickers.append(normalized)

    return tickers


def extract_ticker(text: str) -> str | None:
    tickers = extract_tickers(text)
    return tickers[0] if tickers else None
