# pages/06_pricing.py
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from components.cards import section_title, insight_box, no_data_warning
from services.data_loader import get_numeric_columns, get_categorical_columns
from services import charts
from utils.theme import TEXT_MUTED, ACCENT, SUCCESS, WARNING, DANGER

section_title("Pricing Intelligence", "Sobrevaloración · Elasticidad Promocional · Mapa de Posicionamiento", "💰")

df = st.session_state.get("df")
if df is None:
    no_data_warning()
    st.stop()

num_cols = get_numeric_columns(df)
cat_cols = get_categorical_columns(df)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"<div style='font-size:0.7rem;color:{TEXT_MUTED};text-transform:uppercase;"
                f"letter-spacing:0.1em;margin-bottom:8px;'>⚙ Config. Pricing</div>",
                unsafe_allow_html=True)

    price_col = st.selectbox("Columna de precio", num_cols,
                              index=num_cols.index("precio_venta") if "precio_venta" in num_cols else 0,
                              key="pr_price")
    rating_col = st.selectbox("Columna de rating/calidad", num_cols,
                               index=num_cols.index("calificacion_promedio") if "calificacion_promedio" in num_cols else 0,
                               key="pr_rating")
    discount_col = st.selectbox("Columna de descuento", num_cols,
                                 index=num_cols.index("porcentaje_descuento") if "porcentaje_descuento" in num_cols else 0,
                                 key="pr_disc")
    pop_col = st.selectbox("Columna de popularidad", num_cols,
                            index=num_cols.index("indice_popularidad") if "indice_popularidad" in num_cols else 0,
                            key="pr_pop")
    label_col = st.selectbox("Etiqueta (nombre producto)", ["(ninguno)"] + cat_cols + [c for c in df.columns if "nombre" in c.lower()],
                              key="pr_label")

label_use = None if label_col == "(ninguno)" else label_col

tab_over, tab_elast, tab_bubble, tab_ratio = st.tabs(
    ["🔍 Sobrevaloración", "📉 Elasticidad", "🫧 Posicionamiento", "⚖️ Ratios"]
)

# ── 1. SOBREVALORACIÓN ───────────────────────────────────────────────────────
with tab_over:
    st.markdown("### Regresión Precio ~ Rating — Detección de Anomalías")
    data_ov = df[[price_col, rating_col]].dropna()

    if len(data_ov) < 5:
        st.warning("Datos insuficientes.")
    else:
        X = data_ov[[rating_col]].values
        y = data_ov[price_col].values
        reg = LinearRegression().fit(X, y)
        data_ov = data_ov.copy()
        data_ov["precio_estimado"] = reg.predict(X)
        data_ov["residuo"] = data_ov[price_col] - data_ov["precio_estimado"]
        data_ov["residuo_norm"] = (data_ov["residuo"] / data_ov[price_col].std()).round(4)

        if label_use:
            data_ov[label_use] = df.loc[data_ov.index, label_use].values

        r2 = reg.score(X, y)
        c1, c2, c3 = st.columns(3)
        c1.metric("R² del modelo", f"{r2:.4f}")
        c2.metric("Coef. (pendiente)", f"{reg.coef_[0]:.2f}")
        c3.metric("Intercepto", f"{reg.intercept_:.2f}")

        if r2 > 0.5:
            insight_box(f"R² = {r2:.4f}: El rating explica bien la variación de precio.", "success")
        else:
            insight_box(f"R² = {r2:.4f}: El rating explica poco la variación de precio. "
                        "Existen otros factores determinantes.", "warning")

        st.markdown("<br>")
        st.plotly_chart(
            charts.residuals_plot(data_ov, price_col, price_col, "residuo_norm", label_use),
            use_container_width=True
        )

        # Tablas
        cc1, cc2 = st.columns(2)
        threshold = st.slider("Umbral de residuo normalizado", 0.5, 3.0, 1.5, 0.1, key="ov_thr")
        sobrev = data_ov[data_ov["residuo_norm"] > threshold].sort_values("residuo_norm", ascending=False)
        infrav = data_ov[data_ov["residuo_norm"] < -threshold].sort_values("residuo_norm")

        with cc1:
            st.markdown(f"**🔴 Posiblemente sobrevalorados** (residuo > {threshold})")
            cols_show = ([label_use] if label_use else []) + [price_col, rating_col, "residuo_norm"]
            st.dataframe(sobrev[cols_show].reset_index(drop=True), use_container_width=True)
        with cc2:
            st.markdown(f"**🟢 Posiblemente infravalorados** (residuo < -{threshold})")
            st.dataframe(infrav[cols_show].reset_index(drop=True), use_container_width=True)

