import pandas as pd

from app.agents.intent_router import extract_intent
from app.agents.response_generator import format_response

from app.tools.company_tool import get_company_info
from app.tools.market_data_tool import get_price_history
from app.tools.news_tool import get_news_by_ticker
from app.tools.financial_tool import get_financial_summary
from app.agents.llm_synthesizer import generate_investment_answer
from app.services.technical_analysis import compute_sma, compute_rsi


def dataframe_to_records(df: pd.DataFrame, limit: int = 10) -> list[dict]:
    if df is None or df.empty:
        return []

    result = df.tail(limit).copy()

    if "time" in result.columns:
        result["time"] = result["time"].astype(str)

    return result.to_dict(orient="records")


def get_price_data_by_date_range(ticker: str, date_range):
    date_type = date_range.type

    if date_type in ["relative", "special"]:
        return get_price_history(ticker=ticker, period=date_range.period, interval="1D")

    if date_type == "absolute":
        return get_price_history(
            ticker=ticker, start=date_range.start, end=date_range.end, interval="1D"
        )

    return get_price_history(ticker=ticker, period="3M", interval="1D")


def get_first_ticker(intent_payload):
    if not intent_payload.tickers:
        raise ValueError("Không tìm thấy mã chứng khoán trong câu hỏi")

    return intent_payload.tickers[0]


def handle_company_info(intent_payload) -> dict:
    ticker = get_first_ticker(intent_payload)
    company_info = get_company_info(ticker)

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "data": company_info,
    }


def handle_price_history(intent_payload) -> dict:
    ticker = get_first_ticker(intent_payload)

    df = get_price_data_by_date_range(
        ticker=ticker, date_range=intent_payload.date_range
    )

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "data": dataframe_to_records(df, limit=10),
    }


INDICATOR_FUNCTIONS = {
    "SMA": compute_sma,
    "RSI": compute_rsi,
}


def handle_technical_analysis(intent_payload) -> dict:
    ticker = get_first_ticker(intent_payload)

    df = get_price_data_by_date_range(
        ticker=ticker, date_range=intent_payload.date_range
    )

    selected_columns = ["time", "close"]

    for indicator in intent_payload.indicators:
        indicator_name = indicator.name
        window = indicator.window

        compute_func = INDICATOR_FUNCTIONS.get(indicator_name)

        if compute_func is None:
            continue

        col_name = f"{indicator_name.lower()}_{window}"
        df[col_name] = compute_func(df, window)
        selected_columns.append(col_name)

    result_df = df[selected_columns]

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "indicators": [
            indicator.model_dump() for indicator in intent_payload.indicators
        ],
        "data": dataframe_to_records(result_df, limit=10),
    }


def handle_news_sentiment(intent_payload) -> dict:
    ticker = get_first_ticker(intent_payload)

    news_items = get_news_by_ticker(ticker, limit=10)

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "data": news_items,
    }


def handle_financial_analysis(intent_payload) -> dict:
    ticker = get_first_ticker(intent_payload)

    financials = get_financial_summary(ticker=ticker, period="year", limit=3)

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "data": financials,
    }


def handle_investment_recommendation(intent_payload) -> dict:
    ticker = get_first_ticker(intent_payload)

    company_info = get_company_info(ticker)

    price_df = get_price_data_by_date_range(
        ticker=ticker, date_range=intent_payload.date_range
    )

    latest_prices = dataframe_to_records(price_df, limit=20)

    try:
        news_items = get_news_by_ticker(ticker, limit=5)
    except Exception as e:
        news_items = []
        news_error = str(e)
    else:
        news_error = None

    try:
        financials = get_financial_summary(ticker=ticker, period="year", limit=3)
    except Exception as e:
        financials = {"available": False, "error": str(e)}

    context = {
        "ticker": ticker,
        "company_info": company_info,
        "latest_prices": latest_prices,
        "news": {"items": news_items, "error": news_error},
        "financials": financials,
    }

    answer = generate_investment_answer(context)

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "answer": answer,
        "data": context,
    }


def handle_unknown_intent(intent_payload) -> dict:
    ticker = intent_payload.tickers[0] if intent_payload.tickers else None

    return {
        "intent": intent_payload.intent,
        "ticker": ticker,
        "message": "Intent này chưa được hỗ trợ.",
        "parsed_intent": intent_payload.model_dump(),
    }


INTENT_HANDLERS = {
    "company_info": handle_company_info,
    "price_history": handle_price_history,
    "technical_analysis": handle_technical_analysis,
    "news_sentiment": handle_news_sentiment,
    "financial_analysis": handle_financial_analysis,
    "investment_recommendation": handle_investment_recommendation,
}


def answer_user_query(question: str) -> dict:
    intent_payload = extract_intent(question)

    handler = INTENT_HANDLERS.get(intent_payload.intent, handle_unknown_intent)

    try:
        return handler(intent_payload)

    except Exception as error:
        return {
            "intent": intent_payload.intent,
            "error": str(error),
            "parsed_intent": intent_payload.model_dump(),
        }


def answer_user_query_text(question: str) -> str:
    result = answer_user_query(question)
    return format_response(result)


if __name__ == "__main__":
    questions = [
        "cho tôi thông tin doanh nghiệp FPT",
        "giá HPG 3 tháng gần nhất",
        "RSI 14 của FPT trong 3 tháng gần nhất",
        "SMA 20 của VCB từ 2023-01-01 đến 2023-06-30",
        "tin tức FPT gần đây",
        "phân tích báo cáo tài chính FPT",
        "có nên đầu tư MWG lúc này không",
    ]

    for q in questions:
        print("QUESTION:", q)
        print(answer_user_query_text(q))
        print("-" * 80)
