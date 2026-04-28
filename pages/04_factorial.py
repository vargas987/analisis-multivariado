# pages/04_factorial.py
"""
AFE sin factor_analyzer.fit() — usa PCA + rotación Varimax con numpy/sklearn.
Evita el error: check_array() got an unexpected keyword argument 'force_all_finite'
"""
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from scipy import stats
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from components.cards import section_title, insight_box, no_data_warning
from services.data_loader import get_numeric_columns
from services import charts
from utils.theme import TEXT_MUTED, SUCCESS, WARNING, DANGER, ACCENT, ACCENT2, PLOTLY_COLORS, CARD_BG, BORDER

section_title("Análisis Factorial Exploratorio", "KMO · Bartlett · Scree Plot · Varimax · Comunalidades · Biplot", "🧠")

df = st.session_state.get("df")
if df is None:
    no_data_warning()
    st.stop()

num_cols = get_numeric_columns(df)

# ── Helpers ──────────────────────────────────────────────────────────────────

def varimax(loadings, tol=1e-6, max_iter=1000):
    """Rotación Varimax pura en numpy."""
    p, k = loadings.shape
    rotation = np.eye(k)
    for _ in range(max_iter):
        old = rotation.copy()
        for i in range(k):
            for j in range(i + 1, k):
                x = loadings @ rotation
                u = x[:, i] ** 2 - x[:, j] ** 2
                v = 2 * x[:, i] * x[:, j]
                A = np.sum(u)
                B = np.sum(v)
                C = np.sum(u ** 2 - v ** 2)
                D = np.sum(u * v)
                num = D - 2 * A * B / p
                den = C - (A ** 2 - B ** 2) / p
                theta = np.arctan2(num, den) / 4
                G = np.eye(k)
                G[i, i] = G[j, j] = np.cos(theta)
                G[i, j] = -np.sin(theta)
                G[j, i] = np.sin(theta)
                rotation = rotation @ G
        if np.max(np.abs(rotation - old)) < tol:
            break
    return loadings @ rotation


def kmo_bartlett(X_df):
    """KMO y Bartlett sin factor_analyzer."""
    try:
        from factor_analyzer.factor_analyzer import calculate_kmo, calculate_bartlett_sphericity
        kmo_all, kmo_model = calculate_kmo(X_df)
        chi2, p_bart = calculate_bartlett_sphericity(X_df)
        return float(kmo_model), float(chi2), float(p_bart), list(kmo_all)
    except Exception:
        pass
    # Fallback manual
    R = X_df.corr().values
    n, k = X_df.shape
    # Bartlett
    det = np.linalg.det(R)
    det = max(det, 1e-300)
    chi2 = -(n - 1 - (2*k + 5)/6) * np.log(det)
    df_b = k*(k-1)//2
    p_bart = float(1 - stats.chi2.cdf(chi2, df_b))
    # KMO approx
    R_inv = np.linalg.pinv(R)
    D = np.diag(1/np.sqrt(np.diag(R_inv)))
    P = -D @ R_inv @ D
    np.fill_diagonal(P, 1.0)
    r2 = R**2; p2 = P**2
    np.fill_diagonal(r2, 0); np.fill_diagonal(p2, 0)
    kmo_model = float(r2.sum() / (r2.sum() + p2.sum()))
    kmo_all = [float(r2[i].sum()/(r2[i].sum()+p2[i].sum())) for i in range(k)]
    return kmo_model, float(chi2), p_bart, kmo_all


