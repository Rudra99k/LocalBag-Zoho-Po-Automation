# =============================================================
# vendors/punjab_dairy.py  —  Punjab Dairy
# =============================================================
# Excel se liya gaya:
#   MRP  = unka official price (bill pe yahi aata hai)
#   VP   = hume milta hai (kam wala)
# RULES:
#   NET  = seedha VP use karo
#   SAME = koi discount nahi, MRP pe hi
#   PCT5 = MRP ka 5% off
#   PCT4 = MRP ka 4% off
# =============================================================

ITEM_TABLE = {
    # ── DAIRY ──────────────────────────────────────────────────
    "amul malai paneer":                 {"mrp": 95,   "vp": 90,  "rule": "NET"},
    "fresh malai paneer 500gm":          {"mrp": 200,  "vp": 180, "rule": "NET"},  # online order
    "fresh malai paneer":                {"mrp": 200,  "vp": 180, "rule": "NET"},
    "mother dairy paneer":               {"mrp": 95,   "vp": 90,  "rule": "NET"},
    "paneer":                            {"mrp": 95,   "vp": 90,  "rule": "NET"},
    "arlys veg tofu":                    {"mrp": 60,   "vp": 55,  "rule": "NET"},
    "arlys masala tofu":                 {"mrp": 50,   "vp": 45,  "rule": "NET"},
    "arlys zero cholesterol tofu":       {"mrp": 50,   "vp": 45,  "rule": "NET"},
    "amul masti dahi 400g":              {"mrp": 35,   "vp": 34,  "rule": "NET"},
    "amul masti dahi 1kg":               {"mrp": 77,   "vp": 75,  "rule": "NET"},
    "mother dairy classic dahi 1kg":     {"mrp": 110,  "vp": 105, "rule": "NET"},
    "epigamia dahi":                     {"mrp": 60,   "vp": 55,  "rule": "NET"},
    "epigamia zero sugar":               {"mrp": 70,   "vp": 65,  "rule": "NET"},
    "metro dahi matka 1kg":              {"mrp": 100,  "vp": 95,  "rule": "NET"},
    "metro dahi matka 450g":             {"mrp": 52,   "vp": 49,  "rule": "NET"},
    "nestle a+":                         {"mrp": 75,   "vp": 70,  "rule": "NET"},
    "nestle lactose free 200g":          {"mrp": 45,   "vp": 43,  "rule": "NET"},
    "amul lactose free 250ml":           {"mrp": 26,   "vp": 26,  "rule": "SAME"},
    "dhampur sugar 1kg":                 {"mrp": 65,   "vp": 60,  "rule": "NET"},
    # ── MILK ───────────────────────────────────────────────────
    "amul toned milk":                   {"mrp": 57,   "vp": 57,  "rule": "SAME"},
    "amul toned milk - 1l":              {"mrp": 57,   "vp": 57,  "rule": "SAME"},
    "amul full cream milk":              {"mrp": 69,   "vp": 69,  "rule": "SAME"},
    "amul full cream milk - 1l":         {"mrp": 69,   "vp": 69,  "rule": "SAME"},
    "amul cow milk":                     {"mrp": 59,   "vp": 59,  "rule": "SAME"},
    # ── READY MIX ──────────────────────────────────────────────
    "dosa batter 500g":                  {"mrp": 35,   "vp": 32,  "rule": "NET"},
    "dosa batter 1000g":                 {"mrp": 70,   "vp": 65,  "rule": "NET"},
    "nariyal chutney 150g":              {"mrp": 25,   "vp": 22,  "rule": "NET"},
    # ── BEVERAGES ──────────────────────────────────────────────
    "750ml coke":                        {"mrp": 40,   "vp": None,"rule": "PCT5"},
    "coke":                              {"mrp": 40,   "vp": None,"rule": "PCT5"},
    "cold drink":                        {"mrp": 40,   "vp": None,"rule": "PCT5"},
    "lahori jeera":                      {"mrp": 10,   "vp": 10,  "rule": "SAME"},
    "arora lemon":                       {"mrp": 10,   "vp": 10,  "rule": "SAME"},
    "tonic water":                       {"mrp": 60,   "vp": None,"rule": "PCT5"},
    "ginger ale":                        {"mrp": 60,   "vp": None,"rule": "PCT5"},
    "red bull":                          {"mrp": 125,  "vp": None,"rule": "PCT5"},
    "yakult blue":                       {"mrp": 100,  "vp": None,"rule": "PCT5"},
    "yakult mango":                      {"mrp": 100,  "vp": None, "rule": "PCT5"},
    "yakult red":                       {"mrp": 90,   "vp": None, "rule": "PCT5"},
    "bisleri 1l":                        {"mrp": None, "vp": None,"rule": "SAME"},
    "bisleri 2l":                        {"mrp": None, "vp": None,"rule": "SAME"},
    # ── CHOCOLATES ─────────────────────────────────────────────
    "amul chocolate":                    {"mrp": None, "vp": None,"rule": "PCT5"},
    "cadbury":                           {"mrp": None, "vp": None,"rule": "PCT5"},
    "harvest":                           {"mrp": None, "vp": None,"rule": "PCT4"},
    # ── SNACKS ─────────────────────────────────────────────────
    "kaleva salt chips":                 {"mrp": 110,  "vp": 90,  "rule": "NET"},
    "knb toast sooji khas khas elaichi 350g": {"mrp": 89, "vp": 75, "rule": "NET"},
    "knb atta patti biscuit":            {"mrp": 113,  "vp": 85,  "rule": "NET"},
    "kissan ketchup pouch 850g":         {"mrp": 100,  "vp": 95,  "rule": "NET"},
    # ── ACHAR ──────────────────────────────────────────────────
    "chagan magan marwadi mirch":        {"mrp": 135,  "vp": 130, "rule": "NET"},
    "aam achar":                         {"mrp": 120,  "vp": 120, "rule": "SAME"},
    "mix achar":                         {"mrp": 120,  "vp": 120, "rule": "SAME"},
    "red mirchi achar":                  {"mrp": 130,  "vp": 130, "rule": "SAME"},
    "green mirchi achar":                {"mrp": 130,  "vp": 130, "rule": "SAME"},
    # ── OTHER ──────────────────────────────────────────────────
    "soya chaap 250g":                   {"mrp": 40,   "vp": 35,  "rule": "NET"},
}


def _find(name):
    key = name.strip().lower()
    if key in ITEM_TABLE: return ITEM_TABLE[key]
    for k, v in ITEM_TABLE.items():
        if key in k or k in key: return v
    return None

def apply_rule(item_name, billed_rate, qty, row):
    info = _find(item_name)
    if not info:
        return {"vendor_price": billed_rate, "discount": 0.0,
                "line_total": round(billed_rate*qty,2), "rule_used": "UNKNOWN",
                "warning": f"'{item_name}' list mein nahi! ITEM_TABLE mein add karo."}
    rule = info["rule"]
    mrp  = info["mrp"] or billed_rate
    vp   = info["vp"]
    if rule == "NET":   final = float(vp)
    elif rule == "SAME":final = float(mrp)
    elif rule == "PCT5":final = round(float(mrp)*0.95, 2)
    elif rule == "PCT4":final = round(float(mrp)*0.96, 2)
    else:               final = billed_rate
    return {"vendor_price": final, "discount": round(billed_rate-final,2),
            "line_total": round(final*qty,2), "rule_used": rule, "warning": ""}