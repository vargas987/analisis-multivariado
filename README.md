# Apple Products Analysis

Proyecto de análisis de datos sobre productos Apple iPhone a partir de un dataset de Flipkart. El repositorio implementa un flujo completo de preparación de datos, análisis exploratorio, análisis factorial exploratorio, clustering, pricing intelligence y generación de informe en Word.

El trabajo está organizado por fases, con scripts independientes y archivos de salida que permiten ejecutar el proceso paso a paso o reutilizar solo una parte del pipeline.

## Objetivo del proyecto

Construir un flujo analítico reproducible para:

- limpiar y transformar el dataset original;
- generar variables derivadas útiles para análisis estadístico y comercial;
- explorar distribuciones, relaciones y patrones multivariados;
- identificar factores latentes entre variables numéricas;
- segmentar productos mediante clustering;
- extraer hallazgos de pricing y posicionamiento;
- consolidar resultados en un informe `.docx`.

## Alcance analítico

El repositorio trabaja principalmente con productos iPhone y combina dos enfoques:

- enfoque estadístico: EDA, AFE y segmentación;
- enfoque de negocio: pricing, valor percibido, descuentos y posicionamiento comercial.

## Tecnologías usadas

### Python

Se utiliza para preparación de datos y análisis cuantitativo.

Dependencias definidas en `requirements.txt`:

- `pandas`
- `numpy`
- `matplotlib`
- `seaborn`
- `scipy`
- `scikit-learn`
- `factor_analyzer`

### Node.js

Se utiliza para construir el informe final en Word.

Dependencias definidas en `package.json`:

- `docx`
- `image-size`

## Estructura principal del repositorio

```text
apple_products/
├─ main.py
├─ analisis_explortaorio.py
├─ analisis_factorial_exploratorio.py
├─ clustering.py
├─ pricing.py
├─ generar_informe_afe_apple_products.js
├─ apple_products.csv
├─ requirements.txt
├─ package.json
├─ iphone_datos_limpios.csv
├─ iphone_listo_para_spss.csv
├─ iphone_variables_analisis.csv
├─ diccionario_de_datos.csv
├─ *.png
└─ Informe_AFE_Apple_Products.docx
```

## Dataset base

Archivo de entrada principal:

- `apple_products.csv`

El script de preparación parte de este archivo y produce datasets derivados listos para análisis y documentación.

## Flujo general del proyecto

El orden recomendado de ejecución es este:

1. `main.py`
2. `analisis_explortaorio.py`
3. `analisis_factorial_exploratorio.py`
4. `clustering.py`
5. `pricing.py`
6. `generar_informe_afe_apple_products.js`

## Instalación

### 1. Clonar o abrir el proyecto

Ubícate en la carpeta del repositorio:

```powershell
cd C:\Users\infoe\PycharmProjects\apple_products
```

### 2. Crear y activar entorno virtual en Python

Si aún no existe:

```powershell
python -m venv .venv
```

Activación en PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias de Python

```powershell
pip install -r requirements.txt
```

### 4. Instalar dependencias de Node.js

```powershell
npm install
```

## Ejecución fase por fase

## Fase 0. Preparación y limpieza del dataset

Script principal:

- `main.py`

### Propósito

Transforma el dataset crudo `apple_products.csv` en un conjunto de archivos limpios, enriquecidos y listos para análisis estadístico y comercial.

### Qué hace esta fase

- carga el dataset original;
- renombra columnas al español;
- audita nulos, duplicados y tipos de datos;
- limpia variables numéricas y de texto;
- extrae RAM y almacenamiento;
- clasifica familias de iPhone;
- identifica color del producto;
- segmenta por precio;
- calcula métricas derivadas de popularidad, participación, ahorro y valor;
- clasifica la generación tecnológica;
- exporta datasets derivados y diccionario de datos.

### Variables derivadas generadas

- `memoria_ram_gb`
- `almacenamiento_gb`
- `familia_modelo`
- `color_producto`
- `segmento_precio`
- `indice_popularidad`
- `tasa_participacion_resenas`
- `ahorro_absoluto`
- `indice_valor_calidad`
- `tiene_descuento`
- `generacion_iphone`

### Archivos generados

