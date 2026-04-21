# Vietnam Stock Agent API

Hệ thống agent hỗ trợ nhà đầu tư cá nhân/tổ chức tra cứu và phân tích cổ phiếu Việt Nam dựa trên mã chứng khoán.

## 1. Tổng quan kiến trúc

Dự án hiện tại sử dụng kiến trúc **Tool-Augmented Agent**.

Luồng chính:

```text
User Question
→ Intent Router Gemini hoặc Rule-based fallback
→ Orchestrator
→ Tools lấy dữ liệu
→ Services xử lý dữ liệu
→ Response Generator / LLM Synthesizer
→ Final Answer
```

Nguyên tắc thiết kế:

- LLM chỉ tổng hợp dữ liệu rồi trả lời, không tự tính toán.
- Dữ liệu giá, SMA, RSI được xử lý bằng code.
- LLM chỉ dùng để trích xuất intent hoặc tổng hợp câu trả lời đầu tư.
- Khi nguồn dữ liệu lỗi/rate limit, hệ thống ưu tiên không crash và trả lỗi rõ ràng.

## 2. Chức năng hiện có

### 2.1 Tra cứu thông tin doanh nghiệp

Ví dụ:

```text
cho tôi thông tin doanh nghiệp FPT
```

Hệ thống trả về:

- mã chứng khoán
- loại hình công ty
- sàn giao dịch
- website
- địa chỉ
- ngày thành lập
- ngày niêm yết
- vốn điều lệ
- số nhân viên
- lãnh đạo
- mô hình kinh doanh

### 2.2 Truy xuất dữ liệu giá lịch sử OHLCV

Ví dụ:

```text
gia co phieu FPT 3 thang gan nhat
```

Dữ liệu trả về gồm:

- time
- open
- high
- low
- close
- volume

### 2.3 Tính chỉ báo kỹ thuật

Hỗ trợ:

- SMA
- RSI

Ví dụ:

```text
RSI 14 cua FPT trong 3 thang gan nhat
```

```text
SMA 20 cua VCB tu 2023-01-01 den 2023-06-30
```

### 2.4 Tin tức theo mã chứng khoán

Ví dụ:

```text
tin tuc FPT gan day
```

Hệ thống lấy danh sách tin tức gần đây theo ticker.

### 2.5 Tư vấn đầu tư sơ bộ

Ví dụ:

```text
co nen dau tu MWG luc nay khong
```

Luồng xử lý:

```text
company_info
+ latest_prices
+ news
+ financials nếu lấy được
→ LLM synthesizer
→ nhận xét đầu tư thận trọng
```


## 3. Chức năng best-effort / hạn chế hiện tại

### 3.1 Financial Tool

Module báo cáo tài chính được thiết kế theo hướng best-effort. Trong môi trường hiện tại, một số source của `vnstock.Finance` có thể lỗi như:

- VCI lỗi thiếu key `data`
- KBS có thể lỗi 404
- TCBS không được class Finance hiện tại hỗ trợ

Vì vậy module tài chính không nên làm crash toàn bộ hệ thống. Nếu không lấy được dữ liệu tài chính, hệ thống nên trả `available = false` hoặc thông báo thiếu dữ liệu.


## 4. Cấu trúc thư mục

```text
project/
├── app/
│   ├── main.py
│   ├── config.py
│   │
│   ├── api/
│   │   ├── routes/
│   │   │   ├── query.py
│   │   │   ├── market.py
│   │   │   └── company.py
│   │   └── deps.py
│   │
│   ├── agents/
│   │   ├── orchestrator.py
│   │   ├── intent_router.py
│   │   ├── response_generator.py
│   │   └── llm_synthesizer.py
│   │
│   ├── tools/
│   │   ├── company_tool.py
│   │   ├── market_data_tool.py
│   │   ├── news_tool.py
│   │   ├── report_tool.py
│   │   └── financial_tool.py
│   │
│   ├── services/
│   │   ├── technical_analysis.py
│   │   ├── sentiment_service.py
│   │   ├── recommendation_service.py
│   │   └── retrieval_service.py
│   │
│   ├── schemas/
│   │   ├── request.py
│   │   ├── response.py
│   │   └── domain.py
│   │
│   ├── utils/
│   │   ├── normalizers.py
│   │   ├── validators.py
│   │   ├── date_parser.py
│   │   ├── ticker_parser.py
│   │   └── helpers.py
│   │
│   ├── data/
│   │   ├── cache/
│   │   ├── raw/
│   │   └── vector_store/
│   │
│   └── tests/
│
├── scripts/
│   ├── __init__.py
│   └── build_symbol_cache.py
│
├── notebooks/
├── requirements.txt
├── .env
├── .env.example
└── README.md
```

