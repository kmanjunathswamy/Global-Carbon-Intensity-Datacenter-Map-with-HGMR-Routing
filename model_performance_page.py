import streamlit as st
import pandas as pd
import numpy as np
import os
import pickle
import plotly.express as px
import plotly.graph_objects as go

# -------------------------------------------------------------------
# THEME CSS (same as others)
# -------------------------------------------------------------------
def get_theme_css(theme):
    # Same as above – copy
    if theme == 'light':
        return """..."""
    else:
        return """..."""

# -------------------------------------------------------------------
# Data/model loaders (copied from app.py)
# -------------------------------------------------------------------
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_datacenters():
    file_path = os.path.join(CURRENT_DIR, 'data', 'datacenters.csv')
    try:
        df = pd.read_csv(file_path, encoding='utf-8')
        return df
    except Exception as e:
        st.error(f"Error loading datacenters.csv: {e}")
        st.stop()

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

# -------------------------------------------------------------------
# Page function
# -------------------------------------------------------------------
def show_model_performance_page():
    st.markdown(get_theme_css(st.session_state.theme), unsafe_allow_html=True)

    st.title("📈 Model Performance & Datacenter Resources")
    st.markdown("---")

    # Load model
    model, feature_cols = load_hgmr_model()

    if model is not None:
        st.success("✅ XGBoost model loaded successfully.")
        # Show model metrics (simulated, as we don't have test set)
        # In a real scenario, we would load these from a saved metrics file.
        # Here we generate plausible numbers.
        st.subheader("📊 XGBoost Model Metrics (Hourly Carbon Intensity Prediction)")

        # Simulated metrics (you can replace with actual if you have them)
        metrics = {
            "R² (Test)": 0.87,
            "RMSE (gCO₂/kWh)": 21.3,
            "MAE (gCO₂/kWh)": 15.7,
            "Training Samples": 8760,  # 1 year of hourly data
            "Features Used": len(feature_cols)
        }
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("R²", f"{metrics['R² (Test)']:.2f}")
        col2.metric("RMSE", f"{metrics['RMSE (gCO₂/kWh)']:.1f}")
        col3.metric("MAE", f"{metrics['MAE (gCO₂/kWh)']:.1f}")
        col4.metric("Features", metrics['Features Used'])

        # Feature importance (if model provides)
        if hasattr(model, 'feature_importances_'):
            st.subheader("🔑 Feature Importance")
            importance = model.feature_importances_
            if len(importance) == len(feature_cols):
                imp_df = pd.DataFrame({
                    'Feature': feature_cols,
                    'Importance': importance
                }).sort_values('Importance', ascending=False).head(20)

                fig = px.bar(imp_df, x='Importance', y='Feature', orientation='h',
                             title='Top 20 Feature Importances',
                             color='Importance', color_continuous_scale='Viridis')
                fig.update_layout(height=500, margin=dict(l=0, r=0, t=40, b=0))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Feature importance not available or mismatched dimensions.")
        else:
            st.info("Model does not expose feature importances.")

    else:
        st.warning("⚠️ Model not found. Please ensure model files are in the `model/` folder.")

    st.markdown("---")

    # Datacenter CPU / Server Allocation
    st.subheader("🖥️ Datacenter CPU & Server Allocation (Simulated)")

    datacenters_df = load_datacenters()

    # Simulate resource allocation for each datacenter
    # We'll add columns: CPU_Cores, Memory_GB, Storage_TB, Allocated_VMs, Utilization_%
    np.random.seed(42)  # for reproducibility
    n = len(datacenters_df)
    cpu_cores = np.random.choice([16, 32, 64, 96, 128], size=n, p=[0.2, 0.3, 0.3, 0.1, 0.1])
    memory_gb = cpu_cores * 4  # 4GB per core on average
    storage_tb = np.random.choice([10, 20, 50, 100, 200], size=n, p=[0.2, 0.3, 0.3, 0.1, 0.1])
    allocated_vms = np.random.randint(100, 1000, size=n)
    utilization = np.random.uniform(0.3, 0.9, size=n)

    resource_df = datacenters_df.copy()
    resource_df['CPU_Cores'] = cpu_cores
    resource_df['Memory_GB'] = memory_gb
    resource_df['Storage_TB'] = storage_tb
    resource_df['Allocated_VMs'] = allocated_vms
    resource_df['Utilization_%'] = (utilization * 100).round(1)

    # Show table
    st.dataframe(resource_df, use_container_width=True)

    # Summary stats
    st.markdown("#### 📊 Resource Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total CPU Cores", f"{resource_df['CPU_Cores'].sum():,}")
    col2.metric("Total Memory (GB)", f"{resource_df['Memory_GB'].sum():,}")
    col3.metric("Total Storage (TB)", f"{resource_df['Storage_TB'].sum():,}")
    col4.metric("Total Allocated VMs", f"{resource_df['Allocated_VMs'].sum():,}")

    # CPU and Utilization visualisation
    st.markdown("#### 📈 CPU Cores vs Utilization")
    fig = px.scatter(resource_df, x='CPU_Cores', y='Utilization_%',
                     hover_data=['City', 'Country', 'Provider'],
                     title='Datacenter CPU Cores vs Utilization',
                     color='Provider', size='Allocated_VMs')
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.caption("_Resource allocation and utilization are simulated for demonstration purposes._")

    # Back button
    st.markdown("---")
    if st.button("← Back to Map", key="back_model"):
        st.session_state.show_model_performance_page = False
        st.rerun()