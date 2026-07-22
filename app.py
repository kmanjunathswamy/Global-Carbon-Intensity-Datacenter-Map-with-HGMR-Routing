import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import pycountry
import warnings
import os
import json
import time
import pytz
from math import radians, cos, sin, sqrt, atan2
import pickle

# --- NEW: Reverse geocoding using geocoder (multiple providers) ---
try:
    import geocoder
    GEOCODER_AVAILABLE = True
except ImportError:
    GEOCODER_AVAILABLE = False

# --- Import your HGMR Algorithm ---
from HGMR_Algorithm import HGMRAlgorithm

# Optional tokenizer libraries (with fallback if not installed)
try:
    import tiktoken
    TIKTOKEN_AVAILABLE = True
except ImportError:
    TIKTOKEN_AVAILABLE = False

try:
    from transformers import AutoTokenizer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

# ---- NEW: import the Routing & Availability page (replaces algorithm_page) ----
from routing_availability_page import show_routing_availability_page
# from dataset_page import show_dataset_page   # keep this if you still have it
from dataset_page import show_dataset_page
from model_performance_page import show_model_performance_page

# Get the current directory where app.py is located
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="Global Carbon Intensity & Datacenter Map",
    page_icon="🌍",
    layout="wide"
)

# -------------------------------------------------------------------
# THEME TOGGLE (stored in session state)
# -------------------------------------------------------------------
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'   # default

# -------------------------------------------------------------------
# THEME‐AWARE CSS (injected after the toggle)
# -------------------------------------------------------------------
def get_theme_css(theme):
    if theme == 'light':
        # Light theme – clean, high contrast, modern SaaS
        return """
        <style>
        /* ================================================================
           LIGHT THEME DESIGN TOKENS
           ================================================================ */
        :root {
            --bg-base: #F8FAFC;
            --bg-elevated: #FFFFFF;
            --bg-surface: #F1F5F9;
            --bg-surface-hover: #E2E8F0;
            --border-subtle: #E5E7EB;
            --border-strong: #D1D5DB;
            --text-primary: #111827;
            --text-secondary: #1E293B;
            --text-muted: #64748B;
            --accent: #2563EB;
            --accent-hover: #1D4ED8;
            --accent-soft: #EFF6FF;
            --accent-glow: rgba(37,99,235,0.15);
            --success: #16A34A;
            --warning: #D97706;
            --danger: #DC2626;
            --shadow-sm: 0 1px 3px rgba(0,0,0,0.06);
            --shadow-md: 0 8px 24px rgba(0,0,0,0.08);
            --shadow-lg: 0 16px 40px rgba(0,0,0,0.10);
            --shadow-glow: 0 0 0 1px var(--accent), 0 0 20px var(--accent-glow);
            --radius-sm: 8px;
            --radius-md: 12px;
            --radius-lg: 16px;
            --ease: cubic-bezier(0.22,1,0.36,1);
        }
        .stApp { background: var(--bg-base); }
        h1, h2, h3, h4, h5, h6 { color: var(--text-primary); }
        p, label, .stMarkdown, .stCaption, div, span { color: var(--text-secondary); }

        /* Cards & Metrics */
        .metric-card, div[data-testid="stMetric"] {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1.25rem 0.75rem;
            text-align: center;
            box-shadow: var(--shadow-sm);
            transition: all 0.25s var(--ease);
        }
        .metric-card:hover, div[data-testid="stMetric"]:hover {
            box-shadow: var(--shadow-md), 0 0 0 1px var(--accent);
            transform: translateY(-3px);
        }
        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.2;
        }
        .metric-value.green { color: var(--success); }
        .metric-value.red { color: var(--danger); }
        .metric-label {
            color: var(--text-muted);
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-top: 0.2rem;
        }

        /* Buttons */
        .stButton > button {
            border-radius: var(--radius-sm);
            padding: 0.5rem 1.2rem;
            font-weight: 600;
            font-size: 0.9rem;
            border: 1px solid var(--border-strong);
            background: var(--bg-elevated);
            color: var(--text-primary);
            transition: all 0.2s var(--ease);
            box-shadow: var(--shadow-sm);
        }
        .stButton > button:hover {
            border-color: var(--accent);
            background: var(--accent-soft);
            color: var(--accent);
            box-shadow: var(--shadow-md);
            transform: translateY(-1px);
        }
        .stButton > button[kind="primary"] {
            background: var(--accent);
            border: none;
            color: white;
            box-shadow: 0 4px 12px var(--accent-glow);
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--accent-hover);
            color: white;
            box-shadow: 0 6px 20px var(--accent-glow);
            transform: translateY(-2px);
        }

        /* Inputs */
        .stTextInput input, .stNumberInput input, .stTextArea textarea,
        div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            padding: 0.6rem 1rem;
            font-size: 1rem;
            color: var(--text-primary);
            transition: border-color 0.2s, box-shadow 0.2s;
        }
        .stTextInput input:focus, .stNumberInput input:focus,
        .stTextArea textarea:focus, div[data-baseweb="input"] input:focus,
        div[data-baseweb="textarea"] textarea:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 3px var(--accent-glow);
            outline: none;
        }

        /* Select boxes */
        div[data-baseweb="select"] > div {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            color: var(--text-primary);
        }

        /* Sliders */
        .stSlider [role="slider"] {
            background: var(--accent);
            border: none;
            box-shadow: 0 0 0 4px var(--accent-glow);
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 0.25rem;
            box-shadow: var(--shadow-sm);
        }
        .stTabs [data-baseweb="tab"] {
            color: var(--text-secondary);
            font-weight: 500;
            border-radius: var(--radius-sm);
            padding: 0.5rem 1.2rem;
        }
        .stTabs [data-baseweb="tab"]:hover {
            background: var(--bg-surface-hover);
            color: var(--text-primary);
        }
        .stTabs [aria-selected="true"] {
            background: var(--accent);
            color: white !important;
            box-shadow: var(--shadow-sm);
        }

        /* Expanders */
        .streamlit-expanderHeader, details > summary {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            padding: 0.8rem 1.2rem;
            font-weight: 600;
            color: var(--text-primary);
        }
        .streamlit-expanderContent {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-top: none;
            border-radius: 0 0 var(--radius-sm) var(--radius-sm);
            padding: 1.2rem;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: var(--bg-elevated);
            border-right: 1px solid var(--border-subtle);
            padding: 1.5rem 1rem;
            box-shadow: var(--shadow-sm);
        }
        section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4 {
            color: var(--text-primary);
        }
        section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stMarkdown, section[data-testid="stSidebar"] div {
            color: var(--text-secondary);
        }

        /* DataFrames */
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            overflow: hidden;
            background: var(--bg-elevated);
        }
        div[data-testid="stDataFrame"] thead tr th {
            background: var(--bg-surface);
            color: var(--text-primary);
            font-weight: 600;
        }
        div[data-testid="stDataFrame"] tbody tr:nth-child(even) {
            background: var(--bg-base);
        }
        div[data-testid="stDataFrame"] tbody tr:hover {
            background: var(--accent-soft);
        }

        /* Plotly charts */
        div[data-testid="stPlotlyChart"] {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 0.5rem;
            box-shadow: var(--shadow-sm);
        }

        /* Alerts */
        div[data-testid="stAlert"] {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            padding: 0.8rem 1.2rem;
            box-shadow: var(--shadow-sm);
        }
        div[data-testid="stAlert"].stAlertSuccess { border-left: 4px solid var(--success); }
        div[data-testid="stAlert"].stAlertWarning { border-left: 4px solid var(--warning); }
        div[data-testid="stAlert"].stAlertError { border-left: 4px solid var(--danger); }
        div[data-testid="stAlert"].stAlertInfo { border-left: 4px solid var(--accent); }

        /* Custom classes */
        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.3rem 0.9rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            box-shadow: var(--shadow-sm);
            color: var(--text-primary);
        }
        .status-pill.live {
            border-color: var(--success);
            background: #F0FDF4;
            color: var(--success);
        }
        .app-footer {
            text-align: center;
            font-size: 0.8rem;
            padding: 1.2rem 0 0.4rem 0;
            border-top: 1px solid var(--border-subtle);
            margin-top: 1.5rem;
            color: var(--text-muted);
        }
        .section-header {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin: 1.2rem 0 0.8rem 0;
        }
        .section-header .bar {
            width: 4px;
            height: 1.6rem;
            border-radius: 4px;
            background: var(--accent);
        }
        .section-header .title {
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--text-primary);
        }
        .formula {
            background: var(--accent-soft);
            border: 1px solid var(--accent);
            border-radius: var(--radius-md);
            padding: 1.2rem;
            text-align: center;
            font-family: 'Inter', monospace;
            font-size: 1.1rem;
            color: var(--accent);
            font-weight: 500;
        }
        .candidate-card {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1rem;
            margin: 0.5rem 0;
            box-shadow: var(--shadow-sm);
            transition: all 0.25s var(--ease);
        }
        .candidate-card:hover {
            border-color: var(--accent);
            transform: translateX(6px);
            box-shadow: var(--shadow-md), 0 0 16px var(--accent-glow);
        }
        .selected-card {
            border: 1px solid var(--accent);
            background: var(--accent-soft);
            box-shadow: var(--shadow-md), 0 0 24px var(--accent-glow);
        }
        .green-text { color: var(--success) !important; font-weight: 700; }

        /* Animations */
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .block-container { animation: fadeInUp 0.55s var(--ease); }
        .metric-card { animation: fadeInUp 0.5s var(--ease); }
        .stagger-1 { animation-delay: 0.04s; }
        .stagger-2 { animation-delay: 0.08s; }
        .stagger-3 { animation-delay: 0.12s; }
        .stagger-4 { animation-delay: 0.16s; }
        .stagger-5 { animation-delay: 0.20s; }
        hr { border: none; height: 1px; background: linear-gradient(90deg, transparent, var(--border-strong) 30%, var(--border-strong) 70%, transparent); margin: 1.4rem 0; }
        </style>
        """
    else:
        # Dark theme – deep backgrounds, vibrant accents, high contrast
        return """
        <style>
        /* ================================================================
           DARK THEME DESIGN TOKENS
           ================================================================ */
        :root {
            --bg-base: #0B1120;
            --bg-elevated: #111827;
            --bg-surface: #1E293B;
            --bg-surface-hover: #334155;
            --border-subtle: #334155;
            --border-strong: #475569;
            --text-primary: #F1F5F9;
            --text-secondary: #CBD5E1;
            --text-muted: #94A3B8;
            --accent: #3B82F6;
            --accent-hover: #2563EB;
            --accent-soft: #1E3A5F;
            --accent-glow: rgba(59,130,246,0.20);
            --success: #22C55E;
            --warning: #F59E0B;
            --danger: #EF4444;
            --shadow-sm: 0 1px 3px rgba(0,0,0,0.3);
            --shadow-md: 0 8px 24px rgba(0,0,0,0.4);
            --shadow-lg: 0 16px 40px rgba(0,0,0,0.5);
            --shadow-glow: 0 0 0 1px var(--accent), 0 0 20px var(--accent-glow);
            --radius-sm: 8px;
            --radius-md: 12px;
            --radius-lg: 16px;
            --ease: cubic-bezier(0.22,1,0.36,1);
        }
        .stApp { background: var(--bg-base); }
        h1, h2, h3, h4, h5, h6 { color: var(--text-primary); }
        p, label, .stMarkdown, .stCaption, div, span { color: var(--text-secondary); }

        /* Cards & Metrics */
        .metric-card, div[data-testid="stMetric"] {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1.25rem 0.75rem;
            text-align: center;
            box-shadow: var(--shadow-sm);
            transition: all 0.25s var(--ease);
        }
        .metric-card:hover, div[data-testid="stMetric"]:hover {
            box-shadow: var(--shadow-md), 0 0 0 1px var(--accent);
            transform: translateY(-3px);
        }
        .metric-value {
            font-size: 2rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.2;
        }
        .metric-value.green { color: var(--success); }
        .metric-value.red { color: var(--danger); }
        .metric-label {
            color: var(--text-muted);
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-top: 0.2rem;
        }

        /* Buttons */
        .stButton > button {
            border-radius: var(--radius-sm);
            padding: 0.5rem 1.2rem;
            font-weight: 600;
            font-size: 0.9rem;
            border: 1px solid var(--border-strong);
            background: var(--bg-surface);
            color: var(--text-primary);
            transition: all 0.2s var(--ease);
            box-shadow: var(--shadow-sm);
        }
        .stButton > button:hover {
            border-color: var(--accent);
            background: var(--accent-soft);
            color: var(--accent);
            box-shadow: var(--shadow-md);
            transform: translateY(-1px);
        }
        .stButton > button[kind="primary"] {
            background: var(--accent);
            border: none;
            color: white;
            box-shadow: 0 4px 12px var(--accent-glow);
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--accent-hover);
            color: white;
            box-shadow: 0 6px 20px var(--accent-glow);
            transform: translateY(-2px);
        }

        /* Inputs */
        .stTextInput input, .stNumberInput input, .stTextArea textarea,
        div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            padding: 0.6rem 1rem;
            font-size: 1rem;
            color: var(--text-primary);
            transition: border-color 0.2s, box-shadow 0.2s;
        }
        .stTextInput input:focus, .stNumberInput input:focus,
        .stTextArea textarea:focus, div[data-baseweb="input"] input:focus,
        div[data-baseweb="textarea"] textarea:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 3px var(--accent-glow);
            outline: none;
        }

        /* Select boxes */
        div[data-baseweb="select"] > div {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            color: var(--text-primary);
        }

        /* Sliders */
        .stSlider [role="slider"] {
            background: var(--accent);
            border: none;
            box-shadow: 0 0 0 4px var(--accent-glow);
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 0.25rem;
            box-shadow: var(--shadow-sm);
        }
        .stTabs [data-baseweb="tab"] {
            color: var(--text-secondary);
            font-weight: 500;
            border-radius: var(--radius-sm);
            padding: 0.5rem 1.2rem;
        }
        .stTabs [data-baseweb="tab"]:hover {
            background: var(--bg-surface-hover);
            color: var(--text-primary);
        }
        .stTabs [aria-selected="true"] {
            background: var(--accent);
            color: white !important;
            box-shadow: var(--shadow-sm);
        }

        /* Expanders */
        .streamlit-expanderHeader, details > summary {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            padding: 0.8rem 1.2rem;
            font-weight: 600;
            color: var(--text-primary);
        }
        .streamlit-expanderContent {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-top: none;
            border-radius: 0 0 var(--radius-sm) var(--radius-sm);
            padding: 1.2rem;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: var(--bg-elevated);
            border-right: 1px solid var(--border-subtle);
            padding: 1.5rem 1rem;
            box-shadow: var(--shadow-sm);
        }
        section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4 {
            color: var(--text-primary);
        }
        section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stMarkdown, section[data-testid="stSidebar"] div {
            color: var(--text-secondary);
        }

        /* DataFrames */
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            overflow: hidden;
            background: var(--bg-surface);
        }
        div[data-testid="stDataFrame"] thead tr th {
            background: var(--bg-elevated);
            color: var(--text-primary);
            font-weight: 600;
        }
        div[data-testid="stDataFrame"] tbody tr:nth-child(even) {
            background: var(--bg-base);
        }
        div[data-testid="stDataFrame"] tbody tr:hover {
            background: var(--accent-soft);
        }

        /* Plotly charts */
        div[data-testid="stPlotlyChart"] {
            background: var(--bg-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 0.5rem;
            box-shadow: var(--shadow-sm);
        }

        /* Alerts */
        div[data-testid="stAlert"] {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-sm);
            padding: 0.8rem 1.2rem;
            box-shadow: var(--shadow-sm);
        }
        div[data-testid="stAlert"].stAlertSuccess { border-left: 4px solid var(--success); }
        div[data-testid="stAlert"].stAlertWarning { border-left: 4px solid var(--warning); }
        div[data-testid="stAlert"].stAlertError { border-left: 4px solid var(--danger); }
        div[data-testid="stAlert"].stAlertInfo { border-left: 4px solid var(--accent); }

        /* Custom classes */
        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.3rem 0.9rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            box-shadow: var(--shadow-sm);
            color: var(--text-primary);
        }
        .status-pill.live {
            border-color: var(--success);
            background: #1E3A2A;
            color: var(--success);
        }
        .app-footer {
            text-align: center;
            font-size: 0.8rem;
            padding: 1.2rem 0 0.4rem 0;
            border-top: 1px solid var(--border-subtle);
            margin-top: 1.5rem;
            color: var(--text-muted);
        }
        .section-header {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin: 1.2rem 0 0.8rem 0;
        }
        .section-header .bar {
            width: 4px;
            height: 1.6rem;
            border-radius: 4px;
            background: var(--accent);
        }
        .section-header .title {
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--text-primary);
        }
        .formula {
            background: var(--accent-soft);
            border: 1px solid var(--accent);
            border-radius: var(--radius-md);
            padding: 1.2rem;
            text-align: center;
            font-family: 'Inter', monospace;
            font-size: 1.1rem;
            color: var(--accent);
            font-weight: 500;
        }
        .candidate-card {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md);
            padding: 1rem;
            margin: 0.5rem 0;
            box-shadow: var(--shadow-sm);
            transition: all 0.25s var(--ease);
        }
        .candidate-card:hover {
            border-color: var(--accent);
            transform: translateX(6px);
            box-shadow: var(--shadow-md), 0 0 16px var(--accent-glow);
        }
        .selected-card {
            border: 1px solid var(--accent);
            background: var(--accent-soft);
            box-shadow: var(--shadow-md), 0 0 24px var(--accent-glow);
        }
        .green-text { color: var(--success) !important; font-weight: 700; }

        /* Animations */
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .block-container { animation: fadeInUp 0.55s var(--ease); }
        .metric-card { animation: fadeInUp 0.5s var(--ease); }
        .stagger-1 { animation-delay: 0.04s; }
        .stagger-2 { animation-delay: 0.08s; }
        .stagger-3 { animation-delay: 0.12s; }
        .stagger-4 { animation-delay: 0.16s; }
        .stagger-5 { animation-delay: 0.20s; }
        hr { border: none; height: 1px; background: linear-gradient(90deg, transparent, var(--border-strong) 30%, var(--border-strong) 70%, transparent); margin: 1.4rem 0; }
        </style>
        """

