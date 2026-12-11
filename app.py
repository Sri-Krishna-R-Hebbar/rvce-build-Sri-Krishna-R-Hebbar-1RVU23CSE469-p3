import csv
from datetime import date, datetime, timedelta
from pathlib import Path

from flask import Flask, render_template_string

REPORT_DATE = date(2026, 12, 8)
DATA_FILE = Path(__file__).parent /"data" /"p3_shipments.csv"
HOLIDAY_FILE = Path(__file__).parent / "data" /"p3_holidays.txt"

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


def load_holidays(path):
    """Return a set of (hub, date) pairs. Only this file defines holidays (assumption 9)."""
    holidays = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            hub, day = line.split()
            holidays.add((hub, date.fromisoformat(day)))
    return holidays


def get_deadline(shipment, holidays):
    # A promise that falls on a hub holiday moves to the next day (assumption 2).
    deadline = shipment["promised_by"]
    while (shipment["hub"], deadline.date()) in holidays:
        deadline += timedelta(days=1)
    return deadline


def is_on_time(shipment, holidays):
    delivered = shipment["delivered_at"]
    if delivered is None:
        return False
    # A delivery made on a hub holiday is not counted as late (assumption 4).
    if (shipment["hub"], delivered.date()) in holidays:
        return True
    # Exactly on the deadline is on time (assumption 5); anything later is late (assumption 3).
    return delivered <= get_deadline(shipment, holidays)


def is_data_error(shipment):
    # Promised before the shipment was even created (assumption 7).
    return shipment["promised_by"] < shipment["created_at"]


def build_report(shipments, holidays):
    hubs = {}
    for s in shipments:
        if is_data_error(s) or get_deadline(s, holidays).date() > REPORT_DATE:
            continue
        hub = hubs.setdefault(s["hub"], {"hub": s["hub"], "due": 0, "on_time": 0, "breached": 0})
        hub["due"] += 1
        hub["on_time" if is_on_time(s, holidays) else "breached"] += 1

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
  <p>Data files not found. Add {{ data_files|join(" and ") }} next to app.py.</p>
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
  {% if errors %}
  <p>Excluded as data errors (promised before created): {{ errors|join(", ") }}</p>
  {% endif %}
{% endif %}
"""


@app.route("/")
def index():
    rows, errors = None, []
    if DATA_FILE.exists() and HOLIDAY_FILE.exists():
        shipments = load_shipments(DATA_FILE)
        rows = build_report(shipments, load_holidays(HOLIDAY_FILE))
        errors = [s["id"] for s in shipments if is_data_error(s)]
    return render_template_string(
        PAGE,
        rows=rows,
        errors=errors,
        report_date=REPORT_DATE,
        data_files=[DATA_FILE.name, HOLIDAY_FILE.name],
    )


if __name__ == "__main__":
    app.run()
