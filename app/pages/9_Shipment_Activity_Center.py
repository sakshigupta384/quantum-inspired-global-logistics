import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from app.components.theme import apply_custom_theme

st.set_page_config(
    page_title="Shipment Activity Center",
    page_icon="🚢",
    layout="wide"
)

apply_custom_theme()

# ==================================================
# PAGE HEADER
# ==================================================

st.title("🚢 Shipment Activity Center")
st.caption(
    "Global shipment monitoring, operational statistics "
    "and simulated activity tracking"
)

st.info(
    "Shipment records and timestamps on this page are simulated "
    "demonstration data, not live vessel telemetry."
)

# ==================================================
# SHIPMENT DATA
# ==================================================

SHIPMENTS = [
    {
        "ID": "C001",
        "Ship": "Ocean Titan",
        "Origin": "Singapore",
        "Destination": "Rotterdam",
        "Cargo": "Electronics",
        "Progress": 72,
        "Status": "In Transit",
        "Risk": "Low",
        "ETA Hours": 86
    },
    {
        "ID": "C002",
        "Ship": "Pacific Voyager",
        "Origin": "Shanghai",
        "Destination": "Los Angeles",
        "Cargo": "Machinery",
        "Progress": 48,
        "Status": "In Transit",
        "Risk": "Medium",
        "ETA Hours": 132
    },
    {
        "ID": "C003",
        "Ship": "Atlantic Star",
        "Origin": "Mumbai",
        "Destination": "New York",
        "Cargo": "Textiles",
        "Progress": 100,
        "Status": "Delivered",
        "Risk": "Low",
        "ETA Hours": 0
    },
    {
        "ID": "C004",
        "Ship": "Eastern Horizon",
        "Origin": "Dubai",
        "Destination": "Felixstowe",
        "Cargo": "Industrial Goods",
        "Progress": 35,
        "Status": "In Transit",
        "Risk": "High",
        "ETA Hours": 190
    },
    {
        "ID": "C005",
        "Ship": "Coastal Explorer",
        "Origin": "Singapore",
        "Destination": "Sydney",
        "Cargo": "Food Products",
        "Progress": 90,
        "Status": "Delayed",
        "Risk": "High",
        "ETA Hours": 36
    },
    {
        "ID": "C006",
        "Ship": "Global Carrier",
        "Origin": "Busan",
        "Destination": "Rotterdam",
        "Cargo": "Automobile Parts",
        "Progress": 15,
        "Status": "In Transit",
        "Risk": "Medium",
        "ETA Hours": 240
    }
]

df = pd.DataFrame(SHIPMENTS)

# ==================================================
# KPI SECTION
# ==================================================

total = len(df)
delivered = len(df[df["Status"] == "Delivered"])
transit = len(df[df["Status"] == "In Transit"])
delayed = len(df[df["Status"] == "Delayed"])

delivery_rate = delivered / total * 100 if total else 0

st.subheader("📊 Fleet Activity Overview")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Shipments", total)
k2.metric("Delivered", delivered)
k3.metric("In Transit", transit)
k4.metric("Delayed", delayed)

st.divider()

# ==================================================
# DELIVERY PERFORMANCE
# ==================================================

st.subheader("📈 Delivery Performance")

p1, p2 = st.columns(2)

with p1:
    st.metric(
        "Delivery Completion Rate",
        f"{delivery_rate:.1f}%"
    )

    st.progress(delivery_rate / 100)

with p2:
    on_time = total - delayed
    delayed_rate = delayed / total * 100 if total else 0

    st.metric(
        "Delayed Shipment Rate",
        f"{delayed_rate:.1f}%"
    )

    st.progress(delayed_rate / 100)

st.divider()

# ==================================================
# SHIPMENT STATUS CHART
# ==================================================

st.subheader("🚦 Shipment Status Distribution")

status_counts = df["Status"].value_counts()

status_fig = go.Figure(
    data=[
        go.Pie(
            labels=status_counts.index,
            values=status_counts.values,
            hole=0.55,
            textinfo="label+percent"
        )
    ]
)

status_fig.update_layout(
    height=380,
    title="Shipment Status"
)

st.plotly_chart(
    status_fig,
    use_container_width=True,
    key="shipment_status_chart"
)

# ==================================================
# SHIPMENT PROGRESS
# ==================================================

st.divider()
st.subheader("🛳️ Individual Shipment Progress")

for _, shipment in df.iterrows():

    st.write(
        f"**{shipment['ID']} — {shipment['Ship']}**"
    )

    st.caption(
        f"{shipment['Origin']} → {shipment['Destination']}"
    )

    st.progress(
        float(shipment["Progress"]) / 100
    )

    st.write(
        f"Progress: {shipment['Progress']}% | "
        f"Status: {shipment['Status']} | "
        f"Risk: {shipment['Risk']}"
    )

    st.divider()

# ==================================================
# RECENT SHIPMENT ACTIVITY
# ==================================================

st.subheader("🕒 Recent Shipment Activity")

activities = [
    {
        "Time": "09:15",
        "Shipment": "C001",
        "Event": "Route progress updated",
        "Status": "Normal"
    },
    {
        "Time": "08:45",
        "Shipment": "C005",
        "Event": "Delivery delay detected",
        "Status": "Warning"
    },
    {
        "Time": "08:10",
        "Shipment": "C003",
        "Event": "Cargo delivered",
        "Status": "Completed"
    },
    {
        "Time": "07:30",
        "Shipment": "C004",
        "Event": "High operational risk",
        "Status": "Warning"
    },
    {
        "Time": "06:55",
        "Shipment": "C002",
        "Event": "Shipment in transit",
        "Status": "Normal"
    }
]

activity_df = pd.DataFrame(activities)

st.dataframe(
    activity_df,
    use_container_width=True,
    hide_index=True
)

# ==================================================
# FILTER SHIPMENTS
# ==================================================

st.divider()
st.subheader("🔎 Search and Filter Shipments")

selected_status = st.selectbox(
    "Filter by shipment status",
    ["All", "In Transit", "Delivered", "Delayed"]
)

if selected_status == "All":
    filtered_df = df.copy()
else:
    filtered_df = df[
        df["Status"] == selected_status
    ]

search = st.text_input(
    "Search by shipment ID or ship name"
)

if search:
    filtered_df = filtered_df[
        filtered_df["ID"].str.contains(
            search,
            case=False
        )
        |
        filtered_df["Ship"].str.contains(
            search,
            case=False
        )
    ]

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# ==================================================
# OPERATIONAL INSIGHTS
# ==================================================

st.divider()
st.subheader("🧠 Operational Insights")

highest_risk = df[df["Risk"] == "High"]

if not highest_risk.empty:
    st.warning(
        f"{len(highest_risk)} shipments currently have "
        "high simulated operational risk."
    )

if delayed > 0:
    st.error(
        f"{delayed} shipment(s) are marked as delayed."
    )

if delivered > 0:
    st.success(
        f"{delivered} shipment(s) have been delivered."
    )

st.caption(
    "All shipment activity and progress figures are "
    "illustrative simulation records."
)
