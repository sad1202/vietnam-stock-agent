from pathlib import Path

folders = [
    "app/api/routes",
    "app/agents",
    "app/tools",
    "app/services",
    "app/schemas",
    "app/utils",
    "app/data/cache",
    "app/data/raw",
    "app/data/vector_store",
    "app/tests",
    "notebooks",
]

files = [
    "app/main.py",
    "app/config.py",
    "app/api/routes/query.py",
    "app/api/routes/market.py",
    "app/api/routes/company.py",
    "app/api/deps.py",
    "app/agents/orchestrator.py",
    "app/agents/intent_router.py",
    "app/agents/response_generator.py",
    "app/tools/company_tool.py",
    "app/tools/market_data_tool.py",
    "app/tools/news_tool.py",
    "app/tools/report_tool.py",
    "app/tools/financial_tool.py",
    "app/services/technical_analysis.py",
    "app/services/sentiment_service.py",
    "app/services/recommendation_service.py",
    "app/services/retrieval_service.py",
    "app/schemas/request.py",
    "app/schemas/response.py",
    "app/schemas/domain.py",
    "app/utils/date_parser.py",
    "app/utils/ticker_parser.py",
    "app/utils/validators.py",
    "app/utils/helpers.py",
    "app/tests/test_market_data.py",
    "app/tests/test_indicators.py",
    "app/tests/test_router.py",
    "app/__init__.py",
    "app/api/__init__.py",
    "app/api/routes/__init__.py",
    "app/agents/__init__.py",
    "app/tools/__init__.py",
    "app/services/__init__.py",
    "app/schemas/__init__.py",
    "app/utils/__init__.py",
    "app/tests/__init__.py",
    "requirements.txt",
    ".env",
    "README.md",
]

for folder in folders:
    Path(folder).mkdir(parents=True, exist_ok=True)

for file in files:
    Path(file).touch(exist_ok=True)

print("Done.")