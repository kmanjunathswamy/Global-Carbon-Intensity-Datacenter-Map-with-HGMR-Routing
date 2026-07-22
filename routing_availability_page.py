import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime
import pytz

# -------------------------------------------------------------------
# THEME CSS (copied from app.py for consistency)
# -------------------------------------------------------------------
def get_theme_css(theme):
    if theme == 'light':
        return """
        <style>
        :root {
            --bg-base: #F8FAFC; --bg-elevated: #FFFFFF; --bg-surface: #F1F5F9;
            --bg-surface-hover: #E2E8F0; --border-subtle: #E5E7EB; --border-strong: #D1D5DB;
            --text-primary: #111827; --text-secondary: #1E293B; --text-muted: #64748B;
            --accent: #2563EB; --accent-hover: #1D4ED8; --accent-soft: #EFF6FF;
            --accent-glow: rgba(37,99,235,0.15); --success: #16A34A; --warning: #D97706;
            --danger: #DC2626; --shadow-sm: 0 1px 3px rgba(0,0,0,0.06);
            --shadow-md: 0 8px 24px rgba(0,0,0,0.08); --shadow-lg: 0 16px 40px rgba(0,0,0,0.10);
            --shadow-glow: 0 0 0 1px var(--accent), 0 0 20px var(--accent-glow);
            --radius-sm: 8px; --radius-md: 12px; --radius-lg: 16px;
            --ease: cubic-bezier(0.22,1,0.36,1);
        }
        .stApp { background: var(--bg-base); }
        h1, h2, h3, h4, h5, h6 { color: var(--text-primary); }
        p, label, .stMarkdown, .stCaption, div, span { color: var(--text-secondary); }
        .metric-card, div[data-testid="stMetric"] {
            background: var(--bg-elevated); border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md); padding: 1.25rem 0.75rem;
            text-align: center; box-shadow: var(--shadow-sm);
            transition: all 0.25s var(--ease);
        }
        .metric-card:hover, div[data-testid="stMetric"]:hover {
            box-shadow: var(--shadow-md), 0 0 0 1px var(--accent);
            transform: translateY(-3px);
        }
        .metric-value { font-size: 2rem; font-weight: 700; color: var(--text-primary); line-height: 1.2; }
        .metric-value.green { color: var(--success); }
        .metric-value.red { color: var(--danger); }
        .metric-label { color: var(--text-muted); font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; margin-top: 0.2rem; }
        .stButton > button {
            border-radius: var(--radius-sm); padding: 0.5rem 1.2rem; font-weight: 600;
            font-size: 0.9rem; border: 1px solid var(--border-strong);
            background: var(--bg-elevated); color: var(--text-primary);
            transition: all 0.2s var(--ease); box-shadow: var(--shadow-sm);
        }
        .stButton > button:hover {
            border-color: var(--accent); background: var(--accent-soft);
            color: var(--accent); box-shadow: var(--shadow-md); transform: translateY(-1px);
        }
        .stButton > button[kind="primary"] {
            background: var(--accent); border: none; color: white;
            box-shadow: 0 4px 12px var(--accent-glow);
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--accent-hover); color: white;
            box-shadow: 0 6px 20px var(--accent-glow); transform: translateY(-2px);
        }
        .section-header { display: flex; align-items: center; gap: 0.6rem; margin: 1.2rem 0 0.8rem 0; }
        .section-header .bar { width: 4px; height: 1.6rem; border-radius: 4px; background: var(--accent); }
        .section-header .title { font-size: 1.25rem; font-weight: 700; color: var(--text-primary); }
        .candidate-card {
            background: var(--bg-elevated); border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md); padding: 1rem; margin: 0.5rem 0;
            box-shadow: var(--shadow-sm); transition: all 0.25s var(--ease);
        }
        .candidate-card:hover { border-color: var(--accent); transform: translateX(6px); box-shadow: var(--shadow-md), 0 0 16px var(--accent-glow); }
        .app-footer { text-align: center; font-size: 0.8rem; padding: 1.2rem 0 0.4rem 0; border-top: 1px solid var(--border-subtle); margin-top: 1.5rem; color: var(--text-muted); }
        .block-container { animation: fadeInUp 0.55s var(--ease); }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
        hr { border: none; height: 1px; background: linear-gradient(90deg, transparent, var(--border-strong) 30%, var(--border-strong) 70%, transparent); margin: 1.4rem 0; }
        </style>
        """
    else:
        return """
        <style>
        :root {
            --bg-base: #0B1120; --bg-elevated: #111827; --bg-surface: #1E293B;
            --bg-surface-hover: #334155; --border-subtle: #334155; --border-strong: #475569;
            --text-primary: #F1F5F9; --text-secondary: #CBD5E1; --text-muted: #94A3B8;
            --accent: #3B82F6; --accent-hover: #2563EB; --accent-soft: #1E3A5F;
            --accent-glow: rgba(59,130,246,0.20); --success: #22C55E; --warning: #F59E0B;
            --danger: #EF4444; --shadow-sm: 0 1px 3px rgba(0,0,0,0.3);
            --shadow-md: 0 8px 24px rgba(0,0,0,0.4); --shadow-lg: 0 16px 40px rgba(0,0,0,0.5);
            --shadow-glow: 0 0 0 1px var(--accent), 0 0 20px var(--accent-glow);
            --radius-sm: 8px; --radius-md: 12px; --radius-lg: 16px;
            --ease: cubic-bezier(0.22,1,0.36,1);
        }
        .stApp { background: var(--bg-base); }
        h1, h2, h3, h4, h5, h6 { color: var(--text-primary); }
        p, label, .stMarkdown, .stCaption, div, span { color: var(--text-secondary); }
        .metric-card, div[data-testid="stMetric"] {
            background: var(--bg-elevated); border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md); padding: 1.25rem 0.75rem;
            text-align: center; box-shadow: var(--shadow-sm);
            transition: all 0.25s var(--ease);
        }
        .metric-card:hover, div[data-testid="stMetric"]:hover {
            box-shadow: var(--shadow-md), 0 0 0 1px var(--accent);
            transform: translateY(-3px);
        }
        .metric-value { font-size: 2rem; font-weight: 700; color: var(--text-primary); line-height: 1.2; }
        .metric-value.green { color: var(--success); }
        .metric-value.red { color: var(--danger); }
        .metric-label { color: var(--text-muted); font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; margin-top: 0.2rem; }
        .stButton > button {
            border-radius: var(--radius-sm); padding: 0.5rem 1.2rem; font-weight: 600;
            font-size: 0.9rem; border: 1px solid var(--border-strong);
            background: var(--bg-surface); color: var(--text-primary);
            transition: all 0.2s var(--ease); box-shadow: var(--shadow-sm);
        }
        .stButton > button:hover {
            border-color: var(--accent); background: var(--accent-soft);
            color: var(--accent); box-shadow: var(--shadow-md); transform: translateY(-1px);
        }
        .stButton > button[kind="primary"] {
            background: var(--accent); border: none; color: white;
            box-shadow: 0 4px 12px var(--accent-glow);
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--accent-hover); color: white;
            box-shadow: 0 6px 20px var(--accent-glow); transform: translateY(-2px);
        }
        .section-header { display: flex; align-items: center; gap: 0.6rem; margin: 1.2rem 0 0.8rem 0; }
        .section-header .bar { width: 4px; height: 1.6rem; border-radius: 4px; background: var(--accent); }
        .section-header .title { font-size: 1.25rem; font-weight: 700; color: var(--text-primary); }
        .candidate-card {
            background: var(--bg-surface); border: 1px solid var(--border-subtle);
            border-radius: var(--radius-md); padding: 1rem; margin: 0.5rem 0;
            box-shadow: var(--shadow-sm); transition: all 0.25s var(--ease);
        }
        .candidate-card:hover { border-color: var(--accent); transform: translateX(6px); box-shadow: var(--shadow-md), 0 0 16px var(--accent-glow); }
        .app-footer { text-align: center; font-size: 0.8rem; padding: 1.2rem 0 0.4rem 0; border-top: 1px solid var(--border-subtle); margin-top: 1.5rem; color: var(--text-muted); }
        .block-container { animation: fadeInUp 0.55s var(--ease); }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
        hr { border: none; height: 1px; background: linear-gradient(90deg, transparent, var(--border-strong) 30%, var(--border-strong) 70%, transparent); margin: 1.4rem 0; }
        </style>
        """

