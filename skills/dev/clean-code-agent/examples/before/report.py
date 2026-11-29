import json, sys

def proc(d):
    r = 0
    for o in d:
        if o["status"] == "paid":
            t = 0
            for i in o["items"]:
                t = t + i["price"] * i["qty"]
            try:
                if o["coupon"] == "WELCOME10":
                    t = t * 0.9
                elif o["coupon"]:
                    t = t * {"VIP20": 0.8}[o["coupon"]]
            except:
                pass
            r = r + t
    return r

print(int(proc(json.load(open(sys.argv[1])))))
