# pages/02_cargar_datos.py
import streamlit as st
import pandas as pd
from components.cards import section_title, insight_box
from components.sidebar import render_section_header
from services.data_loader import load_file, data_quality_report, get_numeric_columns, get_categorical_columns
from utils.theme import ACCENT, ACCENT2, TEXT_MUTED, CARD_BG, BORDER, SUCCESS, WARNING

section_title("Cargar Datos", "Sube tu dataset en formato CSV o Excel", "📂")

# ── Upload ───────────────────────────────────────────────────────────────────
uploaded = st.file_uploader(
    "Arrastra o selecciona tu archivo",
    type=["csv", "xlsx", "xls"],
    help="Formatos soportados: CSV (cualquier separador), Excel .xlsx / .xls"
)

if uploaded:
    with st.spinner("Procesando archivo…"):
        df = load_file(uploaded)

    if df is not None:
        st.session_state["df"] = df
        st.session_state["filename"] = uploaded.name
        st.success(f"✅ **{uploaded.name}** cargado correctamente — {df.shape[0]:,} filas · {df.shape[1]} columnas")
    else:
        st.stop()

df = st.session_state.get("df")
if df is None:
    st.markdown("<br>", unsafe_allow_html=True)
    insight_box("Sube un archivo para comenzar. Se aceptan separadores `,` `;` `Tab` `|`.", "info")
    st.stop()

# ── Reporte de calidad ───────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
report = data_quality_report(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Filas", f"{report['total_rows']:,}")
c2.metric("Columnas", report['total_cols'])
c3.metric("Duplicados", report['duplicates'],
          delta="OK" if report['duplicates'] == 0 else f"⚠ {report['duplicates']}",
          delta_color="normal" if report['duplicates'] == 0 else "inverse")
null_total = int(report['null_report']['Nulos'].sum()) if len(report['null_report']) > 0 else 0
c4.metric("Valores nulos", null_total,
          delta="OK" if null_total == 0 else f"⚠ {null_total}",
          delta_color="normal" if null_total == 0 else "inverse")

st.markdown("<br>", unsafe_allow_html=True)

# ── Tipos de columnas ────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📋 Vista previa", "🔢 Tipos de datos", "❓ Valores nulos", "📊 Estadísticos"])

with tab1:
    n_rows = st.slider("Filas a mostrar", 5, min(100, len(df)), 10)
    st.dataframe(df.head(n_rows), use_container_width=True, height=350)

with tab2:
    num_cols = get_numeric_columns(df)
    cat_cols = get_categorical_columns(df)
    cc1, cc2 = st.columns(2)
    with cc1:
        st.markdown(f"**🔢 Numéricas** ({len(num_cols)})")
        for c in num_cols:
            st.markdown(f"""
            <div style="background:{CARD_BG};border:1px solid {BORDER};border-radius:8px;
                        padding:8px 12px;margin-bottom:4px;font-size:0.8rem;
                        display:flex;justify-content:space-between;">
                <span style="color:white;">{c}</span>
                <span style="color:{ACCENT};font-size:0.7rem;">float/int</span>
            </div>""", unsafe_allow_html=True)
    with cc2:
        st.markdown(f"**🏷️ Categóricas** ({len(cat_cols)})")
        for c in cat_cols:
            n_unique = df[c].nunique()
            st.markdown(f"""
            <div style="background:{CARD_BG};border:1px solid {BORDER};border-radius:8px;
                        padding:8px 12px;margin-bottom:4px;font-size:0.8rem;
                        display:flex;justify-content:space-between;">
                <span style="color:white;">{c}</span>
                <span style="color:{ACCENT2};font-size:0.7rem;">{n_unique} únicos</span>
            </div>""", unsafe_allow_html=True)

with tab3:
    if len(report['null_report']) == 0:
        insight_box("✅ No se detectaron valores nulos en el dataset.", "success")
    else:
        st.dataframe(report['null_report'], use_container_width=True)
        insight_box(f"Se encontraron {null_total} valores nulos. Considera imputación antes del modelado.", "warning")

with tab4:
    num_cols = get_numeric_columns(df)
    if num_cols:
        desc = df[num_cols].describe().T.round(4)
        desc.insert(0, "Variable", desc.index)
        st.dataframe(desc, use_container_width=True, height=400)
    else:
        st.info("No hay columnas numéricas para describir.")

# ── Exportar limpio ──────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("**⬇️ Descargar dataset procesado**")
csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button("Descargar CSV limpio", data=csv_bytes,
                   file_name="dataset_procesado.csv", mime="text/csv")
