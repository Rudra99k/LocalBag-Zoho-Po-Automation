# =============================================================
# main.py  —  PURA AUTOMATION YAHAN SE SHURU HOTA HAI
# =============================================================
#
# KAISE USE KARNA HAI:
#
#   OPTION 1 — Bill files directly do (photo ya PDF):
#     python main.py bills/order1.pdf bills/kisan_bill.jpg
#
#   OPTION 2 — bills/ folder mein sab files auto-process:
#     python main.py
#
# Flow:
#   bill file → reader.py padhega → discount lagega → result dikhega
#   Zoho PO banana ka code ready hai — credentials daalo tab on karo
# =============================================================

import sys
import os
from engine.reader      import read_bill
from engine.core_engine import process_bill
# from engine.zoho_books import create_purchase_order  # ← Zoho ready hone pe uncomment


# ── BILLS FOLDER — yahan apni bill files rakhna ──────────────
BILLS_FOLDER = "bills"

# Supported file types
SUPPORTED = (".pdf", ".jpg", ".jpeg", ".png", ".webp")


# ─────────────────────────────────────────────────────────────
# STEP 1: Konsi files process karni hain?
# ─────────────────────────────────────────────────────────────

if len(sys.argv) > 1:
    # Command line se files di hain: python main.py file1.pdf file2.jpg
    bill_files = sys.argv[1:]
else:
    # bills/ folder se automatically sab files uthao
    if not os.path.exists(BILLS_FOLDER):
        os.makedirs(BILLS_FOLDER)
        print(f"'{BILLS_FOLDER}/' folder banaya. Isme apni bill files (PDF/JPG) rakho aur dobara chalao.")
        exit()

    bill_files = [
        os.path.join(BILLS_FOLDER, f)
        for f in sorted(os.listdir(BILLS_FOLDER))
        if f.lower().endswith(SUPPORTED)
    ]

    if not bill_files:
        print(f"'{BILLS_FOLDER}/' folder mein koi PDF ya JPG nahi mili!")
        print(f"Bill files yahan rakho: {BILLS_FOLDER}/")
        exit()


print(f"\n{'=' * 70}")
print(f"  LOCALBAG PO SYSTEM")
print(f"  {len(bill_files)} bill(s) mili — processing shuru...")
print(f"{'=' * 70}")


# ─────────────────────────────────────────────────────────────
# STEP 2: Har bill padhna + discount lagana
# ─────────────────────────────────────────────────────────────

grand_billed = 0
grand_we_pay = 0
all_results  = []
errors       = []

for filepath in bill_files:
    filename = os.path.basename(filepath)

    print(f"\n\n{'═' * 70}")
    print(f"  📄 FILE: {filename}")
    print(f"{'═' * 70}")

    # ── Bill padhna ─────────────────────────────────────────
    try:
        bill_data = read_bill(filepath)
    except Exception as e:
        print(f"  ❌ ERROR reading file: {e}")
        errors.append({"file": filename, "error": str(e)})
        continue

    vendor      = bill_data["vendor_name"]
    bill_number = bill_data["bill_number"]
    bill_date   = bill_data["bill_date"]
    raw_items   = bill_data["items"]

    print(f"  Vendor  : {vendor}")
    print(f"  Bill #  : {bill_number}")
    print(f"  Date    : {bill_date}")
    print(f"  Items   : {len(raw_items)} paye")

    if not raw_items:
        print(f"  ⚠️  Koi items nahi mile! Bill photo aur saaf karo ya manually check karo.")
        errors.append({"file": filename, "error": "No items found in bill"})
        continue

    # ── Items ko engine format mein convert karo ────────────
    items = [
        {
            "item_name":   it["item_name"],
            "billed_rate": float(it.get("price", 0)),
            "qty":         float(it.get("quantity", 1)),
            "category":    it.get("category", ""),
        }
        for it in raw_items
    ]

    # ── Discount lagao ──────────────────────────────────────
    processed = process_bill(vendor, items)

    # ── Is bill ki summary ──────────────────────────────────
    v_billed = sum(i["billed_rate"] * i["qty"] for i in processed)
    v_we_pay = sum(i["line_total"]             for i in processed)
    v_saved  = v_billed - v_we_pay

    print(f"\n  {'─' * 55}")
    print(f"  Bill ka Total    : Rs {v_billed:>9.2f}")
    print(f"  Hum Denge        : Rs {v_we_pay:>9.2f}")
    print(f"  Is Bill Bachat   : Rs {v_saved:>9.2f}")
    print(f"  {'─' * 55}")

    grand_billed += v_billed
    grand_we_pay += v_we_pay

    result_entry = {
        "file":        filename,
        "vendor":      vendor,
        "bill_number": bill_number,
        "items":       processed,
        "v_billed":    v_billed,
        "v_we_pay":    v_we_pay,
    }
    all_results.append(result_entry)

    # ── ZOHO BOOKS — DRAFT PO BANANA ────────────────────────
    # Jab Zoho credentials ready ho tab neeche uncomment karna:
    #
    # try:
    #     po_number = create_purchase_order(vendor, bill_number, processed)
    #     result_entry["zoho_po"] = po_number
    # except Exception as e:
    #     print(f"  ❌ Zoho Error: {e}")
    #     result_entry["zoho_po"] = f"ERROR: {e}"


# ─────────────────────────────────────────────────────────────
# STEP 3: Grand Summary
# ─────────────────────────────────────────────────────────────

if all_results:
    grand_saved = grand_billed - grand_we_pay

    print(f"\n\n{'=' * 70}")
    print(f"  GRAND SUMMARY — SARE VENDORS")
    print(f"{'=' * 70}")
    print(f"  {'VENDOR':<28} {'BILL':>10}  {'HUME':>10}  {'BACHAT':>10}")
    print(f"  {'─' * 63}")

    for r in all_results:
        zoho_info = f"  PO:{r.get('zoho_po','—')}" if r.get("zoho_po") else ""
        print(f"  {r['vendor']:<28} "
              f"Rs{r['v_billed']:>8.2f}  "
              f"Rs{r['v_we_pay']:>8.2f}  "
              f"Rs{r['v_billed']-r['v_we_pay']:>8.2f}"
              f"{zoho_info}")

    print(f"  {'─' * 63}")
    print(f"  {'KULL TOTAL':<28} "
          f"Rs{grand_billed:>8.2f}  "
          f"Rs{grand_we_pay:>8.2f}  "
          f"Rs{grand_saved:>8.2f}")
    print(f"{'=' * 70}")
    print(f"\n  💰 AAJ KI KULL BACHAT : Rs {grand_saved:.2f}")
    print(f"{'=' * 70}")

if errors:
    print(f"\n\n  ⚠️  ERRORS ({len(errors)}):")
    for e in errors:
        print(f"  {e['file']}: {e['error']}")