def interpretar_kmo(v):
    if v >= 0.90: return "Maravilloso"
    if v >= 0.80: return "Meritorio"
    if v >= 0.70: return "Mediano"
    if v >= 0.60: return "Mediocre"
    if v >= 0.50: return "Miserable"
    return "Inaceptable"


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

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"<div style='font-size:0.7rem;color:{TEXT_MUTED};text-transform:uppercase;"
                f"letter-spacing:0.1em;margin-bottom:8px;'>⚙ Config. Factorial</div>",
                unsafe_allow_html=True)

    # Variables por defecto (las del script de referencia si existen)
    DEFAULT_FA = [c for c in ["precio_venta","precio_lista","descuento_pct",
                               "num_ratings","num_reviews","estrellas","ram_gb","storage_gb",
                               "porcentaje_descuento","numero_calificaciones","numero_resenas",
                               "calificacion_promedio","memoria_ram_gb","almacenamiento_gb"]
                  if c in num_cols]
    default_sel = DEFAULT_FA[:min(8, len(DEFAULT_FA))] or num_cols[:min(8, len(num_cols))]

    sel_vars = st.multiselect("Variables para AFE", num_cols, default=default_sel, key="fa_vars")
    n_factors_input = st.number_input("Nº factores (0 = automático Kaiser)", 0, 10, 0, key="fa_n")
    threshold = st.slider("Umbral de carga significativa", 0.30, 0.70, 0.40, 0.05, key="fa_thr")
    run_btn = st.button("▶ Ejecutar AFE", key="fa_run")

if not sel_vars or len(sel_vars) < 3:
    insight_box("Selecciona al menos 3 variables numéricas en el panel izquierdo.", "warning")
    st.stop()

if not run_btn and "fa_results" not in st.session_state:
    insight_box("Configura las variables y presiona **▶ Ejecutar AFE** para comenzar.", "info")
    st.stop()

# ── Ejecutar AFE ──────────────────────────────────────────────────────────────
if run_btn:
    data_fa = df[sel_vars].dropna()
    if len(data_fa) < len(sel_vars) + 5:
        insight_box(f"Datos insuficientes ({len(data_fa)} filas) para {len(sel_vars)} variables.", "danger")
        st.stop()

    with st.spinner("Calculando análisis factorial…"):
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(data_fa)
        X_df = pd.DataFrame(X_scaled, columns=sel_vars)

        # KMO + Bartlett
        kmo_model, chi2, p_bart, kmo_all = kmo_bartlett(X_df)

        # Eigenvalues via correlación
        R = np.corrcoef(X_scaled.T)
        eigenvalues, eigenvectors = np.linalg.eigh(R)
        eigenvalues = eigenvalues[::-1]
        eigenvectors = eigenvectors[:, ::-1]

        n_kaiser = int((eigenvalues > 1).sum())
        n_use = int(n_factors_input) if int(n_factors_input) > 0 else max(2, min(n_kaiser, len(sel_vars)-1))

        # Cargas sin rotar (PCA)
        load_unrot = eigenvectors[:, :n_use] * np.sqrt(np.clip(eigenvalues[:n_use], 0, None))

        # Rotación Varimax
        load_rot = varimax(load_unrot)

        loadings_df = pd.DataFrame(
            load_rot, index=sel_vars,
            columns=[f"F{i+1}" for i in range(n_use)]
        ).round(4)

        # Comunalidades
        communalities = np.sum(load_rot**2, axis=1)
        comm_df = pd.DataFrame({"Variable": sel_vars, "Comunalidad": communalities.round(4)})

        # Varianza explicada (rotada)
        ss_rot = np.sum(load_rot**2, axis=0)
        total_var = ss_rot.sum()
        var_pct = ss_rot / len(sel_vars) * 100
        var_acum = np.cumsum(var_pct)

        var_df = pd.DataFrame({
            "Factor": [f"F{i+1}" for i in range(n_use)],
            "SS Cargas": ss_rot.round(4),
            "% Varianza": var_pct.round(2),
            "% Acumulado": var_acum.round(2),
        })

        # Eigenvalues totales para scree
        var_exp_all = eigenvalues / eigenvalues.sum() * 100
        var_acum_all = np.cumsum(var_exp_all)

        st.session_state["fa_results"] = {
            "kmo_model": kmo_model, "kmo_all": kmo_all,
            "chi2": chi2, "p_bart": p_bart,
            "eigenvalues": eigenvalues, "n_kaiser": n_kaiser,
            "var_exp_all": var_exp_all, "var_acum_all": var_acum_all,
            "n_use": n_use, "loadings_df": loadings_df,
            "comm_df": comm_df, "var_df": var_df,
            "load_rot": load_rot, "sel_vars": sel_vars,
            "data_len": len(data_fa), "threshold": threshold,
        }

