# pages/03_eda.py
import streamlit as st
import pandas as pd
import numpy as np
from scipy import stats
from components.cards import section_title, insight_box, no_data_warning
from services.data_loader import get_numeric_columns, get_categorical_columns
from services import charts
from utils.theme import TEXT_MUTED, ACCENT, PLOTLY_COLORS, CARD_BG, BORDER

section_title("Análisis Exploratorio", "Distribuciones · Correlaciones · Bivariado · Multivariado", "📈")

df = st.session_state.get("df")
if df is None:
    no_data_warning()
    st.stop()

num_cols = get_numeric_columns(df)
cat_cols = get_categorical_columns(df)

# ── Sidebar filters ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"<div style='font-size:0.7rem;color:{TEXT_MUTED};text-transform:uppercase;"
                f"letter-spacing:0.1em;margin-bottom:8px;'>⚙ Filtros EDA</div>",
                unsafe_allow_html=True)
    if cat_cols:
        filter_col = st.selectbox("Filtrar por categoría", ["(ninguno)"] + cat_cols)
        if filter_col != "(ninguno)":
            filter_vals = st.multiselect("Valores", df[filter_col].unique().tolist(),
                                         default=df[filter_col].unique().tolist())
            df = df[df[filter_col].isin(filter_vals)]

st.caption(f"Filas activas: **{len(df):,}**")
st.markdown("<br>", unsafe_allow_html=True)

tab_uni, tab_bi, tab_multi, tab_stats = st.tabs(
    ["📊 Univariado", "🔗 Bivariado", "🌐 Multivariado", "📋 Estadísticos"]
)

# ══════════════════════════════ UNIVARIADO ═══════════════════════════════════
with tab_uni:
    c1, c2 = st.columns([1, 3])
    with c1:
        chart_type = st.radio(
            "Tipo",
            ["Histograma + KDE", "Boxplot", "Violín", "Q-Q Plot", "Barras", "Circular"],
            key="uni_type"
        )
        if chart_type in ["Histograma + KDE", "Boxplot", "Violín", "Q-Q Plot"]:
            if num_cols:
                sel_col = st.selectbox("Variable numérica", num_cols, key="uni_num")
            else:
                st.warning("No hay columnas numéricas.")
                st.stop()
        else:
            if cat_cols:
                sel_col = st.selectbox("Variable categórica", cat_cols, key="uni_cat")
            else:
                st.warning("No hay columnas categóricas.")
                st.stop()

    with c2:
        if chart_type == "Histograma + KDE":
            bins = st.slider("Bins", 5, 80, 25, key="bins_uni")
            st.plotly_chart(charts.histogram(df, sel_col, bins), use_container_width=True)
            # Shapiro-Wilk
            shap_vals = df[sel_col].dropna().values
            if len(shap_vals) >= 3:
                n_test = min(len(shap_vals), 5000)
                stat, p = stats.shapiro(shap_vals[:n_test])
                skew_val = float(pd.Series(shap_vals).skew())
                kurt_val = float(pd.Series(shap_vals).kurt())
                if p < 0.05:
                    insight_box(f"Shapiro-Wilk: W={stat:.4f}, p={p:.4f} → **No normal** (p < 0.05) | "
                                f"Asimetría={skew_val:.3f} | Curtosis={kurt_val:.3f}", "warning")
                else:
                    insight_box(f"Shapiro-Wilk: W={stat:.4f}, p={p:.4f} → Distribución aproximadamente normal | "
                                f"Asimetría={skew_val:.3f} | Curtosis={kurt_val:.3f}", "success")

        elif chart_type == "Boxplot":
            if cat_cols:
                cat_sel = st.selectbox("Agrupar por", ["(ninguno)"] + cat_cols, key="box_cat")
                if cat_sel != "(ninguno)":
                    st.plotly_chart(charts.boxplot_by_cat(df, sel_col, cat_sel), use_container_width=True)
                    # Outliers info
                    q1, q3 = df[sel_col].quantile(0.25), df[sel_col].quantile(0.75)
                    iqr = q3 - q1
                    n_out = int(((df[sel_col] < q1 - 1.5*iqr) | (df[sel_col] > q3 + 1.5*iqr)).sum())
                    insight_box(f"Outliers detectados (IQR): **{n_out}** de {len(df)} filas "
                                f"({n_out/len(df)*100:.1f}%)", "warning" if n_out > 0 else "success")
                else:
                    st.plotly_chart(charts.histogram(df, sel_col), use_container_width=True)
            else:
                st.plotly_chart(charts.histogram(df, sel_col), use_container_width=True)

        elif chart_type == "Violín":
            if cat_cols:
                cat_sel2 = st.selectbox("Agrupar por", cat_cols, key="vio_cat")
                st.plotly_chart(charts.violin_by_cat(df, sel_col, cat_sel2), use_container_width=True)
            else:
                st.info("Se necesita al menos una columna categórica para el gráfico de violín.")

        elif chart_type == "Q-Q Plot":
            st.plotly_chart(charts.qq_plot(df, sel_col), use_container_width=True)
            # Test de normalidad
            qq_vals = df[sel_col].dropna().values
            if len(qq_vals) >= 3:
                stat, p = stats.shapiro(qq_vals[:5000])
                kind = "success" if p >= 0.05 else "warning"
                insight_box(f"Shapiro-Wilk p={p:.4f} → {'Normal' if p >= 0.05 else 'No normal'}", kind)

        elif chart_type == "Barras":
            st.plotly_chart(charts.bar_counts(df, sel_col), use_container_width=True)
            top_val = df[sel_col].value_counts().idxmax()
            top_pct = df[sel_col].value_counts(normalize=True).max() * 100
            insight_box(f"Categoría más frecuente: **{top_val}** ({top_pct:.1f}%)", "info")

        elif chart_type == "Circular":
            st.plotly_chart(charts.pie_chart(df, sel_col), use_container_width=True)

