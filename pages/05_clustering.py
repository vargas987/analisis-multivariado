# pages/05_clustering.py
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
from sklearn.decomposition import PCA
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from components.cards import section_title, insight_box, no_data_warning
from services.data_loader import get_numeric_columns, get_categorical_columns
from services import charts
from utils.theme import TEXT_MUTED, ACCENT, ACCENT2, SUCCESS, WARNING, DANGER, PLOTLY_COLORS, CARD_BG, BORDER

section_title("Clustering", "K-Means · Jerárquico (Ward) · Codo · Silhouette · Perfiles · PCA", "🎯")

df = st.session_state.get("df")
if df is None:
    no_data_warning()
    st.stop()

num_cols = get_numeric_columns(df)
cat_cols = get_categorical_columns(df)

LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Grotesk", color="#E8EDF5", size=12),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=BORDER, borderwidth=1),
    xaxis=dict(gridcolor=BORDER, linecolor=BORDER),
    yaxis=dict(gridcolor=BORDER, linecolor=BORDER),
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"<div style='font-size:0.7rem;color:{TEXT_MUTED};text-transform:uppercase;"
                f"letter-spacing:0.1em;margin-bottom:8px;'>⚙ Config. Clustering</div>",
                unsafe_allow_html=True)

    DEFAULT_CL = [c for c in ["precio_venta","num_ratings","estrellas","ram_gb",
                               "storage_gb","descuento_pct","precio_lista",
                               "numero_calificaciones","memoria_ram_gb","almacenamiento_gb"]
                  if c in num_cols]
    default_cl = DEFAULT_CL[:min(6, len(DEFAULT_CL))] or num_cols[:min(6, len(num_cols))]

    clust_vars = st.multiselect("Variables para clustering", num_cols,
                                 default=default_cl, key="cl_vars")
    k_max  = st.slider("k máximo para búsqueda", 2, 12, 8, key="cl_kmax")
    k_fixed = st.number_input("k final (0 = automático)", 0, 12, 0, key="cl_kfix")
    dend_n  = st.slider("Observaciones en dendrograma", 20, 150, 60, key="dend_n")
    run_cl  = st.button("▶ Ejecutar Clustering", key="cl_run")

if not clust_vars or len(clust_vars) < 2:
    insight_box("Selecciona al menos 2 variables numéricas en el panel izquierdo.", "warning")
    st.stop()

if not run_cl and "cl_results" not in st.session_state:
    insight_box("Configura las variables y presiona **▶ Ejecutar Clustering**.", "info")
    st.stop()

# ── Cálculo ───────────────────────────────────────────────────────────────────
if run_cl:
    data_cl = df[clust_vars].dropna()
    scaler = StandardScaler()
    X = scaler.fit_transform(data_cl)

    with st.spinner("Calculando K-Means para múltiples k…"):
        k_range = range(2, k_max + 1)
        inertias, sil_scores, db_scores, ch_scores = [], [], [], []

        for k in k_range:
            km = KMeans(n_clusters=k, n_init=10, random_state=42)
            labels = km.fit_predict(X)
            inertias.append(float(km.inertia_))
            sil_scores.append(float(silhouette_score(X, labels)))
            db_scores.append(float(davies_bouldin_score(X, labels)))
            ch_scores.append(float(calinski_harabasz_score(X, labels)))

        # k óptimo: votación entre 3 criterios
        best_sil = list(k_range)[int(np.argmax(sil_scores))]
        best_db  = list(k_range)[int(np.argmin(db_scores))]   # menor = mejor
        best_ch  = list(k_range)[int(np.argmax(ch_scores))]
        votes = {}
        for k_v in [best_sil, best_db, best_ch]:
            votes[k_v] = votes.get(k_v, 0) + 1
        best_k_auto = max(votes, key=votes.get)
        k_use = int(k_fixed) if int(k_fixed) >= 2 else best_k_auto

        # K-Means final
        km_final = KMeans(n_clusters=k_use, n_init=20, random_state=42)
        df_cl = data_cl.copy()
        df_cl["Cluster"] = km_final.fit_predict(X).astype(str)

        df_merged = df.loc[data_cl.index].copy()
        df_merged["Cluster"] = df_cl["Cluster"]

        # PCA 2D para visualización
        pca2 = PCA(n_components=2, random_state=42)
        pca_coords = pca2.fit_transform(X)
        df_pca = pd.DataFrame(pca_coords, columns=["PC1", "PC2"], index=data_cl.index)
        df_pca["Cluster"] = df_cl["Cluster"]

        # Centroides en espacio PCA
        centroids_pca = pca2.transform(km_final.cluster_centers_)

        # Perfiles
        profile = df_merged.groupby("Cluster")[clust_vars].mean().reset_index()
        profile_norm = profile.copy()
        for v in clust_vars:
            mn, mx = profile[v].min(), profile[v].max()
            profile_norm[v] = ((profile[v] - mn) / (mx - mn + 1e-9)).round(4)

        # Clustering jerárquico (para comparación)
        hc = AgglomerativeClustering(n_clusters=k_use, linkage="ward")
        hc_labels = hc.fit_predict(X).astype(str)
        hc_sil = float(silhouette_score(X, hc_labels)) if len(set(hc_labels)) > 1 else 0.0

        st.session_state["cl_results"] = {
            "k_range": list(k_range),
            "inertias": inertias,
            "sil_scores": sil_scores,
            "db_scores": db_scores,
            "ch_scores": ch_scores,
            "best_sil": best_sil, "best_db": best_db, "best_ch": best_ch,
            "best_k_auto": best_k_auto,
            "k_use": k_use,
            "df_merged": df_merged,
            "df_pca": df_pca,
            "centroids_pca": centroids_pca,
            "profile": profile,
            "profile_norm": profile_norm,
            "clust_vars": clust_vars,
            "hc_sil": hc_sil,
            "km_sil": sil_scores[list(k_range).index(k_use)],
            "km_db":  db_scores[list(k_range).index(k_use)],
            "pca_var": pca2.explained_variance_ratio_,
        }