# Inject the correct theme CSS
st.markdown(get_theme_css(st.session_state.theme), unsafe_allow_html=True)

# Initialize session state variables
if 'show_hgmr_info' not in st.session_state:
    st.session_state.show_hgmr_info = False
if 'show_hgmr_comparison' not in st.session_state:
    st.session_state.show_hgmr_comparison = False
if 'show_hgmr_routing' not in st.session_state:
    st.session_state.show_hgmr_routing = False
if 'routing_started' not in st.session_state:
    st.session_state.routing_started = False
if 'timeline_events' not in st.session_state:
    st.session_state.timeline_events = []

# ---- NEW: flags for new pages ----
if 'show_dataset_page' not in st.session_state:
    st.session_state.show_dataset_page = False
if 'show_routing_availability_page' not in st.session_state:   # renamed from show_algorithm_page
    st.session_state.show_routing_availability_page = False
if 'show_model_performance_page' not in st.session_state:
    st.session_state.show_model_performance_page = False

# -------------------------------------------------------------------
# NEW: Robust Reverse Geocoding using geocoder (multiple providers)
# -------------------------------------------------------------------
@st.cache_data(ttl=86400)  # cache results for 1 day
def reverse_geocode(lat: float, lon: float) -> tuple:
    """
    Reverse geocode using ArcGIS first, fallback to OSM.
    Returns (country, state) or ("Unknown", "") on failure.
    """
    if not GEOCODER_AVAILABLE:
        return "Unknown", ""

    # Providers to try in order
    providers = [
        ('arcgis', {'method': 'reverse'}),
        ('osm', {'method': 'reverse'}),   # OpenStreetMap Nominatim
    ]

    for provider_name, kwargs in providers:
        try:
            g = geocoder.__getattribute__(provider_name)([lat, lon], **kwargs)
            if g.ok:
                country = g.country
                state = g.state or g.province or g.region or ''
                if country:
                    return country, state
        except Exception:
            continue

    return "Unknown", ""

# -------------------------------------------------------------------
# Replace the old get_location with the new one
# -------------------------------------------------------------------
def get_location(lat: float, lon: float) -> tuple:
    """
    Return (country, state) for the given coordinates.
    Validates input, then calls reverse_geocode (cached).
    """
    # Input validation
    if not (-90 <= lat <= 90):
        return "Invalid Latitude", ""
    if not (-180 <= lon <= 180):
        return "Invalid Longitude", ""

    # Use the cached reverse geocoder
    country, state = reverse_geocode(lat, lon)
    return country, state

# -------------------------------------------------------------------
# UI helper functions (presentation only)
# -------------------------------------------------------------------
def section_header(title, icon=""):
    label = f"{icon} {title}".strip()
    st.markdown(
        f"""<div class="section-header"><div class="bar"></div><div class="title">{label}</div></div>""",
        unsafe_allow_html=True
    )

def status_pill(text, live=False):
    dot = '<span class="pulse-dot"></span>' if live else ""
    cls = "status-pill live" if live else "status-pill"
    st.markdown(f"""<div class="{cls}">{dot}{text}</div>""", unsafe_allow_html=True)

# -------------------------------------------------------------------
# Load data files silently
# -------------------------------------------------------------------
@st.cache_data
def load_countries():
    file_path = os.path.join(CURRENT_DIR, 'data', 'countries.csv')
    try:
        df = pd.read_csv(file_path, encoding='utf-8')
        return df
    except Exception as e:
        st.error(f"Error loading countries.csv: {e}")
        st.stop()

@st.cache_data
def load_datacenters():
    file_path = os.path.join(CURRENT_DIR, 'data', 'datacenters.csv')
    try:
        df = pd.read_csv(file_path, encoding='utf-8')
        return df
    except Exception as e:
        st.error(f"Error loading datacenters.csv: {e}")
        st.stop()

# -------------------------------------------------------------------
# Load model from 'model/' folder silently
# -------------------------------------------------------------------
@st.cache_resource
def load_hgmr_model():
    try:
        model_path = os.path.join(CURRENT_DIR, 'model', 'xgboost_hourly_hgmr_model.pkl')
        features_path = os.path.join(CURRENT_DIR, 'model', 'hourly_feature_columns.pkl')
        if not os.path.exists(model_path) or not os.path.exists(features_path):
            return None, None
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        with open(features_path, 'rb') as f:
            feature_columns = pickle.load(f)
        return model, feature_columns
    except Exception:
        return None, None