# ══════════════════════════════ BIVARIADO ════════════════════════════════════
with tab_bi:

    # 1 — Correlación de Pearson
    st.markdown("#### 🔗 Correlación de Pearson")
    if len(num_cols) >= 2:
        sel_corr = st.multiselect(
            "Variables para correlación", num_cols,
            default=num_cols[:min(8, len(num_cols))], key="corr_sel"
        )
        if len(sel_corr) >= 2:
            st.plotly_chart(charts.correlation_heatmap(df, sel_corr), use_container_width=True)
            # Top correlaciones
            corr_mat = df[sel_corr].corr().abs()
            diag_vals = corr_mat.to_numpy(copy=True)
            np.fill_diagonal(diag_vals, 0)
            corr_mat = pd.DataFrame(diag_vals, index=corr_mat.index, columns=corr_mat.columns)
            pairs = (corr_mat.unstack()
                     .sort_values(ascending=False)
                     .drop_duplicates()
                     .head(5))
            st.markdown("**Top correlaciones:**")
            for (a, b), v in pairs.items():
                color = "success" if v > 0.7 else ("warning" if v > 0.4 else "info")
                insight_box(f"{a} ↔ {b}: r = **{v:.3f}**", color)
        else:
            st.info("Selecciona al menos 2 variables.")
    else:
        st.info("Se necesitan al menos 2 columnas numéricas.")

    st.divider()

    # 2 — Dispersión con tendencia
    st.markdown("#### 📍 Dispersión con tendencia (OLS)")
    if len(num_cols) >= 2:
        cc1, cc2, cc3 = st.columns(3)
        with cc1:
            x_col = st.selectbox("Eje X", num_cols, key="scat_x")
        with cc2:
            y_col = st.selectbox("Eje Y", [c for c in num_cols if c != x_col], key="scat_y")
        with cc3:
            color_c = st.selectbox("Color (cat)", ["(ninguno)"] + cat_cols, key="scat_c")
        col_use = None if color_c == "(ninguno)" else color_c

        # FIX: usar color_col= (nombre correcto del parámetro)
        st.plotly_chart(
            charts.scatter_with_trend(df, x_col, y_col, color_col=col_use),
            use_container_width=True
        )
        # Pearson r
        valid = df[[x_col, y_col]].dropna()
        if len(valid) >= 3:
            r, p = stats.pearsonr(valid[x_col], valid[y_col])
            kind = "success" if abs(r) > 0.7 else ("warning" if abs(r) > 0.4 else "info")
            insight_box(f"Pearson r = **{r:.3f}** (p={p:.4f}) — "
                        f"{'Correlación fuerte' if abs(r)>0.7 else 'Correlación moderada' if abs(r)>0.4 else 'Correlación débil'}",
                        kind)

    st.divider()

    # 3 — Comparativa numérica por categoría (boxplot agrupado)
    st.markdown("#### 📦 Comparativa numérica por categoría")
    if cat_cols and num_cols:
        cc1, cc2 = st.columns(2)
        with cc1:
            bx_num = st.selectbox("Numérica", num_cols, key="bx_num2")
        with cc2:
            bx_cat = st.selectbox("Categórica", cat_cols, key="bx_cat2")
        st.plotly_chart(charts.boxplot_by_cat(df, bx_num, bx_cat), use_container_width=True)

    st.divider()

    # 4 — Barras agrupadas: media y mediana por categoría
    st.markdown("#### 📊 Media y Mediana por categoría")
    if cat_cols and num_cols:
        cc1, cc2 = st.columns(2)
        with cc1:
            bar_num = st.selectbox("Variable numérica", num_cols, key="bar_num")
        with cc2:
            bar_cat = st.selectbox("Agrupar por", cat_cols, key="bar_cat")
        st.plotly_chart(
            charts.grouped_bar_mean_median(df, bar_cat, bar_num),
            use_container_width=True
        )

