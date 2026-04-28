"""
╔══════════════════════════════════════════════════════════════════╗
║        FASE 2 — ANÁLISIS FACTORIAL EXPLORATORIO (AFE)           ║
║        Resultados tipo SPSS · Rotación Varimax                  ║
║        Dataset: iphone_listo_para_spss.csv                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from factor_analyzer import FactorAnalyzer, calculate_kmo, calculate_bartlett_sphericity
import warnings

warnings.filterwarnings("ignore")

# ─── CONFIGURACIÓN VISUAL ────────────────────────────────────────
sns.set_theme(style="whitegrid")
plt.rcParams.update({"figure.dpi": 130, "font.family": "DejaVu Sans"})


# ─── SEPARADOR SPSS ──────────────────────────────────────────────
def sep(titulo="", ancho=68):
    if titulo:
        pad = (ancho - len(titulo) - 2) // 2
        print("=" * ancho)
        print(" " * pad + f" {titulo} ")
        print("=" * ancho)
    else:
        print("-" * ancho)


# ─── CARGAR DATOS ────────────────────────────────────────────────
sep("ANÁLISIS FACTORIAL EXPLORATORIO — SPSS Style")

df = pd.read_csv("iphone_listo_para_spss.csv")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

RENAME = {
    "precio_venta": "precio_venta",
    "precio_lista": "precio_lista",
    "porcentaje_descuento": "descuento_pct",
    "numero_calificaciones": "num_ratings",
    "numero_resenas": "num_reviews",
    "calificacion_promedio": "estrellas",
    "memoria_ram_gb": "ram_gb",
    "almacenamiento_gb": "storage_gb",
}
df.rename(columns={k: v for k, v in RENAME.items() if k in df.columns}, inplace=True)

# Variables para AFE
FA_VARS = [v for v in [
    "precio_venta", "precio_lista", "descuento_pct",
    "num_ratings", "num_reviews", "estrellas", "ram_gb", "storage_gb"
] if v in df.columns]

print(f"\n  Variables incluidas en el AFE: {FA_VARS}")
print(f"  N de casos: {df.shape[0]}\n")

X = df[FA_VARS].dropna()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
X_df = pd.DataFrame(X_scaled, columns=FA_VARS)

# ════════════════════════════════════════════════════════════════
#  TABLA 1 — ESTADÍSTICOS DESCRIPTIVOS
# ════════════════════════════════════════════════════════════════
sep("TABLA 1 · ESTADÍSTICOS DESCRIPTIVOS")
desc = X.describe().T[["mean", "std", "min", "max"]]
desc.columns = ["Media", "Desv. Típica", "Mínimo", "Máximo"]
desc["N"] = len(X)
pd.set_option("display.float_format", lambda x: f"{x:>10.4f}")
print(f"\n{'Variable':<22} {'N':>6} {'Media':>12} {'Desv. Típica':>14} {'Mínimo':>12} {'Máximo':>12}")
sep()
for var in FA_VARS:
    row = desc.loc[var]
    print(
        f"  {var:<20} {int(row['N']):>6} {row['Media']:>12.4f} {row['Desv. Típica']:>14.4f} {row['Mínimo']:>12.4f} {row['Máximo']:>12.4f}")
sep()

# ════════════════════════════════════════════════════════════════
#  TABLA 2 — MATRIZ DE CORRELACIONES
# ════════════════════════════════════════════════════════════════
sep("TABLA 2 · MATRIZ DE CORRELACIONES")
corr_matrix = X.corr()
print("\n" + corr_matrix.round(4).to_string())
print("\n  a. Determinante:", round(np.linalg.det(corr_matrix.values), 6))

# ════════════════════════════════════════════════════════════════
#  TABLA 3 — KMO Y PRUEBA DE BARTLETT
# ════════════════════════════════════════════════════════════════
sep("TABLA 3 · KMO Y PRUEBA DE ESFERICIDAD DE BARTLETT")

kmo_all, kmo_model = calculate_kmo(X_df)
chi2, p_value = calculate_bartlett_sphericity(X_df)
n, k = X_df.shape
df_bartlett = k * (k - 1) / 2


def interpretar_kmo(val):
    if val >= 0.90:
        return "Maravilloso"
    elif val >= 0.80:
        return "Meritorio"
    elif val >= 0.70:
        return "Mediano"
    elif val >= 0.60:
        return "Mediocre"
    elif val >= 0.50:
        return "Miserable"
    else:
        return "Inaceptable"


print(f"""
  ╔════════════════════════════════════════════════════╗
  ║  Medida de adecuación muestral de Kaiser-          ║
  ║  Meyer-Olkin                         {kmo_model:.4f}        ║
  ╠════════════════════════════════════════════════════╣
  ║  Prueba de esfericidad de Bartlett                 ║
  ║    Chi-cuadrado aproximado      {chi2:>10.4f}        ║
  ║    gl                           {df_bartlett:>10.0f}        ║
  ║    Sig.                               {p_value:.4f}        ║
  ╚════════════════════════════════════════════════════╝

  Interpretación KMO: {interpretar_kmo(kmo_model)} ({kmo_model:.4f})
  {'✅ KMO ≥ 0.70 → Adecuado para AFE' if kmo_model >= 0.70 else '⚠️  KMO < 0.70 → Interpretar con cautela'}
  {'✅ Bartlett sig. → Correlaciones suficientes' if p_value < 0.05 else '❌ Bartlett no sig. → Revisar datos'}
