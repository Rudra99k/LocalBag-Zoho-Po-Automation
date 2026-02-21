# =============================================================
# vendors/green_kisan.py  —  Green Kisan Mandi
# =============================================================
# DISCOUNT RULES:
#   V prefix / Vegetable items  → 10% off
#   F prefix / Fruit items      → 10% off
#   Atta items                  →  7% off
#   GKM prefix / Seeds / Til    →  5% off
#   Dal, Oil, Masala            →  5% off
#   Baaki sab                   →  0%
#
# CATEGORY DETECT ORDER (jo pehle match kare wo lagta hai):
#   1. row["prefix"] — image OCR se aata hai (V/F/GKM)
#   2. row["category"] — manual bills se aata hai (Vegetable/Fruit)
#   3. item_name keywords — PDF se aata hai (name se detect)
# =============================================================

# ── PREFIX → DISCOUNT ────────────────────────────────────────
PREFIX_DISCOUNT = {
    "V":   (0.10, "PCT10"),   # Vegetable
    "F":   (0.10, "PCT10"),   # Fruit
    "GKM": (0.05, "PCT5"),    # Green Kisan Mandi seeds/special items
    "MD":  (0.00, "NO_DISC"), # Dairy — no discount from kisan mandi
    "M":   (0.00, "NO_DISC"),
}

# ── CATEGORY FIELD → DISCOUNT ────────────────────────────────
CATEGORY_DISCOUNT = {
    "vegetable": (0.10, "PCT10"),
    "vegetables":(0.10, "PCT10"),
    "fruit":     (0.10, "PCT10"),
    "fruits":    (0.10, "PCT10"),
    "sabzi":     (0.10, "PCT10"),
    "atta":      (0.07, "PCT7"),
    "flour":     (0.07, "PCT7"),
    "dal":       (0.05, "PCT5"),
    "oil":       (0.05, "PCT5"),
    "masala":    (0.05, "PCT5"),
    "seeds":     (0.05, "PCT5"),
    "seed":      (0.05, "PCT5"),
}

# ── ITEM NAME KEYWORDS → DISCOUNT ────────────────────────────
# PDF mein category/prefix nahi hota, isliye naam se detect karo
ITEM_NAME_RULES = [

    # 10% — VEGETABLES
    (0.10, "PCT10", [
        "aloo", "potato", "onion", "pyaaj", "pyaz",
        "cauliflower", "gobhi", "carrot", "gajar",
        "bhindi", "okra", "dhaniya", "coriander",
        "mooli", "muli", "radish", "lauki", "bottle gourd",
        "arbi", "arvi", "taro", "kheera", "cucumber",
        "beans", "capsicum", "shimla", "tomato", "tamatar",
        "amla", "awla", "gooseberry", "lemon", "nimbu", "nimbo",
        "bathua", "methi", "fenugreek",
        "chukundar", "chukunder", "beetroot",
        "brinjal", "baingan", "haldi", "turmeric",
        "matar", "peas", "adrak", "adrakh", "ginger",
        "tinda", "parwal", "palak", "spinach",
        "turai", "karela", "suran", "kaddu",
        "shimla mirch", "green chili", "hari mirch",
    ]),

    # 10% — FRUITS
    (0.10, "PCT10", [
        "banana", "kela", "papita", "papaya",
        "anaar", "pomegranate", "apple", "seb",
        "kinnu", "kinnow", "chiku", "chickoo",
        "mango", "aam", "grapes", "angoor",
        "watermelon", "tarbooz", "guava", "amrood",
        "orange", "santra", "pear", "nashpati",
        "strawberry", "litchi", "kiwi",
        "plum", "aloo bukhara",
    ]),

    # 7% — ATTA
    (0.07, "PCT7", [
        "multigrain atta", "chakki atta", "atta",
        "maida", "sooji", "suji", "besan",
    ]),

    # 5% — SEEDS
    (0.05, "PCT5", [
        "pumpkin seed", "sunflower seed",
        "chia seed", "flax seed", "alsi",
        "sabja seed", "basil seed",
        "kala til", "safed til", "til", "sesame",
        "melon seed", "seed",
    ]),

    # 5% — OIL
    (0.05, "PCT5", [
        "oil", "tel", "sarso oil", "mustard oil",
        "coconut oil", "groundnut oil",
    ]),

    # 5% — DAL + MASALA
    (0.05, "PCT5", [
        "dal", "daal", "chana dal", "moong dal",
        "masoor", "toor dal", "urad dal",
        "rajma", "chhole", "masala", "jeera",
    ]),
]


