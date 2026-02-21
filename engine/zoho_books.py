# =============================================================
# engine/zoho_books.py  —  Zoho Books Draft PO banana
# =============================================================
# Abhi yeh commented hai main.py mein.
# Jab Zoho credentials ready ho tab use karna.
# =============================================================

import requests
from config import ZOHO_CLIENT_ID, ZOHO_CLIENT_SECRET, ZOHO_REFRESH_TOKEN, ZOHO_ORG_ID


def get_access_token():
    """Zoho ka fresh access token lo."""
    url = "https://accounts.zoho.in/oauth/v2/token"
    resp = requests.post(url, params={
        "refresh_token": ZOHO_REFRESH_TOKEN,
        "client_id":     ZOHO_CLIENT_ID,
        "client_secret": ZOHO_CLIENT_SECRET,
        "grant_type":    "refresh_token",
    })
    resp.raise_for_status()
    data = resp.json()
    if "access_token" not in data:
        raise Exception(f"Token nahi mila: {data}")
    return data["access_token"]


def get_vendor_id(token: str, vendor_name: str) -> str:
    """Vendor ka Zoho ID dhundho naam se."""
    resp = requests.get(
        "https://books.zoho.in/api/v3/contacts",
        headers={"Authorization": f"Zoho-oauthtoken {token}"},
        params={"organization_id": ZOHO_ORG_ID, "contact_type": "vendor", "search_text": vendor_name},
    )
    resp.raise_for_status()
    contacts = resp.json().get("contacts", [])
    if not contacts:
        raise Exception(f"Vendor '{vendor_name}' Zoho Books mein nahi mila! Pehle add karo.")
    return contacts[0]["contact_id"]


def create_purchase_order(vendor_name: str, bill_number: str, items: list) -> str:
    """
    Zoho Books mein DRAFT Purchase Order banao.
    items = process_bill ka output (vendor_price wale items)
    Returns PO number.
    """
    print(f"\n  Zoho Books se connect ho raha hai...")
    token     = get_access_token()
    vendor_id = get_vendor_id(token, vendor_name)

    line_items = []
    for item in items:
        line_items.append({
            "name":     item["item_name"],
            "quantity": item["qty"],
            "rate":     item["vendor_price"],  # ← humara calculated price
        })

    payload = {
        "vendor_id":             vendor_id,
        "purchaseorder_number":  bill_number,
        "status":                "draft",
        "line_items":            line_items,
    }

    resp = requests.post(
        "https://books.zoho.in/api/v3/purchaseorders",
        json=payload,
        headers={"Authorization": f"Zoho-oauthtoken {token}", "Content-Type": "application/json"},
        params={"organization_id": ZOHO_ORG_ID},
    )
    resp.raise_for_status()

    po_num = resp.json()["purchaseorder"]["purchaseorder_number"]
    print(f"  ✅ Zoho PO Bana: {po_num} (Draft)")
    return po_num