@st.cache_data
def generate_forecast_from_model(countries_df, model, feature_columns):
    try:
        forecast_rows = []
        hours = list(range(24))
        if 'Hour' not in feature_columns:
            return None
        available_country_cols = [col for col in feature_columns if col in countries_df.columns and col != 'Hour']
        for _, country_row in countries_df.iterrows():
            country_name = country_row['Country']
            for hour in hours:
                feat_dict = {'Hour': hour}
                for col in available_country_cols:
                    feat_dict[col] = country_row[col]
                for col in feature_columns:
                    if col not in feat_dict:
                        feat_dict[col] = 0
                feat_df = pd.DataFrame([feat_dict])[feature_columns]
                pred = model.predict(feat_df)[0]
                forecast_rows.append({
                    'Country': country_name,
                    'Hour': hour,
                    'Predicted_Carbon_Intensity': float(pred)
                })
        forecast_df = pd.DataFrame(forecast_rows)
        return forecast_df
    except Exception:
        return None

@st.cache_data
def load_hgmr_forecast():
    model, feature_cols = load_hgmr_model()
    if model is None:
        return None
    try:
        countries_df = load_countries()
        forecast_df = generate_forecast_from_model(countries_df, model, feature_cols)
        return forecast_df
    except Exception:
        return None

# Load all data and models silently
countries_df = load_countries()
datacenters_df = load_datacenters()
hgmr_model, hgmr_feature_columns = load_hgmr_model()
hgmr_forecast_df = load_hgmr_forecast()

# -------------------------------------------------------------------
# Initialize HGMR Algorithm (using YOUR file)
# -------------------------------------------------------------------
@st.cache_resource
def init_hgmr_algorithm():
    try:
        hgmr_algo = HGMRAlgorithm(
            model_path=os.path.join(CURRENT_DIR, 'model', 'xgboost_hourly_hgmr_model.pkl'),
            feature_columns_path=os.path.join(CURRENT_DIR, 'model', 'hourly_feature_columns.pkl'),
            datacenters_path=os.path.join(CURRENT_DIR, 'data', 'datacenters.csv'),
            countries_path=os.path.join(CURRENT_DIR, 'data', 'countries.csv')
        )
        return hgmr_algo
    except Exception as e:
        st.warning(f"Could not initialize HGMR Algorithm: {e}")
        return None

hgmr_algorithm = init_hgmr_algorithm()

# -------------------------------------------------------------------
# Multi-LLM Token Analyzer
# -------------------------------------------------------------------
@st.cache_resource
def get_tokenizers():
    tokenizers = {}
    if TIKTOKEN_AVAILABLE:
        try:
            tokenizers['gpt-4'] = tiktoken.get_encoding("cl100k_base")
            tokenizers['gpt-3.5-turbo'] = tiktoken.get_encoding("cl100k_base")
        except Exception:
            tokenizers['gpt-4'] = None
            tokenizers['gpt-3.5-turbo'] = None
    else:
        tokenizers['gpt-4'] = None
        tokenizers['gpt-3.5-turbo'] = None
    if TRANSFORMERS_AVAILABLE:
        try:
            tokenizers['llama-2-7b'] = AutoTokenizer.from_pretrained("meta-llama/Llama-2-7b-hf", trust_remote_code=True)
        except Exception:
            tokenizers['llama-2-7b'] = None
    else:
        tokenizers['llama-2-7b'] = None
    tokenizers['gemini-pro'] = None
    return tokenizers

