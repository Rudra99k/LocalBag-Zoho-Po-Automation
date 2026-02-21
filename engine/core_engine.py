# =============================================================
# engine/core_engine.py  —  Discount Engine
# =============================================================
import importlib
from config import VENDOR_MAP

def process_bill(vendor_name: str, items: list) -> list:
    module_path = VENDOR_MAP.get(vendor_name)

    if not module_path:
        print(f"\n  ⚠️  '{vendor_name}' config.py mein nahi hai! Discount nahi lagega.")
        for item in items:
            item.update({
                "vendor_price": item["billed_rate"],
                "discount": 0.0,
                "line_total": round(item["billed_rate"] * item["qty"], 2),
                "rule_used": "VENDOR_NAHI_MILA",
                "warning": f"Vendor '{vendor_name}' config mein add karo",
            })
        return items

    vendor_module = importlib.import_module(module_path)

    print(f"\n  {'ITEM':<38} {'QTY':>6}  {'BILL':>7}  {'HUME':>7}  {'BACH':>7}  {'TOTAL':>9}  RULE")
    print(f"  {'─'*95}")

    results = []
    for item in items:
        r = vendor_module.apply_rule(
            item_name   = item["item_name"],
            billed_rate = float(item.get("billed_rate", 0)),
            qty         = float(item.get("qty", 1)),
            row         = item,
        )
        item.update(r)
        results.append(item)

        warn = f"  ← {item['warning'][:35]}" if item["warning"] else ""
        print(f"  {item['item_name']:<38} {item['qty']:>6.3f}"
              f"  Rs{item['billed_rate']:>5.0f}"
              f"  Rs{item['vendor_price']:>5.2f}"
              f"  Rs{item['discount']:>5.2f}"
              f"  Rs{item['line_total']:>7.2f}"
              f"  [{item['rule_used']}]{warn}")

    return results