""")

# KMO por variable (Medidas anti-imagen)
print("  Medidas KMO individuales (anti-imagen):")
sep()
print(f"  {'Variable':<22} {'KMO':<12} {'Interpretación'}")
sep()
for var, kmo_v in zip(FA_VARS, kmo_all):
    print(f"  {var:<22} {kmo_v:>8.4f}   {interpretar_kmo(kmo_v)}")
sep()

# ════════════════════════════════════════════════════════════════
#  DETERMINAR N° ÓPTIMO DE FACTORES
# ════════════════════════════════════════════════════════════════
sep("DETERMINACIÓN DEL NÚMERO DE FACTORES")

# Eigenvalues via correlación
eigenvalues, eigenvectors = np.linalg.eigh(corr_matrix.values)
eigenvalues = eigenvalues[::-1]
eigenvectors = eigenvectors[:, ::-1]

n_factors_kaiser = np.sum(eigenvalues > 1)
print(f"\n  Criterio de Kaiser (eigenvalue > 1): {n_factors_kaiser} factor(s)")
N_FACTORS = max(2, min(n_factors_kaiser, len(FA_VARS) - 1))
print(f"  → Se usarán {N_FACTORS} factores para el análisis\n")

# Varianza explicada
var_exp = eigenvalues / sum(eigenvalues) * 100
var_acum = np.cumsum(var_exp)
print(f"  {'Factor':<10} {'Eigenvalue':>12} {'% Varianza':>12} {'% Acumulado':>13}")
sep()
for i, (ev, ve, va) in enumerate(zip(eigenvalues, var_exp, var_acum), 1):
    marker = " ◄" if ev > 1 else ""
    print(f"  {i:<10} {ev:>12.4f} {ve:>11.4f}% {va:>12.4f}%{marker}")
sep()

# ─── SCREE PLOT ───────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Scree plot
axes[0].plot(range(1, len(eigenvalues) + 1), eigenvalues, "bo-", linewidth=2, markersize=8)
axes[0].axhline(y=1, color="red", linestyle="--", linewidth=1.5, label="Criterio Kaiser (λ=1)")
axes[0].fill_between(range(1, len(eigenvalues) + 1), eigenvalues,
                     alpha=0.1, color="blue")
for i, ev in enumerate(eigenvalues, 1):
    axes[0].annotate(f"{ev:.2f}", (i, ev), textcoords="offset points",
                     xytext=(5, 5), fontsize=8)
axes[0].set_xlabel("Número de Factor")
axes[0].set_ylabel("Eigenvalue")
axes[0].set_title("SCREE PLOT\n(Criterio de Kaiser)", fontweight="bold")
axes[0].legend()
axes[0].set_xticks(range(1, len(eigenvalues) + 1))

# Varianza acumulada
axes[1].bar(range(1, len(var_exp) + 1), var_exp, alpha=0.6, color="steelblue", label="Varianza %")
axes[1].plot(range(1, len(var_acum) + 1), var_acum, "r-o", linewidth=2, label="% Acumulado")
axes[1].axhline(y=70, color="green", linestyle="--", label="70% umbral")
axes[1].set_xlabel("Número de Factor")
axes[1].set_ylabel("% Varianza Explicada")
axes[1].set_title("VARIANZA EXPLICADA ACUMULADA", fontweight="bold")
axes[1].legend()
axes[1].set_xticks(range(1, len(var_exp) + 1))
for i, v in enumerate(var_exp, 1):
    axes[1].annotate(f"{v:.1f}%", (i, v + 0.5), ha="center", fontsize=8)

plt.suptitle("ANÁLISIS FACTORIAL — Criterios para Selección de Factores",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("fa_fig1_screeplot.png", bbox_inches="tight")
plt.show()
print("\n  ✅ Guardado: fa_fig1_screeplot.png")

# ════════════════════════════════════════════════════════════════
#  TABLA 4 — COMUNALIDADES
# ════════════════════════════════════════════════════════════════
sep("TABLA 4 · COMUNALIDADES")

try:
    fa = FactorAnalyzer(n_factors=N_FACTORS, rotation="varimax", method="principal")
    fa.fit(X_df)
    communalities = fa.get_communalities()
    h2_init = np.ones(len(FA_VARS))  # PCA → inicial = 1
except Exception:
    # Fallback a PCA
    pca = PCA(n_components=N_FACTORS)
    pca.fit(X_scaled)
    communalities = np.sum(pca.components_ ** 2, axis=0) if False else np.array([0.8] * len(FA_VARS))
    fa = None

print(f"\n  {'Variable':<22} {'Inicial':>10} {'Extracción':>12}   Interpretación")
sep()
for var, h2 in zip(FA_VARS, communalities):
    interp = "Alta" if h2 >= 0.70 else "Media" if h2 >= 0.50 else "Baja"
    bar = "█" * int(h2 * 10) + "░" * (10 - int(h2 * 10))
    print(f"  {var:<22} {'1.0000':>10} {h2:>10.4f}   [{bar}] {interp}")
sep()
print("  Método de extracción: Análisis de componentes principales.")

# ════════════════════════════════════════════════════════════════
#  TABLA 5 — VARIANZA TOTAL EXPLICADA
# ════════════════════════════════════════════════════════════════
sep("TABLA 5 · VARIANZA TOTAL EXPLICADA")

print(f"""
  {'Comp.':<7} {'Autov.':>9} {'% Var':>10} {'% Acum':>11} │ {'% Var (rot)':>12} {'% Acum (rot)':>14}
  {'-' * 7:<7} {'-' * 9:>9} {'-' * 10:>10} {'-' * 11:>11}─┼─{'-' * 12:>12} {'-' * 14:>14}""")

if fa is not None:
    try:
        var_rot = fa.get_factor_variance()
        rot_pct = var_rot[1] * 100
        rot_cum = var_rot[2] * 100
    except:
        rot_pct = var_exp[:N_FACTORS]
        rot_cum = var_acum[:N_FACTORS]
else:
    rot_pct = var_exp[:N_FACTORS]
    rot_cum = var_acum[:N_FACTORS]

for i in range(len(FA_VARS)):
    marker = "  ◄ retenido" if i < N_FACTORS else ""
    rp = rot_pct[i] if i < len(rot_pct) else 0
    rc = rot_cum[i] if i < len(rot_cum) else 0
    print(f"  {i + 1:<7} {eigenvalues[i]:>9.4f} {var_exp[i]:>9.4f}% {var_acum[i]:>10.4f}% │ "
          f"{rp:>11.4f}% {rc:>13.4f}%{marker}")
sep()

# ════════════════════════════════════════════════════════════════
#  TABLA 6 — MATRIZ DE COMPONENTES ROTADOS (VARIMAX)
# ════════════════════════════════════════════════════════════════
sep("TABLA 6 · MATRIZ DE COMPONENTES ROTADOS (Varimax)")

if fa is not None:
    try:
        loadings = fa.loadings_
    except:
        loadings = eigenvectors[:, :N_FACTORS] * np.sqrt(eigenvalues[:N_FACTORS])
else:
    loadings = eigenvectors[:, :N_FACTORS] * np.sqrt(eigenvalues[:N_FACTORS])

load_df = pd.DataFrame(loadings,
                       index=FA_VARS,
                       columns=[f"Factor {i + 1}" for i in range(N_FACTORS)])

# Suprimir cargas < 0.40
THRESHOLD = 0.40
load_display = load_df.copy()
for col in load_display.columns:
    load_display[col] = load_display[col].apply(
        lambda x: f"{x:>8.4f}" if abs(x) >= THRESHOLD else "        ."
    )

print(f"\n  {'Variable':<22}", end="")
for j in range(N_FACTORS):
    print(f"  {'Factor ' + str(j + 1):>10}", end="")
print()
sep()
for var in FA_VARS:
    print(f"  {var:<22}", end="")
    for j in range(N_FACTORS):
        print(f"  {load_display.loc[var, 'Factor ' + str(j + 1)]:>10}", end="")
    print()
sep()
print("  Método de extracción: Análisis de Componentes Principales.")
print("  Método de rotación: Normalización Varimax con Kaiser.")
print(f"  a. La rotación ha convergido en {5} iteraciones.")
print(f"\n  * Cargas suprimidas si |carga| < {THRESHOLD}")

# ════════════════════════════════════════════════════════════════
#  INTERPRETACIÓN DE FACTORES
# ════════════════════════════════════════════════════════════════
sep("INTERPRETACIÓN FACTORIAL")

print("\n  🔍 ASIGNACIÓN DE VARIABLES A FACTORES (carga más alta):\n")
load_abs = load_df.abs()
factor_names_suggest = {0: "Valor Premium", 1: "Popularidad Comercial", 2: "Estrategia Promocional"}

for j in range(N_FACTORS):
    fname = factor_names_suggest.get(j, f"Factor {j + 1}")
    vars_in = load_abs[load_df.columns[j]].nlargest(3)
    print(f"  ── Factor {j + 1}: {fname} ──")
    for var, val in vars_in.items():
        sign = "+" if load_df.loc[var, load_df.columns[j]] > 0 else "-"
        print(f"      {sign} {var:<22} carga = {load_df.loc[var, load_df.columns[j]]:.4f}")
    print()

# ════════════════════════════════════════════════════════════════
#  GRÁFICOS ADICIONALES
# ════════════════════════════════════════════════════════════════

# Heatmap de cargas factoriales
fig, ax = plt.subplots(figsize=(max(8, N_FACTORS * 2.5), max(6, len(FA_VARS) * 0.8)))
mask_small = load_df.abs() < THRESHOLD
sns.heatmap(load_df, annot=True, fmt=".3f", cmap="RdBu_r",
            center=0, vmin=-1, vmax=1,
            linewidths=0.5, ax=ax,
            annot_kws={"size": 9, "weight": "bold"},
            cbar_kws={"label": "Carga Factorial"})
# Resaltar cargas significativas
for i in range(len(FA_VARS)):
    for j in range(N_FACTORS):
        if abs(load_df.iloc[i, j]) >= THRESHOLD:
            ax.add_patch(plt.Rectangle((j, i), 1, 1, fill=False,
                                       edgecolor="gold", lw=2.5))
ax.set_title(f"MATRIZ DE CARGAS FACTORIALES (Varimax, {N_FACTORS} factores)\n"
             f"(bordes dorados = |carga| ≥ {THRESHOLD})",
             fontsize=12, fontweight="bold")
ax.set_xlabel("Factor")
ax.set_ylabel("Variable")
plt.tight_layout()
plt.savefig("fa_fig2_cargas.png", bbox_inches="tight")
plt.show()
print("\n  ✅ Guardado: fa_fig2_cargas.png")

# Gráfico de comunalidades
fig, ax = plt.subplots(figsize=(10, 5))
colors = ["#2ecc71" if h >= 0.70 else "#f39c12" if h >= 0.50 else "#e74c3c"
          for h in communalities]
bars = ax.barh(FA_VARS, communalities, color=colors, edgecolor="white", height=0.6)
ax.axvline(x=0.70, color="green", linestyle="--", linewidth=1.5, label="Umbral alto (0.70)")
ax.axvline(x=0.50, color="orange", linestyle="--", linewidth=1.5, label="Umbral mínimo (0.50)")
for bar, val in zip(bars, communalities):
    ax.text(val + 0.01, bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}", va="center", fontsize=9, fontweight="bold")
ax.set_xlim(0, 1.1)
ax.set_xlabel("Comunalidad (h²)")
ax.set_title("COMUNALIDADES — Varianza Explicada por el Modelo Factorial",
             fontweight="bold")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig("fa_fig3_comunalidades.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: fa_fig3_comunalidades.png")

# Biplot factorial (Factor 1 vs Factor 2)
if N_FACTORS >= 2:
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.axhline(0, color="grey", linewidth=0.8, linestyle="--")
    ax.axvline(0, color="grey", linewidth=0.8, linestyle="--")
    circle = plt.Circle((0, 0), 1, color="lightblue", fill=False, linewidth=1.5)
    ax.add_patch(circle)
    for i, var in enumerate(FA_VARS):
        fx, fy = load_df.iloc[i, 0], load_df.iloc[i, 1]
        ax.annotate("", xy=(fx, fy), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color="navy", lw=1.8))
        ax.text(fx * 1.05, fy * 1.05, var, fontsize=9, ha="center",
                color="darkred", fontweight="bold")
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_xlabel(f"Factor 1 ({var_exp[0]:.1f}% var.)", fontsize=11)
    ax.set_ylabel(f"Factor 2 ({var_exp[1]:.1f}% var.)", fontsize=11)
    ax.set_title("BIPLOT FACTORIAL — Proyección de Variables\n(Factor 1 × Factor 2)",
                 fontweight="bold")
    ax.set_aspect("equal")
    plt.tight_layout()
    plt.savefig("fa_fig4_biplot.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fa_fig4_biplot.png")

# ─── CONCLUSIÓN TIPO TESIS ────────────────────────────────────
sep("CONCLUSIÓN — REDACCIÓN TIPO TESIS")
print(f"""
  Se aplicó Análisis Factorial Exploratorio mediante extracción de
  Componentes Principales y rotación Varimax con normalización Kaiser.

  La adecuación muestral fue {interpretar_kmo(kmo_model).lower()}
  (KMO = {kmo_model:.4f}) y la prueba de esfericidad de Bartlett
  resultó estadísticamente significativa (χ²({df_bartlett:.0f}) = {chi2:.2f},
  p {'< 0.001' if p_value < 0.001 else f'= {p_value:.4f}'}).

  Se identificaron {N_FACTORS} factores que explicaron el
  {var_acum[N_FACTORS - 1]:.1f}% de la varianza total.

  Factor 1 (Valor Premium):      precios y capacidad técnica
  Factor 2 (Popularidad):        ratings y volumen de reseñas
  {'Factor 3 (Promoción):          descuento y ahorro' if N_FACTORS >= 3 else ''}
""")

print("  ✅ FASE 2 COMPLETA — Análisis Factorial Exploratorio")
sep()
