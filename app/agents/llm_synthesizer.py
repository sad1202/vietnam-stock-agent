import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


INVESTMENT_PROMPT = """
Bạn là trợ lý phân tích đầu tư chứng khoán Việt Nam.

Nhiệm vụ:
Dựa trên dữ liệu được cung cấp, hãy viết đánh giá đầu tư sơ bộ cho mã cổ phiếu.

Quy tắc bắt buộc:
- Không được bịa số liệu.
- Chỉ dùng dữ liệu trong context.
- Nếu thiếu dữ liệu tài chính hoặc tin tức, phải nói rõ là thiếu.
- Không khẳng định chắc chắn mua/bán.
- Phải có phần rủi ro.
- Trả lời bằng tiếng Việt, dễ hiểu cho nhà đầu tư cá nhân.

Cấu trúc câu trả lời:
1. Tóm tắt nhanh
2. Tín hiệu giá/kỹ thuật
3. Tin tức gần đây
4. Tài chính nếu có
5. Rủi ro
6. Kết luận thận trọng
"""


def generate_investment_answer(context: dict) -> str:
    context_text = json.dumps(context, ensure_ascii=False, indent=2, default=str)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[INVESTMENT_PROMPT, f"Dữ liệu context:\n{context_text}"],
        config=types.GenerateContentConfig(
            temperature=0.2,
        ),
    )

    return response.text
