import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.schemas.request import IntentPayload


load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
SYSTEM_PROMPT = """
Bạn là intent router cho hệ thống trợ lý tài chính chứng khoán Việt Nam.

Nhiệm vụ:
Phân tích câu hỏi người dùng và trả về JSON đúng schema IntentPayload.

Quy tắc intent:
- Nếu user hỏi thông tin doanh nghiệp/công ty -> intent = "company_info".
- Nếu user hỏi giá lịch sử/OHLCV/open/high/low/close/volume -> intent = "price_history".
- Nếu user hỏi SMA hoặc RSI -> intent = "technical_analysis".
- Nếu user hỏi tin tức/sentiment/tâm lý thị trường -> intent = "news_sentiment".
- Nếu user hỏi báo cáo tài chính, doanh thu, lợi nhuận, ROE, ROA -> intent = "financial_analysis".
- Nếu user hỏi có nên mua/bán/nắm giữ/đầu tư không -> intent = "investment_recommendation".

Quy tắc tickers:
- tickers là danh sách mã chứng khoán viết HOA.
- Ví dụ: FPT, HPG, VCB, MWG, SSI.
- Nếu không thấy ticker rõ ràng thì để [].

Quy tắc date_range:
- "3 tháng gần nhất" -> {"type": "relative", "period": "3M"}
- "1 tháng gần nhất" -> {"type": "relative", "period": "1M"}
- "6 tháng gần nhất" -> {"type": "relative", "period": "6M"}
- "1 năm gần nhất" -> {"type": "relative", "period": "1Y"}
- "từ 2023-01-01 đến 2023-06-30" -> {"type": "absolute", "start": "2023-01-01", "end": "2023-06-30"}
- Nếu không có thời gian rõ ràng thì để date_range rỗng.

Quy tắc indicators:
- "SMA 20" -> {"name": "SMA", "window": 20}
- "RSI 14" -> {"name": "RSI", "window": 14}
- Nếu user nói SMA nhưng không nói window, dùng window = 20.
- Nếu user nói RSI nhưng không nói window, dùng window = 14.

Quy tắc needs:
- company_info: needs_company_info = true.
- price_history: needs_price_history = true.
- technical_analysis: needs_price_history = true.
- news_sentiment: needs_news = true.
- financial_analysis: needs_financials = true.
- investment_recommendation: needs_company_info = true, needs_price_history = true, needs_news = true, needs_financials = true.
"""


def extract_intent(user_query: str) -> IntentPayload:
    if not user_query or user_query.strip() == "":
        raise ValueError("User query is empty")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            SYSTEM_PROMPT,
            f"User question: {user_query}",
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=IntentPayload,
            temperature=0,
        ),
    )
    return response.parsed

