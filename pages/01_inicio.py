# pages/01_inicio.py
import streamlit as st
from utils.theme import ACCENT, ACCENT2, TEXT_MUTED, CARD_BG, BORDER, SUCCESS

st.markdown(f"""
<div style="padding: 20px 0 10px 0;">
    <h1 style="font-size:2.4rem;font-weight:800;margin:0;line-height:1.1;">
        Smart Data Lab
        <span style="background:linear-gradient(135deg,{ACCENT2},{ACCENT});
                     -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
            Pro
        </span>
    </h1>
    <p style="font-size:1rem;color:{TEXT_MUTED};margin-top:8px;">
        Plataforma de analítica avanzada · Minería de datos · Business Intelligence
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── Módulos disponibles ─────────────────────────────────────────────────────
modules = [
    ("📂", "Cargar Datos",            "CSV, Excel, separadores automáticos. Reporte de calidad integrado.",       SUCCESS),
    ("📈", "Análisis Exploratorio",   "Estadísticos descriptivos, correlaciones, distribuciones, Q-Q plots.",     ACCENT),
    ("🧠", "Análisis Factorial",      "AFE con KMO, Bartlett, Scree Plot, cargas Varimax y comunalidades.",       ACCENT2),
    ("🎯", "Clustering",              "K-Means + Jerárquico (Ward). Codo, Silhouette y perfiles de clúster.",     "#FF6B35"),
    ("💰", "Pricing Intelligence",    "Regresión de residuos, elasticidad promocional y mapa de posicionamiento.","#FFB300"),
]

cols = st.columns(len(modules))
for col, (icon, title, desc, color) in zip(cols, modules):
    with col:
        st.markdown(f"""
        <div style="background:{CARD_BG};border:1px solid {BORDER};border-radius:14px;
                    padding:22px 18px;height:170px;position:relative;overflow:hidden;">
            <div style="font-size:1.8rem;margin-bottom:10px;">{icon}</div>
            <div style="font-size:0.9rem;font-weight:700;color:white;margin-bottom:6px;">
                {title}
            </div>
            <div style="font-size:0.75rem;color:{TEXT_MUTED};line-height:1.5;">{desc}</div>
            <div style="position:absolute;bottom:0;left:0;right:0;height:3px;
                        background:{color};border-radius:0 0 14px 14px;"></div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Metodología ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="background:{CARD_BG};border:1px solid {BORDER};border-radius:14px;padding:20px 32px 8px 32px;">
    <p style="font-size:1rem;font-weight:700;color:white;margin:0 0 12px 0;">🔬 Metodología CRISP-DM</p>
</div>
""", unsafe_allow_html=True)

steps = [
    ("1", "Comprensión del Negocio", ACCENT2),
    ("2", "Comprensión de los Datos", ACCENT),
    ("3", "Preparación de Datos", "#34D399"),
    ("4", "Modelado", "#FFB300"),
    ("5", "Evaluación", "#FF6B35"),
    ("6", "Despliegue", SUCCESS),
]

crisp_cols = st.columns(len(steps))
for col, (num, label, color) in zip(crisp_cols, steps):
    with col:
        st.markdown(f"""
        <div style="text-align:center;padding:12px 4px;">
            <div style="width:44px;height:44px;border-radius:50%;background:{color};
                        margin:0 auto 8px auto;line-height:44px;
                        font-weight:700;font-size:0.85rem;color:white;">{num}</div>
            <div style="font-size:0.7rem;color:{TEXT_MUTED};line-height:1.3;">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Stack tecnológico ────────────────────────────────────────────────────────
techs = [
    ("🐍", "Python 3.11"),
    ("🎈", "Streamlit"),
    ("📊", "Plotly"),
    ("🐼", "Pandas / NumPy"),
    ("🤖", "Scikit-learn"),
    ("📐", "SciPy"),
    ("🔍", "Factor Analyzer"),
]
cols2 = st.columns(len(techs))
for col, (icon, name) in zip(cols2, techs):
    with col:
        st.markdown(f"""
        <div style="background:rgba(30,45,61,0.5);border:1px solid {BORDER};border-radius:10px;
                    padding:10px;text-align:center;">
            <div style="font-size:1.3rem;">{icon}</div>
            <div style="font-size:0.7rem;color:{TEXT_MUTED};margin-top:4px;">{name}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Estado del dataset ───────────────────────────────────────────────────────
df = st.session_state.get("df")
if df is not None:
    st.markdown("<br>", unsafe_allow_html=True)
    st.success(f"✅ Dataset activo: **{st.session_state.get('filename')}** — {df.shape[0]:,} filas · {df.shape[1]} columnas")
else:
    st.markdown("<br>", unsafe_allow_html=True)
    st.info("👈 Comienza por **Cargar Datos** en el menú lateral para iniciar el análisis.")