res = st.session_state["fa_results"]
sel_vars   = res["sel_vars"]
n_use      = res["n_use"]
loadings_df = res["loadings_df"]
eigenvalues = res["eigenvalues"]
threshold  = res["threshold"]

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 1 — KMO Y BARTLETT
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 1. Pruebas de Adecuación Muestral")

kmo_val   = res["kmo_model"]
kmo_label = interpretar_kmo(kmo_val)
chi2      = res["chi2"]
p_bart    = res["p_bart"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("KMO", f"{kmo_val:.4f}", delta=kmo_label)
c2.metric("Bartlett χ²", f"{chi2:.2f}")
c3.metric("p-valor Bartlett", f"{p_bart:.2e}",
          delta="Significativo ✓" if p_bart < 0.05 else "No sig. ✗")
c4.metric("Factores retenidos", n_use, delta=f"Kaiser sugiere {res['n_kaiser']}")

st.markdown("<br>", unsafe_allow_html=True)

if kmo_val >= 0.70:
    insight_box(f"KMO = {kmo_val:.4f} ({kmo_label}) — Adecuado para AFE (≥ 0.70).", "success")
elif kmo_val >= 0.50:
    insight_box(f"KMO = {kmo_val:.4f} ({kmo_label}) — Aceptable con cautela.", "warning")
else:
    insight_box(f"KMO = {kmo_val:.4f} ({kmo_label}) — Inaceptable para AFE.", "danger")

if p_bart < 0.05:
    insight_box(f"Bartlett significativo (p={p_bart:.2e}): correlaciones suficientes para el AFE.", "success")
else:
    insight_box("Bartlett no significativo: las variables podrían ser independientes.", "danger")

# KMO por variable
with st.expander("📋 KMO por variable (medidas anti-imagen)"):
    kmo_var_df = pd.DataFrame({
        "Variable": sel_vars,
        "KMO": [round(k, 4) for k in res["kmo_all"]],
        "Interpretación": [interpretar_kmo(k) for k in res["kmo_all"]],
    })
    st.dataframe(kmo_var_df, use_container_width=True)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 2 — SCREE PLOT + VARIANZA EXPLICADA
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 2. Scree Plot y Varianza Explicada")

ev      = eigenvalues[:len(sel_vars)]
var_exp = res["var_exp_all"][:len(sel_vars)]
var_cum = res["var_acum_all"][:len(sel_vars)]
x_ax    = list(range(1, len(ev)+1))

fig_scree = make_subplots(rows=1, cols=2,
    subplot_titles=["Scree Plot — Criterio de Kaiser", "Varianza Explicada Acumulada"])

# Scree
fig_scree.add_trace(go.Scatter(
    x=x_ax, y=ev, mode="lines+markers+text",
    text=[f"{v:.2f}" for v in ev], textposition="top center",
    line=dict(color=ACCENT, width=2.5),
    marker=dict(size=10, color=[SUCCESS if v>1 else TEXT_MUTED for v in ev]),
    name="Autovalor"
), row=1, col=1)
fig_scree.add_hline(y=1, line_dash="dash", line_color=WARNING,
                    annotation_text="Kaiser=1", row=1, col=1)

# Varianza
fig_scree.add_trace(go.Bar(
    x=x_ax, y=var_exp,
    marker_color=[ACCENT if v > 1 else TEXT_MUTED for v in ev],
    name="% Varianza", text=[f"{v:.1f}%" for v in var_exp],
    textposition="outside", opacity=0.8
), row=1, col=2)
fig_scree.add_trace(go.Scatter(
    x=x_ax, y=var_cum, mode="lines+markers",
    line=dict(color=SUCCESS, width=2), marker=dict(size=7),
    name="% Acumulado"
), row=1, col=2)
fig_scree.add_hline(y=70, line_dash="dot", line_color=WARNING,
                    annotation_text="70%", row=1, col=2)

fig_scree.update_layout(height=420, **LAYOUT)
st.plotly_chart(fig_scree, use_container_width=True)

insight_box(
    f"Se retienen **{n_use} factores** (Kaiser: autovalor > 1). "
    f"Varianza explicada acumulada: **{var_cum[n_use-1]:.1f}%**",
    "success" if var_cum[n_use-1] >= 60 else "warning"
)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 3 — VARIANZA TOTAL EXPLICADA (tabla SPSS)
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 3. Varianza Total Explicada")

full_var_df = pd.DataFrame({
    "Factor": [f"F{i+1}" for i in range(len(ev))],
    "Autovalor": ev.round(4),
    "% Varianza": var_exp.round(2),
    "% Acumulado": var_cum.round(2),
    "Retenido": ["✅" if i < n_use else "" for i in range(len(ev))],
})
st.dataframe(full_var_df, use_container_width=True)
st.dataframe(res["var_df"].rename(columns={
    "SS Cargas":"SS Cargas (rot.)", "% Varianza":"% Var. (rot.)", "% Acumulado":"% Acum. (rot.)"
}), use_container_width=True)

st.divider()

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 4 — MATRIZ DE CARGAS (heatmap interactivo)
# ════════════════════════════════════════════════════════════════════════════
st.markdown(f"### 4. Cargas Factoriales — Rotación Varimax (umbral |carga| ≥ {threshold})")

col_left, col_right = st.columns([3, 2])
with col_left:
    # Heatmap con highlight de cargas significativas
    load_vals = loadings_df.values
    annot = [[f"{v:.3f}" if abs(v) >= threshold else "·"
              for v in row] for row in load_vals]

    fig_load = go.Figure(go.Heatmap(
        z=load_vals,
        x=loadings_df.columns.tolist(),
        y=loadings_df.index.tolist(),
        colorscale=[[0, DANGER], [0.5, CARD_BG], [1, ACCENT]],
        zmin=-1, zmax=1,
        text=annot, texttemplate="%{text}", textfont={"size": 10},
        hoverongaps=False,
    ))
    fig_load.update_layout(
        title=f"Cargas Factoriales Varimax ({n_use} factores)",
        height=max(350, len(sel_vars)*40), **LAYOUT
    )
    st.plotly_chart(fig_load, use_container_width=True)

with col_right:
    # Tabla con highlight
    styled = loadings_df.style.background_gradient(
        cmap="RdBu_r", vmin=-1, vmax=1, axis=None
    ).format("{:.3f}")
    st.dataframe(loadings_df, use_container_width=True, height=350)
    insight_box(f"Cargas |≥ {threshold}| se resaltan como significativas. "
                "Método: PCA + rotación Varimax.", "info")

st.divider()

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 5 — COMUNALIDADES
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 5. Comunalidades (h²)")

comm_vals = res["comm_df"]["Comunalidad"].values
colors_c  = [SUCCESS if v >= 0.70 else WARNING if v >= 0.50 else DANGER for v in comm_vals]

fig_comm = go.Figure(go.Bar(
    x=comm_vals, y=sel_vars, orientation="h",
    marker_color=colors_c,
    text=[f"{v:.3f}" for v in comm_vals], textposition="outside",
))
fig_comm.add_vline(x=0.70, line_dash="dash", line_color=SUCCESS,
                   annotation_text="Alta (0.70)")
fig_comm.add_vline(x=0.50, line_dash="dash", line_color=WARNING,
                   annotation_text="Mínima (0.50)")
fig_comm.update_layout(
    title="Comunalidades — Varianza explicada por el modelo factorial",
    **LAYOUT
)
fig_comm.update_xaxes(range=[0, 1.1])
st.plotly_chart(fig_comm, use_container_width=True)

low_comm = res["comm_df"][res["comm_df"]["Comunalidad"] < 0.50]["Variable"].tolist()
if low_comm:
    insight_box(f"Variables con h² < 0.50 (considerar eliminar): **{', '.join(low_comm)}**", "warning")
else:
    insight_box("Todas las variables tienen comunalidades ≥ 0.50. Buena representación.", "success")

st.divider()

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 6 — BIPLOT (Factor 1 × Factor 2)
# ════════════════════════════════════════════════════════════════════════════
if n_use >= 2:
    st.markdown("### 6. Biplot Factorial (F1 × F2)")

    load_rot = res["load_rot"]
    f1 = load_rot[:, 0]
    f2 = load_rot[:, 1]

    fig_bi = go.Figure()
    # Círculo de correlación
    theta_c = np.linspace(0, 2*np.pi, 200)
    fig_bi.add_trace(go.Scatter(
        x=np.cos(theta_c), y=np.sin(theta_c),
        mode="lines", line=dict(color=BORDER, width=1, dash="dot"),
        name="Círculo unitario", showlegend=False
    ))
    # Líneas guía
    fig_bi.add_hline(y=0, line_color=BORDER, line_width=1)
    fig_bi.add_vline(x=0, line_color=BORDER, line_width=1)
    # Vectores
    for i, var in enumerate(sel_vars):
        fig_bi.add_annotation(
            x=f1[i], y=f2[i], ax=0, ay=0,
            xref="x", yref="y", axref="x", ayref="y",
            arrowhead=3, arrowwidth=2,
            arrowcolor=PLOTLY_COLORS[i % len(PLOTLY_COLORS)],
        )
        fig_bi.add_trace(go.Scatter(
            x=[f1[i]*1.08], y=[f2[i]*1.08],
            mode="text", text=[var],
            textfont=dict(size=10, color=PLOTLY_COLORS[i % len(PLOTLY_COLORS)]),
            showlegend=False
        ))
    # Puntos
    fig_bi.add_trace(go.Scatter(
        x=f1, y=f2, mode="markers",
        marker=dict(size=8, color=PLOTLY_COLORS[:len(sel_vars)], opacity=0.9),
        text=sel_vars, name="Variables"
    ))
    fig_bi.update_layout(
        title=f"Biplot Factorial — F1 ({var_exp[0]:.1f}%) × F2 ({var_exp[1]:.1f}%)",
        height=550, **LAYOUT
    )
    fig_bi.update_xaxes(range=[-1.35, 1.35], title=f"Factor 1 ({var_exp[0]:.1f}% var.)")
    fig_bi.update_yaxes(range=[-1.35, 1.35], title=f"Factor 2 ({var_exp[1]:.1f}% var.)")
    st.plotly_chart(fig_bi, use_container_width=True)
    st.divider()

# ════════════════════════════════════════════════════════════════════════════
#  SECCIÓN 7 — INTERPRETACIÓN Y CONCLUSIÓN
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 7. Interpretación de Factores")

load_abs = loadings_df.abs()
for j, fcol in enumerate(loadings_df.columns):
    top3 = load_abs[fcol].nlargest(3)
    lines = []
    for var, val in top3.items():
        sign = "+" if loadings_df.loc[var, fcol] > 0 else "−"
        lines.append(f"{sign} **{var}** (carga={loadings_df.loc[var, fcol]:.3f})")
    insight_box(
        f"**{fcol}** — top variables: " + " | ".join(lines),
        "info"
    )

st.divider()

# Conclusión tipo tesis
kmo_interp = interpretar_kmo(kmo_val)
p_str = "< 0.001" if p_bart < 0.001 else f"= {p_bart:.4f}"
var_total = float(res["var_acum_all"][n_use-1])
df_bart = len(sel_vars)*(len(sel_vars)-1)//2

st.markdown(f"""
> **Conclusión:**
> Se aplicó Análisis Factorial Exploratorio mediante PCA y rotación Varimax.
> La adecuación muestral fue **{kmo_interp.lower()}** (KMO = {kmo_val:.4f}).
> La prueba de Bartlett resultó estadísticamente significativa
> (χ²({df_bart}) = {chi2:.2f}, p {p_str}).
> Se identificaron **{n_use} factores** que explicaron el **{var_total:.1f}%** de la varianza total.
""")

st.divider()

# ── Exportar ──────────────────────────────────────────────────────────────
st.markdown("### ⬇️ Exportar resultados")
cc1, cc2, cc3 = st.columns(3)
with cc1:
    st.download_button("Cargas factoriales (.csv)",
                       loadings_df.to_csv().encode("utf-8"),
                       "cargas_factoriales.csv", "text/csv")
with cc2:
    st.download_button("Comunalidades (.csv)",
                       res["comm_df"].to_csv(index=False).encode("utf-8"),
                       "comunalidades.csv", "text/csv")
with cc3:
    st.download_button("Varianza explicada (.csv)",
                       res["var_df"].to_csv(index=False).encode("utf-8"),
                       "varianza_factorial.csv", "text/csv")
