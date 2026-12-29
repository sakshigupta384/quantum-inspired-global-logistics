import streamlit as st


def apply_custom_theme():

    st.markdown("""
    <style>

    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #07111F 0%, #0B192B 100%);
        color: #EAF6FF;
    }

    /* Main content */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    /* Headings */
    h1, h2, h3 {
        color: #EAF6FF !important;
        font-weight: 700 !important;
    }

    h1 {
        letter-spacing: 1px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A192A, #10243A);
        border-right: 1px solid #153B55;
    }

    section[data-testid="stSidebar"] * {
        color: #D9F2FF;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #102940, #0C1D30);
        border: 1px solid #15506B;
        padding: 18px;
        border-radius: 15px;
        box-shadow: 0 4px 18px rgba(0, 212, 255, 0.08);
        transition: all 0.25s ease;
    }

    div[data-testid="stMetric"]:hover {
        border-color: #00D4FF;
        box-shadow: 0 0 18px rgba(0, 212, 255, 0.22);
        transform: translateY(-3px);
    }

    div[data-testid="stMetricLabel"] {
        color: #91B8D0 !important;
    }

    div[data-testid="stMetricValue"] {
        color: #00D4FF !important;
        font-weight: 700;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #007FA8, #00C8E8);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 22px;
        font-weight: 700;
        transition: 0.25s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(90deg, #00A5D5, #00E5FF);
        color: #06111D;
        box-shadow: 0 0 18px rgba(0, 212, 255, 0.35);
        border: none;
    }

    /* Input fields */
    .stSelectbox, .stSlider, .stNumberInput {
        border-radius: 10px;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: #A9C9DD;
        font-weight: 600;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #00D4FF !important;
        border-bottom-color: #00D4FF !important;
    }

    /* Dataframes */
    div[data-testid="stDataFrame"] {
        border: 1px solid #16445F;
        border-radius: 12px;
        overflow: hidden;
    }

    /* Alerts */
    div[data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Dividers */
    hr {
        border-color: #1A4058;
    }

    </style>
    """, unsafe_allow_html=True)
