from app.utils.validators import refresh_symbol_cache

symbols = refresh_symbol_cache()
print(f"Đã cache {len(symbols)} mã chứng khoán.")
