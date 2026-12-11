
from pathlib import Path

from processor import process_shipments, REPORT_DATE


BASE_DIR = Path(__file__).resolve().parent

report, due, invalid = process_shipments(
    BASE_DIR / "p3_shipments.csv",
    BASE_DIR / "p3_holidays.txt"
)

print("\n========== HUB-WISE REPORT ==========\n")

print(report.to_string(index=False))

print("\n========== INVALID SHIPMENTS ==========\n")

print(invalid[
    ["shipment_id", "hub", "created_at", "promised_by"]
].to_string(index=False))

print("\n========== SHIPMENT STATUS ==========\n")

print(due[
    ["shipment_id", "hub", "adjusted_deadline", "delivered_at", "status"]
].to_string(index=False))

print("\nReport cutoff:", REPORT_DATE)