# ══════════════════════════════ MULTIVARIADO ═════════════════════════════════
with tab_multi:

    # 1 — Pairplot (scatter matrix)
    st.markdown("#### 🔵 Matriz de Dispersión (Pairplot)")
    if len(num_cols) >= 2:
        sel_pair = st.multiselect(
            "Variables", num_cols,
            default=num_cols[:min(5, len(num_cols))], key="pair_sel"
        )
        color_pair = st.selectbox("Color por", ["(ninguno)"] + cat_cols, key="pair_color")
        if len(sel_pair) >= 2:
            col_use2 = None if color_pair == "(ninguno)" else color_pair
            st.plotly_chart(charts.pairplot_matrix(df, sel_pair, col_use2), use_container_width=True)
        else:
            st.info("Selecciona al menos 2 variables.")

    st.divider()

    # 2 — Heatmap normalizado por categoría
    st.markdown("#### 🌡️ Heatmap normalizado por categoría")
    if cat_cols and num_cols:
        grp_col = st.selectbox("Agrupar por", cat_cols, key="heat_grp")
        heat_vars = st.multiselect(
            "Variables a agregar", num_cols,
            default=num_cols[:min(6, len(num_cols))], key="heat_vars"
        )
        if heat_vars:
            agg = df.groupby(grp_col)[heat_vars].mean()
            norm = (agg - agg.min()) / (agg.max() - agg.min() + 1e-9)
            st.plotly_chart(charts.loadings_heatmap(norm), use_container_width=True)
            st.caption("Valores normalizados min-max por columna.")

    st.divider()

    # 3 — Bubble chart multivariado
    st.markdown("#### 🫧 Bubble Chart Multivariado")
    if len(num_cols) >= 3:
        bc1, bc2, bc3, bc4 = st.columns(4)
        with bc1:
            b_x = st.selectbox("Eje X", num_cols, key="bub_x")
        with bc2:
            b_y = st.selectbox("Eje Y", [c for c in num_cols if c != b_x], key="bub_y")
        with bc3:
            b_size = st.selectbox("Tamaño", [c for c in num_cols if c not in [b_x, b_y]], key="bub_sz")
        with bc4:
            b_color = st.selectbox("Color", ["(ninguno)"] + cat_cols + num_cols, key="bub_c")
        b_color_use = None if b_color == "(ninguno)" else b_color
        label_col = cat_cols[0] if cat_cols else None
        st.plotly_chart(
            charts.bubble_chart(df, b_x, b_y, b_size, b_color_use, label_col),
            use_container_width=True
        )

    st.divider()

    # 4 — Radar por categoría
    st.markdown("#### 🕸️ Radar — Perfil por Categoría")
    if cat_cols and len(num_cols) >= 3:
        rc1, rc2 = st.columns(2)
        with rc1:
            radar_cat = st.selectbox("Categoría (grupos)", cat_cols, key="rad_cat")
        with rc2:
            radar_vars = st.multiselect(
                "Variables (ejes)", num_cols,
                default=num_cols[:min(6, len(num_cols))], key="rad_vars"
            )
        if len(radar_vars) >= 3:
            st.plotly_chart(
                charts.radar_by_category(df, radar_cat, radar_vars),
                use_container_width=True
            )
        else:
            st.info("Selecciona al menos 3 variables para el radar.")