res     = st.session_state["cl_results"]
df_m    = res["df_merged"]
df_pca  = res["df_pca"]
clust_vars = res["clust_vars"]
k_use   = res["k_use"]

# ── KPIs ─────────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Clusters (k usado)", k_use)
c2.metric("k óptimo auto", res["best_k_auto"],
          delta=f"Sil={res['best_sil']} DB={res['best_db']} CH={res['best_ch']}")
c3.metric("Silhouette K-Means", f"{res['km_sil']:.4f}")
c4.metric("Davies-Bouldin", f"{res['km_db']:.4f}", delta="↓ menor=mejor")
c5.metric("Silhouette Jerárquico", f"{res['hc_sil']:.4f}")

km_sil = res["km_sil"]
insight_box(
    ("Silhouette > 0.5 → estructura sólida ✅" if km_sil > 0.5 else
     "Silhouette 0.25–0.5 → estructura razonable ⚠️" if km_sil > 0.25 else
     "Silhouette < 0.25 → separación débil. Prueba otras variables o k."),
    "success" if km_sil > 0.5 else "warning" if km_sil > 0.25 else "danger"
)
st.markdown("<br>", unsafe_allow_html=True)

tab_opt, tab_viz, tab_pca, tab_hier, tab_prof, tab_comp = st.tabs([
    "📐 Optimización k", "🔵 Scatter", "🧭 PCA 2D",
    "🌲 Jerárquico", "📊 Perfiles", "📋 Comparativa"
])

