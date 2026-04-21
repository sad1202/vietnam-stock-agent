import re


def parse_date_range(text: str) -> dict:
    if not text or not isinstance(text, str):
        return {}

    text = text.lower().strip()

    match = re.search(r"từ\s*(\d{4}-\d{2}-\d{2})\s*đến\s*(\d{4}-\d{2}-\d{2})", text)
    if match:
        return {
            "type": "absolute",
            "start": match.group(1),
            "end": match.group(2),
        }

    match = re.search(r"(\d+)\s*ngày\s*gần\s*nhất", text)
    if match:
        days = int(match.group(1))
        return {"type": "relative", "period": f"{days}D"}

    match = re.search(r"(\d+)\s*tháng\s*gần\s*nhất", text)
    if match:
        months = int(match.group(1))
        return {"type": "relative", "period": f"{months}M"}

    match = re.search(r"(\d+)\s*năm\s*gần\s*nhất", text)
    if match:
        years = int(match.group(1))
        return {"type": "relative", "period": f"{years}Y"}

    if "hôm nay" in text:
        return {"type": "special", "period": "1D"}

    return {}
