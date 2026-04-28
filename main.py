# =============================================================================
#  PREPROCESAMIENTO COMPLETO - PRODUCTOS APPLE iPHONE (FLIPKART)
#  Preparado para análisis en IBM SPSS Statistics
#  Flujo: Python (Limpieza + Ingeniería de Variables) → SPSS (AFE + Cluster)
# =============================================================================
# Autor  : Investigador
# Dataset: apple_products.csv
# Método : CRISP-DM  →  Fase de Preparación de Datos
# =============================================================================

import pandas as pd
import numpy as np
import re
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# PASO 0 ─ CARGA DEL DATASET ORIGINAL
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 65)
print("  PREPROCESAMIENTO DE DATOS  |  PRODUCTOS APPLE iPHONE")
print("=" * 65)

df_original = pd.read_csv("apple_products.csv")

print(f"\n📦 DATASET CARGADO")
print(f"   Filas    : {df_original.shape[0]}")
print(f"   Columnas : {df_original.shape[1]}")
print(f"   Columnas disponibles: {list(df_original.columns)}")

# Guardamos una copia intacta del original
df = df_original.copy()


# ─────────────────────────────────────────────────────────────────────────────
# PASO 1 ─ RENOMBRAR COLUMNAS AL ESPAÑOL
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "─" * 65)
print("PASO 1 │ RENOMBRAR COLUMNAS AL ESPAÑOL")
print("─" * 65)

df = df.rename(columns={
    "Product Name"       : "nombre_producto",
    "Product URL"        : "url_producto",
    "Brand"              : "marca",
    "Sale Price"         : "precio_venta",
    "Mrp"                : "precio_lista",
    "Discount Percentage": "porcentaje_descuento",
    "Number Of Ratings"  : "numero_calificaciones",
    "Number Of Reviews"  : "numero_resenas",
    "Upc"                : "codigo_producto",
    "Star Rating"        : "calificacion_promedio",
    "Ram"                : "memoria_ram_texto"   # temporal antes de limpiar
})

print("   ✅ Columnas renombradas al español correctamente")
print(f"   Nuevas columnas: {list(df.columns)}")


# ─────────────────────────────────────────────────────────────────────────────
# PASO 2 ─ DIAGNÓSTICO INICIAL (AUDITORÍA DE CALIDAD)
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "─" * 65)
print("PASO 2 │ DIAGNÓSTICO Y AUDITORÍA DE CALIDAD DE DATOS")
print("─" * 65)

# 2.1 ─ Valores nulos
print("\n  📋 Valores nulos por columna:")
nulos = df.isnull().sum()
for col, n in nulos.items():
    estado = "⚠️  TIENE NULOS" if n > 0 else "✅ Sin nulos"
    print(f"     {col:<30} → {n:>3} nulos   {estado}")

# 2.2 ─ Duplicados
dup_total = df.duplicated().sum()
dup_codigo = df["codigo_producto"].duplicated().sum()
print(f"\n  📋 Filas duplicadas (exactas)      : {dup_total}")
print(f"  📋 Códigos de producto duplicados : {dup_codigo}")

# 2.3 ─ Tipos de datos actuales
print("\n  📋 Tipos de datos actuales:")
for col, dtype in df.dtypes.items():
    print(f"     {col:<30} → {str(dtype)}")

# 2.4 ─ Estadística básica de variables numéricas
print("\n  📋 Estadística descriptiva básica:")
cols_num = ["precio_venta", "precio_lista", "porcentaje_descuento",
            "numero_calificaciones", "numero_resenas", "calificacion_promedio"]
print(df[cols_num].describe().round(2).to_string())


# ─────────────────────────────────────────────────────────────────────────────
# PASO 3 ─ LIMPIEZA DE TIPOS Y VALORES
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "─" * 65)
print("PASO 3 │ LIMPIEZA DE TIPOS DE DATOS")
print("─" * 65)

# 3.1 ─ Limpiar memoria RAM  →  extraer solo el número entero
#  Ejemplo: "4 GB" → 4
df["memoria_ram_gb"] = (
    df["memoria_ram_texto"]
    .str.extract(r"(\d+)")
    .astype(int)
)
df.drop(columns=["memoria_ram_texto"], inplace=True)

print("   ✅ memoria_ram_gb: texto 'X GB' convertido a entero")
print(f"      Valores únicos: {sorted(df['memoria_ram_gb'].unique())}")

