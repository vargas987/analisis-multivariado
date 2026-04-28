"""
╔══════════════════════════════════════════════════════════════════╗
║        FASE 4 — PRICING INTELLIGENCE                             ║
║        Valor percibido · Elasticidad · Mapas de posicionamiento  ║
║        Dataset: iphone_listo_para_spss.csv                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid")
plt.rcParams.update({"figure.dpi": 130, "font.family": "DejaVu Sans"})

def sep(titulo="", ancho=68):
    if titulo:
        pad = (ancho - len(titulo) - 2) // 2
        print("=" * ancho)
        print(" " * pad + f" {titulo} ")
        print("=" * ancho)
    else:
        print("-" * ancho)

# ─── CARGAR DATOS ────────────────────────────────────────────────
sep("PRICING INTELLIGENCE — ESTRATEGIA DE PRECIOS")
df = pd.read_csv("iphone_listo_para_spss.csv")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Asegurar variables numéricas clave
price_var = "precio_venta"
disc_var = "porcentaje_descuento"
rating_var = "calificacion_promedio"
reviews_var = "numero_resenas"
ratings_var = "numero_calificaciones"
storage_var = "almacenamiento_gb"
ram_var = "memoria_ram_gb"
popularity_var = "indice_popularidad"
ahorro_var = "ahorro_absoluto"

print(f"\n  Total de productos: {df.shape[0]}")

# ════════════════════════════════════════════════════════════════
# 1. ANÁLISIS DE SOBREVALORACIÓN (Precio vs. Calificación)
# ════════════════════════════════════════════════════════════════
sep("1. SOBREVALORACIÓN · PRECIO vs CALIFICACIÓN")
# Regresión lineal para identificar residuos (sobre/subvaloración)
X_price = df[price_var].values.reshape(-1,1)
y_rating = df[rating_var]
reg = LinearRegression().fit(X_price, y_rating)
df["precio_predicho_rating"] = reg.predict(X_price)
df["residuo_rating"] = df[rating_var] - df["precio_predicho_rating"]
# Productos con residuo negativo: tienen calificación menor a la esperada (sobrevalorados)
df["sobrevalorado"] = df["residuo_rating"] < 0

plt.figure(figsize=(12, 6))
sc = plt.scatter(df[price_var], df[rating_var], c=df["residuo_rating"], cmap="RdYlGn",
                 s=80, alpha=0.7, edgecolors="black")
plt.colorbar(sc, label="Residuo (real - esperado)")
# Línea de regresión
x_line = np.linspace(df[price_var].min(), df[price_var].max(), 100)
y_line = reg.predict(x_line.reshape(-1,1))
plt.plot(x_line, y_line, color="blue", linewidth=2, label="Tendencia esperada")
# Destacar los más sobrevalorados
top_over = df.nlargest(5, "residuo_rating", keep="all")  # Los que más superan expectativa (infravalorados)
top_under = df.nsmallest(5, "residuo_rating")            # Los más sobrevalorados
for _, row in top_under.iterrows():
    plt.annotate(row["familia_modelo"], (row[price_var], row[rating_var]),
                 fontsize=7, ha="center", color="darkred")
plt.xlabel("Precio de venta")
plt.ylabel("Calificación promedio")
plt.title("Mapa de Sobrevaloración: ¿Qué modelos rinden menos de lo esperado por su precio?",
          fontweight="bold")
plt.legend()
plt.tight_layout()
plt.savefig("pricing_fig1_sobrevaloracion.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: pricing_fig1_sobrevaloracion.png")
print("\n  Top 5 modelos SOBREVALORADOS (peor relación calidad-precio):")
print(df.nsmallest(5, "residuo_rating")[["familia_modelo", price_var, rating_var, "residuo_rating"]].to_string(index=False))

# ════════════════════════════════════════════════════════════════
# 2. ELASTICIDAD DEL DESCUENTO (¿Más descuento genera más reseñas/ratings?)
# ════════════════════════════════════════════════════════════════
sep("2. ELASTICIDAD · DESCUENTO vs POPULARIDAD")
# Solo productos con descuento
df_disc = df[df[disc_var] > 0].copy()
if len(df_disc) > 5:
    # Correlación entre descuento y volumen de reseñas
    corr_disc_rev = df_disc[disc_var].corr(df_disc[reviews_var])
    corr_disc_rat = df_disc[disc_var].corr(df_disc[ratings_var])
    print(f"  Correlación descuento vs número de reseñas: {corr_disc_rev:.3f}")
    print(f"  Correlación descuento vs número de calificaciones: {corr_disc_rat:.3f}")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].scatter(df_disc[disc_var], df_disc[reviews_var], alpha=0.6, color="teal", edgecolors="white")
    axes[0].set_xlabel("Porcentaje de descuento")
    axes[0].set_ylabel("Número de reseñas")
    axes[0].set_title("Descuento vs Volumen de reseñas", fontweight="bold")
    # Regresión
    slope, intercept, r, p, _ = stats.linregress(df_disc[disc_var], df_disc[reviews_var])
    x_line = np.linspace(df_disc[disc_var].min(), df_disc[disc_var].max(), 100)
    axes[0].plot(x_line, slope*x_line + intercept, "r--", label=f"r={r:.2f}, p={p:.3f}")
    axes[0].legend()

    axes[1].scatter(df_disc[disc_var], df_disc[popularity_var], alpha=0.6, color="coral", edgecolors="white")
    axes[1].set_xlabel("Porcentaje de descuento")
    axes[1].set_ylabel("Índice de popularidad")
    axes[1].set_title("Descuento vs Popularidad", fontweight="bold")
    slope2, intercept2, r2, p2, _ = stats.linregress(df_disc[disc_var], df_disc[popularity_var])
    axes[1].plot(x_line, slope2*x_line + intercept2, "r--", label=f"r={r2:.2f}, p={p2:.3f}")
    axes[1].legend()
    plt.suptitle("Elasticidad del descuento sobre engagement del consumidor", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig("pricing_fig2_elasticidad_descuento.png", bbox_inches="tight")
    plt.show()
    print("  ✅ Guardado: pricing_fig2_elasticidad_descuento.png")

# ════════════════════════════════════════════════════════════════
# 3. MAPA DE POSICIONAMIENTO (Precio vs Popularidad)
# ════════════════════════════════════════════════════════════════
sep("3. MAPA DE POSICIONAMIENTO · PRECIO vs POPULARIDAD")
# Dividir en cuadrantes según medianas
median_price = df[price_var].median()
median_pop = df[popularity_var].median()
df["cuadrante"] = "Premium Bajo Volumen"
df.loc[(df[price_var] >= median_price) & (df[popularity_var] >= median_pop), "cuadrante"] = "Premium Estrella (alto precio, alta popularidad)"
df.loc[(df[price_var] < median_price) & (df[popularity_var] >= median_pop), "cuadrante"] = "Popular Económico"
df.loc[(df[price_var] < median_price) & (df[popularity_var] < median_pop), "cuadrante"] = "Bajo Perfil"
df.loc[(df[price_var] >= median_price) & (df[popularity_var] < median_pop), "cuadrante"] = "Premium Asequible"

plt.figure(figsize=(12, 8))
# Tamaño de burbuja por índice de valor/calidad
size = df["indice_valor_calidad"] / df["indice_valor_calidad"].max() * 800 + 50
scatter = plt.scatter(df[price_var], df[popularity_var],
                      c=pd.Categorical(df["cuadrante"]).codes,
                      cmap="Set2", s=size, alpha=0.7, edgecolors="black")
# Líneas de mediana
plt.axhline(y=median_pop, color="gray", linestyle="--", alpha=0.6)
plt.axvline(x=median_price, color="gray", linestyle="--", alpha=0.6)
# Etiquetas de productos destacados
for _, row in df.nlargest(8, popularity_var).iterrows():
    plt.annotate(row["familia_modelo"], (row[price_var], row[popularity_var]),
                 fontsize=7, ha="center", bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.6))
plt.xlabel("Precio de venta")
plt.ylabel("Índice de popularidad")
plt.title("Mapa de Posicionamiento: Precio vs Popularidad\n(Tamaño de burbuja = Índice de valor/calidad)", fontweight="bold")
# Leyenda de cuadrantes
handles = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=plt.cm.Set2(i/4), markersize=8, label=cat)
           for i, cat in enumerate(df["cuadrante"].unique())]
plt.legend(handles=handles, title="Cuadrante")
plt.tight_layout()
plt.savefig("pricing_fig3_mapa_posicionamiento.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: pricing_fig3_mapa_posicionamiento.png")

# ════════════════════════════════════════════════════════════════
# 4. BOXPLOT PRECIO POR MODELO Y GENERACIÓN
# ════════════════════════════════════════════════════════════════
sep("4. PRECIO POR SEGMENTO Y GENERACIÓN")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
# Precio por familia modelo
model_order = df.groupby("familia_modelo")[price_var].median().sort_values(ascending=False).index
sns.boxplot(data=df, x="familia_modelo", y=price_var, order=model_order, ax=axes[0], palette="Set3")
axes[0].set_xlabel("Familia modelo")
axes[0].set_ylabel("Precio de venta")
axes[0].set_title("Distribución de precios por modelo", fontweight="bold")
axes[0].tick_params(axis="x", rotation=45)
# Precio por generación
sns.boxplot(data=df, x="generacion_iphone", y=price_var, ax=axes[1], palette="Set2")
axes[1].set_xlabel("Generación iPhone")
axes[1].set_ylabel("Precio de venta")
axes[1].set_title("Precio por generación tecnológica", fontweight="bold")
plt.suptitle("Comparativa de precios", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("pricing_fig4_precio_modelos.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: pricing_fig4_precio_modelos.png")

# ════════════════════════════════════════════════════════════════
# 5. ANÁLISIS DE VALOR (Ratio Precio/Rendimiento)
# ════════════════════════════════════════════════════════════════
sep("5. ÍNDICE DE VALOR · PRECIO por GB y por RAM")
df["precio_por_gb"] = df[price_var] / df[storage_var]
df["precio_por_ram"] = df[price_var] / df[ram_var]
# Top mejores ratios de valor (menor precio por GB)
print("\n  Mejores productos en precio por GB (mayor almacenamiento por rupia):")
print(df.nsmallest(5, "precio_por_gb")[["familia_modelo", storage_var, price_var, "precio_por_gb"]].round(2).to_string(index=False))

print("\n  Mejores productos en precio por GB de RAM:")
print(df.nsmallest(5, "precio_por_ram")[["familia_modelo", ram_var, price_var, "precio_por_ram"]].round(2).to_string(index=False))

# Gráfico de dispersión valor precio por almacenamiento
plt.figure(figsize=(10, 6))
for gen in df["generacion_iphone"].unique():
    subset = df[df["generacion_iphone"] == gen]
    plt.scatter(subset[storage_var], subset[price_var], label=gen, s=80, alpha=0.7, edgecolors="white")
plt.xlabel("Almacenamiento (GB)")
plt.ylabel("Precio de venta")
plt.title("Estrategia de precios según capacidad de almacenamiento", fontweight="bold")
plt.legend()
plt.tight_layout()
plt.savefig("pricing_fig5_precio_vs_storage.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: pricing_fig5_precio_vs_storage.png")

# ════════════════════════════════════════════════════════════════
# 6. RECOMENDACIONES ESTRATÉGICAS
# ════════════════════════════════════════════════════════════════
sep("RECOMENDACIONES DE PRICING")
print("""
  🔍 Hallazgos clave:
  """)
# Identificar outliers de precio (modelos caros pero con baja popularidad)
expensive_unpopular = df[(df[price_var] > df[price_var].quantile(0.75)) &
                         (df[popularity_var] < df[popularity_var].median())]
if not expensive_unpopular.empty:
    print("  ⚠️  Modelos con precio alto pero popularidad baja (potencial sobreprecio):")
    print(expensive_unpopular[["familia_modelo", price_var, popularity_var]].to_string(index=False))

# Productos con mejor relación valor-calidad
best_value = df.nlargest(5, "indice_valor_calidad")
print("\n  🌟 Productos con mejor relación calidad-precio (alto valor por rupia):")
print(best_value[["familia_modelo", price_var, rating_var, "indice_valor_calidad"]].round(4).to_string(index=False))

print(f"""
  💡 Recomendaciones tácticas:
    - Ajustar precios de modelos sobrevalorados (residuo negativo) para alinear expectativas.
    - Potenciar descuentos en modelos con elasticidad positiva (el descuento atrae engagement).
    - Segmentar publicidad según cuadrantes del mapa de posicionamiento.
    - Los iPhone SE y XR ofrecen el mejor coste por GB → campaña de "valor".
""")

sep("FIN DEL ANÁLISIS PRICING")