- `iphone_datos_limpios.csv`: dataset completo con todas las columnas.
- `iphone_listo_para_spss.csv`: dataset limpio para análisis estadístico y cruces.
- `iphone_variables_analisis.csv`: variables numéricas para AFE y clustering.
- `diccionario_de_datos.csv`: catálogo descriptivo de variables.

### Cómo ejecutar

```powershell
python main.py
```

## Fase 1. Análisis exploratorio de datos

Script:

- `analisis_explortaorio.py`

### Propósito

Realiza el EDA del dataset `iphone_listo_para_spss.csv` con enfoque univariado, bivariado y multivariado.

### Qué analiza

- estadísticos descriptivos;
- distribución de variables numéricas;
- outliers;
- variables categóricas;
- normalidad con Q-Q plots;
- correlaciones;
- relaciones entre precio, segmento, ratings y otras variables.

### Visualizaciones generadas

- `fig1_histogramas.png`
- `fig2_boxplots.png`
- `fig3_violin_segmento.png`
- `fig4_categ_color.png`
- `fig4_categ_generacion.png`
- `fig4_categ_modelo.png`
- `fig4_categ_segmento.png`
- `fig5_qqplots.png`
- `fig6_correlacion.png`
- `fig7_scatter_bivariado.png`
- `fig8_precio_modelo.png`
- `fig9_precio_grupo.png`
- `fig10_pairplot.png`
- `fig11_heatmap_modelos.png`
- `fig12_bubble_multivariado.png`
- `fig13_radar_segmento.png`

### Cómo ejecutar

```powershell
python analisis_explortaorio.py
```

## Fase 2. Análisis factorial exploratorio

Script:

- `analisis_factorial_exploratorio.py`

### Propósito

Identificar dimensiones latentes entre variables numéricas del dataset preparado, utilizando un esquema similar al de SPSS con rotación Varimax.

### Qué hace

- estandariza variables;
- calcula matriz de correlaciones;
- evalúa adecuación muestral con KMO;
- aplica la prueba de esfericidad de Bartlett;
- estima autovalores;
- selecciona número de factores con criterio de Kaiser;
- estima comunalidades;
- obtiene cargas factoriales;
- resume la varianza explicada;
- genera visualizaciones de apoyo.

### Variables de análisis usadas en AFE

- `precio_venta`
- `precio_lista`
- `porcentaje_descuento`
- `numero_calificaciones`
- `numero_resenas`
- `calificacion_promedio`
- `memoria_ram_gb`
- `almacenamiento_gb`

### Visualizaciones generadas

- `fa_fig1_screeplot.png`
- `fa_fig2_cargas.png`
- `fa_fig3_comunalidades.png`
- `fa_fig4_biplot.png`

### Cómo ejecutar

```powershell
python analisis_factorial_exploratorio.py
```

## Fase 3. Clustering y segmentación

Script:

- `clustering.py`

### Propósito

Segmentar productos en grupos homogéneos según variables numéricas comerciales y técnicas.

### Qué hace

- selecciona variables de clustering;
- estandariza datos;
- calcula correlaciones entre variables de segmentación;
- construye clustering jerárquico con Ward;
- genera dendrograma;
- evalúa diferentes valores de `k` con método del codo y silhouette;
- ajusta `K-Means`;
- perfila clusters;
- representa clusters en 2D con PCA;
- imprime una interpretación comercial básica.

### Variables usadas para clustering

- `precio_venta`
- `porcentaje_descuento`
- `numero_calificaciones`
- `numero_resenas`
- `calificacion_promedio`
- `memoria_ram_gb`
- `almacenamiento_gb`
- `indice_popularidad`
- `tasa_participacion_resenas`
- `ahorro_absoluto`
- `indice_valor_calidad`
- `tiene_descuento`

### Visualizaciones generadas

- `clust_fig0_correlaciones.png`
- `clust_fig1_dendrograma.png`
- `clust_fig2_optimo_k.png`
- `clust_fig3_perfil_clusters.png`
- `clust_fig4_silhouette.png`
- `clust_fig5_pca_clusters.png`

### Cómo ejecutar

```powershell
python clustering.py
```

## Fase 4. Pricing Intelligence

Script:

- `pricing.py`

### Propósito

Extraer hallazgos de negocio sobre relación calidad-precio, sobrevaloración, elasticidad del descuento y posicionamiento competitivo.

### Qué hace

