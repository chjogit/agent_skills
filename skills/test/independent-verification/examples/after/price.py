def discounted(price, percent):
    """Apply a percentage discount and round to the nearest 100 won (half up, like the shop's receipts)."""
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    value = price * (100 - percent) / 100
    return int(value // 100 * 100 + (100 if value % 100 >= 50 else 0))
