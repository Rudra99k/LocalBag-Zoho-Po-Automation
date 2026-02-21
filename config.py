# =============================================================
# config.py  —  Sab settings ek jagah
# =============================================================

# ── VENDOR MAP ────────────────────────────────────────────────
# Left  = PDF/image mein jo restaurant naam aata hai
# Right = us vendor ki Python file
# IMPORTANT: Left side exactly wahi likhna jo PDF mein aata hai
VENDOR_MAP = {
    "Punjab Dairy":               "vendors.punjab_dairy",
    "Sindhi Namkeen & DryFruits": "vendors.sindhi_namkeen",
    "Sindhi Namkeen":             "vendors.sindhi_namkeen",
    "Green Kisan Mandi":          "vendors.green_kisan",
}

# ── ZOHO BOOKS ────────────────────────────────────────────────
# Yeh baad mein bharenge — abhi as-is rakhna
ZOHO_CLIENT_ID     = "YAHAN_CLIENT_ID_DALENGE"
ZOHO_CLIENT_SECRET = "YAHAN_SECRET_DALENGE"
ZOHO_REFRESH_TOKEN = "YAHAN_REFRESH_TOKEN_DALENGE"
ZOHO_ORG_ID        = "YAHAN_ORG_ID_DALENGE"