def _get_discount(item_name: str, category: str, prefix: str):
    """
    Priority order:
    1. prefix (V/F/GKM) — image bills se
    2. category field — manual bills se
    3. item name keywords — PDF se
    """

    # 1. PREFIX check
    prefix_up = (prefix or "").strip().upper()
    if prefix_up in PREFIX_DISCOUNT:
        rate, label = PREFIX_DISCOUNT[prefix_up]
        return rate, label, f"PREFIX:{prefix_up}"

    # 2. CATEGORY field check
    cat_low = (category or "").strip().lower()
    for kw, (rate, label) in CATEGORY_DISCOUNT.items():
        if kw in cat_low:
            return rate, label, f"CAT:{kw}"

    # 3. ITEM NAME keywords
    name_low = item_name.strip().lower()
    for rate, label, keywords in ITEM_NAME_RULES:
        for kw in keywords:
            if kw in name_low:
                return rate, label, f"NAME:{kw}"

    return 0.0, "NO_DISC", "NO_MATCH"


def apply_rule(item_name: str, billed_rate: float, qty: float, row: dict) -> dict:
    category = row.get("category", "")
    prefix   = row.get("prefix", "")

    rate, label, matched = _get_discount(item_name, category, prefix)

    final      = round(billed_rate * (1 - rate), 2)
    discount   = round(billed_rate - final, 2)
    line_total = round(final * qty, 2)

    warning = ""
    if rate == 0 and item_name.strip():
        warning = f"'{item_name[:30]}' — category detect nahi hua"

    return {
        "vendor_price": final,
        "discount":     discount,
        "line_total":   line_total,
        "rule_used":    label,
        "warning":      warning,
    }


# ── TEST ──────────────────────────────────────────────────────
if __name__ == "__main__":
    tests = [
        # PDF items (no prefix, no category)
        ("Naya Aloo - 500gm",            18,  4,  "", "", "10%"),
        ("Onion - 500gm",                20,  1,  "", "", "10%"),
        ("Cauliflower - 1 Pc (700-900gm)",25, 1,  "", "", "10%"),
        ("Bhindi - 500gm",               70,  1,  "", "", "10%"),
        ("Tomato Desi - 500gm",          35,  2,  "", "", "10%"),
        ("Banana - 6 Pc",                70,  1,  "", "", "10%"),
        ("Anaar - 500gm",               140,  2,  "", "", "10%"),
        ("Apple - Kashmiri - 500gm",     75,  2,  "", "", "10%"),
        ("Multigrain Atta - 10kg",      560,  1,  "", "", "7%"),
        ("Pumpkin Seeds - 100gm",        80,  1,  "", "", "5%"),
        ("Flax Seeds - 200gm",           50,  1,  "", "", "5%"),
        ("Kala Til - 100gm",             35,  1,  "", "", "5%"),
        # Image items (with prefix)
        ("Aaloo New",                    25, 2.018, "", "V", "10%"),
        ("Papita Super",                 55, 2.142, "", "F", "10%"),
        ("Pumpking Seed",                80,  1,  "", "GKM", "5%"),
        # Manual bill (with category)
        ("Tamatar",                      40,  5,  "Vegetable", "", "10%"),
        ("Dhaniya Seeds",                80,  1,  "Seeds",     "", "5%"),
    ]

    print("\n" + "="*80)
    print(f"  {'ITEM':<35} {'EXP':>4}  {'GOT':>4}  {'RULE':<12}  STATUS")
    print("="*80)
    all_ok = True
    for naam, rate, qty, cat, prefix, expected in tests:
        r = apply_rule(naam, rate, qty, {"category": cat, "prefix": prefix})
        got = f"{int(round(r['discount']/rate*100))}%" if r['discount']>0 else "0%"
        ok  = "✅" if got == expected else "❌"
        if got != expected: all_ok = False
        print(f"  {naam:<35} {expected:>4}  {got:>4}  {r['rule_used']:<12}  {ok}")
    print("="*80)
    print(f"  {'✅ SARE RULES SAHI!' if all_ok else '❌ KUCH GALAT HAIN!'}")
    print("="*80)