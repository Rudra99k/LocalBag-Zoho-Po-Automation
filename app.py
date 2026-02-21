# =============================================================
# app.py  —  LocalBag PO System — Web Interface
# =============================================================
# Chalao: python app.py
# Browser mein kholo: http://localhost:5000
# =============================================================

import os, json, uuid, shutil
from flask import Flask, request, jsonify, render_template_string
from werkzeug.utils import secure_filename

# ── CACHE CLEAR — purani .pyc files delete karo ──────────────
# Yeh ensure karta hai ki hamesha nayi files load hon
_base = os.path.dirname(os.path.abspath(__file__))
for _folder in ["vendors", "engine"]:
    _cache = os.path.join(_base, _folder, "__pycache__")
    if os.path.exists(_cache):
        shutil.rmtree(_cache)

from engine.reader      import read_bill
from engine.core_engine import process_bill

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20MB max

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "bills")
ALLOWED       = {".pdf", ".jpg", ".jpeg", ".png", ".webp"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ── ROUTES ────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/process", methods=["POST"])
def process():
    files = request.files.getlist("bills")
    if not files or all(f.filename == "" for f in files):
        return jsonify({"error": "Koi file nahi mili!"}), 400

    results   = []
    errors    = []
    saved     = []

    for f in files:
        if not f.filename:
            continue
        ext = os.path.splitext(f.filename)[1].lower()
        if ext not in ALLOWED:
            errors.append({"file": f.filename, "error": f"Format '{ext}' support nahi"})
            continue
        # Save with unique name to avoid conflicts
        safe_name = f"{uuid.uuid4().hex[:8]}_{secure_filename(f.filename)}"
        filepath  = os.path.join(UPLOAD_FOLDER, safe_name)
        f.save(filepath)
        saved.append((f.filename, filepath))

    for orig_name, filepath in saved:
        try:
            bill_data = read_bill(filepath)
        except Exception as e:
            errors.append({"file": orig_name, "error": str(e)})
            os.remove(filepath)
            continue

        vendor    = bill_data["vendor_name"]
        bill_no   = bill_data["bill_number"]
        bill_date = bill_data["bill_date"]
        raw_items = bill_data["items"]

        if not raw_items:
            errors.append({"file": orig_name,
                           "error": "Koi items nahi mile — photo aur saaf lo"})
            os.remove(filepath)
            continue

        items = [{
            "item_name":   it["item_name"],
            "billed_rate": float(it.get("price", 0)),
            "qty":         float(it.get("quantity", 1)),
            "category":    it.get("category", ""),
        } for it in raw_items]

        processed  = process_bill(vendor, items)
        v_billed   = sum(i["billed_rate"] * i["qty"] for i in processed)
        v_we_pay   = sum(i["line_total"]             for i in processed)

        results.append({
            "file":        orig_name,
            "vendor":      vendor,
            "bill_number": bill_no,
            "bill_date":   bill_date,
            "v_billed":    round(v_billed, 2),
            "v_we_pay":    round(v_we_pay, 2),
            "v_saved":     round(v_billed - v_we_pay, 2),
            "items": [{
                "name":          i["item_name"],
                "qty":           i["qty"],
                "billed_rate":   i["billed_rate"],
                "vendor_price":  i["vendor_price"],
                "discount":      i["discount"],
                "line_total":    i["line_total"],
                "rule":          i["rule_used"],
                "warning":       i["warning"],
            } for i in processed],
        })

        os.remove(filepath)   # cleanup temp file

    grand_billed = sum(r["v_billed"] for r in results)
    grand_we_pay = sum(r["v_we_pay"] for r in results)

    return jsonify({
        "results":       results,
        "errors":        errors,
        "grand_billed":  round(grand_billed, 2),
        "grand_we_pay":  round(grand_we_pay, 2),
        "grand_saved":   round(grand_billed - grand_we_pay, 2),
    })


# ── HTML ──────────────────────────────────────────────────────
HTML = """
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LocalBag PO System</title>
<style>
:root {
  --bg:       #0b0f19;
  --surface:  #131929;
  --border:   #1e2d45;
  --blue:     #3b82f6;
  --blue2:    #1d4ed8;
  --green:    #22c55e;
  --amber:    #f59e0b;
  --red:      #ef4444;
  --text:     #e2e8f0;
  --muted:    #64748b;
  --radius:   12px;
}
* { box-sizing:border-box; margin:0; padding:0; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Segoe UI', sans-serif;
  min-height: 100vh;
}

/* ── HEADER ── */
.header {
  background: linear-gradient(135deg, #0f1f3d 0%, #131929 100%);
  border-bottom: 1px solid var(--border);
  padding: 20px 32px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.logo { font-size: 28px; }
.header h1 { font-size: 20px; font-weight: 700; color: #93c5fd; }
.header p  { font-size: 13px; color: var(--muted); margin-top: 2px; }
.badge {
  margin-left: auto;
  background: #0f3460;
  color: #60a5fa;
  font-size: 11px;
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 20px;
  border: 1px solid #1d4ed8;
}

/* ── MAIN ── */
.main { max-width: 900px; margin: 0 auto; padding: 32px 20px; }

/* ── UPLOAD ZONE ── */
.upload-card {
  background: var(--surface);
  border: 2px dashed var(--border);
  border-radius: var(--radius);
  padding: 48px 32px;
  text-align: center;
  cursor: pointer;
  transition: all .2s;
  margin-bottom: 24px;
  position: relative;
}
.upload-card:hover, .upload-card.drag  {
  border-color: var(--blue);
  background: #0f1e3d;
}
.upload-card input[type=file] {
  position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; height: 100%;
}
.upload-icon { font-size: 48px; margin-bottom: 12px; }
.upload-card h2 { font-size: 18px; color: #93c5fd; margin-bottom: 8px; }
.upload-card p  { font-size: 14px; color: var(--muted); }
.file-types {
  display: flex; gap: 8px; justify-content: center; margin-top: 16px; flex-wrap: wrap;
}
.file-type {
  background: #0f2347;
  color: #60a5fa;
  font-size: 11px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 20px;
  border: 1px solid #1d4ed8;
}

/* ── SELECTED FILES ── */
.selected-files { margin-bottom: 16px; display: none; }
.selected-files h3 { font-size: 13px; color: var(--muted); margin-bottom: 8px; }
.file-pill {
  display: inline-flex; align-items: center; gap: 6px;
  background: #0f2347; color: #93c5fd;
  font-size: 12px; padding: 4px 12px;
  border-radius: 20px; margin: 3px;
  border: 1px solid #1d4ed8;
}
.file-pill span { cursor: pointer; color: var(--muted); }
.file-pill span:hover { color: var(--red); }

/* ── BUTTON ── */
.btn-process {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, var(--blue) 0%, var(--blue2) 100%);
  color: white;
  border: none;
  border-radius: var(--radius);
  font-size: 16px;
  font-weight: 700;
  cursor: pointer;
  transition: opacity .2s, transform .1s;
  margin-bottom: 32px;
  display: flex; align-items: center; justify-content: center; gap: 10px;
}
.btn-process:hover   { opacity: .9; }
.btn-process:active  { transform: scale(.99); }
.btn-process:disabled { opacity: .5; cursor: not-allowed; }

/* ── LOADER ── */
.loader { display:none; text-align:center; padding: 48px; }
.spinner {
  width: 48px; height: 48px;
  border: 3px solid var(--border);
  border-top-color: var(--blue);
  border-radius: 50%;
  animation: spin .8s linear infinite;
  margin: 0 auto 16px;
}
@keyframes spin { to { transform: rotate(360deg); } }
.loader p { color: var(--muted); font-size: 14px; }

/* ── GRAND SUMMARY ── */
.grand-summary {
  display: none;
  background: linear-gradient(135deg, #0f2347 0%, #0f1f3d 100%);
  border: 1px solid #1d4ed8;
  border-radius: var(--radius);
  padding: 24px 28px;
  margin-bottom: 28px;
}
.grand-summary h2 { font-size: 16px; color: #93c5fd; margin-bottom: 16px; }
.summary-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
}
.summary-stat { text-align: center; }
.summary-stat .label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; margin-bottom: 4px; }
.summary-stat .value { font-size: 26px; font-weight: 700; }
.val-billed { color: #94a3b8; }
.val-pay    { color: var(--blue); }
.val-saved  { color: var(--green); }

/* ── VENDOR CARDS ── */
.vendor-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  margin-bottom: 20px;
  overflow: hidden;
}
.vendor-header {
  display: flex; align-items: center; gap: 12px;
  padding: 16px 20px;
  background: #0f1929;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
}
.vendor-icon { font-size: 22px; }
.vendor-name { font-size: 15px; font-weight: 700; color: #93c5fd; }
.vendor-meta { font-size: 12px; color: var(--muted); margin-top: 2px; }
.vendor-savings {
  margin-left: auto;
  text-align: right;
}
.vendor-savings .saved-amt { font-size: 18px; font-weight: 700; color: var(--green); }
.vendor-savings .saved-lbl { font-size: 11px; color: var(--muted); }
.chevron { margin-left: 12px; color: var(--muted); transition: transform .2s; font-size: 12px; }
.chevron.open { transform: rotate(180deg); }

/* ── ITEMS TABLE ── */
.items-wrap { overflow-x: auto; }
table {
  width: 100%; border-collapse: collapse; font-size: 13px;
}
th {
  background: #0f1929;
  color: var(--muted);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: .05em;
  padding: 10px 16px;
  text-align: left;
}
td {
  padding: 11px 16px;
  border-bottom: 1px solid var(--border);
  color: var(--text);
}
tr:last-child td { border-bottom: none; }
tr:hover td      { background: #0f1929; }
.rule-badge {
  font-size: 10px; font-weight: 700; padding: 2px 8px;
  border-radius: 20px; white-space: nowrap;
}
.rule-NET   { background:#0f3460; color:#60a5fa; border:1px solid #1d4ed8; }
.rule-SAME  { background:#1e293b; color:#64748b; border:1px solid #334155; }
.rule-PCT5,.rule-PCT10,.rule-PCT7 { background:#052e16; color:#86efac; border:1px solid #166534; }
.rule-FLAT_7PCT { background:#052e16; color:#86efac; border:1px solid #166534; }
.rule-UNKNOWN { background:#450a0a; color:#fca5a5; border:1px solid #991b1b; }
.warn-text { font-size: 11px; color: var(--amber); margin-top: 3px; }
.disc-val { color: var(--green); font-weight: 600; }
.num-right { text-align: right; }

/* ── VENDOR TOTALS ROW ── */
.totals-row td {
  background: #0f1929;
  font-weight: 700;
  border-top: 2px solid var(--border);
}

/* ── ERRORS ── */
.error-card {
  background: #1c0a0a;
  border: 1px solid #7f1d1d;
  border-radius: var(--radius);
  padding: 16px 20px;
  margin-bottom: 16px;
}
.error-card h3 { color: var(--red); font-size: 14px; margin-bottom: 8px; }
.error-item { font-size: 13px; color: #fca5a5; padding: 4px 0; }

/* ── RESPONSIVE ── */
@media (max-width: 600px) {
  .summary-grid { grid-template-columns: 1fr; gap: 12px; }
  .header { padding: 16px; }
  .header h1 { font-size: 16px; }
  .badge { display: none; }
}
</style>
</head>
<body>

<div class="header">
  <div class="logo">🛒</div>
  <div>
    <h1>LocalBag PO System</h1>
    <p>Bill upload karo → discount calculate hoga → Zoho PO ready</p>
  </div>
  <div class="badge">v1.0 — Local</div>
</div>

<div class="main">

  <!-- Upload Zone -->
  <div class="upload-card" id="dropzone">
    <input type="file" id="fileInput" multiple accept=".pdf,.jpg,.jpeg,.png">
    <div class="upload-icon">📂</div>
    <h2>Bills yahan drop karo ya click karo</h2>
    <p>PDF (deonde orders) ya JPG/PNG (manual bills) — ek saath multiple files</p>
    <div class="file-types">
      <span class="file-type">PDF</span>
      <span class="file-type">JPG</span>
      <span class="file-type">PNG</span>
    </div>
  </div>

  <!-- Selected files list -->
  <div class="selected-files" id="selectedFiles">
    <h3>Selected Files:</h3>
    <div id="filePills"></div>
  </div>

  <!-- Process Button -->
  <button class="btn-process" id="processBtn" onclick="processBills()" disabled>
    ⚡ Process Karo & Discount Calculate Karo
  </button>

  <!-- Loader -->
  <div class="loader" id="loader">
    <div class="spinner"></div>
    <p>Bills padh raha hai aur discount calculate kar raha hai...</p>
  </div>

  <!-- Grand Summary -->
  <div class="grand-summary" id="grandSummary">
    <h2>💰 Grand Summary — Sare Vendors</h2>
    <div class="summary-grid">
      <div class="summary-stat">
        <div class="label">Bill ka Total</div>
        <div class="value val-billed" id="grandBilled">—</div>
      </div>
      <div class="summary-stat">
        <div class="label">Hum Denge</div>
        <div class="value val-pay" id="grandPay">—</div>
      </div>
      <div class="summary-stat">
        <div class="label">Kul Bachat 🎉</div>
        <div class="value val-saved" id="grandSaved">—</div>
      </div>
    </div>
  </div>

  <!-- Results -->
  <div id="results"></div>

</div>

<script>
let selectedFiles = new DataTransfer();

const dropzone    = document.getElementById('dropzone');
const fileInput   = document.getElementById('fileInput');
const processBtn  = document.getElementById('processBtn');

// Drag & Drop
dropzone.addEventListener('dragover',  e => { e.preventDefault(); dropzone.classList.add('drag'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag'));
dropzone.addEventListener('drop', e => {
  e.preventDefault(); dropzone.classList.remove('drag');
  addFiles(e.dataTransfer.files);
});

fileInput.addEventListener('change', () => addFiles(fileInput.files));

function addFiles(files) {
  for (let f of files) selectedFiles.items.add(f);
  renderPills();
}

function removeFile(name) {
  const dt = new DataTransfer();
  for (let f of selectedFiles.files) if (f.name !== name) dt.items.add(f);
  selectedFiles = dt;
  renderPills();
}

function renderPills() {
  const wrap  = document.getElementById('selectedFiles');
  const pills = document.getElementById('filePills');
  const count = selectedFiles.files.length;
  pills.innerHTML = '';
  for (let f of selectedFiles.files) {
    const icon = f.name.endsWith('.pdf') ? '📄' : '🖼️';
    pills.innerHTML += `<span class="file-pill">${icon} ${f.name} <span onclick="removeFile('${f.name}')">✕</span></span>`;
  }
  wrap.style.display       = count ? 'block' : 'none';
  processBtn.disabled      = count === 0;
}

async function processBills() {
  if (!selectedFiles.files.length) return;

  // Show loader
  document.getElementById('loader').style.display = 'block';
  document.getElementById('results').innerHTML     = '';
  document.getElementById('grandSummary').style.display = 'none';
  processBtn.disabled = true;

  const form = new FormData();
  for (let f of selectedFiles.files) form.append('bills', f);

  try {
    const resp = await fetch('/process', { method: 'POST', body: form });
    const data = await resp.json();
    document.getElementById('loader').style.display = 'none';
    renderResults(data);
  } catch(e) {
    document.getElementById('loader').style.display = 'none';
    document.getElementById('results').innerHTML =
      `<div class="error-card"><h3>❌ Server Error</h3><p class="error-item">${e}</p></div>`;
  }
  processBtn.disabled = false;
}

function rs(n) { return 'Rs ' + Number(n).toFixed(2); }

function ruleClass(rule) {
  if (!rule) return '';
  if (rule.startsWith('PCT') || rule.startsWith('FLAT')) return 'rule-PCT5';
  return 'rule-' + rule;
}

function renderResults(data) {
  // Grand summary
  if (data.results && data.results.length) {
    document.getElementById('grandBilled').textContent = rs(data.grand_billed);
    document.getElementById('grandPay').textContent    = rs(data.grand_we_pay);
    document.getElementById('grandSaved').textContent  = rs(data.grand_saved);
    document.getElementById('grandSummary').style.display = 'block';
  }

  let html = '';

  // Errors
  if (data.errors && data.errors.length) {
    html += '<div class="error-card"><h3>⚠️ Warnings</h3>';
    data.errors.forEach(e => {
      html += `<div class="error-item">📄 <strong>${e.file}</strong>: ${e.error}</div>`;
    });
    html += '</div>';
  }

  // Vendor cards
  (data.results || []).forEach((r, idx) => {
    const vendor_icon = r.vendor.includes('Dairy') ? '🥛'
                      : r.vendor.includes('Kisan') ? '🥬'
                      : r.vendor.includes('Sindhi') ? '🍘' : '🏪';
    html += `
    <div class="vendor-card">
      <div class="vendor-header" onclick="toggleCard(${idx})">
        <div class="vendor-icon">${vendor_icon}</div>
        <div>
          <div class="vendor-name">${r.vendor}</div>
          <div class="vendor-meta">Bill #${r.bill_number} &nbsp;|&nbsp; ${r.bill_date} &nbsp;|&nbsp; ${r.items.length} items</div>
        </div>
        <div class="vendor-savings">
          <div class="saved-amt">Rs ${r.v_saved.toFixed(2)}</div>
          <div class="saved-lbl">bachat</div>
        </div>
        <div class="chevron open" id="chev${idx}">▼</div>
      </div>
      <div class="items-wrap" id="card${idx}">
        <table>
          <thead>
            <tr>
              <th>Item</th>
              <th class="num-right">Qty</th>
              <th class="num-right">Bill Rate</th>
              <th class="num-right">Hume Rate</th>
              <th class="num-right">Discount</th>
              <th class="num-right">Total</th>
              <th>Rule</th>
            </tr>
          </thead>
          <tbody>`;

    r.items.forEach(it => {
      const warnHtml = it.warning ? `<div class="warn-text">⚠️ ${it.warning}</div>` : '';
      html += `<tr>
        <td>${it.name}${warnHtml}</td>
        <td class="num-right">${Number(it.qty).toFixed(3)}</td>
        <td class="num-right">Rs ${it.billed_rate.toFixed(2)}</td>
        <td class="num-right">Rs ${it.vendor_price.toFixed(2)}</td>
        <td class="num-right disc-val">${it.discount > 0 ? '- Rs ' + it.discount.toFixed(2) : '—'}</td>
        <td class="num-right">Rs ${it.line_total.toFixed(2)}</td>
        <td><span class="rule-badge ${ruleClass(it.rule)}">${it.rule}</span></td>
      </tr>`;
    });

    html += `
          </tbody>
          <tfoot>
            <tr class="totals-row">
              <td colspan="4"><strong>Totals</strong></td>
              <td class="num-right disc-val"><strong>- Rs ${r.v_saved.toFixed(2)}</strong></td>
              <td class="num-right"><strong>Rs ${r.v_we_pay.toFixed(2)}</strong></td>
              <td></td>
            </tr>
          </tfoot>
        </table>
      </div>
    </div>`;
  });

  document.getElementById('results').innerHTML = html;
}

function toggleCard(idx) {
  const card = document.getElementById('card' + idx);
  const chev = document.getElementById('chev' + idx);
  if (card.style.display === 'none') {
    card.style.display = ''; chev.classList.add('open');
  } else {
    card.style.display = 'none'; chev.classList.remove('open');
  }
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    print("\n" + "="*55)
    print("  🛒  LocalBag PO System — Web Interface")
    print("="*55)
    print("  Browser mein kholo: http://localhost:5000")
    print("  Band karna ho to:   Ctrl+C")
    print("="*55 + "\n")
    app.run(debug=False, port=5000)