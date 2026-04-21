from vnstock import Listing


def normalize_company_name(ticker: str) -> str:
    return ticker.strip().upper()


def is_valid_ticker(ticker: str) -> bool:
    normalized_ticker = normalize_company_name(ticker)
    listing = Listing()
    df_symbols = listing.all_symbols()

    symbols = df_symbols["symbol"].astype(str).str.upper().tolist()

    return normalized_ticker in symbols


from functools import lru_cache
from pathlib import Path
import json

from vnstock import Listing


CACHE_DIR = Path("app/data/cache")
CACHE_FILE = CACHE_DIR / "symbols.json"


def _load_symbols_from_file() -> set[str]:
    if not CACHE_FILE.exists():
        return set()

    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        symbols = json.load(f)

    return set(str(symbol).strip().upper() for symbol in symbols)


def _save_symbols_to_file(symbols: set[str]) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(symbols)), f, ensure_ascii=False, indent=2)


def refresh_symbol_cache() -> set[str]:
    """
    Chỉ gọi hàm này khi muốn update danh sách mã.
    Không gọi mỗi request.
    """
    try:
        listing = Listing()
        df_symbols = listing.all_symbols()

        if df_symbols is None or df_symbols.empty or "symbol" not in df_symbols.columns:
            raise RuntimeError("Không lấy được danh sách mã chứng khoán")

        symbols = df_symbols["symbol"].astype(str).str.strip().str.upper().tolist()

        symbols_set = set(symbols)
        _save_symbols_to_file(symbols_set)

        return symbols_set

    except BaseException as e:
        cached_symbols = _load_symbols_from_file()

        if cached_symbols:
            return cached_symbols

        raise RuntimeError(f"Không lấy được symbol list và chưa có cache. Error: {e}")


@lru_cache(maxsize=1)
def get_valid_symbols() -> set[str]:

    cached_symbols = _load_symbols_from_file()

    if cached_symbols:
        return cached_symbols

    return refresh_symbol_cache()


def is_valid_ticker(ticker: str) -> bool:
    ticker = normalize_company_name(ticker)
    return ticker in get_valid_symbols()


def validate_ticker_or_raise(ticker: str) -> str:
    ticker = normalize_company_name(ticker)

    if not is_valid_ticker(ticker):
        raise ValueError(f"Mã chứng khoán '{ticker}' không tồn tại")

    return ticker
