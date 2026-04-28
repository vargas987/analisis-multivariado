# app.py
import streamlit as st

st.set_page_config(
    page_title="Smart Data Lab",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inyectar CSS global ──────────────────────────────────────────────────────
from utils.theme import CSS
st.markdown(CSS, unsafe_allow_html=True)

# ── Inicializar sesión ───────────────────────────────────────────────────────
import os, pandas as pd
from services.data_loader import _postprocess

DEFAULT_CSV = os.path.join(os.path.dirname(__file__), "iphone_listo_para_spss.csv")

if "df" not in st.session_state:
    st.session_state["df"] = None
if "filename" not in st.session_state:
    st.session_state["filename"] = None

# Cargar dataset por defecto si no hay ninguno activo
if st.session_state["df"] is None and os.path.exists(DEFAULT_CSV):
    try:
        _df = pd.read_csv(DEFAULT_CSV)
        st.session_state["df"] = _postprocess(_df)
        st.session_state["filename"] = "iphone_listo_para_spss.csv"
    except Exception:
        pass  # Si falla, el usuario carga manualmente

# ── Sidebar: logo + estado ───────────────────────────────────────────────────
from components.sidebar import render_logo, render_data_status, render_section_header

with st.sidebar:
    render_logo()
    st.divider()
    render_data_status()
    st.divider()

# ── Navegación multipágina ───────────────────────────────────────────────────
pg = st.navigation([
    st.Page("pages/01_inicio.py",         title="Inicio",            icon="🏠"),
    st.Page("pages/02_cargar_datos.py",   title="Cargar Datos",      icon="📂"),
    st.Page("pages/03_eda.py",            title="Análisis Exploratorio", icon="📈"),
    st.Page("pages/04_factorial.py",      title="Análisis Factorial",icon="🧠"),
    st.Page("pages/05_clustering.py",     title="Clustering",        icon="🎯"),
    st.Page("pages/06_pricing.py",        title="Pricing Intelligence", icon="💰"),
])

pg.run()
