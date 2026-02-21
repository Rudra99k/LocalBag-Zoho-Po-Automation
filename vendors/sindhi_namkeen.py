# =============================================================
# vendors/sindhi_namkeen.py  —  Sindhi Namkeen & DryFruits
# =============================================================
# RULE: Sab items pe 7% off
# =============================================================

DISCOUNT = 0.07

def apply_rule(item_name, billed_rate, qty, row):
    final      = round(billed_rate * (1 - DISCOUNT), 2)
    return {
        "vendor_price": final,
        "discount":     round(billed_rate - final, 2),
        "line_total":   round(final * qty, 2),
        "rule_used":    "FLAT_7PCT",
        "warning":      "",
    }