# 3.2 ─ Asegurar tipos numéricos correctos
df["precio_venta"]           = pd.to_numeric(df["precio_venta"],          errors="coerce")
df["precio_lista"]           = pd.to_numeric(df["precio_lista"],           errors="coerce")
df["porcentaje_descuento"]   = pd.to_numeric(df["porcentaje_descuento"],  errors="coerce")
df["numero_calificaciones"]  = pd.to_numeric(df["numero_calificaciones"], errors="coerce").astype("Int64")
df["numero_resenas"]         = pd.to_numeric(df["numero_resenas"],        errors="coerce").astype("Int64")
df["calificacion_promedio"]  = pd.to_numeric(df["calificacion_promedio"], errors="coerce")

print("   ✅ Tipos numéricos verificados y corregidos")

# 3.3 ─ Limpieza de texto: nombre_producto y marca
df["nombre_producto"] = df["nombre_producto"].str.strip()
df["marca"]           = df["marca"].str.strip().str.title()

print("   ✅ Textos limpios (espacios eliminados, capitalización corregida)")

# 3.4 ─ Validación de rangos lógicos
print("\n  📋 Validación de rangos lógicos:")

invalidos_precio     = (df["precio_venta"] <= 0).sum()
invalidos_descuento  = ((df["porcentaje_descuento"] < 0) |
                        (df["porcentaje_descuento"] > 100)).sum()
invalidos_rating     = ((df["calificacion_promedio"] < 1) |
                        (df["calificacion_promedio"] > 5)).sum()

print(f"     Precios negativos o cero     : {invalidos_precio}")
print(f"     Descuentos fuera de [0,100]  : {invalidos_descuento}")
print(f"     Calificaciones fuera de [1,5]: {invalidos_rating}")

if invalidos_precio == 0 and invalidos_descuento == 0 and invalidos_rating == 0:
    print("     ✅ Todos los rangos son válidos")


# ─────────────────────────────────────────────────────────────────────────────
# PASO 4 ─ INGENIERÍA DE CARACTERÍSTICAS (FEATURE ENGINEERING)
#          Se agregan nuevas variables SIN eliminar las originales
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "─" * 65)
print("PASO 4 │ INGENIERÍA DE CARACTERÍSTICAS (FEATURE ENGINEERING)")
print("─" * 65)

# ── 4.1  almacenamiento_gb ──────────────────────────────────────────────────
#  Extrae la capacidad de almacenamiento del nombre del producto
#  Ejemplo: "iPhone 12 Pro Max (Gold, 256 GB)" → 256
df["almacenamiento_gb"] = (
    df["nombre_producto"]
    .str.extract(r",\s*(\d+)\s*GB", flags=re.IGNORECASE)
    .astype(float)
    .astype("Int64")
)

print("   ✅ almacenamiento_gb: capacidad extraída del nombre del producto")
print(f"      Valores únicos: {sorted(df['almacenamiento_gb'].dropna().unique())}")

# ── 4.2  familia_modelo ─────────────────────────────────────────────────────
#  Extrae la línea/familia del modelo iPhone para segmentación
def extraer_familia(nombre):
    """Clasifica el modelo iPhone en su familia comercial."""
    nombre = str(nombre).lower()
    if "12 pro max"  in nombre: return "iPhone 12 Pro Max"
    if "12 pro"      in nombre: return "iPhone 12 Pro"
    if "12 mini"     in nombre: return "iPhone 12 Mini"
    if "12"          in nombre: return "iPhone 12"
    if "11 pro max"  in nombre: return "iPhone 11 Pro Max"
    if "11 pro"      in nombre: return "iPhone 11 Pro"
    if "11"          in nombre: return "iPhone 11"
    if "xs max"      in nombre: return "iPhone XS Max"
    if "xr"          in nombre: return "iPhone XR"
    if "8 plus"      in nombre: return "iPhone 8 Plus"
    if "8"           in nombre: return "iPhone 8"
    if "se"          in nombre: return "iPhone SE"
    return "Otro"

df["familia_modelo"] = df["nombre_producto"].apply(extraer_familia)
print(f"\n   ✅ familia_modelo: línea comercial del producto")
print(f"      Familias encontradas: {df['familia_modelo'].value_counts().to_dict()}")