## 5. Cài đặt

### 5.1 Tạo môi trường ảo

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.venv\Scripts\activate
```

### 5.2 Cài thư viện

```bash
pip install -r requirements.txt
```

## 6. Cấu hình môi trường

Tạo file `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
USE_LLM_ROUTER=false
```

Giải thích:

- `GEMINI_API_KEY`: dùng cho Gemini intent router hoặc LLM synthesizer.
- `USE_LLM_ROUTER=false`: dùng rule-based router khi đang dev hoặc khi Gemini hết quota.
- `USE_LLM_ROUTER=true`: bật Gemini router khi cần demo khả năng hiểu ngôn ngữ tự nhiên.


## 7. Cache danh sách mã chứng khoán

Vnstock có rate limit, nên không nên gọi `Listing().all_symbols()` ở mỗi request.

Chạy script sau để tạo cache:

```bash
python -m scripts.build_symbol_cache
```

Sau khi chạy xong, hệ thống sẽ có file:

```text
app/data/cache/symbols.json
```

Từ đó `is_valid_ticker()` sẽ đọc từ cache thay vì gọi API liên tục.

## 8. Chạy server

```bash
uvicorn app.main:app --reload
```

Mở Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## 9. API chính

### POST `/query/`

Request body:

```json
{
  "question": "RSI 14 cua FPT trong 3 thang gan nhat"
}
```

Response:

```json
{
  "question": "RSI 14 cua FPT trong 3 thang gan nhat",
  "answer": "Kết quả phân tích kỹ thuật RSI 14 của FPT: ..."
}
```

## 10. Câu hỏi test mẫu

### Company Info

```json
{
  "question": "cho tôi thông tin doanh nghiệp FPT"
}
```

### Price History

```json
{
  "question": "gia co phieu FPT 3 thang gan nhat"
}
```

### RSI

```json
{
  "question": "RSI 14 cua FPT trong 3 thang gan nhat"
}
```

### SMA

```json
{
  "question": "SMA 20 cua VCB tu 2023-01-01 den 2023-06-30"
}
```

### News

```json
{
  "question": "tin tuc FPT gan day"
}
```

### Investment Recommendation

```json
{
  "question": "co nen dau tu MWG luc nay khong"
}
```

## 11. Luồng xử lý chi tiết

### 11.1 Câu hỏi kỹ thuật

Ví dụ:

```text
RSI 14 cua FPT trong 3 thang gan nhat
```

Luồng:

```text
intent_router
→ intent = technical_analysis
→ ticker = FPT
→ indicator = RSI 14
→ date_range = 3M
→ market_data_tool.get_price_history()
→ technical_analysis.compute_rsi()
→ response_generator.format_technical_analysis()
```

### 11.2 Câu hỏi đầu tư

Ví dụ:

```text
co nen dau tu FPT luc nay khong
```

Luồng:

```text
intent_router
→ intent = investment_recommendation
→ orchestrator lấy company_info, price, news, financials nếu có
→ llm_synthesizer sinh nhận xét đầu tư
→ response_generator trả answer
```

## 12. Ghi chú về rate limit

Trong quá trình dev, nên hạn chế test liên tục câu hỏi đầu tư vì câu này có thể gọi nhiều tool cùng lúc:

- company info
- price history
- news
- financials
- Gemini synthesizer


## 13. Hướng phát triển tiếp theo

### 13.1 RAG báo cáo phân tích

Thêm pipeline:

```text
PDF reports
→ extract text
→ chunk
→ embedding
→ vector store
→ retrieve top-k chunks
→ LLM synthesis
```

### 13.2 Sentiment bằng LLM

Hiện tại news mới dừng ở mức lấy tin. Có thể thêm:

```text
news title + summary
→ LLM classify sentiment
→ aggregate sentiment by ticker/sector
```

### 13.3 Dashboard

Có thể thêm giao diện:

- Streamlit
- React
- simple chart OHLCV/SMA/RSI

