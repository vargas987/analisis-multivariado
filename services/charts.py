# services/charts.py
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from utils.theme import PLOTLY_COLORS, PLOTLY_TEMPLATE, ACCENT, ACCENT2, SUCCESS, WARNING, DANGER, TEXT_MUTED, CARD_BG, BORDER, TEXT

LAYOUT_DEFAULTS = dict(
    template=PLOTLY_TEMPLATE,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Grotesk", color=TEXT, size=12),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        bordercolor=BORDER,
        borderwidth=1
    ),
    xaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
    yaxis=dict(gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER),
)


def _apply(fig) -> go.Figure:
    fig.update_layout(**LAYOUT_DEFAULTS)
    return fig


# ── EDA ─────────────────────────────────────────────────────────────────────

def histogram(df, col, bins=25, color=ACCENT):
    fig = px.histogram(df, x=col, nbins=bins, color_discrete_sequence=[color],
                       marginal="box", title=f"Distribución de {col}")
    fig.update_traces(marker_line_width=0.5, marker_line_color=BORDER)
    return _apply(fig)


def boxplot_by_cat(df, num_col, cat_col):
    fig = px.box(df, x=cat_col, y=num_col,
                 color=cat_col, color_discrete_sequence=PLOTLY_COLORS,
                 title=f"{num_col} por {cat_col}")
    fig.update_traces(boxmean=True)
    return _apply(fig)


def violin_by_cat(df, num_col, cat_col):
    fig = px.violin(df, x=cat_col, y=num_col,
                    color=cat_col, color_discrete_sequence=PLOTLY_COLORS,
                    box=True, points="all",
                    title=f"Violín: {num_col} por {cat_col}")
    return _apply(fig)


def bar_counts(df, col):
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, "count"]
    fig = px.bar(counts, x=col, y="count",
                 color=col, color_discrete_sequence=PLOTLY_COLORS,
                 title=f"Frecuencia de {col}", text="count")
    fig.update_traces(textposition="outside")
    return _apply(fig)


def pie_chart(df, col):
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, "count"]
    fig = px.pie(counts, names=col, values="count",
                 color_discrete_sequence=PLOTLY_COLORS,
                 title=f"Distribución de {col}",
                 hole=0.45)
    fig.update_traces(textinfo="percent+label", pull=[0.03]*len(counts))
    return _apply(fig)


def scatter_with_trend(df, x, y, color_col=None, size_col=None):
    """Scatter con línea de tendencia OLS manual (sin statsmodels)."""
    fig = px.scatter(df, x=x, y=y,
                     color=color_col,
                     size=size_col,
                     color_discrete_sequence=PLOTLY_COLORS,
                     title=f"{x} vs {y}",
                     hover_data=df.columns[:5].tolist())

    # Línea de tendencia OLS con numpy (sin statsmodels)
    valid = df[[x, y]].dropna()
    if len(valid) >= 2:
        coeffs = np.polyfit(valid[x].astype(float), valid[y].astype(float), 1)
        x_range = np.linspace(valid[x].min(), valid[x].max(), 100)
        y_trend = np.polyval(coeffs, x_range)
        fig.add_trace(go.Scatter(
            x=x_range, y=y_trend,
            mode="lines",
            name="Tendencia OLS",
            line=dict(color=WARNING, width=2, dash="dash"),
            showlegend=True,
        ))
    return _apply(fig)


def grouped_bar_mean_median(df, cat_col, num_col):
    """Barras agrupadas: media y mediana de num_col por cat_col."""
    grp = df.groupby(cat_col)[num_col].agg(["mean", "median", "std"]).reset_index()
    grp.columns = [cat_col, "Media", "Mediana", "SD"]
    grp = grp.sort_values("Media", ascending=False)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=grp[cat_col], y=grp["Media"],
        name="Media",
        marker_color=ACCENT,
        error_y=dict(type="data", array=grp["SD"], visible=True),
        text=grp["Media"].round(1), textposition="outside",
    ))
    fig.add_trace(go.Bar(
        x=grp[cat_col], y=grp["Mediana"],
        name="Mediana",
        marker_color=PLOTLY_COLORS[1],
        text=grp["Mediana"].round(1), textposition="outside",
    ))
    fig.update_layout(
        title=f"Media y Mediana de {num_col} por {cat_col} (±SD)",
        barmode="group",
        xaxis_title=cat_col,
        yaxis_title=num_col,
        **LAYOUT_DEFAULTS
    )
    return fig


