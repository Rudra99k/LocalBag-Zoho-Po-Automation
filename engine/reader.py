# =============================================================
# engine/reader.py  —  Bill Reader (PDF + Image)
# =============================================================
import re, os, platform
import pdfplumber
import pytesseract
from PIL import Image, ImageEnhance

# Windows pe zaruri hai
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def read_bill(filepath: str) -> dict:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return _read_deonde_pdf(filepath)
    elif ext in [".jpg", ".jpeg", ".png", ".webp"]:
        return _read_image_bill(filepath)
    else:
        raise ValueError(f"'{ext}' support nahi hai. PDF, JPG, PNG use karo.")


# ── PDF READER (deonde.co) ────────────────────────────────────
def _read_deonde_pdf(filepath):
    with pdfplumber.open(filepath) as pdf:
        full_text = "\n".join(p.extract_text() or "" for p in pdf.pages)

    result = {"vendor_name":"Unknown","bill_number":"N/A",
              "bill_date":"N/A","source_type":"pdf","items":[]}

    m = re.search(r"Restaurant:\s*(.+)", full_text)
    if m: result["vendor_name"] = m.group(1).strip()

    m = re.search(r"Order\s*#\s*(\d+)", full_text)
    if m: result["bill_number"] = m.group(1).strip()

    m = re.search(r"Order Date:\s*([\d\-/]+ +[\d:]+ *[APMapm]*)", full_text)
    if m: result["bill_date"] = m.group(1).strip()

    lines = full_text.split("\n")
    in_items = False
    for line in lines:
        if "ORDER SUMMARY" in line.upper():
            in_items = True; continue
        if not in_items: continue
        if re.search(r"Sub Total|Delivery Fee|Convenience|Order Total|Thank You", line, re.I):
            break
        # Pattern: NO. ITEM QTY PRICE - TOTAL
        m = re.match(
            r"^\s*\d+\s+(.+?)\s+(\d+)\s+[₹Rs]?\s*([\d,]+\.?\d*)\s+[-–]\s+[₹Rs]?\s*([\d,]+\.?\d*)",
            line.strip()
        )
        if m:
            result["items"].append({
                "item_name": m.group(1).strip(),
                "quantity":  int(m.group(2)),
                "price":     float(m.group(3).replace(",","")),
                "category":  "",   # PDF mein category nahi hoti
                "prefix":    "",   # PDF mein prefix nahi hota
            })
    return result


# ── IMAGE READER (Green Kisan manual bills) ───────────────────
def _read_image_bill(filepath):
    img = Image.open(filepath)
    w, h = img.size
    if w > h:
        img = img.rotate(90, expand=True)

    # Best preprocessing combo (tested)
    attempt = img.convert("L")
    attempt = ImageEnhance.Contrast(attempt).enhance(1.5)
    attempt = ImageEnhance.Sharpness(attempt).enhance(2.0)
    attempt = attempt.resize((attempt.width*3, attempt.height*3), Image.LANCZOS)

    text = pytesseract.image_to_string(attempt, config="--psm 6 --oem 3")

    result = {"vendor_name":"Unknown","bill_number":"N/A",
              "bill_date":"N/A","source_type":"image","items":[]}

    lines = text.split("\n")

    # ── Vendor naam ───────────────────────────────────────────
    for line in lines:
        up = line.upper()
        if "GREEN KISAN" in up or ("KISAN" in up and "MANDI" in up):
            result["vendor_name"] = "Green Kisan Mandi"; break
        if "SINDHI" in up and "NAMKEEN" in up:
            result["vendor_name"] = "Sindhi Namkeen";    break
        if "PUNJAB" in up and "DAIRY" in up:
            result["vendor_name"] = "Punjab Dairy";      break

    # ── Bill number ───────────────────────────────────────────
    for line in lines:
        m = re.search(r"Bill\s*No[:\s]+([A-Z0-9\-]+)", line, re.I)
        if m: result["bill_number"] = m.group(1).strip(); break

    # ── Date ──────────────────────────────────────────────────
    for line in lines:
        m = re.search(r"Date\s*[:\s]*([\d/\-]+)", line, re.I)
        if m: result["bill_date"] = m.group(1).strip(); break

    # ── PREFIX → CATEGORY map ─────────────────────────────────
    PREFIX_CAT = {
        "V":   "Vegetable",
        "F":   "Fruit",
        "GKM": "Seeds",
        "MD":  "Dairy",
        "M":   "Dairy",
    }

    # ── Items extract karo ────────────────────────────────────
    for line in lines:
        up = line.strip().upper()
        if len(up) < 10: continue

        # Pattern: serial + prefix + name + qty + rate
        # e.g: "1 V AALOO NEW 2.018 25.00 50.45"
        m = re.search(
            r'\b(\d{1,2})\s+'           # serial number
            r'(V|F|GKM|MD|M)\s+'        # prefix
            r'([A-Z][A-Z\s]{2,25}?)\s+' # item name
            r'([\d]+\.[\d]{2,3})\s+'    # qty
            r'([\d]+\.[\d]{1,2})',       # rate
            up
        )
        if m:
            prefix   = m.group(2).strip()
            name_raw = m.group(3).strip()
            qty      = float(m.group(4))
            rate     = float(m.group(5))

            # Clean name
            name = re.sub(r'\s+[A-Z]$', '', name_raw).strip().title()
            if len(name) < 2: continue

            # Skip header/footer lines
            if any(s in name.upper() for s in ["GST","TOTAL","DISC","ROUND","CGST","SGST"]):
                continue

            category = PREFIX_CAT.get(prefix, "")

            result["items"].append({
                "item_name": name,
                "quantity":  qty,
                "price":     rate,
                "category":  category,
                "prefix":    prefix,   # ← prefix pass karo green_kisan.py ko
            })
            continue

        # Fallback: GKM items often come without serial
        # e.g: "GKM PUMPKIN SEED 10 1 80.00 80.00"
        m = re.search(
            r'\b(GKM)\s+'
            r'([A-Z][A-Z\s]{2,25}?)\s+'
            r'(\d+)\s+'
            r'([\d]+\.[\d]{1,2})\s+'
            r'([\d]+\.[\d]{1,2})',
            up
        )
        if m:
            prefix   = "GKM"
            name_raw = m.group(2).strip()
            qty      = float(m.group(3))
            rate     = float(m.group(4))
            name     = name_raw.title()
            if len(name) < 3: continue

            result["items"].append({
                "item_name": name,
                "quantity":  qty,
                "price":     rate,
                "category":  "Seeds",
                "prefix":    "GKM",
            })

    return result


if __name__ == "__main__":
    files = [
        "/mnt/user-data/uploads/Order_Details__1204438.pdf",
        "/mnt/user-data/uploads/WhatsApp_3jan_Image_2026-01-11_at_1_42_09_PM.jpeg",
    ]
    for f in files:
        print(f"\n{'='*65}\nFILE: {f.split('/')[-1]}")
        d = read_bill(f)
        print(f"Vendor: {d['vendor_name']}  |  Bill#: {d['bill_number']}")
        print(f"Items ({len(d['items'])}):")
        for it in d["items"]:
            pfx = f"[{it['prefix']}]" if it.get('prefix') else ""
            print(f"  {pfx:<6} {it['item_name']:<30} x{it['quantity']}  @Rs{it['price']}  {it['category']}")