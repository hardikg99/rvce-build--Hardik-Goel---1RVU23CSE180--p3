
import streamlit as st
import pandas as pd


from pathlib import Path
from processor import process_shipments


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Shadowfax | Late Delivery Report",
    page_icon="📦",
    layout="wide"
)


# ==========================================
# 2. FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "p3_shipments.csv"
HOLIDAY_PATH = BASE_DIR / "p3_holidays.txt"


# ==========================================
# 3. PAGE HEADER
# ==========================================

st.title("📦 Shadowfax - Late Delivery Analytics")

st.caption(
    "Hub-wise shipment SLA performance report | "
    "Reporting Date: 08 December 2026"
)

st.divider()


# ==========================================
# 4. LOAD AND PROCESS DATA
# ==========================================

@st.cache_data
def load_report():

    return process_shipments(
        CSV_PATH,
        HOLIDAY_PATH
    )


try:

    report, due, invalid = load_report()

except Exception as error:

    st.error(f"Unable to process shipment data: {error}")
    st.stop()


# ==========================================
# 5. OVERALL PERFORMANCE METRICS
# ==========================================

total_due = int(report["shipments_due"].sum())

total_on_time = int(
    report["shipments_on_time"].sum()
)

total_breached = int(
    report["shipments_breached"].sum()
)

overall_breach = (
    total_breached / total_due * 100
    if total_due > 0 else 0
)


st.subheader("Overall Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Shipments Due",
    total_due
)

col2.metric(
    "Delivered On Time",
    total_on_time
)

col3.metric(
    "Shipments Breached",
    total_breached
)

col4.metric(
    "Overall Breach Rate",
    f"{overall_breach:.2f}%"
)


st.divider()


# ==========================================
# 6. HUB-WISE PERFORMANCE
# ==========================================

st.subheader("Hub-wise SLA Performance")

display_report = report.rename(columns={
    "hub": "Hub",
    "shipments_due": "Shipments Due",
    "shipments_on_time": "On Time",
    "shipments_breached": "Breached",
    "breach_percentage": "Breach Rate (%)"
})

display_report = display_report[
    [
        "Hub",
        "Shipments Due",
        "On Time",
        "Breached",
        "Breach Rate (%)"
    ]
]

st.table(display_report)


# ==========================================
# 7. BREACH RATE CHART
# ==========================================

st.subheader("Breach Rate by Hub")

chart_data = report.set_index("hub")[
    ["breach_percentage"]
]

st.bar_chart(
    chart_data,
    y="breach_percentage",
    y_label="Breach Percentage (%)",
    x_label="Hub"
)


# ==========================================
# 8. HUB FILTER
# ==========================================

st.divider()

st.subheader("Detailed Shipment Records")

hubs = ["All Hubs"] + sorted(due["hub"].unique().tolist())

selected_hub = st.selectbox(
    "Filter by Hub",
    hubs
)

filtered_data = due.copy()

if selected_hub != "All Hubs":

    filtered_data = filtered_data[
        filtered_data["hub"] == selected_hub
    ]


# ==========================================
# 9. SHIPMENT STATUS FILTER
# ==========================================

selected_status = st.selectbox(
    "Filter by Shipment Status",
    ["All", "On Time", "Breached"]
)

if selected_status != "All":

    filtered_data = filtered_data[
        filtered_data["status"] == selected_status
    ]


# ==========================================
# 10. DISPLAY SHIPMENT TABLE
# ==========================================

columns_to_display = [
    "shipment_id",
    "hub",
    "created_at",
    "promised_by",
    "adjusted_deadline",
    "delivered_at",
    "status"
]

st.dataframe(
    filtered_data[columns_to_display],
    use_container_width=True,
    hide_index=True,
    height=450,
    column_config={
        "shipment_id": "Shipment ID",
        "hub": "Hub",
        "created_at": "Created At",
        "promised_by": "Original Deadline",
        "adjusted_deadline": "Adjusted Deadline",
        "delivered_at": "Delivered At",
        "status": "Status"
    }
)

st.caption(
    f"Displaying {len(filtered_data)} of {total_due} due shipments"
)


# ==========================================
# 11. INVALID SHIPMENT RECORDS
# ==========================================

st.divider()

st.subheader("⚠️ Data Quality Issues")

st.metric(
    "Invalid Shipments",
    len(invalid)
)

if not invalid.empty:

    st.warning(
        "Some shipments were excluded from SLA calculations."
    )

    st.dataframe(
        invalid,
        use_container_width=True,
        hide_index=True
    )

else:

    st.success("No invalid shipment records found.")


# ==========================================
# 12. DOWNLOAD REPORT
# ==========================================

st.divider()

csv_output = report.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Hub-wise Report",
    data=csv_output,
    file_name="shadowfax_late_delivery_report.csv",
    mime="text/csv"
)

st.success("Late delivery report generated successfully.")

