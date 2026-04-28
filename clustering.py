"""
╔══════════════════════════════════════════════════════════════════╗
║        FASE 3 — ANÁLISIS DE CLUSTERING                          ║
║        Jerárquico · K-Means · Validación                         ║
║        Dataset: iphone_listo_para_spss.csv                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from scipy.spatial.distance import pdist
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, silhouette_samples
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings("ignore")

# ─── CONFIGURACIÓN VISUAL ────────────────────────────────────────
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
sep("CLUSTERING — ANÁLISIS DE SEGMENTACIÓN DE PRODUCTOS")
df = pd.read_csv("iphone_listo_para_spss.csv")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Columnas relevantes para clustering (numéricas significativas)
CLUST_VARS = [
    "precio_venta", "porcentaje_descuento", "numero_calificaciones",
    "numero_resenas", "calificacion_promedio", "memoria_ram_gb",
    "almacenamiento_gb", "indice_popularidad", "tasa_participacion_resenas",
    "ahorro_absoluto", "indice_valor_calidad", "tiene_descuento"
]
# Seleccionar solo las que existen
CLUST_VARS = [v for v in CLUST_VARS if v in df.columns]

print(f"\n  Variables para clustering: {CLUST_VARS}")
print(f"  Total de productos (filas): {df.shape[0]}\n")

X_raw = df[CLUST_VARS].copy()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_raw)

# ════════════════════════════════════════════════════════════════
# 1. MATRIZ DE CORRELACIONES ENTRE VARIABLES DE CLUSTERING
# ════════════════════════════════════════════════════════════════
sep("MATRIZ DE CORRELACIONES (Variables de clustering)")
corr_clust = X_raw.corr()
plt.figure(figsize=(10, 8))
mask = np.triu(np.ones_like(corr_clust, dtype=bool))
sns.heatmap(corr_clust, mask=mask, annot=True, fmt=".2f", cmap="RdYlGn",
            center=0, square=True, linewidths=0.5,
            cbar_kws={"shrink": 0.8})
plt.title("Correlaciones entre variables de segmentación", fontweight="bold", fontsize=12)
plt.tight_layout()
plt.savefig("clust_fig0_correlaciones.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: clust_fig0_correlaciones.png")

# ════════════════════════════════════════════════════════════════
# 2. CLUSTERING JERÁRQUICO – DENDOGRAMA
# ════════════════════════════════════════════════════════════════
sep("CLUSTERING JERÁRQUICO")
# Distancia euclidiana y método de Ward
dist_matrix = pdist(X_scaled, metric="euclidean")
Z = linkage(dist_matrix, method="ward")

plt.figure(figsize=(14, 7))
dendrogram(Z, labels=df.index, leaf_rotation=90, leaf_font_size=8,
           color_threshold=0.7*max(Z[:,2]), above_threshold_color="grey")
plt.axhline(y=np.mean(Z[-10:,2]), color="red", linestyle="--", label="Corte sugerido")
plt.title("Dendrograma – Clustering Jerárquico (Método de Ward)", fontweight="bold")
plt.xlabel("Índice de producto")
plt.ylabel("Distancia")
plt.legend()
plt.tight_layout()
plt.savefig("clust_fig1_dendrograma.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: clust_fig1_dendrograma.png")

# Elegir número óptimo de clusters con codo y silhouette
max_k = min(10, df.shape[0]-1)
inertias = []
sil_scores = []
for k in range(2, max_k+1):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sil_scores.append(silhouette_score(X_scaled, labels))

# Gráfico del codo y silhouette
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].plot(range(2, max_k+1), inertias, "bo-", linewidth=2)
axes[0].set_xlabel("Número de clusters (k)")
axes[0].set_ylabel("Inercia (within-cluster sum of squares)")
axes[0].set_title("Método del Codo", fontweight="bold")
axes[0].grid(True, alpha=0.3)

axes[1].plot(range(2, max_k+1), sil_scores, "ro-", linewidth=2)
axes[1].axhline(y=max(sil_scores), color="green", linestyle="--", alpha=0.7)
axes[1].set_xlabel("Número de clusters (k)")
axes[1].set_ylabel("Coeficiente de Silhouette promedio")
axes[1].set_title("Validación por Silhouette", fontweight="bold")
axes[1].grid(True, alpha=0.3)
plt.suptitle("Selección del número óptimo de clusters", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("clust_fig2_optimo_k.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: clust_fig2_optimo_k.png")

# Elegir k óptimo (el que maximiza silhouette, mínimo 2)
best_k = sil_scores.index(max(sil_scores)) + 2
print(f"\n  ✅ Número óptimo de clusters según Silhouette: {best_k}")
print(f"     Silhouette score máximo: {max(sil_scores):.4f}")

# Aplicar K-Means con k óptimo
kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
df["cluster"] = kmeans.fit_predict(X_scaled)

# ════════════════════════════════════════════════════════════════
# 3. PERFIL DE CLUSTERS (Medias estandarizadas y originales)
# ════════════════════════════════════════════════════════════════
sep(f"PERFIL DE CLUSTERS (k={best_k})")

# Medias originales por cluster
cluster_means_orig = df.groupby("cluster")[CLUST_VARS].mean()
# Medias estandarizadas (para interpretar desviaciones)
global_mean = df[CLUST_VARS].mean()
global_std  = df[CLUST_VARS].std()

cluster_means_z = (cluster_means_orig - global_mean) / global_std
print("\n  📊 Medias de variables por cluster (valores originales):\n")
print(cluster_means_orig.round(2).to_string())

print("\n  📊 Perfil estandarizado (desviaciones respecto al global):\n")
print(cluster_means_z.round(2).to_string())

# Heatmap de perfil estandarizado
plt.figure(figsize=(12, max(4, best_k*0.8)))
sns.heatmap(cluster_means_z, annot=True, fmt=".2f", cmap="RdBu_r",
            center=0, linewidths=0.5, cbar_kws={"label": "Desviación estándar"})
plt.title(f"Perfil de clusters (k={best_k}) – Valores estandarizados\n"
          "(rojo = por encima de la media, azul = por debajo)", fontweight="bold")
plt.xlabel("Variables")
plt.ylabel("Cluster")
plt.tight_layout()
plt.savefig("clust_fig3_perfil_clusters.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: clust_fig3_perfil_clusters.png")

# ════════════════════════════════════════════════════════════════
# 4. ANÁLISIS DE SILHOUETTE POR CLUSTER
# ════════════════════════════════════════════════════════════════
sil_samples = silhouette_samples(X_scaled, df["cluster"])
df_sil = pd.DataFrame({"cluster": df["cluster"], "silhouette": sil_samples})
sil_summary = df_sil.groupby("cluster")["silhouette"].agg(["mean", "count", "std"])

print("\n  📈 Coeficiente de Silhouette por cluster:")
print(sil_summary.round(4).to_string())

# Gráfico de silhouette
fig, ax = plt.subplots(figsize=(10, 6))
y_lower = 10
for i in range(best_k):
    cluster_sil = sil_samples[df["cluster"] == i]
    cluster_sil.sort()
    size = len(cluster_sil)
    y_upper = y_lower + size
    color = plt.cm.tab10(i / best_k)
    ax.fill_betweenx(np.arange(y_lower, y_upper), 0, cluster_sil,
                     facecolor=color, edgecolor=color, alpha=0.7)
    ax.text(-0.05, y_lower + size/2, f"Cluster {i}", fontsize=10)
    y_lower = y_upper + 10
ax.axvline(x=np.mean(sil_samples), color="red", linestyle="--", label=f"Promedio global = {np.mean(sil_samples):.3f}")
ax.set_xlabel("Coeficiente de Silhouette")
ax.set_ylabel("Muestra (ordenada por cluster)")
ax.set_title(f"Gráfico de Silhouette (k={best_k})", fontweight="bold")
ax.legend()
plt.tight_layout()
plt.savefig("clust_fig4_silhouette.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: clust_fig4_silhouette.png")

# ════════════════════════════════════════════════════════════════
# 5. VISUALIZACIÓN CON PCA (2D)
# ════════════════════════════════════════════════════════════════
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X_scaled)
df["pca1"] = X_pca[:, 0]
df["pca2"] = X_pca[:, 1]

plt.figure(figsize=(10, 7))
scatter = plt.scatter(df["pca1"], df["pca2"], c=df["cluster"], cmap="tab10",
                      s=80, alpha=0.7, edgecolors="white", linewidth=0.8)
plt.colorbar(scatter, label="Cluster")
plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% var.)")
plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}% var.)")
plt.title("Proyección de clusters en espacio PCA", fontweight="bold")
# Añadir centroides
centroids = kmeans.cluster_centers_
centroids_pca = pca.transform(centroids)
plt.scatter(centroids_pca[:, 0], centroids_pca[:, 1], marker="X", s=200,
            c="black", edgecolors="white", linewidth=2, label="Centroides")
plt.legend()
plt.tight_layout()
plt.savefig("clust_fig5_pca_clusters.png", bbox_inches="tight")
plt.show()
print("  ✅ Guardado: clust_fig5_pca_clusters.png")

# ════════════════════════════════════════════════════════════════
# 6. INTERPRETACIÓN COMERCIAL DE LOS CLUSTERS
# ════════════════════════════════════════════════════════════════
sep("INTERPRETACIÓN COMERCIAL")
print("\n  🧩 Segmentos identificados:\n")

for cluster_id in sorted(df["cluster"].unique()):
    size = (df["cluster"] == cluster_id).sum()
    # Variables más distintivas (mayor desviación absoluta estandarizada)
    profile = cluster_means_z.loc[cluster_id].abs().nlargest(3)
    # Rango de precios
    precio_min = df[df["cluster"] == cluster_id]["precio_venta"].min()
    precio_max = df[df["cluster"] == cluster_id]["precio_venta"].max()
    precio_med = df[df["cluster"] == cluster_id]["precio_venta"].median()
    # Modelos comunes
    top_models = df[df["cluster"] == cluster_id]["familia_modelo"].value_counts().head(3).index.tolist()
    # Color predominante
    top_color = df[df["cluster"] == cluster_id]["color_producto"].mode().iloc[0] if not df[df["cluster"] == cluster_id]["color_producto"].empty else "N/A"

    print(f"  ── Cluster {cluster_id} (n={size}) ──")
    print(f"      Rango precio: {precio_min:,.0f} – {precio_max:,.0f}   Mediana: {precio_med:,.0f}")
    print(f"      Características distintivas: {', '.join([f'{var} (z={profile[var]:+.2f})' for var in profile.index])}")
    print(f"      Modelos representativos: {', '.join(top_models)}")
    print(f"      Color más frecuente: {top_color}")
    print()

# Guardar dataset con asignación de cluster
df.to_csv("iphone_con_clusters.csv", index=False, encoding="utf-8-sig")
print("  ✅ Guardado: iphone_con_clusters.csv (dataset con cluster asignado)")

sep("FIN DEL ANÁLISIS DE CLUSTERING")