# ════════════════════════════════════════════════════ TAB 1: Optimización k ══
with tab_opt:
    st.markdown("#### Criterios para selección de k óptimo")

    k_list = res["k_range"]

    fig_opt = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            "Método del Codo (Inercia)",
            "Silhouette (↑ mayor=mejor)",
            "Davies-Bouldin (↓ menor=mejor)",
            "Calinski-Harabasz (↑ mayor=mejor)",
        ]
    )
    # Codo
    fig_opt.add_trace(go.Scatter(
        x=k_list, y=res["inertias"], mode="lines+markers",
        line=dict(color=ACCENT, width=2.5),
        marker=dict(size=9, color=[SUCCESS if k==k_use else ACCENT for k in k_list]),
        name="Inercia"
    ), row=1, col=1)
    # Silhouette
    fig_opt.add_trace(go.Bar(
        x=k_list, y=res["sil_scores"],
        marker_color=[SUCCESS if k==res["best_sil"] else ACCENT for k in k_list],
        text=[f"{v:.3f}" for v in res["sil_scores"]], textposition="outside",
        name="Silhouette"
    ), row=1, col=2)
    # Davies-Bouldin
    fig_opt.add_trace(go.Bar(
        x=k_list, y=res["db_scores"],
        marker_color=[SUCCESS if k==res["best_db"] else PLOTLY_COLORS[3] for k in k_list],
        text=[f"{v:.3f}" for v in res["db_scores"]], textposition="outside",
        name="Davies-Bouldin"
    ), row=2, col=1)
    # Calinski-Harabasz
    fig_opt.add_trace(go.Bar(
        x=k_list, y=res["ch_scores"],
        marker_color=[SUCCESS if k==res["best_ch"] else PLOTLY_COLORS[4] for k in k_list],
        text=[f"{v:.0f}" for v in res["ch_scores"]], textposition="outside",
        name="Calinski-Harabasz"
    ), row=2, col=2)

    # Línea vertical k seleccionado
    for r, c in [(1,1),(1,2),(2,1),(2,2)]:
        fig_opt.add_vline(x=k_use, line_dash="dash", line_color=WARNING,
                          annotation_text=f"k={k_use}", row=r, col=c)

    fig_opt.update_layout(height=600, showlegend=False, **LAYOUT)
    st.plotly_chart(fig_opt, use_container_width=True)

    # Tabla resumen
    summary_df = pd.DataFrame({
        "k": k_list,
        "Inercia": [round(v, 1) for v in res["inertias"]],
        "Silhouette ↑": [round(v, 4) for v in res["sil_scores"]],
        "Davies-Bouldin ↓": [round(v, 4) for v in res["db_scores"]],
        "Calinski-Harabasz ↑": [round(v, 1) for v in res["ch_scores"]],
        "k seleccionado": ["✅" if k==k_use else "" for k in k_list],
    })
    st.dataframe(summary_df, use_container_width=True)
    insight_box(
        f"**k óptimo automático = {res['best_k_auto']}** "
        f"(Silhouette→k={res['best_sil']}, DB→k={res['best_db']}, CH→k={res['best_ch']}). "
        f"k seleccionado: **{k_use}**", "info"
    )

# ════════════════════════════════════════════════════ TAB 2: Scatter ══
with tab_viz:
    cv = clust_vars
    cc1, cc2, cc3 = st.columns(3)
    with cc1:
        x_cl = st.selectbox("Eje X", cv, key="cl_x")
    with cc2:
        y_cl = st.selectbox("Eje Y", [c for c in cv if c != x_cl], key="cl_y")
    with cc3:
        sz_cl = st.selectbox("Tamaño burbuja", ["(ninguno)"] + cv, key="cl_sz")
    sz_use = None if sz_cl == "(ninguno)" else sz_cl

    st.plotly_chart(
        charts.cluster_scatter(df_m, x_cl, y_cl, "Cluster", sz_use),
        use_container_width=True
    )

    # Distribución de tamaños
    size_counts = df_m["Cluster"].value_counts().sort_index().reset_index()
    size_counts.columns = ["Cluster", "n"]
    size_counts["% del total"] = (size_counts["n"] / len(df_m) * 100).round(1)
    st.markdown("**Distribución de tamaño por cluster:**")
    bar_cols = st.columns(len(size_counts))
    for col, row in zip(bar_cols, size_counts.itertuples()):
        col.metric(f"Cluster {row.Cluster}", row.n, delta=f"{row._3}%")

# ════════════════════════════════════════════════════ TAB 3: PCA 2D ══
with tab_pca:
    st.markdown("#### Proyección PCA 2D (varianza explicada por componente)")
    pv = res["pca_var"]
    insight_box(
        f"PC1 explica **{pv[0]*100:.1f}%**, PC2 explica **{pv[1]*100:.1f}%** "
        f"→ total representado: **{(pv[0]+pv[1])*100:.1f}%**", "info"
    )

    fig_pca = px.scatter(
        df_pca.reset_index(), x="PC1", y="PC2", color="Cluster",
        color_discrete_sequence=PLOTLY_COLORS,
        title=f"K-Means k={k_use} — Proyección PCA 2D",
        labels={"PC1": f"PC1 ({pv[0]*100:.1f}%)", "PC2": f"PC2 ({pv[1]*100:.1f}%)"},
        opacity=0.75,
    )
    # Centroides
    ctrs = res["centroids_pca"]
    fig_pca.add_trace(go.Scatter(
        x=ctrs[:, 0], y=ctrs[:, 1], mode="markers+text",
        marker=dict(symbol="x", size=18, color="white",
                    line=dict(color="black", width=2)),
        text=[f"C{i}" for i in range(len(ctrs))],
        textposition="top center",
        name="Centroides",
    ))
    fig_pca.update_layout(height=500, **LAYOUT)
    st.plotly_chart(fig_pca, use_container_width=True)

