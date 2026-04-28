"""
╔══════════════════════════════════════════════════════════════════╗
║        FASE 1 — ANÁLISIS EXPLORATORIO DE DATOS (EDA)            ║
║        Univariado · Bivariado · Multivariado                     ║
║        Dataset: iphone_listo_para_spss.csv                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

# ─── CONFIGURACIÓN VISUAL ────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "figure.dpi": 130,
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
})
COLORS = sns.color_palette("Set2", 10)

# ─── CARGAR DATOS ────────────────────────────────────────────────
print("=" * 65)
print("  CARGANDO DATOS: iphone_listo_para_spss.csv")
print("=" * 65)

df = pd.read_csv("iphone_listo_para_spss.csv")

# Normalizar nombres de columnas
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Mapear columnas esperadas (flexible)
RENAME = {
    "precio_venta":              "precio_venta",
    "precio_lista":              "precio_lista",
    "porcentaje_descuento":      "descuento_pct",
    "numero_calificaciones":     "num_ratings",
    "numero_resenas":            "num_reviews",
    "calificacion_promedio":     "estrellas",
    "memoria_ram_gb":            "ram_gb",
    "almacenamiento_gb":         "storage_gb",
    "indice_popularidad":        "pop_index",
    "ahorro_absoluto":           "ahorro",
    "indice_valor_calidad":      "valor_calidad",
    "tiene_descuento":           "tiene_descuento",
    "familia_modelo":            "modelo",
    "segmento_precio":           "segmento",
    "generacion_iphone":         "generacion",
    "color_producto":            "color",
    "nombre_producto":           "nombre",
}
df.rename(columns={k: v for k, v in RENAME.items() if k in df.columns}, inplace=True)

# Variables numéricas de análisis
NUM_VARS = [c for c in [
    "precio_venta", "precio_lista", "descuento_pct",
    "num_ratings", "num_reviews", "estrellas",
    "ram_gb", "storage_gb", "pop_index", "ahorro", "valor_calidad"
] if c in df.columns]

CAT_VARS = [c for c in ["modelo", "segmento", "generacion", "color"] if c in df.columns]

print(f"\n  Filas     : {df.shape[0]}")
print(f"  Columnas  : {df.shape[1]}")
print(f"  Num. vars : {NUM_VARS}")
print(f"  Cat. vars : {CAT_VARS}")


# ════════════════════════════════════════════════════════════════
#  SECCIÓN 1 — RESUMEN ESTADÍSTICO
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("  SECCIÓN 1 · ESTADÍSTICOS DESCRIPTIVOS")
print("=" * 65)

desc = df[NUM_VARS].describe().T
desc["CV%"] = (desc["std"] / desc["mean"] * 100).round(2)
desc["asimetría"] = df[NUM_VARS].skew().round(4)
desc["curtosis"] = df[NUM_VARS].kurt().round(4)
pd.set_option("display.float_format", lambda x: f"{x:,.3f}")
pd.set_option("display.max_columns", 15)
pd.set_option("display.width", 140)
print(desc)

print("\n  Valores nulos por columna:")
print(df.isnull().sum()[df.isnull().sum() > 0] if df.isnull().sum().sum() > 0 else "  ✅ Sin valores nulos")


# ════════════════════════════════════════════════════════════════
#  SECCIÓN 2 — ANÁLISIS UNIVARIADO
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("  SECCIÓN 2 · ANÁLISIS UNIVARIADO")
print("=" * 65)

n = len(NUM_VARS)
cols = 3
rows = (n + cols - 1) // cols

# 2A — Histogramas + KDE
fig, axes = plt.subplots(rows, cols, figsize=(16, rows * 4))
axes = axes.flatten()
for i, var in enumerate(NUM_VARS):
    ax = axes[i]
    data = df[var].dropna()
    ax.hist(data, bins=25, color=COLORS[i % len(COLORS)], alpha=0.7, edgecolor="white")
    ax2 = ax.twinx()
    data.plot.kde(ax=ax2, color="black", linewidth=2)
    ax2.set_ylabel("KDE", fontsize=8)
    ax.set_title(f"Distribución: {var}", fontweight="bold")
    ax.set_xlabel(var)
    ax.set_ylabel("Frecuencia")
    skew_val = data.skew()
    ax.annotate(f"Asim: {skew_val:.2f}", xy=(0.72, 0.88), xycoords="axes fraction",
                fontsize=8, bbox=dict(boxstyle="round,pad=0.3", fc="lightyellow", alpha=0.8))
for j in range(i + 1, len(axes)):
    axes[j].set_visible(False)
plt.suptitle("HISTOGRAMAS + KDE — Variables Numéricas", fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("fig1_histogramas.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: fig1_histogramas.png")

# 2B — Boxplots
fig, axes = plt.subplots(rows, cols, figsize=(16, rows * 4))
axes = axes.flatten()
for i, var in enumerate(NUM_VARS):
    ax = axes[i]
    bp = ax.boxplot(df[var].dropna(), patch_artist=True, notch=True,
                    medianprops=dict(color="red", linewidth=2))
    bp["boxes"][0].set_facecolor(COLORS[i % len(COLORS)])
    bp["boxes"][0].set_alpha(0.7)
    ax.set_title(f"Boxplot: {var}", fontweight="bold")
    ax.set_ylabel(var)
    q1, q3 = df[var].quantile(0.25), df[var].quantile(0.75)
    iqr = q3 - q1
    outliers = df[(df[var] < q1 - 1.5 * iqr) | (df[var] > q3 + 1.5 * iqr)]
    ax.annotate(f"Outliers: {len(outliers)}", xy=(0.62, 0.92), xycoords="axes fraction",
                fontsize=8, bbox=dict(boxstyle="round,pad=0.3", fc="lightcoral", alpha=0.8))
for j in range(i + 1, len(axes)):
    axes[j].set_visible(False)
plt.suptitle("BOXPLOTS — Detección de Outliers", fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("fig2_boxplots.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: fig2_boxplots.png")

# 2C — Violin plots por segmento
if "segmento" in df.columns and "precio_venta" in df.columns:
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    sns.violinplot(data=df, x="segmento", y="precio_venta", palette="Set2", ax=axes[0])
    axes[0].set_title("Precio Venta por Segmento", fontweight="bold")
    axes[0].set_xlabel("Segmento")
    axes[0].set_ylabel("Precio Venta")
    axes[0].tick_params(axis="x", rotation=15)

    if "num_ratings" in df.columns:
        sns.violinplot(data=df, x="segmento", y="num_ratings", palette="Set3", ax=axes[1])
        axes[1].set_title("N° Ratings por Segmento", fontweight="bold")
        axes[1].set_xlabel("Segmento")
        axes[1].set_ylabel("N° Ratings")
        axes[1].tick_params(axis="x", rotation=15)

    plt.suptitle("VIOLIN PLOTS — Distribución por Segmento", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig("fig3_violin_segmento.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig3_violin_segmento.png")

# 2D — Frecuencias variables categóricas
for cat in CAT_VARS:
    vc = df[cat].value_counts()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    # Barras
    vc.plot(kind="bar", ax=axes[0], color=sns.color_palette("Set2", len(vc)), edgecolor="white")
    axes[0].set_title(f"Frecuencia: {cat}", fontweight="bold")
    axes[0].set_xlabel(cat)
    axes[0].set_ylabel("Conteo")
    axes[0].tick_params(axis="x", rotation=30)
    for p in axes[0].patches:
        axes[0].annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2, p.get_height()),
                         ha="center", va="bottom", fontsize=8)
    # Pie
    axes[1].pie(vc, labels=vc.index, autopct="%1.1f%%",
                colors=sns.color_palette("Set2", len(vc)), startangle=90)
    axes[1].set_title(f"Distribución %: {cat}", fontweight="bold")
    plt.tight_layout()
    fname = f"fig4_categ_{cat}.png"
    plt.savefig(fname, bbox_inches="tight")
    plt.show()
    print(f"  ✅ Guardado: {fname}")

# 2E — QQ Plots normalidad
fig, axes = plt.subplots(rows, cols, figsize=(16, rows * 4))
axes = axes.flatten()
for i, var in enumerate(NUM_VARS):
    ax = axes[i]
    data = df[var].dropna()
    stats.probplot(data, dist="norm", plot=ax)
    ax.set_title(f"Q-Q Plot: {var}", fontweight="bold")
    stat, p = stats.shapiro(data[:50] if len(data) > 50 else data)
    ax.annotate(f"Shapiro p={p:.4f}", xy=(0.05, 0.9), xycoords="axes fraction",
                fontsize=8, bbox=dict(boxstyle="round,pad=0.3",
                fc="lightgreen" if p > 0.05 else "lightcoral", alpha=0.8))
for j in range(i + 1, len(axes)):
    axes[j].set_visible(False)
plt.suptitle("Q-Q PLOTS — Test de Normalidad (Shapiro-Wilk)", fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("fig5_qqplots.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: fig5_qqplots.png")


# ════════════════════════════════════════════════════════════════
#  SECCIÓN 3 — ANÁLISIS BIVARIADO
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("  SECCIÓN 3 · ANÁLISIS BIVARIADO")
print("=" * 65)

# 3A — Matriz de correlación
corr = df[NUM_VARS].corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
fig, ax = plt.subplots(figsize=(12, 9))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, square=True, linewidths=0.5, ax=ax,
            annot_kws={"size": 8}, cbar_kws={"shrink": 0.8})
ax.set_title("MATRIZ DE CORRELACIÓN DE PEARSON", fontsize=14, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig("fig6_correlacion.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: fig6_correlacion.png")

# Correlaciones significativas
print("\n  Top correlaciones absolutas:")
corr_pairs = corr.abs().unstack().sort_values(ascending=False)
corr_pairs = corr_pairs[corr_pairs < 1].drop_duplicates()
print(corr_pairs.head(10).to_string())

# 3B — Scatter plots clave
key_pairs = []
if "precio_venta" in df.columns and "num_ratings" in df.columns:
    key_pairs.append(("precio_venta", "num_ratings"))
if "descuento_pct" in df.columns and "num_reviews" in df.columns:
    key_pairs.append(("descuento_pct", "num_reviews"))
if "precio_venta" in df.columns and "estrellas" in df.columns:
    key_pairs.append(("precio_venta", "estrellas"))
if "ram_gb" in df.columns and "precio_venta" in df.columns:
    key_pairs.append(("ram_gb", "precio_venta"))

if key_pairs:
    fig, axes = plt.subplots(1, len(key_pairs), figsize=(5 * len(key_pairs), 5))
    if len(key_pairs) == 1:
        axes = [axes]
    for ax, (x, y) in zip(axes, key_pairs):
        hue_col = "segmento" if "segmento" in df.columns else None
        if hue_col:
            for seg, grp in df.groupby(hue_col):
                ax.scatter(grp[x], grp[y], label=seg, alpha=0.7, s=60)
            ax.legend(fontsize=8)
        else:
            ax.scatter(df[x], df[y], alpha=0.7, color=COLORS[0], s=60)
        m, b, r, p, _ = stats.linregress(df[x].dropna(), df[y].dropna())
        xr = np.linspace(df[x].min(), df[x].max(), 100)
        ax.plot(xr, m * xr + b, color="red", linewidth=1.8, linestyle="--")
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        ax.set_title(f"{x} vs {y}\n(r={r:.2f}, p={p:.4f})", fontweight="bold")
    plt.suptitle("SCATTER PLOTS — Relaciones Bivariadas Clave", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig("fig7_scatter_bivariado.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig7_scatter_bivariado.png")

# 3C — Barras agrupadas: precio medio por modelo
if "modelo" in df.columns and "precio_venta" in df.columns:
    resumen = df.groupby("modelo")["precio_venta"].agg(["mean", "median", "std"]).reset_index()
    resumen.columns = ["modelo", "media", "mediana", "std"]
    resumen = resumen.sort_values("media", ascending=False)

    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(resumen))
    w = 0.35
    bars1 = ax.bar(x - w / 2, resumen["media"], w, label="Media", color=COLORS[0], alpha=0.85)
    bars2 = ax.bar(x + w / 2, resumen["mediana"], w, label="Mediana", color=COLORS[1], alpha=0.85)
    ax.errorbar(x - w / 2, resumen["media"], yerr=resumen["std"],
                fmt="none", color="black", capsize=4, linewidth=1.2)
    ax.set_xticks(x)
    ax.set_xticklabels(resumen["modelo"], rotation=30, ha="right")
    ax.set_title("Precio Promedio / Mediana por Modelo (±SD)", fontweight="bold")
    ax.set_ylabel("Precio Venta")
    ax.legend()
    for bar in bars1:
        ax.annotate(f"{bar.get_height():,.0f}",
                    (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=7, rotation=45)
    plt.tight_layout()
    plt.savefig("fig8_precio_modelo.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig8_precio_modelo.png")

# 3D — Box comparativo: precio por segmento y generación
if "segmento" in df.columns and "generacion" in df.columns and "precio_venta" in df.columns:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    df.boxplot(column="precio_venta", by="segmento", ax=axes[0],
               patch_artist=True)
    axes[0].set_title("Precio por Segmento")
    axes[0].set_xlabel("Segmento")
    axes[0].set_ylabel("Precio")
    plt.sca(axes[0])
    plt.xticks(rotation=20)

    df.boxplot(column="precio_venta", by="generacion", ax=axes[1],
               patch_artist=True)
    axes[1].set_title("Precio por Generación")
    axes[1].set_xlabel("Generación")
    axes[1].set_ylabel("Precio")
    plt.sca(axes[1])
    plt.xticks(rotation=20)

    plt.suptitle("COMPARATIVO DE PRECIO por Segmento y Generación", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig("fig9_precio_grupo.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig9_precio_grupo.png")


# ════════════════════════════════════════════════════════════════
#  SECCIÓN 4 — ANÁLISIS MULTIVARIADO
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("  SECCIÓN 4 · ANÁLISIS MULTIVARIADO")
print("=" * 65)

# 4A — Pairplot completo
hue = "segmento" if "segmento" in df.columns else None
plot_vars = [v for v in ["precio_venta", "descuento_pct", "num_ratings", "estrellas", "ram_gb"] if v in df.columns]
g = sns.pairplot(df[plot_vars + ([hue] if hue else [])], hue=hue,
                 diag_kind="kde", plot_kws={"alpha": 0.6, "s": 40},
                 palette="Set2")
g.figure.suptitle("PAIRPLOT MULTIVARIADO — Relaciones entre Variables Clave",
                   y=1.01, fontsize=14, fontweight="bold")
plt.savefig("fig10_pairplot.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: fig10_pairplot.png")

# 4B — Heatmap de medias por modelo
if "modelo" in df.columns:
    heat_vars = [v for v in ["precio_venta", "descuento_pct", "num_ratings", "estrellas", "ram_gb", "storage_gb"] if v in df.columns]
    heat_df = df.groupby("modelo")[heat_vars].mean()
    heat_norm = (heat_df - heat_df.min()) / (heat_df.max() - heat_df.min())

    fig, ax = plt.subplots(figsize=(12, max(5, len(heat_norm) * 0.7)))
    sns.heatmap(heat_norm, annot=True, fmt=".2f", cmap="YlOrRd",
                linewidths=0.5, ax=ax, annot_kws={"size": 8},
                cbar_kws={"label": "Valor Normalizado (0–1)"})
    ax.set_title("HEATMAP NORMALIZADO — Perfil Promedio por Modelo de iPhone",
                 fontsize=13, fontweight="bold")
    ax.set_xlabel("Variable")
    ax.set_ylabel("Modelo")
    plt.tight_layout()
    plt.savefig("fig11_heatmap_modelos.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig11_heatmap_modelos.png")

# 4C — Bubble chart multivariado
if all(v in df.columns for v in ["precio_venta", "num_ratings", "estrellas"]):
    fig, ax = plt.subplots(figsize=(12, 7))
    bubble_size = df["num_ratings"] / df["num_ratings"].max() * 1500 + 50
    scatter = ax.scatter(
        df["precio_venta"], df["num_ratings"],
        s=bubble_size, c=df["estrellas"],
        cmap="RdYlGn", alpha=0.65, edgecolors="grey", linewidth=0.5
    )
    plt.colorbar(scatter, ax=ax, label="Estrellas Promedio")
    if "modelo" in df.columns:
        for _, row in df.drop_duplicates("modelo").iterrows():
            ax.annotate(row["modelo"], (row["precio_venta"], row["num_ratings"]),
                        fontsize=7, alpha=0.85)
    ax.set_xlabel("Precio de Venta")
    ax.set_ylabel("Número de Ratings")
    ax.set_title("BUBBLE CHART — Precio × Popularidad × Estrellas (tamaño = ratings)",
                 fontweight="bold")
    plt.tight_layout()
    plt.savefig("fig12_bubble_multivariado.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig12_bubble_multivariado.png")

# 4D — Radar/Spider por segmento
if "segmento" in df.columns:
    radar_vars = [v for v in ["precio_venta", "num_ratings", "estrellas", "ram_gb", "descuento_pct"] if v in df.columns]
    seg_means = df.groupby("segmento")[radar_vars].mean()
    seg_norm = (seg_means - seg_means.min()) / (seg_means.max() - seg_means.min())

    N = len(radar_vars)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    col_map = {"Economico": "#2ecc71", "Medio": "#3498db", "Premium": "#e74c3c"}
    for seg in seg_norm.index:
        values = seg_norm.loc[seg].tolist()
        values += values[:1]
        ax.plot(angles, values, linewidth=2, label=seg,
                color=col_map.get(seg, COLORS[list(seg_norm.index).index(seg)]))
        ax.fill(angles, values, alpha=0.15,
                color=col_map.get(seg, COLORS[list(seg_norm.index).index(seg)]))

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(radar_vars, fontsize=10)
    ax.set_title("RADAR — Perfil por Segmento de Precio", fontweight="bold", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
    plt.savefig("fig13_radar_segmento.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: fig13_radar_segmento.png")

# ─── REPORTE FINAL ────────────────────────────────────────────
print("\n" + "=" * 65)
print("  RESUMEN EJECUTIVO — ANÁLISIS EXPLORATORIO")
print("=" * 65)

if "precio_venta" in df.columns:
    print(f"\n  💰 Rango de precios: {df['precio_venta'].min():,.0f} – {df['precio_venta'].max():,.0f}")
if "descuento_pct" in df.columns:
    pct_desc = (df["descuento_pct"] > 0).mean() * 100
    print(f"  🏷️  Productos con descuento: {pct_desc:.1f}%")
if "estrellas" in df.columns:
    print(f"  ⭐ Rating promedio general: {df['estrellas'].mean():.2f}")
if "num_ratings" in df.columns:
    print(f"  📊 Ratings totales (suma): {df['num_ratings'].sum():,.0f}")
if "modelo" in df.columns:
    print(f"  📱 Modelos únicos: {df['modelo'].nunique()}")
if "segmento" in df.columns:
    print(f"\n  Distribución por segmento:")
    print(df["segmento"].value_counts().to_string())

print("\n  ✅ FASE 1 COMPLETA — 13 gráficos generados")
print("=" * 65)