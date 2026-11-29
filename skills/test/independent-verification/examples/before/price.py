def discounted(price, percent):
    """Apply a percentage discount and round to the nearest 100 won."""
    return round(price * (1 - percent / 100), -2)