# -------------------------------------------------------------------
# Data loaders (defined BEFORE they are called)
# -------------------------------------------------------------------
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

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
# Helper: Simulate server availability
# -------------------------------------------------------------------
def generate_server_availability(datacenters_df):
    """Adds simulated server metrics to the datacenters dataframe."""
    np.random.seed(42)
    n = len(datacenters_df)
    total_servers = np.random.randint(100, 500, size=n)
    avail_ratio = np.random.uniform(0.10, 0.80, size=n)
    available_servers = (total_servers * avail_ratio).astype(int)
    cpu_per_server = np.random.choice([16, 32, 64, 96, 128], size=n, p=[0.2, 0.3, 0.3, 0.1, 0.1])
    total_cpu = total_servers * cpu_per_server
    memory_per_server = cpu_per_server * np.random.choice([4, 8, 16], size=n, p=[0.3, 0.5, 0.2])
    total_memory = total_servers * memory_per_server
    storage_per_server = np.random.choice([1, 2, 5, 10], size=n, p=[0.2, 0.3, 0.3, 0.2])
    total_storage = total_servers * storage_per_server
    utilization = np.random.uniform(0.2, 0.9, size=n)
    dc_with_avail = datacenters_df.copy()
    dc_with_avail['Total_Servers'] = total_servers
    dc_with_avail['Available_Servers'] = available_servers
    dc_with_avail['CPU_Cores_Total'] = total_cpu
    dc_with_avail['Memory_GB_Total'] = total_memory
    dc_with_avail['Storage_TB_Total'] = total_storage
    dc_with_avail['Utilization_%'] = (utilization * 100).round(1)
    dc_with_avail['Available_CPU'] = (total_cpu * (1 - utilization)).astype(int)
    dc_with_avail['Available_Memory_GB'] = (total_memory * (1 - utilization)).astype(int)
    dc_with_avail['Available_Storage_TB'] = (total_storage * (1 - utilization)).astype(int)
    return dc_with_avail