# ── 4.3  color_producto ─────────────────────────────────────────────────────
#  Extrae el color del nombre del producto
def extraer_color(nombre):
    """Extrae el color del nombre del producto."""
    colores = [
        "Gold", "Silver", "Space Grey", "Midnight Green", "Pacific Blue",
        "Black", "White", "Red", "Blue", "Green", "Coral", "Purple",
        "Graphite", r"\(PRODUCT\)RED"
    ]
    for color in colores:
        if re.search(color, nombre, re.IGNORECASE):
            color_limpio = re.sub(r"[\\(\\)]", "", color).strip()
            return color_limpio
    return "Desconocido"

df["color_producto"] = df["nombre_producto"].apply(extraer_color)
print(f"\n   ✅ color_producto: color del dispositivo extraído")
print(f"      Colores únicos: {df['color_producto'].unique().tolist()}")

# ── 4.4  segmento_precio ────────────────────────────────────────────────────
#  Clasifica el producto según rango de precio (en rupias indias)
def clasificar_segmento(precio):
    """Clasifica el precio en segmento de mercado."""
    if precio < 40000:
        return "Economico"
    elif precio < 80000:
        return "Medio"
    else:
        return "Premium"

df["segmento_precio"] = df["precio_venta"].apply(clasificar_segmento)
print(f"\n   ✅ segmento_precio: segmentación por rango de precio")
print(f"      Distribución: {df['segmento_precio'].value_counts().to_dict()}")

# ── 4.5  indice_popularidad ─────────────────────────────────────────────────
#  Combina volumen de calificaciones × puntuación promedio
#  Mide el "peso" de popularidad de cada producto en el mercado
df["indice_popularidad"] = (
    df["numero_calificaciones"] * df["calificacion_promedio"]
).round(2)

print(f"\n   ✅ indice_popularidad = numero_calificaciones × calificacion_promedio")
print(f"      Rango: [{df['indice_popularidad'].min():.0f} – {df['indice_popularidad'].max():.0f}]")

# ── 4.6  tasa_participacion_resenas ─────────────────────────────────────────
#  Proporción de clientes que dejaron reseña escrita vs. los que solo calificaron
#  Mide el nivel de compromiso del comprador
df["tasa_participacion_resenas"] = (
    df["numero_resenas"] / df["numero_calificaciones"]
).round(4)

print(f"\n   ✅ tasa_participacion_resenas = numero_resenas / numero_calificaciones")
print(f"      Rango: [{df['tasa_participacion_resenas'].min():.4f} – {df['tasa_participacion_resenas'].max():.4f}]")

# ── 4.7  ahorro_absoluto ────────────────────────────────────────────────────
#  Cantidad en rupias que el cliente ahorra vs. el precio de lista
df["ahorro_absoluto"] = df["precio_lista"] - df["precio_venta"]
print(f"\n   ✅ ahorro_absoluto = precio_lista - precio_venta")
print(f"      Rango: [{df['ahorro_absoluto'].min()} – {df['ahorro_absoluto'].max()}] rupias")

# ── 4.8  indice_valor_calidad ───────────────────────────────────────────────
#  Relación entre calificación promedio y precio de venta (normalizado × 10.000)
#  Mayor valor = mejor calidad por precio pagado
df["indice_valor_calidad"] = (
    (df["calificacion_promedio"] / df["precio_venta"]) * 10000
).round(6)

print(f"\n   ✅ indice_valor_calidad = (calificacion_promedio / precio_venta) × 10000")

# ── 4.9  tiene_descuento ────────────────────────────────────────────────────
#  Variable binaria: 1 si el producto tiene descuento, 0 si no
df["tiene_descuento"] = (df["porcentaje_descuento"] > 0).astype(int)
print(f"\n   ✅ tiene_descuento: 1 = con descuento | 0 = sin descuento")
print(f"      Con descuento: {df['tiene_descuento'].sum()} | Sin descuento: {(df['tiene_descuento']==0).sum()}")

# ── 4.10  generacion_iphone ─────────────────────────────────────────────────
#  Clasifica en generación tecnológica para análisis histórico
def clasificar_generacion(familia):
    gen_moderna  = ["iPhone 12", "iPhone 12 Pro", "iPhone 12 Mini",
                    "iPhone 12 Pro Max"]
    gen_media    = ["iPhone 11", "iPhone 11 Pro", "iPhone 11 Pro Max",
                    "iPhone XR", "iPhone XS Max"]
    gen_anterior = ["iPhone SE", "iPhone 8", "iPhone 8 Plus"]
    if familia in gen_moderna  : return "Moderna (2020)"
    if familia in gen_media    : return "Media (2019)"
    if familia in gen_anterior : return "Anterior (2018)"
    return "Otro"

