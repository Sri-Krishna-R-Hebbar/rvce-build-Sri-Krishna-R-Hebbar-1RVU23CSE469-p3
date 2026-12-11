import csv
from datetime import date, datetime
from pathlib import Path

from flask import Flask, render_template_string

REPORT_DATE = date(2026, 12, 8)
DATA_FILE = Path(__file__).parent / "p3_shipments.csv"

app = Flask(__name__)


def parse_time(text):
    """Return a datetime, or None if the field is empty (not delivered)."""
    text = text.strip()
    if not text:
        return None
    # SF4101 uses day/month/year (assumption 6); the other rows use year-month-day.
    fmt = "%d/%m/%Y %H:%M" if "/" in text else "%Y-%m-%d %H:%M"
    return datetime.strptime(text, fmt)


def load_shipments(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [
            {
                "id": row["shipment_id"],
                "hub": row["hub"],
                "created_at": parse_time(row["created_at"]),
                "promised_by": parse_time(row["promised_by"]),
                "delivered_at": parse_time(row["delivered_at"]),
            }
            for row in csv.DictReader(f)
        ]


def is_on_time(shipment):
    delivered = shipment["delivered_at"]
    # Delivered exactly at the promised time counts as on time (assumption 5).
    return delivered is not None and delivered <= shipment["promised_by"]


def build_report(shipments):
    hubs = {}
    for s in shipments:
        if s["promised_by"].date() > REPORT_DATE:
            continue
        hub = hubs.setdefault(s["hub"], {"hub": s["hub"], "due": 0, "on_time": 0, "breached": 0})
        hub["due"] += 1
        hub["on_time" if is_on_time(s) else "breached"] += 1

    for hub in hubs.values():
        hub["breach_pct"] = 100 * hub["breached"] / hub["due"]

    # Worst hub first, so operations can act on it.
    return sorted(hubs.values(), key=lambda h: h["breach_pct"], reverse=True)


PAGE = """
<!doctype html>
<title>Late delivery report</title>
<h1>Late delivery report</h1>
<p>Report date: {{ report_date }}</p>
{% if rows is none %}
  <p>Data file <code>{{ data_file }}</code> not found. Add it next to app.py.</p>
{% else %}
  <table border="1" cellpadding="6">
    <tr><th>Hub</th><th>Due</th><th>On time</th><th>Breached</th><th>Breach %</th></tr>
    {% for r in rows %}
    <tr>
      <td>{{ r.hub }}</td>
      <td>{{ r.due }}</td>
      <td>{{ r.on_time }}</td>
      <td>{{ r.breached }}</td>
      <td>{{ "%.1f"|format(r.breach_pct) }}%</td>
    </tr>
    {% endfor %}
  </table>
{% endif %}
"""


@app.route("/")
def index():
    rows = build_report(load_shipments(DATA_FILE)) if DATA_FILE.exists() else None
    return render_template_string(PAGE, rows=rows, report_date=REPORT_DATE, data_file=DATA_FILE.name)


if __name__ == "__main__":
    app.run(debug=True)