# ════════════════════════════════════════════════════ TAB 4: Jerárquico ══
with tab_hier:
    st.markdown(f"#### Dendrograma Ward (n={dend_n} observaciones)")
    st.plotly_chart(
        charts.dendrogram_plot(df, clust_vars, dend_n),
        use_container_width=True
    )
    insight_box(
        f"Silhouette clustering jerárquico (k={k_use}): **{res['hc_sil']:.4f}** "
        f"vs K-Means: **{res['km_sil']:.4f}**. "
        "El método Ward minimiza la varianza intracluster.", "info"
    )

# ════════════════════════════════════════════════════ TAB 5: Perfiles ══
with tab_prof:
    st.markdown("#### Medias por Cluster (valores originales)")
    st.dataframe(res["profile"].round(4), use_container_width=True)

    st.markdown("#### Radar de Perfiles (normalizado min-max)")
    pn = res["profile_norm"].rename(columns={"Cluster": "Cluster"})
    st.plotly_chart(charts.cluster_profile_radar(pn, "Cluster"), use_container_width=True)

    # Heatmap de perfiles
    st.markdown("#### Heatmap de perfiles normalizados")
    prof_heat = res["profile_norm"].set_index("Cluster")[clust_vars]
    fig_heat = go.Figure(go.Heatmap(
        z=prof_heat.values,
        x=clust_vars,
        y=[f"Cluster {c}" for c in prof_heat.index],
        colorscale=[[0, ACCENT2], [0.5, CARD_BG], [1, ACCENT]],
        zmin=0, zmax=1,
        text=prof_heat.values.round(3),
        texttemplate="%{text}", textfont={"size": 10},
    ))
    fig_heat.update_layout(title="Perfil normalizado por cluster", height=300, **LAYOUT)
    st.plotly_chart(fig_heat, use_container_width=True)

    if cat_cols:
        st.markdown("#### Distribución categórica por Cluster")
        cat_sel = st.selectbox("Variable", cat_cols, key="cl_cat_dist")
        cross = pd.crosstab(df_m["Cluster"], df_m[cat_sel], normalize="index").round(3) * 100
        st.dataframe(cross.style.background_gradient(cmap="Blues"), use_container_width=True)
        st.caption("Valores en % de fila.")

# ════════════════════════════════════════════════════ TAB 6: Comparativa ══
with tab_comp:
    st.markdown("#### Métricas comparativas por k")
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Scatter(
        x=res["k_range"], y=res["sil_scores"],
        mode="lines+markers", name="Silhouette",
        line=dict(color=SUCCESS, width=2),
        marker=dict(size=8),
        yaxis="y1"
    ))
    fig_comp.add_trace(go.Scatter(
        x=res["k_range"], y=res["db_scores"],
        mode="lines+markers", name="Davies-Bouldin (inv.)",
        line=dict(color=DANGER, width=2, dash="dash"),
        marker=dict(size=8),
        yaxis="y1"
    ))
    fig_comp.add_vline(x=k_use, line_dash="dot", line_color=WARNING,
                       annotation_text=f"k={k_use} seleccionado")
    fig_comp.update_layout(
        title="Silhouette vs Davies-Bouldin por k",
        xaxis_title="k", yaxis_title="Score",
        height=400, **LAYOUT
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    insight_box(
        f"**Resumen k={k_use}:** "
        f"Silhouette={res['km_sil']:.4f} | "
        f"Davies-Bouldin={res['km_db']:.4f} | "
        f"Jerárquico Sil={res['hc_sil']:.4f}",
        "success" if res["km_sil"] > 0.4 else "warning"
    )

st.divider()
# ── Exportar ──────────────────────────────────────────────────────────────────
cc1, cc2 = st.columns(2)
with cc1:
    csv_cl = df_m.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Dataset con etiquetas de cluster",
                       csv_cl, "dataset_clusters.csv", "text/csv")
with cc2:
    csv_prof = res["profile"].to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Perfiles de cluster",
                       csv_prof, "perfiles_clusters.csv", "text/csv")