def count_tokens(text, tokenizer, model_name):
    if tokenizer is None:
        return max(1, len(text) // 4)
    try:
        if model_name.startswith("gpt"):
            return len(tokenizer.encode(text))
        else:
            return len(tokenizer.encode(text))
    except Exception:
        return len(text) // 4

def analyze_prompt_for_llms(prompt_text):
    tokenizers = get_tokenizers()
    models = [
        ("ChatGPT (GPT-4)", "gpt-4", "No live internet (knowledge cutoff Sept 2021)"),
        ("ChatGPT (GPT-3.5 Turbo)", "gpt-3.5-turbo", "No live internet"),
        ("Gemini Pro", "gemini-pro", "Can access Google Search (optional) – extra tokens for search results"),
        ("LLaMA 2 (7B)", "llama-2-7b", "No internet; offline only"),
        ("Claude 2", None, "No internet by default; 100k context window"),
        ("Mistral 7B", None, "No internet; offline only"),
    ]
    results = []
    for display_name, model_key, internet_note in models:
        tokenizer = tokenizers.get(model_key, None) if model_key else None
        token_count = count_tokens(prompt_text, tokenizer, model_key or display_name)
        results.append({
            "Model": display_name,
            "Tokens (prompt only)": token_count,
            "Internet Content Available": "✅ Yes" if "Google Search" in internet_note else "❌ No",
            "Note": internet_note
        })
    return pd.DataFrame(results)

# -------------------------------------------------------------------
# Helper functions
# -------------------------------------------------------------------

def calculate_carbon_intensity_fallback(renewable_pct, utc_hour, longitude):
    timezone_offset = int(longitude / 15)
    local_hour = (utc_hour + timezone_offset) % 24
    if 10 <= local_hour <= 15:
        solar_factor = 1.0
        solar_status = "☀️ Peak Solar - BEST"
    elif 7 <= local_hour <= 9 or 16 <= local_hour <= 18:
        solar_factor = 0.5
        solar_status = "🌤️ Partial Solar - GOOD"
    else:
        solar_factor = 0.0
        solar_status = "🌙 Night - HIGH CARBON"
    if solar_factor == 1.0:
        effective_renewable = renewable_pct * 1.4
    elif solar_factor == 0.5:
        effective_renewable = renewable_pct * 1.0
    else:
        effective_renewable = renewable_pct * 0.6
    effective_renewable = min(98, effective_renewable)
    if effective_renewable >= 80:
        intensity = 35 + (100 - effective_renewable) * 0.5
        color_category = "🟢 EXCELLENT GREEN"
    elif effective_renewable >= 60:
        intensity = 45 + (80 - effective_renewable) * 1.5
        color_category = "🟢 GOOD GREEN"
    elif effective_renewable >= 40:
        intensity = 75 + (60 - effective_renewable) * 2.5
        color_category = "🟡 MODERATE"
    elif effective_renewable >= 20:
        intensity = 125 + (40 - effective_renewable) * 5
        color_category = "🟠 HIGH CARBON"
    else:
        intensity = 225 + (20 - effective_renewable) * 10
        color_category = "🔴 VERY HIGH CARBON"
    if solar_factor == 1.0:
        intensity *= 0.65
    elif solar_factor == 0.5:
        intensity *= 0.85
    intensity = max(30, min(500, intensity))
    return {
        'local_hour': int(local_hour),
        'effective_renewable': round(effective_renewable, 1),
        'intensity': round(intensity),
        'color_category': color_category,
        'solar_status': solar_status
    }

def get_ai_predicted_carbon_intensity(country_name, utc_hour, renewable_pct, longitude):
    if hgmr_model is not None and hgmr_forecast_df is not None:
        try:
            forecast_row = hgmr_forecast_df[
                (hgmr_forecast_df['Country'].str.lower() == country_name.lower()) & 
                (hgmr_forecast_df['Hour'] == utc_hour)
            ]
            if not forecast_row.empty:
                predicted_intensity = forecast_row.iloc[0].get('Predicted_Carbon_Intensity', None)
                if predicted_intensity is not None and not pd.isna(predicted_intensity):
                    return float(predicted_intensity)
            return calculate_carbon_intensity_fallback(renewable_pct, utc_hour, longitude)['intensity']
        except Exception:
            return calculate_carbon_intensity_fallback(renewable_pct, utc_hour, longitude)['intensity']
    else:
        return calculate_carbon_intensity_fallback(renewable_pct, utc_hour, longitude)['intensity']

def calculate_carbon_intelligence_with_ai(country_row, utc_hour):
    country_name = country_row['Country']
    renewable_pct = country_row['Renewable_Percentage']
    longitude = country_row['Longitude']
    ai_intensity = get_ai_predicted_carbon_intensity(country_name, utc_hour, renewable_pct, longitude)
    timezone_offset = int(longitude / 15)
    local_hour = (utc_hour + timezone_offset) % 24
    if 10 <= local_hour <= 15:
        solar_status = "☀️ Peak Solar - BEST"
    elif 7 <= local_hour <= 9 or 16 <= local_hour <= 18:
        solar_status = "🌤️ Partial Solar - GOOD"
    else:
        solar_status = "🌙 Night - HIGH CARBON"
    if 10 <= local_hour <= 15:
        effective_renewable = renewable_pct * 1.4
    elif 7 <= local_hour <= 9 or 16 <= local_hour <= 18:
        effective_renewable = renewable_pct * 1.0
    else:
        effective_renewable = renewable_pct * 0.6
    effective_renewable = min(98, effective_renewable)
    if ai_intensity < 80:
        color_category = "🟢 EXCELLENT GREEN"
    elif ai_intensity < 120:
        color_category = "🟢 GOOD GREEN"
    elif ai_intensity < 180:
        color_category = "🟡 MODERATE"
    elif ai_intensity < 260:
        color_category = "🟠 HIGH CARBON"
    else:
        color_category = "🔴 VERY HIGH CARBON"
    return {
        'local_hour': int(local_hour),
        'effective_renewable': round(effective_renewable, 1),
        'intensity': round(ai_intensity),
        'color_category': color_category,
        'solar_status': solar_status,
        'ai_predicted': hgmr_model is not None
    }

def calculate_carbon_intensity(country_row, utc_hour):
    return calculate_carbon_intelligence_with_ai(country_row, utc_hour)

def get_color_for_intensity(intensity):
    if intensity < 80:
        return '#22c55e'
    elif intensity < 120:
        return '#4ade80'
    elif intensity < 180:
        return '#facc15'
    elif intensity < 260:
        return '#f97316'
    else:
        return '#ef4444'

def get_country_iso3(country_name, iso_code=None):
    country_name_corrections = {
        "Russia": "Russian Federation", 
        "Vietnam": "Viet Nam", 
        "South Korea": "Korea, Republic of",
        "North Korea": "Korea, Democratic People's Republic of", 
        "United States": "United States of America",
        "United Kingdom": "United Kingdom of Great Britain and Northern Ireland",
        "USA": "United States of America",
        "UK": "United Kingdom of Great Britain and Northern Ireland",
        "UAE": "United Arab Emirates",
    }
    corrected_name = country_name_corrections.get(country_name, country_name)
    try:
        country_obj = pycountry.countries.get(name=corrected_name)
        if country_obj:
            return country_obj.alpha_3
    except:
        pass
    try:
        if iso_code and len(iso_code) == 2:
            country_obj = pycountry.countries.get(alpha_2=iso_code)
            if country_obj:
                return country_obj.alpha_3
    except:
        pass
    try:
        for country in pycountry.countries:
            if country.name.lower() == country_name.lower():
                return country.alpha_3
            if corrected_name.lower() in country.name.lower():
                return country.alpha_3
    except:
        pass
    return None

def create_map(pred_df, datacenters_df, utc_hour, show_carbon_intensity, theme):
    fig = go.Figure()
    iso3_codes = []
    for _, row in pred_df.iterrows():
        iso3 = get_country_iso3(row['Country'], row.get('ISO', None))
        iso3_codes.append(iso3)
    pred_df['ISO3'] = iso3_codes
    valid_pred_df = pred_df[pred_df['ISO3'].notna()].copy()
    if show_carbon_intensity and len(valid_pred_df) > 0:
        fig.add_trace(go.Choropleth(
            locations=valid_pred_df['ISO3'],
            z=valid_pred_df['Carbon_Intensity'],
            text=valid_pred_df['Country'],
            locationmode='ISO-3',
            colorscale=[
                [0.00, '#22c55e'],
                [0.25, '#4ade80'],
                [0.50, '#facc15'],
                [0.75, '#f97316'],
                [1.00, '#ef4444']
            ],
            zmin=30,
            zmax=500,
            marker_line_color='#d1d5db' if theme == 'light' else '#475569',
            marker_line_width=0.5,
            colorbar_title="Carbon Intensity<br>gCO₂/kWh",
            hovertemplate="<b>%{text}</b><br>💨 Carbon Intensity: %{z:.0f} gCO₂/kWh<br><extra></extra>",
            showscale=True
        ))
    elif not show_carbon_intensity and len(valid_pred_df) > 0:
        fig.add_trace(go.Choropleth(
            locations=valid_pred_df['ISO3'],
            z=[1] * len(valid_pred_df),
            text=valid_pred_df['Country'],
            locationmode='ISO-3',
            colorscale=[[0, '#e5e7eb' if theme == 'light' else '#334155'], [1, '#e5e7eb' if theme == 'light' else '#334155']],
            zmin=0,
            zmax=2,
            marker_line_color='#9ca3af' if theme == 'light' else '#475569',
            marker_line_width=1.5,
            showscale=False,
            hovertemplate="<b>%{text}</b><extra></extra>"
        ))
    if not show_carbon_intensity and len(valid_pred_df) > 0:
        fig.add_trace(go.Scattergeo(
            lon=valid_pred_df['Longitude'],
            lat=valid_pred_df['Latitude'],
            mode='text',
            text=valid_pred_df['Country'],
            textfont=dict(size=8, color='#4B5563' if theme == 'light' else '#94A3B8'),
            hoverinfo='none',
            showlegend=False
        ))
    if len(datacenters_df) > 0:
        country_intensity_map = dict(zip(pred_df['Country'], pred_df['Carbon_Intensity']))
        datacenters_with_intensity = datacenters_df.copy()
        datacenters_with_intensity['Carbon_Intensity'] = datacenters_with_intensity['Country'].map(country_intensity_map).fillna(150)
        provider_markers = {
            'HyperScale': {'size': 7, 'symbol': 'star', 'name': '⭐ HyperScale'},
            'AWS': {'size': 6, 'symbol': 'square', 'name': '☁️ AWS'},
            'Azure': {'size': 6, 'symbol': 'diamond', 'name': '☁️ Azure'},
            'Google': {'size': 6, 'symbol': 'circle', 'name': '🔵 Google'},
            'Tencent': {'size': 6, 'symbol': 'triangle-up', 'name': '🐧 Tencent'}
        }
        for provider, marker_info in provider_markers.items():
            provider_dcs = datacenters_with_intensity[datacenters_with_intensity['Provider'] == provider]
            if len(provider_dcs) > 0:
                if show_carbon_intensity:
                    dc_colors = [get_color_for_intensity(dc['Carbon_Intensity']) for _, dc in provider_dcs.iterrows()]
                else:
                    dc_colors = ['#9ca3af' if theme == 'light' else '#64748B'] * len(provider_dcs)
                fig.add_trace(go.Scattergeo(
                    lon=provider_dcs['Longitude'],
                    lat=provider_dcs['Latitude'],
                    mode='markers',
                    marker=dict(
                        size=marker_info['size'], 
                        symbol=marker_info['symbol'], 
                        color=dc_colors, 
                        opacity=0.85, 
                        line=dict(width=0.5, color='#ffffff' if theme == 'light' else '#1E293B')
                    ),
                    name=f"{marker_info['name']} ({len(provider_dcs)} DCs)",
                    text=provider_dcs.apply(
                        lambda x: f"🏢 {x['Datacenter']}<br>📍 {x['City']}, {x['Country']}<br>🔧 Provider: {x['Provider']}" + 
                                 (f"<br>💨 Carbon: {x['Carbon_Intensity']:.0f} gCO₂/kWh" if show_carbon_intensity else ""), 
                        axis=1
                    ),
                    hovertemplate="<b>%{text}</b><extra></extra>",
                    showlegend=True
                ))
    # Set geo colors based on theme
    landcolor = '#e2e8f0' if theme == 'light' else '#1E293B'
    coastlinecolor = '#94a3b8' if theme == 'light' else '#475569'
    oceancolor = '#f1f5f9' if theme == 'light' else '#0B1120'
    countrycolor = '#94a3b8' if theme == 'light' else '#475569'

    fig.update_geos(
        projection_type="equirectangular",
        showland=True,
        landcolor=landcolor,
        coastlinecolor=coastlinecolor,
        showocean=True,
        oceancolor=oceancolor,
        showcountries=True,
        countrycolor=countrycolor,
        showframe=False,
        showcoastlines=True,
        coastlinewidth=1
    )
    title_text = f"📍 {len(datacenters_df):,} Datacenters on Map"
    if show_carbon_intensity:
        ai_status = " (AI-Powered Predictions)" if hgmr_model is not None else ""
        title_text += f" (Carbon Intensity Mode - UTC {utc_hour:02d}:00){ai_status}"
    else:
        title_text += " (Plain Map Mode)"
    text_color = '#111827' if theme == 'light' else '#F1F5F9'
    fig.update_layout(
        height=750,
        margin=dict(l=0, r=0, t=44, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, sans-serif", color=text_color),
        legend=dict(
            x=0.02, 
            y=0.98, 
            bgcolor="rgba(255,255,255,0.85)" if theme == 'light' else "rgba(17,24,39,0.85)",
            bordercolor="#e5e7eb" if theme == 'light' else "#334155",
            borderwidth=1,
            font=dict(color=text_color, size=10)
        ),
        title=dict(
            text=title_text, 
            x=0.5, 
            xanchor='center', 
            font=dict(color=text_color, size=15, family="Inter, -apple-system, sans-serif")
        )
    )
    return fig

def create_predictions_folder():
    if not os.path.exists('predictions'):
        os.makedirs('predictions')
        return True
    return False

def save_predictions(pred_df, datacenters_df, utc_hour):
    try:
        create_predictions_folder()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        countries_file = f'predictions/countries_predictions_{timestamp}.csv'
        pred_df.to_csv(countries_file, index=False)
        country_intensity_map = dict(zip(pred_df['Country'], pred_df['Carbon_Intensity']))
        datacenters_with_intensity = datacenters_df.copy()
        datacenters_with_intensity['Carbon_Intensity'] = datacenters_with_intensity['Country'].map(country_intensity_map).fillna(150)
        datacenters_with_intensity['UTC_Hour'] = utc_hour
        datacenters_with_intensity['Timestamp'] = timestamp
        datacenters_file = f'predictions/datacenters_predictions_{timestamp}.csv'
        datacenters_with_intensity.to_csv(datacenters_file, index=False)
        summary = {
            'timestamp': timestamp,
            'utc_hour': utc_hour,
            'total_countries': len(pred_df),
            'total_datacenters': len(datacenters_df),
            'global_avg_carbon_intensity': float(pred_df['Carbon_Intensity'].mean()),
            'greenest_country': pred_df.loc[pred_df['Carbon_Intensity'].idxmin(), 'Country'],
            'most_carbon_intensive_country': pred_df.loc[pred_df['Carbon_Intensity'].idxmax(), 'Country'],
            'ai_model_used': hgmr_model is not None
        }
        summary_file = f'predictions/summary_{timestamp}.json'
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        return {'countries_file': countries_file, 'datacenters_file': datacenters_file, 'summary_file': summary_file}
    except Exception as e:
        st.error(f"Error saving predictions: {e}")
        return None

def list_saved_predictions():
    if not os.path.exists('predictions'):
        return []
    files = []
    for file in os.listdir('predictions'):
        if file.endswith('.csv') or file.endswith('.json'):
            file_path = os.path.join('predictions', file)
            file_time = datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d %H:%M:%S')
            files.append({'name': file, 'path': file_path, 'time': file_time, 'size': f"{os.path.getsize(file_path) / 1024:.1f} KB"})
    return sorted(files, key=lambda x: x['time'], reverse=True)

def show_hgmr_algorithm_info():
    st.header("🧠 HGMR: Hybrid Green Multi-Objective Routing Algorithm")
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📐 Algorithm Formula")
        st.markdown("""
        <div class="formula">
        HGMR Score = (RSS × DGSF × GreenEfficiency × WorkloadPressure) / (LatencyPenalty + CPI)
        </div>
        """, unsafe_allow_html=True)
        st.subheader("🆓 Unique Components")
        st.markdown("""
        | Component | Description |
        |-----------|-------------|
        | **CPI** | Carbon Pressure Index - Measures environmental pressure |
        | **DGSF** | Dynamic Green Shift Factor - Adaptive solar-aware shifting |
        | **RSS** | Renewable Stability Score - Includes renewable consistency |
        | **WorkloadPressure** | Token-aware AI workload pressure |
        | **LatencyPenalty** | Logarithmic penalty (log(1+latency)) |
        """)
        st.subheader("📊 CPI Formula")
        st.markdown("""CPI = (CarbonIntensity × WorkloadTokens) / (RenewableAvailability + SolarFactor)""")
    with col2:
        st.subheader("🎯 Research Innovation")
        st.markdown("""
        - ✅ **Token-Aware Routing**: Larger workloads prioritize greener DCs
        - ✅ **Solar-Adaptive**: Changes behavior based on time of day
        - ✅ **Renewable Stability**: Considers energy source reliability
        - ✅ **Carbon Pressure Index**: Dynamic environmental pressure
        - ✅ **Uses Trained XGBoost Model**: Real carbon predictions
        """)
        if hgmr_model is not None:
            st.success("✅ Trained XGBoost Hourly Model Active")
        else:
            st.warning("⚠️ Using fallback calculations")
        st.subheader("🌍 DGSF Formula")
        st.markdown("""DGSF = α(TimeFactor) + β(SolarAvailability) + γ(CarbonTrend)""")
    st.markdown("---")
    st.subheader("📈 Why HGMR is Unique")
    st.markdown("""
    Most existing routing algorithms use simple weighted scoring. HGMR introduces:
    1. **Dynamic behavior** - Adapts to time of day and solar availability
    2. **Token-aware pressure** - Large AI workloads get greener routing
    3. **Renewable stability** - Considers energy source reliability (hydro vs solar)
    4. **Carbon Pressure Index** - Measures environmental urgency
    5. **Logarithmic latency penalty** - More realistic network behavior
    """)
    if st.button("← Back to Map", key="back_from_hgmr_info", width='content'):
        st.session_state.show_hgmr_info = False
        st.rerun()

def show_hgmr_comparison():
    st.header("📊 Traditional vs HGMR Routing Comparison")
    st.markdown("---")
    if hgmr_algorithm is None:
        st.error("HGMR Algorithm not initialized. Please check your model files.")
        if st.button("← Back to Map", key="back_from_compare_error", width='content'):
            st.session_state.show_hgmr_comparison = False
            st.rerun()
        return
    st.info("✅ HGMR Algorithm is active and using your trained XGBoost model!")
    test_locations = {
        "🇮🇳 Mumbai, India": (19.0760, 72.8777),
        "🇺🇸 New York, USA": (40.7128, -74.0060),
        "🇬🇧 London, UK": (51.5074, -0.1278),
        "🇸🇬 Singapore": (1.3521, 103.8198),
        "🇯🇵 Tokyo, Japan": (35.6762, 139.6503),
    }
    selected_location = st.selectbox("Choose user location:", list(test_locations.keys()), key="compare_location")
    lat, lon = test_locations[selected_location]
    workload_tokens = st.slider("Workload Size (tokens)", 100, 10000, 1000, key="compare_tokens")
    model_complexity = st.select_slider("Model Complexity", options=["simple", "normal", "complex"], value="normal", key="compare_complexity")
    if st.button("Run HGMR Comparison", type="primary", key="compare_run", width='stretch'):
        with st.spinner("Running HGMR Algorithm..."):
            try:
                start_time = time.time()
                current_time = datetime.now(pytz.UTC)
                comparison = hgmr_algorithm.compare_with_traditional(lat, lon, workload_tokens, current_time)
                decision_time_ms = (time.time() - start_time) * 1000
                col1, col2, col3 = st.columns(3)
                with col1:
                    trad_dc = comparison['traditional']['datacenter']
                    st.markdown(f"""
                    <div class="candidate-card">
                        <h4 style="color: #ef4444; margin-top:0;">🔴 Traditional (Nearest)</h4>
                        <b>DC:</b> {trad_dc['City']}, {trad_dc['Country']}<br>
                        <b>Provider:</b> {trad_dc['Provider']}<br>
                        <b>Carbon:</b> {comparison['traditional']['carbon_intensity']} gCO₂/kWh<br>
                        <b>Distance:</b> {comparison['traditional']['distance_km']} km
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    hgmr_dc = comparison['hgmr']['selected_datacenter']
                    st.markdown(f"""
                    <div class="candidate-card selected-card">
                        <h4 style="color: #22c55e; margin-top:0;">🌿 HGMR Optimized</h4>
                        <b>DC:</b> {hgmr_dc['City']}, {hgmr_dc['Country']}<br>
                        <b>Provider:</b> {hgmr_dc['Provider']}<br>
                        <b>Carbon:</b> {comparison['hgmr']['carbon_intensity']} gCO₂/kWh<br>
                        <b>HGMR Score:</b> {comparison['hgmr']['hgmr_score']:.4f}
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="candidate-card">
                        <h4 style="color: #22c55e; margin-top:0;">🌱 Savings</h4>
                        <span style="font-size: 2rem; font-weight: 800; color: var(--success);">⬇️ {comparison['carbon_saved_gco2']:.0f} gCO₂/kWh</span><br>
                        <b>{comparison['percent_improvement']:.1f}% cleaner</b><br>
                        <b>Renewable:</b> {comparison['hgmr']['renewable_percentage']:.0f}%<br>
                        <b>Latency:</b> {comparison['hgmr']['latency_ms']} ms
                    </div>
                    """, unsafe_allow_html=True)
                with st.expander("📊 HGMR Algorithm Details"):
                    st.markdown("""
### HGMR Formula
HGMR Score = (RSS × DGSF × GreenEfficiency × WorkloadPressure) / (LatencyPenalty + CPI)
""")
                    st.json(comparison['hgmr']['algorithm_metrics'])
                st.markdown("---")
                st.subheader("⏱️ Routing Decision Metrics")
                col_t1, col_t2 = st.columns(2)
                with col_t1:
                    st.metric("Decision Time", f"{decision_time_ms:.1f} ms")
                with col_t2:
                    st.metric("Datacenters Evaluated", f"{comparison.get('num_candidates', 'N/A')}")
                with st.expander("📋 Factors Considered in Decision"):
                    st.markdown("""
                    - **Distance** (km) → converted to latency
                    - **Carbon Intensity** (gCO₂/kWh) – AI-predicted or fallback
                    - **Renewable Energy Percentage** (%) – with solar time‑of‑day adjustment
                    - **Workload Size** (tokens) – affects WorkloadPressure
                    - **Time of Day (UTC)** – influences DGSF (Dynamic Green Shift Factor)
                    - **Model Complexity** – adjusts response token estimation
                    - **RSS** (Renewable Stability Score)
                    - **DGSF** (Dynamic Green Shift Factor)
                    - **Green Efficiency** (inverse of carbon intensity)
                    - **Workload Pressure** (token‑aware)
                    - **Latency Penalty** (logarithmic)
                    - **CPI** (Carbon Pressure Index)
                    """)
            except Exception as e:
                st.error(f"Error running comparison: {e}")
    if st.button("← Back to Map", key="back_from_compare", width='content'):
        st.session_state.show_hgmr_comparison = False
        st.rerun()

def estimate_response_tokens(prompt_tokens, model_name, complexity="normal"):
    if complexity == "simple":
        multiplier = 0.5
    elif complexity == "complex":
        multiplier = 2.5
    else:
        multiplier = 1.5
    if "gpt-4" in model_name.lower():
        multiplier *= 1.2
    elif "gemini" in model_name.lower():
        multiplier *= 1.1
    elif "llama" in model_name.lower():
        multiplier *= 0.9
    estimated = int(prompt_tokens * multiplier)
    return max(20, min(4000, estimated))

def estimate_internet_extra_tokens(prompt_text, model_name):
    if "gemini" not in model_name.lower():
        return 0
    keywords = ["latest", "current", "today", "now", "news", "weather", "stock", "price", "live", "recent"]
    if any(kw in prompt_text.lower() for kw in keywords):
        return 300
    return 0

def show_hgmr_routing():
    st.header("🎯 HGMR Interactive Routing - Full AI Inference Lifecycle")
    st.markdown("---")
    if hgmr_algorithm is None:
        st.error("HGMR Algorithm not initialized. Please check your model files.")
        if st.button("← Back to Map", key="back_from_routing_error", width='content'):
            st.session_state.show_hgmr_routing = False
            st.rerun()
        return
    st.info("✅ HGMR Algorithm is active! Using your trained XGBoost model for carbon predictions.")
    utc_now = datetime.now(pytz.UTC)
    ist_now = utc_now.astimezone(pytz.timezone('Asia/Kolkata'))
    col_time1, col_time2 = st.columns(2)
    with col_time1:
        st.metric("🕐 UTC Time", utc_now.strftime("%H:%M:%S"))
    with col_time2:
        st.metric("🇮🇳 Indian Standard Time (IST)", ist_now.strftime("%H:%M:%S"))
    st.markdown("---")

    # -------- Location Selection using NEW robust geocoding --------
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📍 User Location")
        # Latitude and Longitude inputs
        user_lat = st.number_input("Latitude", value=19.0760, format="%.4f", key="route_lat")
        user_lon = st.number_input("Longitude", value=72.8777, format="%.4f", key="route_lon")

        # Button to get location using geocoder
        if st.button("📍 Get Location", key="get_location_btn", width='content'):
            # Validate coordinates
            if not (-90 <= user_lat <= 90):
                st.error("❌ Latitude must be between -90 and 90.")
            elif not (-180 <= user_lon <= 180):
                st.error("❌ Longitude must be between -180 and 180.")
            else:
                with st.spinner("Looking up location..."):
                    country, state = get_location(user_lat, user_lon)
                    if country == "Unknown" or country.startswith("Invalid"):
                        if not GEOCODER_AVAILABLE:
                            st.warning("⚠️ The 'geocoder' library is not installed. Please run `pip install geocoder`.")
                        else:
                            st.warning("📍 Could not determine location from these coordinates. Please check your internet connection or try again later.")
                        st.session_state['detected_location'] = "Unknown Location"
                    else:
                        display = f"{country}, {state}" if state else country
                        st.session_state['detected_location'] = display
                        st.success(f"✅ Location: {display}")

        # Read-only location display (Country, State)
        location_display = st.text_input(
            "Location (Country, State)",
            value=st.session_state.get('detected_location', ''),
            disabled=True,
            key="route_location_display"
        )
        location_name = location_display if location_display else "User"

    with col2:
        st.subheader("🤖 LLM Model & Complexity")
        llm_model_options = {
            "ChatGPT (GPT-4)": "gpt-4",
            "ChatGPT (GPT-3.5 Turbo)": "gpt-3.5-turbo",
            "Gemini Pro": "gemini-pro",
            "LLaMA 2 (7B)": "llama-2-7b",
            "Claude 2": "claude2",
            "Mistral 7B": "mistral"
        }
        selected_llm_display = st.selectbox("Select LLM", list(llm_model_options.keys()), key="routing_llm")
        selected_llm_key = llm_model_options[selected_llm_display]
        complexity = st.select_slider(
            "Response Complexity",
            options=["simple", "normal", "complex"],
            value="normal",
            key="routing_complexity"
        )

    # ---- ADDED SIMULATE DOWNTIME HERE ----
    st.subheader("🛑 Simulate Server Downtime")
    excluded_countries = st.multiselect(
        "Select countries to temporarily take offline (Simulate Outage):",
        options=sorted(datacenters_df['Country'].unique().tolist()),
        default=[]
    )

    st.subheader("📝 Your Prompt")
    prompt_text = st.text_area(
        "Enter your prompt",
        value="Explain how quantum computing can help solve climate change challenges in detail with examples.",
        height=150,
        key="routing_prompt"
    )
    if st.button("🔢 Calculate Tokens", key="calc_tokens_btn", width='content'):
        if not prompt_text.strip():
            st.warning("Please enter a prompt first.")
        else:
            tokenizers = get_tokenizers()
            tokenizer = tokenizers.get(selected_llm_key, None) if selected_llm_key not in ["claude2", "mistral"] else None
            base_prompt_tokens = count_tokens(prompt_text, tokenizer, selected_llm_key)
            internet_extra = estimate_internet_extra_tokens(prompt_text, selected_llm_display)
            prompt_tokens = base_prompt_tokens + internet_extra
            response_tokens = estimate_response_tokens(prompt_tokens, selected_llm_display, complexity)
            total_tokens = prompt_tokens + response_tokens
            char_count = len(prompt_text)
            word_count = len(prompt_text.split())
            st.session_state['calc_prompt_tokens'] = prompt_tokens
            st.session_state['calc_response_tokens'] = response_tokens
            st.session_state['calc_total_tokens'] = total_tokens
            st.session_state['calc_char_count'] = char_count
            st.session_state['calc_word_count'] = word_count
            st.session_state['calc_base_prompt_tokens'] = base_prompt_tokens
            st.session_state['calc_internet_extra'] = internet_extra
            st.session_state['tokenization_method'] = (
                "OpenAI tiktoken (exact)" if selected_llm_key.startswith("gpt") else
                "Gemini heuristic (chars/4) + internet search" if selected_llm_key == "gemini-pro" else
                "HuggingFace LLaMA tokenizer" if selected_llm_key == "llama-2-7b" and tokenizer else
                "Heuristic (chars/4)" 
            )
            st.session_state['tokens_calculated'] = True
    if st.session_state.get('tokens_calculated', False):
        st.markdown("---")
        st.subheader("📊 Token Analysis Summary")
        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            st.metric("📝 Characters", st.session_state['calc_char_count'])
            st.metric("📊 Words", st.session_state['calc_word_count'])
        with col_t2:
            st.metric("🔤 Prompt Tokens", f"{st.session_state['calc_prompt_tokens']:,}")
            if st.session_state['calc_internet_extra'] > 0:
                st.caption(f"(base {st.session_state['calc_base_prompt_tokens']} + {st.session_state['calc_internet_extra']} internet search)")
            else:
                st.caption(f"(base {st.session_state['calc_base_prompt_tokens']})")
        with col_t3:
            st.metric("💬 Estimated Response Tokens", f"{st.session_state['calc_response_tokens']:,}")
            st.metric("📚 Total Tokens", f"{st.session_state['calc_total_tokens']:,}")
        st.info(f"**Tokenization method:** {st.session_state['tokenization_method']}")
        if "gemini" in selected_llm_display.lower() and st.session_state['calc_internet_extra'] == 0:
            st.info("ℹ️ **Gemini Pro** – No internet search triggered. Add keywords like 'latest', 'current', 'news' to enable live search.")
        elif "gemini" in selected_llm_display.lower() and st.session_state['calc_internet_extra'] > 0:
            st.success("🌐 **Gemini Pro** – Internet search activated! Extra tokens added for search results.")
    st.markdown("---")
    if st.button("🚀 Route with HGMR", type="primary", key="route_run", width='stretch'):
        if not prompt_text.strip():
            st.error("Please enter a prompt before routing.")
        elif not st.session_state.get('tokens_calculated', False):
            st.error("Please click 'Calculate Tokens' first to analyze your prompt.")
        else:
            with st.spinner("HGMR Algorithm analyzing all datacenters..."):
                try:
                    start_time = time.time()
                    current_time = datetime.now(pytz.UTC)
                    prompt_tokens = st.session_state['calc_prompt_tokens']
                    response_tokens = st.session_state['calc_response_tokens']
                    result = hgmr_algorithm.route_request(
                        user_lat=user_lat,
                        user_lon=user_lon,
                        prompt_tokens=prompt_tokens,
                        response_tokens=response_tokens,
                        model_complexity=complexity,
                        current_time=current_time,
                        excluded_countries=excluded_countries # ---- ADDED EXCLUDED COUNTRIES CALL HERE ----
                    )
                    decision_time_ms = (time.time() - start_time) * 1000
                    selected_dc = result['selected_datacenter']
                    st.markdown("---")
                    st.subheader("🏆 HGMR Recommendation")
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("Selected Datacenter", f"{selected_dc['City']}, {selected_dc['Country']}")
                        st.metric("Provider", selected_dc['Provider'])
                        st.metric("HGMR Score", f"{result['hgmr_score']:.4f}")
                    with col_b:
                        st.metric("Carbon Intensity", f"{result['carbon_intensity']} gCO₂/kWh")
                        st.metric("Renewable Energy", f"{result['renewable_percentage']:.0f}%")
                        st.metric("Distance", f"{result['distance_km']} km")
                    with col_c:
                        st.metric("Latency", f"{result['latency_ms']} ms")
                        st.metric("Total Tokens", f"{result['workload_tokens']:,}")
                        st.metric("Model Complexity", complexity.upper())
                    st.metric("⏱️ Routing Decision Time", f"{decision_time_ms:.1f} ms")
                    with st.expander("📊 HGMR Algorithm Metrics (Your Implementation)"):
                        st.markdown("""
                        ### HGMR Formula Components
                        HGMR Score = (RSS × DGSF × GreenEfficiency × WorkloadPressure) / (LatencyPenalty + CPI)
                        """)
                        metrics = result['algorithm_metrics']
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("RSS (Renewable Stability)", f"{metrics['RSS (Renewable Stability)']:.3f}")
                            st.metric("DGSF (Dynamic Green Shift)", f"{metrics['DGSF (Dynamic Green Shift)']:.3f}")
                            st.metric("Green Efficiency", f"{metrics['Green Efficiency']:.3f}")
                        with col2:
                            st.metric("Workload Pressure", f"{metrics['Workload Pressure']:.3f}")
                            st.metric("Latency Penalty", f"{metrics['Latency Penalty']:.3f}")
                            st.metric("CPI (Carbon Pressure)", f"{metrics['CPI (Carbon Pressure Index)']:.2f}")
                        numerator = metrics['RSS (Renewable Stability)'] * metrics['DGSF (Dynamic Green Shift)'] * metrics['Green Efficiency'] * metrics['Workload Pressure']
                        denominator = metrics['Latency Penalty'] + (metrics['CPI (Carbon Pressure Index)'] / 100)
                        st.info(f"**Calculation:** ({metrics['RSS (Renewable Stability)']:.3f} × {metrics['DGSF (Dynamic Green Shift)']:.3f} × {metrics['Green Efficiency']:.3f} × {metrics['Workload Pressure']:.3f}) / ({metrics['Latency Penalty']:.3f} + {metrics['CPI (Carbon Pressure Index)']:.2f}/100) = **{result['hgmr_score']:.4f}**")
                    if result.get('alternatives'):
                        with st.expander("🔄 Alternative Datacenters Considered"):
                            for i, alt in enumerate(result['alternatives'][:3]):
                                alt_dc = alt['datacenter']
                                st.markdown(f"""
                                <div class="candidate-card">
                                    <b>#{i+1}: {alt_dc['City']}, {alt_dc['Country']}</b> - {alt_dc['Provider']}<br>
                                    HGMR Score: {alt['hgmr_score']:.4f} | 
                                    Carbon: {alt['carbon_intensity']} gCO₂/kWh | 
                                    Latency: {alt['network_latency']} ms
                                </div>
                                """, unsafe_allow_html=True)
                    st.subheader("🗺️ Route Visualization")
                    fig = go.Figure()
                    # Set geo colors based on theme
                    landcolor = '#e2e8f0' if st.session_state.theme == 'light' else '#1E293B'
                    coastlinecolor = '#94a3b8' if st.session_state.theme == 'light' else '#475569'
                    oceancolor = '#f1f5f9' if st.session_state.theme == 'light' else '#0B1120'
                    countrycolor = '#94a3b8' if st.session_state.theme == 'light' else '#475569'
                    fig.update_geos(
                        projection_type="natural earth",
                        showland=True,
                        landcolor=landcolor,
                        coastlinecolor=coastlinecolor,
                        showocean=True,
                        oceancolor=oceancolor,
                        showcountries=True,
                        countrycolor=countrycolor
                    )
                    text_color = '#111827' if st.session_state.theme == 'light' else '#F1F5F9'
                    fig.add_trace(go.Scattergeo(
                        lon=[user_lon], lat=[user_lat],
                        mode='markers+text',
                        marker=dict(size=20, color='#2563eb', symbol='circle', line=dict(width=2, color='#ffffff' if st.session_state.theme == 'light' else '#1E293B')),
                        text=["📍 USER"], textposition="top center",
                        name=f"👤 {location_name}"
                    ))
                    fig.add_trace(go.Scattergeo(
                        lon=[user_lon, selected_dc['Longitude']],
                        lat=[user_lat, selected_dc['Latitude']],
                        mode='lines', line=dict(width=4, color='#22c55e', dash='dot'),
                        name="🌿 HGMR Route"
                    ))
                    fig.add_trace(go.Scattergeo(
                        lon=[selected_dc['Longitude']], lat=[selected_dc['Latitude']],
                        mode='markers+text', marker=dict(size=24, color='#22c55e', symbol='star', line=dict(width=2, color='#ffffff' if st.session_state.theme == 'light' else '#1E293B')),
                        text=["🌿 SELECTED"], textposition="top center",
                        name=f"✅ {selected_dc['City']}"
                    ))
                    fig.update_layout(
                        title=dict(
                            text=f"HGMR Routing: {location_name} → {selected_dc['City']}, {selected_dc['Country']}",
                            font=dict(color=text_color, size=14, family="Inter, -apple-system, sans-serif")
                        ),
                        geo=dict(projection_type="natural earth"),
                        height=500, margin=dict(l=0, r=0, t=60, b=0),
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(family="Inter, -apple-system, sans-serif", color=text_color),
                        legend=dict(
                            bgcolor="rgba(255,255,255,0.85)" if st.session_state.theme == 'light' else "rgba(17,24,39,0.85)",
                            bordercolor="#e5e7eb" if st.session_state.theme == 'light' else "#334155",
                            borderwidth=1,
                            font=dict(color=text_color, size=10)
                        )
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error in routing: {e}")
                    st.info("Make sure your HGMR_Algorithm.py file is in the same directory and the model files exist.")
    if st.button("← Back to Map", key="back_from_routing", width='content'):
        st.session_state.show_hgmr_routing = False
        st.rerun()

def show_llm_routing_simulation():
    st.header("🤖 LLM Request Routing Simulation")
    st.markdown("### Carbon-Aware Routing for Sustainable AI Inference")
    datacenters_df_local = load_datacenters()
    countries_df_local = load_countries()
    class LLMRequestSimulator:
        def __init__(self):
            self.available_models = {
                "GPT-4": {"context_window": 8192, "cost_per_1k_tokens": 0.03, "speed_ms_per_token": 0.5},
                "GPT-3.5 Turbo": {"context_window": 4096, "cost_per_1k_tokens": 0.002, "speed_ms_per_token": 0.3},
                "LLaMA-2-7B": {"context_window": 4096, "cost_per_1k_tokens": 0.001, "speed_ms_per_token": 0.4},
                "Claude-2": {"context_window": 100000, "cost_per_1k_tokens": 0.011, "speed_ms_per_token": 0.6},
                "Gemini Pro": {"context_window": 32768, "cost_per_1k_tokens": 0.0005, "speed_ms_per_token": 0.35}
            }
        def tokenize_prompt(self, text):
            words = text.split()
            estimated_tokens = int(len(words) * 1.33)
            return max(1, estimated_tokens)
        def generate_response_tokens(self, prompt_tokens, model, complexity="normal"):
            if complexity == "simple":
                response_tokens = prompt_tokens * 0.5
            elif complexity == "normal":
                response_tokens = prompt_tokens * 1.5
            else:
                response_tokens = prompt_tokens * 3
            max_tokens = self.available_models[model]["context_window"]
            return min(int(response_tokens), max_tokens - prompt_tokens)
        def calculate_inference_time(self, prompt_tokens, response_tokens, model):
            speed = self.available_models[model]["speed_ms_per_token"]
            total_tokens = prompt_tokens + response_tokens
            return total_tokens * speed
        def calculate_energy_consumption(self, prompt_tokens, response_tokens, carbon_intensity):
            total_tokens = prompt_tokens + response_tokens
            energy_wh = total_tokens * 0.0005
            carbon_g = (energy_wh / 1000) * carbon_intensity
            return {'energy_wh': round(energy_wh, 3), 'carbon_g': round(carbon_g, 3), 'carbon_mg': round(carbon_g * 1000, 1)}
    class SimpleRoutingEngine:
        def __init__(self, datacenters_df, countries_df):
            self.datacenters = datacenters_df
            self.countries = countries_df
            self.country_carbon = {}
            self.country_renewable = {}
            for _, row in countries_df.iterrows():
                country = row['Country']
                renewable = row.get('Renewable_Percentage', 25)
                self.country_renewable[country] = renewable
                self.country_carbon[country] = max(50, min(650, 500 - (renewable * 4.5)))
        def calculate_distance(self, lat1, lon1, lat2, lon2):
            R = 6371
            lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * atan2(sqrt(a), sqrt(1-a))
            return R * c
        def estimate_latency(self, distance):
            return (distance / 100) + 50
        def get_carbon_intensity(self, country, hour):
            country_row = self.countries[self.countries['Country'] == country]
            if not country_row.empty:
                renewable = country_row.iloc[0].get('Renewable_Percentage', 30)
                longitude = country_row.iloc[0].get('Longitude', 0)
                ai_intensity = get_ai_predicted_carbon_intensity(country, hour, renewable, longitude)
                return ai_intensity
            base = self.country_carbon.get(country, 350)
            if 10 <= hour <= 15:
                return base * 0.65
            elif 7 <= hour <= 9 or 16 <= hour <= 18:
                return base * 0.85
            return base
        def get_renewable_percentage(self, country, hour):
            base = self.country_renewable.get(country, 30)
            if 10 <= hour <= 15:
                return min(98, base * 1.3)
            elif 7 <= hour <= 9 or 16 <= hour <= 18:
                return min(98, base * 1.1)
            return base * 0.7
        def route_traditional(self, user_lat, user_lon):
            results = []
            for _, dc in self.datacenters.iterrows():
                distance = self.calculate_distance(user_lat, user_lon, dc['Latitude'], dc['Longitude'])
                latency = self.estimate_latency(distance)
                results.append({'dc': dc, 'distance': distance, 'latency': latency})
            return min(results, key=lambda x: x['distance'])
        # ---------- UPDATED with extreme time‑dependent weights ----------
        def route_green(self, user_lat, user_lon, hour):
            results = []
            for _, dc in self.datacenters.iterrows():
                distance = self.calculate_distance(user_lat, user_lon, dc['Latitude'], dc['Longitude'])
                latency = self.estimate_latency(distance)
                carbon = self.get_carbon_intensity(dc['Country'], hour)
                renewable = self.get_renewable_percentage(dc['Country'], hour)

                # Determine local hour for this datacenter (based on longitude)
                local_hour = (hour + int(dc['Longitude'] / 15)) % 24

                # ---- MUCH STRONGER time‑dependent weights ----
                if 10 <= local_hour <= 15:          # peak solar
                    w_carbon = 0.60
                    w_latency = 0.10
                    w_renewable = 0.30
                elif 7 <= local_hour <= 9 or 16 <= local_hour <= 18:   # partial solar
                    w_carbon = 0.50
                    w_latency = 0.20
                    w_renewable = 0.30
                else:                               # night
                    w_carbon = 0.20
                    w_latency = 0.70
                    w_renewable = 0.10

                # Normalised scores (0 = worst, 1 = best)
                carbon_score = 1 - (carbon / 600)
                latency_score = 1 - (latency / 500)
                renewable_score = renewable / 100

                total_score = (w_carbon * carbon_score) + (w_latency * latency_score) + (w_renewable * renewable_score)
                results.append({
                    'dc': dc,
                    'distance': distance,
                    'latency': latency,
                    'carbon': carbon,
                    'renewable': renewable,
                    'total_score': total_score
                })
            return max(results, key=lambda x: x['total_score'])
        # ---------- END OF UPDATE ----------
    llm_sim = LLMRequestSimulator()
    router = SimpleRoutingEngine(datacenters_df_local, countries_df_local)
    user_cities = datacenters_df_local[['City', 'Country', 'Latitude', 'Longitude']].drop_duplicates()
    user_options = {}
    for _, row in user_cities.iterrows():
        label = f"{row['City']}, {row['Country']}"
        user_options[label] = (row['Latitude'], row['Longitude'])
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("📍 Request Origin")
        selected_user_city = st.selectbox("Where does the LLM request come from?", list(user_options.keys()), key="llm_user")
        user_lat, user_lon = user_options[selected_user_city]
        st.subheader("🤖 LLM Model")
        model = st.selectbox("Select AI Model", list(llm_sim.available_models.keys()), key="llm_model")
        complexity = st.select_slider("Response Complexity", options=["simple", "normal", "complex"], value="normal", key="llm_complex")
    with col2:
        st.subheader("⏰ Time Settings")
        use_current = st.checkbox("Use current UTC time", value=True, key="llm_time")
        if use_current:
            current_hour = datetime.now(pytz.UTC).hour
            st.info(f"🕐 UTC {current_hour:02d}:00")
        else:
            current_hour = st.slider("Select UTC Hour", 0, 23, 14, key="llm_hour")
        if 10 <= current_hour <= 15:
            st.success("☀️ Peak Solar Hours - Green energy advantage!")
        elif 7 <= current_hour <= 9 or 16 <= current_hour <= 18:
            st.info("🌤️ Partial Solar - Balanced routing")
        else:
            st.warning("🌙 Night Time - Favoring latency over carbon")
    st.subheader("💬 Enter Your Prompt")
    prompt_text = st.text_area("What would you like the LLM to do?",
                               value="Explain how AI can help reduce carbon emissions in cloud computing.",
                               height=100, key="llm_prompt")
    if prompt_text:
        prompt_tokens = llm_sim.tokenize_prompt(prompt_text)
        response_tokens = llm_sim.generate_response_tokens(prompt_tokens, model, complexity)
        total_tokens = prompt_tokens + response_tokens
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📝 Prompt Tokens", f"{prompt_tokens:,}")
        with col2:
            st.metric("💬 Response Tokens", f"{response_tokens:,}")
        with col3:
            st.metric("📊 Total Tokens", f"{total_tokens:,}")
        with col4:
            st.metric("💰 Est. Cost", f"${total_tokens/1000 * llm_sim.available_models[model]['cost_per_1k_tokens']:.4f}")
    st.markdown("---")
    if st.button("🚀 ROUTE LLM REQUEST", type="primary", key="llm_route", width='stretch'):
        with st.spinner("Finding optimal datacenter for your request..."):
            traditional = router.route_traditional(user_lat, user_lon)
            green = router.route_green(user_lat, user_lon, current_hour)
            trad_energy = llm_sim.calculate_energy_consumption(prompt_tokens, response_tokens, router.get_carbon_intensity(traditional['dc']['Country'], current_hour))
            green_energy = llm_sim.calculate_energy_consumption(prompt_tokens, response_tokens, green['carbon'])
            carbon_saved = trad_energy['carbon_g'] - green_energy['carbon_g']
            percent_saved = (carbon_saved / trad_energy['carbon_g']) * 100 if trad_energy['carbon_g'] > 0 else 0
            st.subheader("🗺️ Routing Visualization")
            fig = go.Figure()
            # Set geo colors based on theme
            landcolor = '#e2e8f0' if st.session_state.theme == 'light' else '#1E293B'
            coastlinecolor = '#94a3b8' if st.session_state.theme == 'light' else '#475569'
            oceancolor = '#f1f5f9' if st.session_state.theme == 'light' else '#0B1120'
            countrycolor = '#94a3b8' if st.session_state.theme == 'light' else '#475569'
            fig.update_geos(
                projection_type="natural earth",
                showland=True,
                landcolor=landcolor,
                coastlinecolor=coastlinecolor,
                showocean=True,
                oceancolor=oceancolor,
                showcountries=True,
                countrycolor=countrycolor
            )
            text_color = '#111827' if st.session_state.theme == 'light' else '#F1F5F9'
            fig.add_trace(go.Scattergeo(
                lon=[user_lon], lat=[user_lat],
                mode='markers+text',
                marker=dict(size=20, color='#2563eb', symbol='circle', line=dict(width=2, color='#ffffff' if st.session_state.theme == 'light' else '#1E293B')),
                text=["📍 USER"], textposition="top center",
                name=f"👤 User: {selected_user_city}"
            ))
            trad_dc = traditional['dc']
            fig.add_trace(go.Scattergeo(
                lon=[user_lon, trad_dc['Longitude']], lat=[user_lat, trad_dc['Latitude']],
                mode='lines', line=dict(width=3, color='#ef4444', dash='solid'),
                name="🔴 Traditional Routing (Nearest DC)"
            ))
            fig.add_trace(go.Scattergeo(
                lon=[trad_dc['Longitude']], lat=[trad_dc['Latitude']],
                mode='markers+text', marker=dict(size=18, color='#ef4444', symbol='square', line=dict(width=2, color='#ffffff' if st.session_state.theme == 'light' else '#1E293B')),
                text=["🏭 TRADITIONAL"], textposition="top center",
                name=f"⚠️ Traditional DC: {trad_dc['City']}"
            ))
            green_dc = green['dc']
            fig.add_trace(go.Scattergeo(
                lon=[user_lon, green_dc['Longitude']], lat=[user_lat, green_dc['Latitude']],
                mode='lines', line=dict(width=3, color='#22c55e', dash='dot'),
                name="🌿 Green Routing (Our Algorithm)"
            ))
            fig.add_trace(go.Scattergeo(
                lon=[green_dc['Longitude']], lat=[green_dc['Latitude']],
                mode='markers+text', marker=dict(size=22, color='#22c55e', symbol='star', line=dict(width=2, color='#ffffff' if st.session_state.theme == 'light' else '#1E293B')),
                text=["🌿 GREEN DC"], textposition="top center",
                name=f"✅ Green DC: {green_dc['City']}"
            ))
            fig.update_layout(
                title=dict(
                    text=f"🔄 LLM Request Routing: {selected_user_city} → {green_dc['City']} (UTC {current_hour:02d}:00)",
                    font=dict(color=text_color, size=14, family="Inter, -apple-system, sans-serif")
                ),
                geo=dict(projection_type="natural earth"),
                height=500, margin=dict(l=0, r=0, t=60, b=0),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, -apple-system, sans-serif", color=text_color),
                legend=dict(
                    bgcolor="rgba(255,255,255,0.85)" if st.session_state.theme == 'light' else "rgba(17,24,39,0.85)",
                    bordercolor="#e5e7eb" if st.session_state.theme == 'light' else "#334155",
                    borderwidth=1,
                    font=dict(color=text_color, size=10)
                )
            )
            st.plotly_chart(fig, use_container_width=True)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""
                <div class="candidate-card">
                    <h4 style="color: #ef4444; margin-top:0;">🔴 Traditional Routing</h4>
                    <b>Datacenter:</b> {traditional['dc']['City']}, {traditional['dc']['Country']}<br>
                    <b>Provider:</b> {traditional['dc']['Provider']}<br>
                    <b>Latency:</b> {traditional['latency']:.0f} ms<br>
                    <b>Carbon:</b> {router.get_carbon_intensity(traditional['dc']['Country'], current_hour):.0f} gCO₂/kWh<br>
                    <b>Carbon Emitted:</b> {trad_energy['carbon_mg']:.0f} mg CO₂
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="candidate-card selected-card">
                    <h4 style="color: #22c55e; margin-top:0;">🌿 Green Routing (Ours)</h4>
                    <b>Datacenter:</b> {green['dc']['City']}, {green['dc']['Country']}<br>
                    <b>Provider:</b> {green['dc']['Provider']}<br>
                    <b>Latency:</b> {green['latency']:.0f} ms<br>
                    <b>Carbon:</b> {green['carbon']:.0f} gCO₂/kWh<br>
                    <b>Carbon Emitted:</b> {green_energy['carbon_mg']:.0f} mg CO₂
                </div>
                """, unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div class="candidate-card">
                    <h4 style="color: #22c55e; margin-top:0;">🌱 Carbon Savings</h4>
                    <span style="font-size: 2rem; color: #22c55e; font-weight: 800;">⬇️ {carbon_saved*1000:.0f} mg CO₂</span><br>
                    <b>{percent_saved:.1f}% cleaner</b><br>
                    <b>Renewable:</b> {green['renewable']:.0f}%<br>
                    <b>Total Tokens:</b> {total_tokens:,}<br>
                    <b>Inference Time:</b> {llm_sim.calculate_inference_time(prompt_tokens, response_tokens, model):.0f} ms
                </div>
                """, unsafe_allow_html=True)

# -------------------------------------------------------------------
# Main
# -------------------------------------------------------------------
def main():
    # Load data first so it's available everywhere
    countries_df = load_countries()
    datacenters_df = load_datacenters()
    current_utc = datetime.utcnow()
    ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))

    # Sidebar – controls
    with st.sidebar:
        st.header("🎨 Appearance")
        theme_toggle = st.toggle("🌙 Dark Mode", value=(st.session_state.theme == 'dark'))
        if theme_toggle:
            if st.session_state.theme != 'dark':
                st.session_state.theme = 'dark'
                st.rerun()
        else:
            if st.session_state.theme != 'light':
                st.session_state.theme = 'light'
                st.rerun()
        st.markdown("---")

        st.header("⚙️ Controls")
        
        use_manual = st.checkbox("Set custom UTC time", value=False, key="chk_manual_time")
        if use_manual:
            utc_hour = st.slider("UTC Hour", 0, 23, current_utc.hour, key="slider_utc_hour")
        else:
            utc_hour = current_utc.hour
            st.info(f"🕐 Current UTC Time: {utc_hour:02d}:00")
        
        st.info(f"🇮🇳 Indian Standard Time (IST): {ist_time.strftime('%H:%M:%S')}")

        st.markdown("---")

        if hgmr_model is not None:
            st.markdown("### 🤖 AI Model Status")
            st.success("✅ XGBoost Hourly Model Active")

        st.markdown("### 🗺️ Map Mode")
        show_carbon_intensity = st.toggle("🌡️ Show Carbon Intensity Colors", value=True, key="toggle_map_mode")

        if show_carbon_intensity:
            st.markdown("### 🎨 Color Legend")
            st.markdown("""
            - 🟢 **<80** - Excellent Green
            - 🟢 **80-120** - Good Green  
            - 🟡 **120-180** - Moderate
            - 🟠 **180-260** - High Carbon
            - 🔴 **>260** - Very High Carbon
            """)

        st.markdown("---")
        st.markdown("### 📍 Data Stats")
        st.info(f"**Countries:** {len(countries_df)}\n**Datacenters:** {len(datacenters_df):,}")

        st.markdown("---")
        st.markdown("### 💾 Save Predictions")
        save_now = st.button("💾 Save Current Predictions to Folder", key="btn_save_predictions", width='stretch')

    if st.session_state.show_hgmr_info:
        st.title("🌍 Global Carbon Intensity & Datacenter Map")
        show_hgmr_algorithm_info()
        return

    if st.session_state.show_hgmr_comparison:
        st.title("🌍 Global Carbon Intensity & Datacenter Map")
        show_hgmr_comparison()
        return

    if st.session_state.show_hgmr_routing:
        st.title("🌍 Global Carbon Intensity & Datacenter Map")
        show_hgmr_routing()
        return

    # ---- NEW PAGE RENDERING ----
    if st.session_state.show_dataset_page:
        show_dataset_page()
        return

    if st.session_state.show_routing_availability_page:   # renamed
        show_routing_availability_page()
        return

    if st.session_state.show_model_performance_page:
        show_model_performance_page()
        return

    # Main page
    st.title("🌍 Global Carbon Intensity & Datacenter Map")

    if hgmr_model is not None:
        status_pill("AI-Powered Mode Active — Trained XGBoost hourly model driving carbon predictions", live=True)
    else:
        status_pill("Standard Mode — Using renewable-based calculations", live=False)

    st.write("")

    # Control buttons – now with 8 columns (some empty to align)
    col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([1.5, 1, 1, 1, 1, 1, 1, 0.5])

    # We'll keep the same buttons and add new ones

    with col1:
        # Placeholder for title or nothing
        st.write("")  

    with col2:
        if st.button("🧠 **HGMR Algo**", help="View HGMR Algorithm Details", key="btn_hgmr_algo", width='stretch'):
            st.session_state.show_hgmr_info = True
            st.rerun()

    with col3:
        if st.button("📊 **Compare**", help="Compare Traditional vs HGMR", key="btn_compare", width='stretch'):
            st.session_state.show_hgmr_comparison = True
            st.rerun()

    with col4:
        if st.button("🎯 **HGMR Route**", help="Route with HGMR Algorithm", key="btn_hgmr_route", width='stretch'):
            st.session_state.show_hgmr_routing = True
            st.rerun()

    # ---- NEW BUTTONS ----
    with col5:
        if st.button("📊 **Datasets**", help="View datasets and project info", key="btn_datasets", width='stretch'):
            st.session_state.show_dataset_page = True
            st.rerun()

    with col6:
        # Replaced Algorithm with Routing & Availability
        if st.button("🚦 **Routing**", help="Request routing and server availability", key="btn_routing_avail", width='stretch'):
            st.session_state.show_routing_availability_page = True
            st.rerun()

    with col7:
        if st.button("📈 **Model Perf**", help="Model performance and DC resources", key="btn_model_perf", width='stretch'):
            st.session_state.show_model_performance_page = True
            st.rerun()

    with col8:
        # empty spacer
        st.write("")

    st.markdown("---")

    if 'save_success' not in st.session_state:
        st.session_state.save_success = None

    # Calculate predictions for each country
    predictions = []
    for _, country in countries_df.iterrows():
        result = calculate_carbon_intensity(country, utc_hour)
        predictions.append({
            'Country': country['Country'],
            'ISO': country.get('ISO', ''),
            'Latitude': country['Latitude'],
            'Longitude': country['Longitude'],
            'Renewable_Base': country['Renewable_Percentage'],
            'Local_Hour': result['local_hour'],
            'Effective_Renewable': result['effective_renewable'],
            'Carbon_Intensity': result['intensity'],
            'Color_Category': result['color_category'],
            'Solar_Status': result['solar_status']
        })

    pred_df = pd.DataFrame(predictions)

    # Save predictions if requested
    if save_now:
        with st.spinner("Saving predictions..."):
            saved_files = save_predictions(pred_df, datacenters_df, utc_hour)
            if saved_files:
                st.success(f"✅ Saved predictions successfully!")
            else:
                st.error("Failed to save")

    # Dashboard metrics
    section_header("Dashboard Overview", "📊")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(f"<div class='metric-card stagger-1'><div class='metric-value'>{len(pred_df)}</div><div class='metric-label'>🌍 Total Countries</div></div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='metric-card stagger-2'><div class='metric-value'>{len(datacenters_df):,}</div><div class='metric-label'>🏢 Datacenters</div></div>", unsafe_allow_html=True)
    with col3:
        green_count = len(pred_df[pred_df['Carbon_Intensity'] < 120])
        st.markdown(f"<div class='metric-card stagger-3'><div class='metric-value green'>{green_count}</div><div class='metric-label'>🟢 Green Countries</div></div>", unsafe_allow_html=True)
    with col4:
        red_count = len(pred_df[pred_df['Carbon_Intensity'] >= 260])
        st.markdown(f"<div class='metric-card stagger-4'><div class='metric-value red'>{red_count}</div><div class='metric-label'>🔴 High Carbon</div></div>", unsafe_allow_html=True)
    with col5:
        st.markdown(f"<div class='metric-card stagger-5'><div class='metric-value'>{utc_hour:02d}:00</div><div class='metric-label'>🕐 Current UTC</div></div>", unsafe_allow_html=True)

    # Highlight greenest country name in green
    greenest_country = pred_df.loc[pred_df['Carbon_Intensity'].idxmin(), 'Country']
    st.markdown(f"""
    <div class="kpi-grid">
        <div class="metric-card stagger-1"><div class="metric-label">🌍 Global Avg Carbon</div><div class="metric-value">{pred_df['Carbon_Intensity'].mean():.0f} gCO₂/kWh</div></div>
        <div class="metric-card stagger-2"><div class="metric-label">📊 Median Carbon</div><div class="metric-value">{pred_df['Carbon_Intensity'].median():.0f} gCO₂/kWh</div></div>
        <div class="metric-card stagger-3"><div class="metric-label">💚 Avg Renewable %</div><div class="metric-value">{pred_df['Effective_Renewable'].mean():.1f}%</div></div>
        <div class="metric-card stagger-4"><div class="metric-label">🌟 Greenest</div><div class="metric-value green-text">{greenest_country}</div></div>
        <div class="metric-card stagger-5"><div class="metric-label">🔴 Dirtiest</div><div class="metric-value">{pred_df.loc[pred_df['Carbon_Intensity'].idxmax(), 'Country']}</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🗺️ Global Map", "📊 Insights & Summary", "📥 Export Data", "💾 Saved Predictions", "🤖 LLM Routing Simulation"])

    with tab1:
        fig = create_map(pred_df, datacenters_df, utc_hour, show_carbon_intensity, st.session_state.theme)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("💡 **Tip:** Use mouse wheel to zoom. Hover over markers for details.")

    with tab2:
        st.subheader("📊 Green Energy Insights")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🟢 Top 20 Greenest Countries")
            greenest = pred_df.nsmallest(20, 'Carbon_Intensity')[['Country', 'Carbon_Intensity', 'Color_Category', 'Effective_Renewable']]
            greenest.columns = ['Country', 'gCO₂/kWh', 'Status', 'Renewable %']
            st.dataframe(greenest.style.apply(lambda x: ['color: #22c55e' if x.name == 0 else '' for i in x], axis=1), use_container_width=True, hide_index=True)
        with col2:
            st.markdown("### 🔴 Top 20 Highest Carbon Countries")
            reddest = pred_df.nlargest(20, 'Carbon_Intensity')[['Country', 'Carbon_Intensity', 'Color_Category', 'Effective_Renewable']]
            reddest.columns = ['Country', 'gCO₂/kWh', 'Status', 'Renewable %']
            st.dataframe(reddest, use_container_width=True, hide_index=True)
        st.markdown("### 🏢 Datacenter Distribution by Provider")
        provider_counts = datacenters_df['Provider'].value_counts()
        st.bar_chart(provider_counts)
        st.markdown("### ⏰ Best Time for Computing")
        st.success("""
        **For Lowest Carbon Intensity (GREEN Energy):**
        - Schedule workloads between **10:00 AM - 4:00 PM Local Time**
        - Carbon intensity can be 35-65% lower during peak sun hours
        """)

    with tab3:
        st.subheader("📥 Export Data")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🌍 Countries Data")
            countries_export = pred_df[['Country', 'ISO', 'Carbon_Intensity', 'Color_Category', 'Effective_Renewable', 'Local_Hour', 'Solar_Status']]
            csv_countries = countries_export.to_csv(index=False)
            st.download_button("📥 Download Countries CSV", data=csv_countries, file_name=f"countries_carbon_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", key="download_countries")
            st.dataframe(countries_export, use_container_width=True, hide_index=True)
        with col2:
            st.markdown("### 🏢 Datacenters Data")
            datacenters_export = datacenters_df.copy()
            csv_dcs = datacenters_export.to_csv(index=False)
            st.download_button(f"📥 Download {len(datacenters_export):,} Datacenters CSV", data=csv_dcs, file_name=f"datacenters_all_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", key="download_datacenters")
            st.dataframe(datacenters_export.head(100), use_container_width=True, hide_index=True)

    with tab4:
        st.subheader("💾 Saved Predictions History")
        create_predictions_folder()
        saved_files = list_saved_predictions()
        if not saved_files:
            st.info("No predictions saved yet. Click 'Save Current Predictions' in the sidebar.")
        else:
            st.dataframe(pd.DataFrame(saved_files), use_container_width=True, hide_index=True)

    with tab5:
        show_llm_routing_simulation()

    st.markdown(f"""
    <div class="app-footer">
        🌍 Global Carbon Intensity & Datacenter Map | 🤖 LLM Routing Simulation<br>
        📍 {len(datacenters_df):,} datacenters mapped | 🎯 Carbon-Aware Intelligent Routing
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()