df["generacion_iphone"] = df["familia_modelo"].apply(clasificar_generacion)
print(f"\n   ✅ generacion_iphone: clasificación por generación tecnológica")
print(f"      Distribución: {df['generacion_iphone'].value_counts().to_dict()}")


# ─────────────────────────────────────────────────────────────────────────────
# PASO 5 ─ VERIFICACIÓN FINAL DEL DATASET LIMPIO
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "─" * 65)
print("PASO 5 │ VERIFICACIÓN FINAL DEL DATASET LIMPIO")
print("─" * 65)

print(f"\n   Filas    : {df.shape[0]}")
print(f"   Columnas : {df.shape[1]}")

print("\n  📋 Resumen final de columnas y tipos:")
for col in df.columns:
    dtype    = str(df[col].dtype)
    nulos    = df[col].isnull().sum()
    unicos   = df[col].nunique()
    print(f"     {col:<35} │ Tipo: {dtype:<10} │ Nulos: {nulos:>2} │ Únicos: {unicos:>4}")

# Muestra de las 3 primeras filas
print("\n  📋 Muestra de los primeros 3 registros (variables numéricas nuevas):")
cols_muestra = [
    "nombre_producto", "precio_venta", "porcentaje_descuento",
    "calificacion_promedio", "memoria_ram_gb", "almacenamiento_gb",
    "familia_modelo", "segmento_precio", "indice_popularidad",
    "tasa_participacion_resenas", "ahorro_absoluto",
    "tiene_descuento", "generacion_iphone"
]
print(df[cols_muestra].head(3).to_string(index=False))


# ─────────────────────────────────────────────────────────────────────────────
# PASO 6 ─ EXPORTACIÓN DE DATASETS
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "─" * 65)
print("PASO 6 │ EXPORTACIÓN DE ARCHIVOS")
print("─" * 65)

# ── Archivo 1: Dataset completo limpio (todas las columnas) ─────────────────
df.to_csv("iphone_datos_limpios.csv",
          index=False,
          encoding="utf-8-sig")   # utf-8-sig para compatibilidad con Excel/SPSS
print("   ✅ iphone_datos_limpios.csv  → Dataset completo (todas las columnas)")

# ── Archivo 2: Dataset SPSS Ready (solo variables para análisis) ────────────
#  Excluye textos que no entran en AFE/Cluster (URL, código de producto)
columnas_spss = [
    # Variables originales numéricas
    "precio_venta",
    "precio_lista",
    "porcentaje_descuento",
    "numero_calificaciones",
    "numero_resenas",
    "calificacion_promedio",
    "memoria_ram_gb",
    # Variables derivadas numéricas
    "almacenamiento_gb",
    "indice_popularidad",
    "tasa_participacion_resenas",
    "ahorro_absoluto",
    "indice_valor_calidad",
    "tiene_descuento",
    # Variables categóricas para cruce
    "familia_modelo",
    "segmento_precio",
    "generacion_iphone",
    "color_producto",
    # Referencia identificadora
    "nombre_producto",
    "codigo_producto"
]

df_spss = df[columnas_spss].copy()
df_spss.to_csv("iphone_listo_para_spss.csv",
               index=False,
               encoding="utf-8-sig")
print("   ✅ iphone_listo_para_spss.csv → Dataset listo para importar en SPSS")

# ── Archivo 3: Solo variables numéricas para AFE y Cluster ──────────────────
columnas_analisis = [
    "precio_venta",
    "porcentaje_descuento",
    "numero_calificaciones",
    "numero_resenas",
    "calificacion_promedio",
    "memoria_ram_gb",
    "almacenamiento_gb",
    "indice_popularidad",
    "tasa_participacion_resenas",
    "ahorro_absoluto",
    "indice_valor_calidad",
    "tiene_descuento"
]

df_analisis = df[columnas_analisis].copy()
df_analisis.to_csv("iphone_variables_analisis.csv",
                   index=False,
                   encoding="utf-8-sig")
print("   ✅ iphone_variables_analisis.csv → Solo variables numéricas (AFE / Cluster)")