def bubble_chart(df, x, y, size_col, color_col=None, label_col=None):
    """Bubble chart interactivo: x, y, tamaño y color configurables."""
    size_vals = df[size_col].fillna(0).clip(lower=0)
    # Normalizar tamaño para evitar burbujas enormes
    size_norm = (size_vals / size_vals.max() * 50 + 5).fillna(5)

    if color_col and color_col in df.columns:
        if pd.api.types.is_numeric_dtype(df[color_col]):
            fig = px.scatter(df, x=x, y=y,
                             size=size_norm, color=color_col,
                             color_continuous_scale=[[0, ACCENT2], [0.5, ACCENT], [1, SUCCESS]],
                             hover_name=label_col,
                             title=f"Bubble: {x} × {y} × {size_col} (color={color_col})",
                             size_max=55)
        else:
            fig = px.scatter(df, x=x, y=y,
                             size=size_norm, color=color_col,
                             color_discrete_sequence=PLOTLY_COLORS,
                             hover_name=label_col,
                             title=f"Bubble: {x} × {y} × {size_col} (color={color_col})",
                             size_max=55)
    else:
        fig = px.scatter(df, x=x, y=y,
                         size=size_norm,
                         color_discrete_sequence=[ACCENT],
                         hover_name=label_col,
                         title=f"Bubble: {x} × {y} (tamaño={size_col})",
                         size_max=55)
    return _apply(fig)


def radar_by_category(df, cat_col, num_vars):
    """Radar / spider chart: perfil normalizado por categoría."""
    grp = df.groupby(cat_col)[num_vars].mean()
    # Normalizar min-max
    grp_norm = (grp - grp.min()) / (grp.max() - grp.min() + 1e-9)

    fig = go.Figure()
    for i, cat in enumerate(grp_norm.index):
        vals = grp_norm.loc[cat].tolist()
        vals.append(vals[0])  # cerrar el polígono
        cats = num_vars + [num_vars[0]]
        fig.add_trace(go.Scatterpolar(
            r=vals,
            theta=cats,
            fill="toself",
            name=str(cat),
            line_color=PLOTLY_COLORS[i % len(PLOTLY_COLORS)],
            opacity=0.75,
        ))
    fig.update_layout(
        title=f"Radar — Perfil por {cat_col} (valores normalizados)",
        polar=dict(
            radialaxis=dict(visible=True, gridcolor=BORDER, range=[0, 1]),
            bgcolor="rgba(0,0,0,0)",
        ),
        **LAYOUT_DEFAULTS
    )
    return fig


def correlation_heatmap(df, cols):
    corr = df[cols].corr().round(3)
    fig = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale=[[0, "#1A0533"], [0.5, "#2D1B69"], [1, ACCENT]],
        zmin=-1, zmax=1,
        text=corr.values.round(2),
        texttemplate="%{text}",
        textfont={"size": 10},
        hoverongaps=False,
    ))
    fig.update_layout(title="Matriz de Correlación de Pearson", **LAYOUT_DEFAULTS)
    return fig


def qq_plot(data, col):
    from scipy import stats
    vals = data[col].dropna().values
    (osm, osr), (slope, intercept, r) = stats.probplot(vals, dist="norm")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=osm, y=osr, mode="markers",
                             marker=dict(color=ACCENT, size=6, opacity=0.7),
                             name="Datos"))
    line_x = np.array([osm.min(), osm.max()])
    fig.add_trace(go.Scatter(x=line_x, y=slope * line_x + intercept,
                             mode="lines", line=dict(color=WARNING, width=2),
                             name="Línea normal"))
    fig.update_layout(title=f"Q-Q Plot: {col}", xaxis_title="Cuantiles teóricos",
                      yaxis_title="Cuantiles muestra", **LAYOUT_DEFAULTS)
    return fig