# ── 2. ELASTICIDAD PROMOCIONAL ───────────────────────────────────────────────
with tab_elast:
    st.markdown("### Impacto del Descuento sobre Popularidad y Reseñas")
    data_el = df[[discount_col, pop_col]].dropna()
    if "numero_resenas" in df.columns:
        data_el["numero_resenas"] = df.loc[data_el.index, "numero_resenas"]

    cc1, cc2 = st.columns(2)
    with cc1:
        st.plotly_chart(charts.discount_impact(data_el, discount_col, pop_col), use_container_width=True)
        corr1 = data_el[[discount_col, pop_col]].corr().iloc[0, 1]
        color = "success" if abs(corr1) > 0.5 else "warning" if abs(corr1) > 0.2 else "info"
        insight_box(f"Correlación descuento ↔ popularidad: r = **{corr1:.4f}**", color)

    with cc2:
        if "numero_resenas" in data_el.columns:
            st.plotly_chart(charts.discount_impact(data_el, discount_col, "numero_resenas"),
                            use_container_width=True)
            corr2 = data_el[[discount_col, "numero_resenas"]].corr().iloc[0, 1]
            insight_box(f"Correlación descuento ↔ reseñas: r = **{corr2:.4f}**", color)

    # ── Distribución de descuentos ────────────────────────────────────────
    st.markdown("#### Distribución de descuentos")
    disc_dist = df[discount_col].value_counts().sort_index().reset_index()
    disc_dist.columns = [discount_col, "n_productos"]
    st.dataframe(disc_dist, use_container_width=True, height=250)

    # Segmentos por descuento
    if discount_col in df.columns:
        bins = [-1, 0, 10, 20, 30, 100]
        labels_d = ["Sin descuento", "1-10%", "11-20%", "21-30%", ">30%"]
        data_seg = df.copy()
        data_seg["rango_descuento"] = pd.cut(data_seg[discount_col], bins=bins, labels=labels_d)
        agg_seg = data_seg.groupby("rango_descuento", observed=True)[[price_col, pop_col]].mean().reset_index()
        agg_seg.columns = ["Rango descuento", f"Precio medio", "Popularidad media"]
        st.markdown("**Precio y popularidad media por rango de descuento:**")
        st.dataframe(agg_seg.round(2), use_container_width=True)

# ── 3. MAPA DE POSICIONAMIENTO ───────────────────────────────────────────────
with tab_bubble:
    st.markdown("### Mapa de Posicionamiento: Precio × Popularidad")
    data_bub = df[[price_col, pop_col]].dropna()
    if label_use:
        data_bub[label_use] = df.loc[data_bub.index, label_use].values

    # Valor calidad-precio
    if "indice_valor_calidad" in df.columns:
        data_bub["indice_valor_calidad"] = df.loc[data_bub.index, "indice_valor_calidad"]
        size_b = "indice_valor_calidad"
        color_b = "indice_valor_calidad"
    else:
        size_b = pop_col
        color_b = price_col

    st.plotly_chart(
        charts.bubble_map(data_bub, price_col, pop_col, size_b, color_b, label_use),
        use_container_width=True
    )
    insight_box("Burbujas grandes y arriba-izquierda = mayor valor relativo (populares y económicos).", "info")

    # Cuadrantes
    st.markdown("#### Cuadrantes de Posicionamiento")
    med_p = df[price_col].median()
    med_pop = df[pop_col].median()
    df_quad = df[[price_col, pop_col]].copy()
    df_quad["cuadrante"] = np.where(
        (df_quad[price_col] <= med_p) & (df_quad[pop_col] >= med_pop), "Valor (bajo precio, alta popularidad)",
        np.where(
            (df_quad[price_col] > med_p) & (df_quad[pop_col] >= med_pop), "Premium popular",
            np.where(
                (df_quad[price_col] <= med_p) & (df_quad[pop_col] < med_pop), "Económico nicho",
                "Premium nicho"
            )
        )
    )
    if label_use:
        df_quad[label_use] = df[label_use].values
    q_counts = df_quad["cuadrante"].value_counts().reset_index()
    q_counts.columns = ["Cuadrante", "Productos"]
    st.dataframe(q_counts, use_container_width=True)

# ── 4. RATIOS DE EFICIENCIA ──────────────────────────────────────────────────
with tab_ratio:
    st.markdown("### Ratios Precio / Capacidad Técnica")
    ratio_df = df.copy()

    if label_use:
        show_cols = [label_use]
    else:
        show_cols = []

    # Precio / Almacenamiento
    if "almacenamiento_gb" in df.columns:
        ratio_df["precio_por_gb_storage"] = (ratio_df[price_col] / ratio_df["almacenamiento_gb"]).round(2)
        show_cols.append("precio_por_gb_storage")

    # Precio / RAM
    if "memoria_ram_gb" in df.columns:
        ratio_df["precio_por_gb_ram"] = (ratio_df[price_col] / ratio_df["memoria_ram_gb"]).round(2)
        show_cols.append("precio_por_gb_ram")

    # Precio / Rating
    ratio_df["precio_por_rating"] = (ratio_df[price_col] / ratio_df[rating_col].replace(0, np.nan)).round(2)
    show_cols.append("precio_por_rating")
    show_cols.append(price_col)

    ratio_show = ratio_df[show_cols].dropna()
    st.dataframe(ratio_show.sort_values("precio_por_rating").reset_index(drop=True),
                 use_container_width=True, height=350)

    # Gráfico mejor eficiencia almacenamiento
    if "precio_por_gb_storage" in ratio_df.columns and label_use:
        st.plotly_chart(
            charts.price_ratio_bar(ratio_show, label_use, "precio_por_gb_storage",
                                   "Precio por GB de Almacenamiento (menor = mejor valor)"),
            use_container_width=True
        )
        insight_box("Los modelos en verde ofrecen el mejor valor por GB almacenado.", "success")

    st.divider()
    csv_pr = ratio_show.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar ratios (.csv)", csv_pr, "pricing_ratios.csv", "text/csv")
