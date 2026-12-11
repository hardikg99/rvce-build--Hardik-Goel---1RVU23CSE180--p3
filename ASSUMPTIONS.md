# Assumptions

1. **Holiday deadlines:** Shipments promised on a hub holiday will have their deadline moved to the next non-holiday calendar day, preserving the original time. This applies to SF4008, SF4009, SF4020, SF4022 (BLR-KORA) and SF4004, SF4007, SF4012, SF4027, SF4102 (PNQ-HADP).

2. **Undelivered shipments:** Shipments without a `delivered_at` timestamp will be counted as breached if their adjusted promised deadline has passed by the report cutoff. Otherwise, they remain pending and are excluded from delivered-on-time and breached counts.

3. **Report cutoff:** The report date 2026-12-08 is interpreted as the end of that day (23:59:59). Events occurring after this cutoff are not considered.

4. **Invalid shipment:** SF4103 has a `promised_by` timestamp earlier than its `created_at` timestamp. It will be excluded from SLA calculations and flagged as invalid rather than silently corrected.

5. **Date format:** The slash-separated timestamp in SF4101 (`04/12/2026 18:30`) is interpreted as DD/MM/YYYY HH:MM, consistent with the dataset's date conventions.