# ══════════════════════════════ ESTADÍSTICOS ═════════════════════════════════
with tab_stats:

    # 1 — Tabla descriptiva completa
    st.markdown("#### 📋 Estadísticos Descriptivos")
    if num_cols:
        desc = df[num_cols].describe().T
        desc["CV (%)"] = (desc["std"] / desc["mean"].replace(0, np.nan) * 100).round(2)
        desc["asimetría"] = df[num_cols].skew().round(4)
        desc["curtosis"] = df[num_cols].kurt().round(4)
        desc = desc.round(4)
        desc.insert(0, "Variable", desc.index)
        st.dataframe(desc, use_container_width=True, height=420)

        st.markdown("<br>", unsafe_allow_html=True)
        insight_box("CV > 30% indica alta dispersión relativa. Asimetría > |1| sugiere distribución sesgada. "
                    "Curtosis > 3 (leptocúrtica) indica colas pesadas.", "info")

    st.divider()

    # 2 — Valores nulos
    st.markdown("#### 🔍 Calidad del Dato")
    null_s = df.isnull().sum()
    null_df = null_s[null_s > 0].reset_index()
    if not null_df.empty:
        null_df.columns = ["Columna", "Nulos"]
        null_df["% Nulos"] = (null_df["Nulos"] / len(df) * 100).round(2)
        st.dataframe(null_df, use_container_width=True)
        insight_box(f"Se detectaron **{null_df['Nulos'].sum()}** valores nulos en "
                    f"**{len(null_df)}** columna(s).", "warning")
    else:
        insight_box("✅ Sin valores nulos en el dataset.", "success")

    st.divider()

    # 3 — Test de normalidad masivo
    st.markdown("#### 🧪 Test de Normalidad (Shapiro-Wilk)")
    if num_cols:
        norm_results = []
        for col in num_cols:
            vals_n = df[col].dropna().values
            if len(vals_n) >= 3:
                stat, p = stats.shapiro(vals_n[:5000])
                norm_results.append({
                    "Variable": col,
                    "W": round(stat, 4),
                    "p-valor": round(p, 5),
                    "Normal (α=0.05)": "✅ Sí" if p >= 0.05 else "❌ No",
                    "Asimetría": round(float(pd.Series(vals_n).skew()), 4),
                    "Curtosis":  round(float(pd.Series(vals_n).kurt()), 4),
                })
        norm_df = pd.DataFrame(norm_results)
        st.dataframe(norm_df, use_container_width=True)
        n_normal = (norm_df["Normal (α=0.05)"] == "✅ Sí").sum()
        insight_box(f"**{n_normal}/{len(norm_df)}** variables con distribución normal. "
                    "Las variables no normales requieren pruebas no paramétricas.", "info")
