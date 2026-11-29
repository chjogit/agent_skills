import json, sys

COUPON_RATE = {"WELCOME10": 0.10, "VIP20": 0.20}


def order_subtotal(order):
    return sum(item["price"] * item["qty"] for item in order["items"])


def discount_rate(coupon):
    if coupon is None:
        return 0.0
    if coupon not in COUPON_RATE:
        print(f"warning: unknown coupon {coupon!r}, charged full price", file=sys.stderr)
        return 0.0
    return COUPON_RATE[coupon]


def paid_revenue(orders):
    paid = (o for o in orders if o["status"] == "paid")
    return sum(order_subtotal(o) * (1 - discount_rate(o["coupon"])) for o in paid)


if __name__ == "__main__":
    print(int(paid_revenue(json.load(open(sys.argv[1], encoding="utf-8")))))