def pairplot_matrix(df, cols, color_col=None):
    fig = px.scatter_matrix(df, dimensions=cols,
                            color=color_col,
                            color_discrete_sequence=PLOTLY_COLORS,
                            title="Matriz de Dispersión")
    fig.update_traces(diagonal_visible=True, showupperhalf=False,
                      marker=dict(size=4, opacity=0.7))
    fig.update_layout(height=700, **LAYOUT_DEFAULTS)
    return fig


# ── FACTORIAL ────────────────────────────────────────────────────────────────

def scree_plot(eigenvalues):
    n = len(eigenvalues)
    x = list(range(1, n + 1))
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=eigenvalues,
                         marker_color=[ACCENT if v >= 1 else TEXT_MUTED for v in eigenvalues],
                         name="Autovalor"))
    fig.add_hline(y=1, line_dash="dash", line_color=WARNING,
                  annotation_text="Kaiser = 1")
    fig.add_trace(go.Scatter(x=x, y=eigenvalues, mode="lines+markers",
                             line=dict(color=SUCCESS, width=2),
                             marker=dict(size=8), name="Tendencia"))
    fig.update_layout(title="Scree Plot – Criterio de Kaiser",
                      xaxis_title="Factor", yaxis_title="Autovalor",
                      **LAYOUT_DEFAULTS)
    return fig


def loadings_heatmap(loadings_df):
    fig = go.Figure(go.Heatmap(
        z=loadings_df.values,
        x=loadings_df.columns.tolist(),
        y=loadings_df.index.tolist(),
        colorscale=[[0, DANGER], [0.5, CARD_BG], [1, ACCENT]],
        zmin=-1, zmax=1,
        text=loadings_df.values.round(3),
        texttemplate="%{text}",
        textfont={"size": 10},
    ))
    fig.update_layout(title="Cargas Factoriales (Rotación Varimax)",
                      **LAYOUT_DEFAULTS)
    return fig


def communalities_bar(comm_df):
    fig = px.bar(comm_df.sort_values("Comunalidad"),
                 x="Comunalidad", y="Variable", orientation="h",
                 color="Comunalidad",
                 color_continuous_scale=[[0, DANGER], [0.5, WARNING], [1, SUCCESS]],
                 title="Comunalidades por Variable")
    fig.add_vline(x=0.5, line_dash="dash", line_color=TEXT_MUTED,
                  annotation_text="Umbral 0.5")
    return _apply(fig)


# ── CLUSTERING ───────────────────────────────────────────────────────────────

def elbow_plot(inertias, k_range):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(k_range), y=inertias,
                             mode="lines+markers",
                             line=dict(color=ACCENT, width=2.5),
                             marker=dict(size=9, color=PLOTLY_COLORS[:len(k_range)]),
                             name="Inercia"))
    fig.update_layout(title="Método del Codo – K-Means",
                      xaxis_title="Número de Clusters (k)",
                      yaxis_title="Inercia (SSE)", **LAYOUT_DEFAULTS)
    return fig


def silhouette_bar(sil_scores, k_range):
    colors = [SUCCESS if s == max(sil_scores) else ACCENT for s in sil_scores]
    fig = go.Figure(go.Bar(
        x=list(k_range), y=sil_scores,
        marker_color=colors, text=[f"{s:.3f}" for s in sil_scores],
        textposition="outside"
    ))
    fig.update_layout(title="Coeficiente de Silhouette por k",
                      xaxis_title="k", yaxis_title="Silhouette",
                      **LAYOUT_DEFAULTS)
    return fig


def cluster_scatter(df, x, y, cluster_col, size_col=None):
    fig = px.scatter(df, x=x, y=y, color=cluster_col,
                     size=size_col,
                     color_discrete_sequence=PLOTLY_COLORS,
                     title=f"Clusters: {x} vs {y}",
                     hover_data=[cluster_col],
                     symbol=cluster_col)
    fig.update_traces(marker=dict(size=10, opacity=0.85,
                                  line=dict(width=0.5, color=TEXT_MUTED)))
    return _apply(fig)


