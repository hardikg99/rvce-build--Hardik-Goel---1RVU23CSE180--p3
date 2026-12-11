
import pandas as pd
from datetime import datetime, timedelta


# Fixed reporting date provided in the problem statement
REPORT_DATE = datetime(2026, 12, 8, 23, 59, 59)


# --------------------------------------------------
# 1. LOAD HUB HOLIDAYS
# --------------------------------------------------

def load_holidays(file_path):
    """
    Read hub holidays from the text file.

    Returns:
        Dictionary containing hub-wise holiday dates.
    """

    holidays = {}

    with open(file_path, "r") as file:

        for line in file:

            parts = line.strip().split()

            if len(parts) != 2:
                continue

            hub, holiday = parts

            holiday_date = datetime.strptime(
                holiday, "%Y-%m-%d"
            ).date()

            holidays.setdefault(hub, set()).add(holiday_date)

    return holidays


# --------------------------------------------------
# 2. PARSE TIMESTAMPS
# --------------------------------------------------

def parse_timestamp(value):
    """
    Handle multiple timestamp formats.
    Empty values represent undelivered shipments.
    """

    if pd.isna(value) or str(value).strip() == "":
        return None

    value = str(value).strip()

    formats = [
        "%Y-%m-%d %H:%M",
        "%d/%m/%Y %H:%M"
    ]

    for fmt in formats:

        try:
            return datetime.strptime(value, fmt)

        except ValueError:
            continue

    raise ValueError(f"Invalid timestamp: {value}")


# --------------------------------------------------
# 3. ADJUST DEADLINES FOR HUB HOLIDAYS
# --------------------------------------------------

def adjust_deadline(deadline, hub, holidays):
    """
    Move a holiday deadline to the next working
    calendar day, preserving its original time.
    """

    adjusted_deadline = deadline

    hub_holidays = holidays.get(hub, set())

    while adjusted_deadline.date() in hub_holidays:

        adjusted_deadline += timedelta(days=1)

    return adjusted_deadline


# --------------------------------------------------
# 4. PROCESS SHIPMENT DATA
# --------------------------------------------------

def process_shipments(csv_path, holiday_path):

    # Load shipment data
    df = pd.read_csv(
        csv_path,
        dtype=str,
        keep_default_na=False
    )

    # Validate required columns
    required_columns = [
        "shipment_id",
        "hub",
        "created_at",
        "promised_by",
        "delivered_at"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Load holiday data
    holidays = load_holidays(holiday_path)

    # Remove accidental whitespace
    for column in ["shipment_id", "hub"]:
        df[column] = df[column].str.strip()

    # Check unique shipment IDs
    if df["shipment_id"].duplicated().any():
        raise ValueError("Duplicate shipment IDs found")

    # Parse timestamps
    for column in [
        "created_at",
        "promised_by",
        "delivered_at"
    ]:

        df[column] = df[column].apply(parse_timestamp)

    # --------------------------------------------------
    # 5. IDENTIFY INVALID SHIPMENTS
    # --------------------------------------------------

    invalid_mask = (
        df["promised_by"].isna()
        | df["created_at"].isna()
        | (df["promised_by"] < df["created_at"])
    )

    invalid = df[invalid_mask].copy()

    # Exclude invalid records from SLA calculations
    valid = df[~invalid_mask].copy()

    # --------------------------------------------------
    # 6. ADJUST PROMISED DEADLINES
    # --------------------------------------------------

    valid["adjusted_deadline"] = valid.apply(
        lambda row: adjust_deadline(
            row["promised_by"],
            row["hub"],
            holidays
        ),
        axis=1
    )

    # --------------------------------------------------
    # 7. IDENTIFY SHIPMENTS DUE BY REPORT DATE
    # --------------------------------------------------

    due = valid[
        valid["adjusted_deadline"] <= REPORT_DATE
    ].copy()

    # --------------------------------------------------
    # 8. CLASSIFY SHIPMENT STATUS
    # --------------------------------------------------

    due["status"] = due.apply(
        lambda row: (
            "On Time"
            if (
                row["delivered_at"] is not None
                and row["delivered_at"] <= row["adjusted_deadline"]
            )
            else "Breached"
        ),
        axis=1
    )

    # --------------------------------------------------
    # 9. GENERATE HUB-WISE REPORT
    # --------------------------------------------------

    report = due.groupby("hub").agg(
        shipments_due=("shipment_id", "count"),

        shipments_on_time=(
            "status",
            lambda x: (x == "On Time").sum()
        ),

        shipments_breached=(
            "status",
            lambda x: (x == "Breached").sum()
        )

    ).reset_index()

    # Calculate breach percentage
    report["breach_percentage"] = (
        report["shipments_breached"]
        / report["shipments_due"]
        * 100
    ).round(2)

    # Return report and supporting records
    return report, due, invalid
