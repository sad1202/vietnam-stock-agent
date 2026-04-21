# app/agents/response_generator.py
from app.tools.news_tool import get_news_by_ticker
from app.tools.financial_tool import get_financial_summary


def format_company_info(result: dict) -> str:
    data = result.get("data", {})
    ticker = result.get("ticker")

    return f"""
Thông tin doanh nghiệp {ticker}

- Loại hình: {data.get("company_type")}
- Sàn giao dịch: {data.get("exchange")}
- Website: {data.get("website")}
- Địa chỉ: {data.get("address")}
- Điện thoại: {data.get("phone")}
- Email: {data.get("email")}
- Ngày thành lập: {data.get("founded_date")}
- Ngày niêm yết: {data.get("listing_date")}
- Vốn điều lệ: {data.get("charter_capital")}
- Số nhân viên: {data.get("number_of_employees")}
- Lãnh đạo: {data.get("ceo_name")}

Mô hình kinh doanh:
{data.get("business_model")}
""".strip()


def format_llm_answer(result: dict) -> str:
    return result.get("answer", "Không tạo được câu trả lời.")


def format_price_history(result: dict) -> str:
    ticker = result.get("ticker")
    rows = result.get("data", [])

    if not rows:
        return f"Không có dữ liệu giá cho mã {ticker}."

    lines = [f"Dữ liệu giá gần nhất của {ticker}:"]

    for row in rows:
        lines.append(
            f"- {row.get('time')}: "
            f"open={row.get('open')}, high={row.get('high')}, "
            f"low={row.get('low')}, close={row.get('close')}, "
            f"volume={row.get('volume')}"
        )

    return "\n".join(lines)


def format_technical_analysis(result: dict) -> str:
    ticker = result.get("ticker")
    indicators = result.get("indicators", [])
    rows = result.get("data", [])

    if not rows:
        return f"Không có dữ liệu phân tích kỹ thuật cho mã {ticker}."

    indicator_text = ", ".join(
        [f"{item.get('name')} {item.get('window')}" for item in indicators]
    )

    lines = [f"Kết quả phân tích kỹ thuật {indicator_text} của {ticker}:"]

    for row in rows:
        base = f"- {row.get('time')}: close={row.get('close')}"

        extra_parts = []
        for key, value in row.items():
            if key not in ["time", "close"]:
                extra_parts.append(f"{key}={value}")

        if extra_parts:
            base += ", " + ", ".join(extra_parts)

        lines.append(base)

    return "\n".join(lines)


def format_unknown_response(result: dict) -> str:
    if result.get("error"):
        return result["error"]

    return result.get("message", "Chưa hỗ trợ loại câu hỏi này.")


def format_news_response(result: dict) -> str:
    ticker = result.get("ticker")
    news_items = result.get("data", [])

    if not news_items:
        return f"Không tìm thấy tin tức gần đây cho mã {ticker}."

    lines = [f"Tin tức gần đây của {ticker}:"]

    for item in news_items:
        title = item.get("title") or "Không có tiêu đề"
        published_at = item.get("published_at") or "Không rõ ngày"
        summary = item.get("summary")
        source_url = item.get("source_url")

        lines.append(f"- {title}")

        if published_at:
            lines.append(f"  Ngày: {published_at}")

        if summary:
            lines.append(f"  Tóm tắt: {summary}")

        if source_url:
            lines.append(f"  Link: {source_url}")

    return "\n".join(lines)


def format_response(result: dict) -> str:
    formatter = RESPONSE_FORMATTERS.get(result.get("intent"), format_unknown_response)

    return formatter(result)


RESPONSE_FORMATTERS = {
    "company_info": format_company_info,
    "price_history": format_price_history,
    "technical_analysis": format_technical_analysis,
    "news_sentiment": format_news_response,
    "investment_recommendation": format_llm_answer,
}