def cluster_profile_radar(profile_df, cluster_col):
    cols = [c for c in profile_df.columns if c != cluster_col]
    fig = go.Figure()
    for i, row in profile_df.iterrows():
        vals = row[cols].tolist()
        vals.append(vals[0])
        fig.add_trace(go.Scatterpolar(
            r=vals, theta=cols + [cols[0]],
            fill="toself",
            name=str(row[cluster_col]),
            line_color=PLOTLY_COLORS[i % len(PLOTLY_COLORS)],
            opacity=0.75
        ))
    fig.update_layout(title="Perfil de Clusters (Radar)",
                      polar=dict(radialaxis=dict(visible=True, gridcolor=BORDER)),
                      **LAYOUT_DEFAULTS)
    return fig


def dendrogram_plot(df, cols, n_samples=50):
    """Dendrograma Ward usando scipy → Plotly manual (evita height=inf de ff.create_dendrogram)."""
    from scipy.cluster.hierarchy import dendrogram, linkage
    from sklearn.preprocessing import StandardScaler

    sample = df[cols].dropna().head(n_samples)
    scaled = StandardScaler().fit_transform(sample)
    Z = linkage(scaled, method="ward")

    # Calcular dendrograma con scipy (sin renderizar)
    dend = dendrogram(Z, no_plot=True)

    fig = go.Figure()

    # Dibujar cada rama (icoord = x, dcoord = y)
    for xs, ys in zip(dend["icoord"], dend["dcoord"]):
        fig.add_trace(go.Scatter(
            x=xs, y=ys,
            mode="lines",
            line=dict(color=ACCENT, width=1.2),
            showlegend=False,
            hoverinfo="skip",
        ))



    _apply(fig)
    fig.update_layout(
        title=f"Dendrograma – Clustering Jerárquico (Ward) | n={len(sample)}",
        height=450,
    )
    fig.update_xaxes(
        tickvals=sorted(set(sum(dend["icoord"], [])))[::max(1, len(dend["leaves"])//20)],
        showticklabels=False
    )
    fig.update_yaxes(title="Distancia Ward")
    return fig


# ── PRICING ──────────────────────────────────────────────────────────────────

def bubble_map(df, x, y, size, color, label_col=None):
    fig = px.scatter(df, x=x, y=y,
                     size=size, color=color,
                     color_continuous_scale=[[0, ACCENT2], [1, ACCENT]],
                     hover_name=label_col,
                     title="Mapa de Posicionamiento (Bubble Chart)",
                     size_max=55)
    return _apply(fig)


def residuals_plot(df, x, y, residual_col, label_col=None):
    fig = px.scatter(df, x=x, y=residual_col,
                     color=residual_col,
                     color_continuous_scale=[[0, DANGER], [0.5, TEXT_MUTED], [1, SUCCESS]],
                     hover_name=label_col,
                     title="Residuos de Regresión – Detección de Sobrevaloración")
    fig.add_hline(y=0, line_dash="dash", line_color=WARNING)
    return _apply(fig)


def discount_impact(df, discount_col, impact_col):
    fig = px.scatter(df, x=discount_col, y=impact_col,
                     color_discrete_sequence=[ACCENT],
                     title=f"Impacto del Descuento sobre {impact_col}")

    # Línea de tendencia no lineal (polinomio grado 2) manual sin statsmodels
    valid = df[[discount_col, impact_col]].dropna()
    if len(valid) >= 3:
        coeffs = np.polyfit(valid[discount_col].astype(float), valid[impact_col].astype(float), 2)
        x_range = np.linspace(valid[discount_col].min(), valid[discount_col].max(), 100)
        y_trend = np.polyval(coeffs, x_range)
        fig.add_trace(go.Scatter(
            x=x_range, y=y_trend,
            mode="lines",
            name="Tendencia",
            line=dict(color=WARNING, width=2.5),
            showlegend=True,
        ))
    return _apply(fig)


def price_ratio_bar(df, model_col, ratio_col, title=""):
    top = df.sort_values(ratio_col).head(15)
    fig = px.bar(top, x=ratio_col, y=model_col, orientation="h",
                 color=ratio_col,
                 color_continuous_scale=[[0, SUCCESS], [0.5, WARNING], [1, DANGER]],
                 title=title or f"Ratio {ratio_col} por Modelo")
    return _apply(fig)
