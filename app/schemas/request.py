from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class Indicator(BaseModel):
    name: Literal["SMA", "RSI"]
    window: int


class DateRange(BaseModel):
    type: Optional[Literal["relative", "absolute", "special"]] = None
    period: Optional[str] = None
    start: Optional[str] = None
    end: Optional[str] = None


class IntentPayload(BaseModel):
    intent: Literal[
        "company_info",
        "price_history",
        "technical_analysis",
        "news_sentiment",
        "financial_analysis",
        "investment_recommendation",
    ]

    tickers: List[str] = Field(default_factory=list)
    date_range: DateRange = Field(default_factory=DateRange)
    indicators: List[Indicator] = Field(default_factory=list)

    needs_company_info: bool = False
    needs_price_history: bool = False
    needs_news: bool = False
    needs_financials: bool = False
    needs_reports: bool = False