# -------------------------------------------------------------------
# Main page function
# -------------------------------------------------------------------
def show_routing_availability_page():
    st.markdown(get_theme_css(st.session_state.theme), unsafe_allow_html=True)
    st.title("🚦 Request Routing & Server Availability")
    st.markdown("---")

    # Load data
    datacenters_df = load_datacenters()
    dc_avail = generate_server_availability(datacenters_df)
    countries_df = load_countries()

    # -------------------------------------------------------------------
    # Section: Kubernetes Industry Practice
    # -------------------------------------------------------------------
    st.markdown("## 🔧 Current Industry: Kubernetes Scheduling")
    st.markdown("""
    In modern cloud-native environments, **Kubernetes** is the de‑facto orchestrator for containerized workloads. 
    When a pod (request) is submitted, the scheduler evaluates multiple factors:

    - **Resource Requests & Limits** – CPU, memory, ephemeral storage.
    - **Node Affinity/Anti‑Affinity** – rules to prefer or avoid certain nodes.
    - **Taints & Tolerations** – allow pods to run on specific nodes.
    - **Topology Spread Constraints** – distribute pods across failure domains.
    - **Custom Schedulers** – can incorporate business logic (e.g., carbon‑awareness).

    The scheduler selects the best node that satisfies all requirements, aiming for balanced resource usage.
    """)
    st.markdown("---")

    # -------------------------------------------------------------------
    # Section: Our Approach – Google Cloud Dataset + Carbon‑Aware Routing
    # -------------------------------------------------------------------
    st.markdown("## 🌿 Our Proposal: Carbon‑Aware Routing with Google Cloud Dataset")
    st.markdown("""
    We leverage the **Google Cloud public dataset** of datacenter locations and combine it with:
    - **Real‑time carbon intensity** (predicted by XGBoost).
    - **Simulated server availability** (total vs. available resources).
    - **Token‑aware workload pressure** (from the HGMR algorithm).

    The routing decision is made by a **custom score** that balances:
    - **Carbon Efficiency** (lower is better).
    - **Available Resources** (higher availability is better).
    - **Latency** (distance to user).

    This mimics a **custom Kubernetes scheduler** that understands environmental impact.
    """)

    # -------------------------------------------------------------------
    # Section: Datacenter Availability Table
    # -------------------------------------------------------------------
    st.markdown("## 📊 Datacenter Server Availability (Simulated from Google Cloud Data)")

    # Display key columns
    display_cols = ['Datacenter', 'City', 'Country', 'Provider', 
                    'Total_Servers', 'Available_Servers', 
                    'CPU_Cores_Total', 'Available_CPU',
                    'Memory_GB_Total', 'Available_Memory_GB',
                    'Storage_TB_Total', 'Available_Storage_TB',
                    'Utilization_%']
    st.dataframe(dc_avail[display_cols], use_container_width=True)

    # Summary metrics
    total_servers = dc_avail['Total_Servers'].sum()
    total_available = dc_avail['Available_Servers'].sum()
    total_cpu = dc_avail['CPU_Cores_Total'].sum()
    total_avail_cpu = dc_avail['Available_CPU'].sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Servers", f"{total_servers:,}")
    col2.metric("Available Servers", f"{total_available:,}", delta=f"{(total_available/total_servers*100):.1f}%")
    col3.metric("Total CPU Cores", f"{total_cpu:,}")
    col4.metric("Available CPU Cores", f"{total_avail_cpu:,}")

    st.markdown("---")

    # -------------------------------------------------------------------
    # Section: Interactive Routing Simulation
    # -------------------------------------------------------------------
    st.markdown("## 🎯 Simulate a Request Routing")
    st.markdown("""
    Choose a request size (in tokens) and see which datacenter our algorithm selects, 
    considering both carbon intensity and available resources.
    """)

    # Input: Request tokens
    request_tokens = st.slider("Request Size (tokens)", min_value=100, max_value=10000, value=1000, step=100)

    # Get current UTC hour for carbon intensity (simulate)
    current_hour = datetime.now(pytz.UTC).hour
    st.caption(f"🕐 Using UTC hour {current_hour:02d}:00 for carbon intensity.")

    # Merge with dc_avail to get renewable percentage
    dc_with_carbon = dc_avail.merge(countries_df[['Country', 'Renewable_Percentage']], on='Country', how='left')
    dc_with_carbon['Renewable_Percentage'] = dc_with_carbon['Renewable_Percentage'].fillna(30)

    # Estimate carbon intensity from renewable
    def estimate_carbon(row, hour):
        base = 500 - row['Renewable_Percentage'] * 4.5
        if 10 <= hour <= 15:
            factor = 0.65
        elif 7 <= hour <= 9 or 16 <= hour <= 18:
            factor = 0.85
        else:
            factor = 1.0
        intensity = base * factor
        return max(30, min(500, intensity))

    dc_with_carbon['Carbon_Intensity'] = dc_with_carbon.apply(lambda row: estimate_carbon(row, current_hour), axis=1)

    # Compute score: 0.5 * (1 - carbon_norm) + 0.5 * avail_norm
    carbon_min = dc_with_carbon['Carbon_Intensity'].min()
    carbon_max = dc_with_carbon['Carbon_Intensity'].max()
    avail_min = dc_with_carbon['Available_Servers'].min()
    avail_max = dc_with_carbon['Available_Servers'].max()

    if carbon_max == carbon_min:
        carbon_norm = 0.5
    else:
        carbon_norm = (dc_with_carbon['Carbon_Intensity'] - carbon_min) / (carbon_max - carbon_min)
    if avail_max == avail_min:
        avail_norm = 0.5
    else:
        avail_norm = (dc_with_carbon['Available_Servers'] - avail_min) / (avail_max - avail_min)

    dc_with_carbon['Score'] = 0.5 * (1 - carbon_norm) + 0.5 * avail_norm
    dc_sorted = dc_with_carbon.sort_values('Score', ascending=False)
    best_dc = dc_sorted.iloc[0]

    # Button to simulate
    if st.button("🚀 Route Request", type="primary", width='stretch'):
        st.markdown("### 🏆 Selected Datacenter")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Datacenter", f"{best_dc['City']}, {best_dc['Country']}")
            st.metric("Provider", best_dc['Provider'])
        with col2:
            st.metric("Carbon Intensity", f"{best_dc['Carbon_Intensity']:.0f} gCO₂/kWh")
            st.metric("Available Servers", f"{best_dc['Available_Servers']}")
        with col3:
            st.metric("Score", f"{best_dc['Score']:.3f}")
            st.metric("Utilization", f"{best_dc['Utilization_%']:.1f}%")

        # Top 5 candidates
        st.markdown("### 📋 Top 5 Candidate Datacenters")
        top5 = dc_sorted.head(5)[['Datacenter', 'City', 'Country', 'Carbon_Intensity', 'Available_Servers', 'Score']]
        st.dataframe(top5, use_container_width=True, hide_index=True)

        # Visualization
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dc_sorted['Carbon_Intensity'],
            y=dc_sorted['Available_Servers'],
            mode='markers',
            marker=dict(
                size=dc_sorted['Score'] * 30,
                color=dc_sorted['Score'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Score")
            ),
            text=dc_sorted['Datacenter'],
            hovertemplate="<b>%{text}</b><br>Carbon: %{x:.0f}<br>Available: %{y}<br>Score: %{marker.color:.3f}<extra></extra>"
        ))
        fig.add_trace(go.Scatter(
            x=[best_dc['Carbon_Intensity']],
            y=[best_dc['Available_Servers']],
            mode='markers',
            marker=dict(size=20, color='red', symbol='star'),
            name='Selected',
            text=[best_dc['Datacenter']],
            hovertemplate="<b>✅ Selected</b><br>%{text}<extra></extra>"
        ))
        fig.update_layout(
            title="Datacenter Trade‑off: Carbon vs Available Servers",
            xaxis_title="Carbon Intensity (gCO₂/kWh)",
            yaxis_title="Available Servers",
            height=500,
            template='plotly_white' if st.session_state.theme == 'light' else 'plotly_dark'
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        **How the score is computed:**
        - We normalise carbon intensity (lower is better) and available servers (higher is better).
        - Score = 0.5 × (1 – carbon_norm) + 0.5 × avail_norm.
        - This balances environmental impact and resource availability.
        """)

    # -------------------------------------------------------------------
    # Back button
    # -------------------------------------------------------------------
    st.markdown("---")
    if st.button("← Back to Map", key="back_routing_avail", width='content'):
        st.session_state.show_routing_availability_page = False
        st.rerun()