# ── Diccionario de datos ─────────────────────────────────────────────────────
diccionario = {
    "Variable": [
        "nombre_producto", "url_producto", "marca", "codigo_producto",
        "precio_venta", "precio_lista", "porcentaje_descuento",
        "numero_calificaciones", "numero_resenas", "calificacion_promedio",
        "memoria_ram_gb", "almacenamiento_gb", "familia_modelo",
        "color_producto", "segmento_precio", "generacion_iphone",
        "indice_popularidad", "tasa_participacion_resenas",
        "ahorro_absoluto", "indice_valor_calidad", "tiene_descuento"
    ],
    "Tipo": [
        "Texto", "Texto", "Texto", "Texto",
        "Numérico", "Numérico", "Numérico",
        "Numérico", "Numérico", "Numérico",
        "Numérico", "Numérico", "Categórico",
        "Categórico", "Categórico", "Categórico",
        "Numérico", "Numérico",
        "Numérico", "Numérico", "Binario"
    ],
    "Origen": [
        "Original", "Original", "Original", "Original",
        "Original", "Original", "Original",
        "Original", "Original", "Original",
        "Derivada", "Derivada", "Derivada",
        "Derivada", "Derivada", "Derivada",
        "Derivada", "Derivada",
        "Derivada", "Derivada", "Derivada"
    ],
    "Descripcion": [
        "Nombre completo del producto con modelo, color y almacenamiento",
        "Enlace web del producto en Flipkart",
        "Marca del fabricante (Apple)",
        "Identificador único del producto en la plataforma",
        "Precio final de venta al público (en rupias indias)",
        "Precio de lista o precio sin descuento (en rupias indias)",
        "Porcentaje de reducción de precio respecto al precio de lista",
        "Cantidad total de usuarios que calificaron el producto",
        "Cantidad de usuarios que escribieron una reseña detallada",
        "Puntuación promedio otorgada por los compradores (escala 1-5)",
        "Capacidad de memoria RAM del dispositivo (en GB)",
        "Capacidad de almacenamiento interno (en GB)",
        "Línea comercial del modelo iPhone",
        "Color del dispositivo",
        "Segmento de mercado según precio: Economico / Medio / Premium",
        "Generación tecnológica del dispositivo",
        "Popularidad = numero_calificaciones × calificacion_promedio",
        "Proporción de compradores que dejaron reseña escrita",
        "Diferencia entre precio de lista y precio de venta (en rupias)",
        "Relación calidad-precio = (calificacion_promedio / precio_venta) × 10000",
        "1 si el producto tiene descuento activo, 0 si no tiene descuento"
    ]
}

df_diccionario = pd.DataFrame(diccionario)
df_diccionario.to_csv("diccionario_de_datos.csv",
                      index=False,
                      encoding="utf-8-sig")
print("   ✅ diccionario_de_datos.csv    → Diccionario profesional de variables")


# ─────────────────────────────────────────────────────────────────────────────
# RESUMEN FINAL
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("  RESUMEN FINAL DEL PREPROCESAMIENTO")
print("=" * 65)
print(f"""
  📊 Dataset original  : {df_original.shape[0]} filas × {df_original.shape[1]} columnas
  📊 Dataset procesado : {df.shape[0]} filas × {df.shape[1]} columnas
  📦 Variables nuevas añadidas : {df.shape[1] - df_original.shape[1]}

  📁 ARCHIVOS GENERADOS:
     1. iphone_datos_limpios.csv       → Dataset completo
     2. iphone_listo_para_spss.csv     → Dataset para SPSS
     3. iphone_variables_analisis.csv  → Solo numéricas (AFE/Cluster)
     4. diccionario_de_datos.csv       → Diccionario de variables

  📌 EN SPSS UTILIZAR PARA:
     AFE (Análisis Factorial Exploratorio):
       precio_venta, porcentaje_descuento, numero_calificaciones,
       numero_resenas, calificacion_promedio, memoria_ram_gb,
       almacenamiento_gb, indice_popularidad

     CLUSTER (K-Means / Jerárquico):
       precio_venta, calificacion_promedio, memoria_ram_gb,
       almacenamiento_gb, indice_popularidad,
       tasa_participacion_resenas

     SEGMENTACIÓN COMERCIAL (tablas cruzadas):
       segmento_precio × familia_modelo × generacion_iphone
""")
print("=" * 65)
print("  ✅ PREPROCESAMIENTO COMPLETADO EXITOSAMENTE")
print("=" * 65)