- estima relación entre precio y calificación;
- detecta productos potencialmente sobrevalorados;
- analiza elasticidad entre descuento y engagement;
- construye mapa de posicionamiento precio vs popularidad;
- compara precios por modelo y generación;
- calcula ratios de valor como precio por GB y precio por RAM;
- imprime recomendaciones tácticas de pricing.

### Visualizaciones generadas

- `pricing_fig1_sobrevaloracion.png`
- `pricing_fig2_elasticidad_descuento.png`
- `pricing_fig3_mapa_posicionamiento.png`
- `pricing_fig4_precio_modelos.png`
- `pricing_fig5_precio_vs_storage.png`

### Cómo ejecutar

```powershell
python pricing.py
```

## Fase 5. Generación del informe final

Script:

- `generar_informe_afe_apple_products.js`

### Propósito

Construir un documento Word consolidado con resumen del dataset, resultados del AFE, hallazgos clave y figuras exportadas.

### Qué hace

- define estilos y estructura del documento;
- inserta tablas resumen;
- agrega resultados metodológicos e interpretativos;
- incorpora imágenes `.png` generadas en fases anteriores;
- exporta el documento final en formato `.docx`.

### Archivo generado

- `Informe_AFE_Apple_Products.docx`

### Cómo ejecutar

Con `npm`:

```powershell
npm run report
```

O directamente:

```powershell
node generar_informe_afe_apple_products.js
```

## Archivos de salida relevantes

### Datos

- `apple_products.csv`
- `iphone_datos_limpios.csv`
- `iphone_listo_para_spss.csv`
- `iphone_variables_analisis.csv`
- `diccionario_de_datos.csv`

### Figuras del EDA

- `fig1_histogramas.png`
- `fig2_boxplots.png`
- `fig3_violin_segmento.png`
- `fig4_categ_*.png`
- `fig5_qqplots.png`
- `fig6_correlacion.png`
- `fig7_scatter_bivariado.png`
- `fig8_precio_modelo.png`
- `fig9_precio_grupo.png`
- `fig10_pairplot.png`
- `fig11_heatmap_modelos.png`
- `fig12_bubble_multivariado.png`
- `fig13_radar_segmento.png`

### Figuras del AFE

- `fa_fig1_screeplot.png`
- `fa_fig2_cargas.png`
- `fa_fig3_comunalidades.png`
- `fa_fig4_biplot.png`

### Figuras de clustering

- `clust_fig0_correlaciones.png`
- `clust_fig1_dendrograma.png`
- `clust_fig2_optimo_k.png`
- `clust_fig3_perfil_clusters.png`
- `clust_fig4_silhouette.png`
- `clust_fig5_pca_clusters.png`

### Figuras de pricing

- `pricing_fig1_sobrevaloracion.png`
- `pricing_fig2_elasticidad_descuento.png`
- `pricing_fig3_mapa_posicionamiento.png`
- `pricing_fig4_precio_modelos.png`
- `pricing_fig5_precio_vs_storage.png`

### Documento final

- `Informe_AFE_Apple_Products.docx`

## Orden recomendado para reproducir todo el proyecto

```powershell
python main.py
python analisis_explortaorio.py
python analisis_factorial_exploratorio.py
python clustering.py
python pricing.py
npm run report
```

## Notas importantes

- El archivo `analisis_explortaorio.py` está escrito con ese nombre en el repositorio actual; el `README` conserva el nombre real para evitar errores al ejecutar.
- El proyecto genera muchos archivos `.png` en la raíz del repositorio.
- El informe Word depende de que las imágenes ya existan.
- Algunos textos impresos por consola muestran formato orientado a presentación académica y estilo SPSS.
- La carpeta `node_modules/` y el entorno `.venv/` están excluidos por `.gitignore`.

## Posibles mejoras futuras

- mover salidas a carpetas como `data/`, `reports/` y `figures/`;
- agregar argumentos por línea de comandos;
- automatizar el pipeline completo con un solo script;
- separar configuración, utilidades y lógica analítica por módulos;
- incorporar pruebas para validación de transformaciones;
- exportar resultados tabulares adicionales en CSV o Excel.

## Autoría y uso

Repositorio orientado a análisis académico y comercial de productos Apple iPhone. Puede reutilizarse como base para estudios de segmentación, pricing o minería de datos aplicada a catálogos de e-commerce.
