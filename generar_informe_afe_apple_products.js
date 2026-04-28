const {
    Document,
    Packer,
    Paragraph,
    TextRun,
    HeadingLevel,
    AlignmentType,
    BorderStyle,
    Header,
    Footer,
    PageBreak,
    ImageRun,
    Table,
    TableRow,
    TableCell,
    WidthType,
    VerticalAlign,
    ShadingType,
} = require("docx");
const fs = require("fs");
const path = require("path");
const sizeOf = require("image-size");

// -----------------------------------------------------------------------------
// 1. CONFIGURACION GENERAL
// -----------------------------------------------------------------------------

const OUTPUT_FILE = path.join(process.cwd(), "Informe_AFE_Apple_Products.docx");
const IMG_DIR = process.cwd();

const C_PRIMARY = "1D3557";
const C_SECONDARY = "457B9D";
const C_ACCENT = "B56576";
const C_LIGHT = "F1F5F9";
const C_TEXT = "333333";
const C_BORDER = "D9E2EC";
const C_WHITE = "FFFFFF";

const MARGIN = 1440;
const PAGE_WIDTH = 12240;
const PAGE_HEIGHT = 15840;
const CONTENT_WIDTH = PAGE_WIDTH - MARGIN * 2;

const tableBorder = {
    top: { style: BorderStyle.SINGLE, size: 1, color: C_BORDER },
    bottom: { style: BorderStyle.SINGLE, size: 1, color: C_BORDER },
    left: { style: BorderStyle.SINGLE, size: 1, color: C_BORDER },
    right: { style: BorderStyle.SINGLE, size: 1, color: C_BORDER },
};

// -----------------------------------------------------------------------------
// 2. DATOS DEL DOCUMENTO
// -----------------------------------------------------------------------------

const datasetSummary = [
    { label: "Registros (filas)", value: "62" },
    { label: "Variables totales", value: "19" },
    { label: "Variables numericas analizadas", value: "11" },
    { label: "Variables categoricas analizadas", value: "4" },
    { label: "Valores nulos", value: "0" },
    { label: "Modelos unicos", value: "12" },
    { label: "Productos con descuento", value: "77.4%" },
    { label: "Rating promedio general", value: "4.58" },
];

const afeVariables = [
    { label: "precio_venta", value: "Incluida" },
    { label: "precio_lista", value: "Incluida" },
    { label: "descuento_pct", value: "Incluida" },
    { label: "num_ratings", value: "Incluida" },
    { label: "num_reviews", value: "Incluida" },
    { label: "estrellas", value: "Incluida" },
    { label: "ram_gb", value: "Incluida" },
    { label: "storage_gb", value: "Incluida" },
];

const keyFindings = [
    "El dataset presenta buena calidad estructural: 62 registros, 19 variables y ausencia de valores nulos.",
    "El precio de venta promedio es 80,073.89 rupias, con un rango entre 29,999 y 140,900 rupias.",
    "La popularidad comercial esta muy concentrada: num_ratings y num_reviews muestran fuerte asimetria positiva.",
    "Existe una colinealidad extrema entre num_ratings y num_reviews (r = 0.9991), por lo que representan practicamente la misma senal de mercado.",
    "El AFE identifica 3 factores con criterio de Kaiser que explican 84.15% de la varianza total.",
    "La prueba de Bartlett es significativa (chi-cuadrado = 897.29; gl = 28; p < 0.001), por lo que existe estructura correlacional suficiente.",
    "La adecuacion muestral global es limitada (KMO = 0.5864), asi que la interpretacion factorial debe hacerse con cautela.",
    "La solucion rotada sugiere tres dimensiones de negocio: valor premium, popularidad comercial y estrategia promocional/capacidad tecnica."
];

const adequacyRows = [
    { indicador: "KMO global", valor: "0.5864", interpretacion: "Adecuacion baja; interpretar con cautela" },
    { indicador: "Bartlett chi-cuadrado", valor: "897.2942", interpretacion: "Correlaciones suficientes para AFE" },
    { indicador: "Bartlett gl", valor: "28", interpretacion: "Modelo con 8 variables observadas" },
    { indicador: "Bartlett sig.", valor: "0.0000", interpretacion: "Resultado significativo (p < 0.001)" },
];

const factorVarianceRows = [
    { factor: "1", eigen: "4.4001", variance: "55.0011%", cumulative: "55.0011%" },
    { factor: "2", eigen: "1.3118", variance: "16.3979%", cumulative: "71.3990%" },
    { factor: "3", eigen: "1.0197", variance: "12.7460%", cumulative: "84.1450%" },
];

const rotatedLoadingsRows = [
    { variable: "precio_venta", f1: "-0.9315", f2: ".", f3: "." },
    { variable: "precio_lista", f1: "-0.9018", f2: ".", f3: "." },
    { variable: "descuento_pct", f1: "0.7017", f2: ".", f3: "0.5835" },
    { variable: "num_ratings", f1: "0.8979", f2: ".", f3: "." },
    { variable: "num_reviews", f1: "0.8959", f2: ".", f3: "." },
    { variable: "estrellas", f1: ".", f2: "0.5603", f3: "." },
    { variable: "ram_gb", f1: "-0.5404", f2: ".", f3: "0.7623" },
    { variable: "storage_gb", f1: "-0.4420", f2: "-0.8288", f3: "." },
];

const factorInterpretation = [
    "Factor 1. Valor premium y traccion comercial: concentra precio_venta, precio_lista, num_ratings, num_reviews, descuento_pct, ram_gb y storage_gb. Refleja una mezcla de posicionamiento premium con volumen de mercado.",
    "Factor 2. Satisfaccion percibida y configuracion: destaca estrellas y storage_gb. Este factor separa la valoracion promedio del cliente respecto al eje principal de precio-popularidad.",
    "Factor 3. Capacidad tecnica y promocion: concentra ram_gb y descuento_pct. Sugiere que ciertas configuraciones con mayor RAM se asocian a dinamicas promocionales diferenciadas.",
];

const methodologicalNotes = [
    "Software sugerido: IBM SPSS Statistics.",
    "Ruta en SPSS: Analyze > Dimension Reduction > Factor.",
    "Extraccion empleada en el script actual: analisis de componentes principales.",
    "Rotacion: Varimax con normalizacion Kaiser.",
    "Criterio de retencion: autovalores mayores a 1.",
    "Supresion sugerida en matriz rotada: cargas absolutas menores a 0.40.",
];

const figures = [
    {
        file: "fig1_histogramas.png",
        title: "Figura 1",
        caption: "Histogramas y curvas KDE de las variables numericas.",
        note: "La figura muestra dispersion amplia en precios, ratings y almacenamiento. Las variables de popularidad presentan colas derechas pronunciadas."
    },
    {
        file: "fig2_boxplots.png",
        title: "Figura 2",
        caption: "Boxplots para deteccion de outliers.",
        note: "Los outliers se concentran sobre todo en variables comerciales de volumen, lo que sugiere presencia de modelos altamente dominantes."
    },
    {
        file: "fig3_violin_segmento.png",
        title: "Figura 3",
        caption: "Distribucion del precio de venta y ratings por segmento.",
        note: "Los segmentos medio y premium concentran la mayor parte del catalogo y exhiben dispersion relevante en precio y recepcion comercial."
    },
    {
        file: "fig4_categ_modelo.png",
        title: "Figura 4",
        caption: "Frecuencia por familia de modelo.",
        note: "La composicion del dataset incluye 12 modelos unicos, con predominio de lineas comerciales mas representadas dentro del catalogo analizado."
    },
    {
        file: "fig4_categ_segmento.png",
        title: "Figura 5",
        caption: "Distribucion por segmento de precio.",
        note: "El segmento medio domina la muestra, seguido del premium, mientras el economico representa una proporcion menor."
    },
    {
        file: "fig4_categ_generacion.png",
        title: "Figura 6",
        caption: "Distribucion por generacion de iPhone.",
        note: "La mezcla generacional permite comparar modelos legacy y modelos recientes dentro de un mismo espacio comercial."
    },
    {
        file: "fig4_categ_color.png",
        title: "Figura 7",
        caption: "Distribucion por color de producto.",
        note: "La variacion cromatica funciona como descriptor comercial, aunque no participa del AFE por su naturaleza categorica."
    },
    {
        file: "fig5_qqplots.png",
        title: "Figura 8",
        caption: "Q-Q plots y prueba de normalidad.",
        note: "Las variables no siguen normalidad estricta, especialmente las de popularidad, lo que es coherente con el comportamiento de mercados digitales."
    },
    {
        file: "fig6_correlacion.png",
        title: "Figura 9",
        caption: "Matriz de correlacion de Pearson.",
        note: "Se observa una relacion muy alta entre precio_venta y precio_lista, asi como entre num_ratings y num_reviews."
    },
    {
        file: "fig7_scatter_bivariado.png",
        title: "Figura 10",
        caption: "Diagramas de dispersion bivariados clave.",
        note: "La figura permite visualizar la asociacion entre precio, ratings, descuento y RAM en los principales cruces exploratorios."
    },
    {
        file: "fig8_precio_modelo.png",
        title: "Figura 11",
        caption: "Comparativa del precio de venta por modelo.",
        note: "La estructura de precios confirma diferencias claras entre lineas de entrada, gama media y alta gama."
    },
    {
        file: "fig9_precio_grupo.png",
        title: "Figura 12",
        caption: "Comparativa del precio por grupo o segmento.",
        note: "Los grupos de precio muestran separacion suficiente para justificar analisis de segmentacion posterior."
    },
    {
        file: "fig10_pairplot.png",
        title: "Figura 13",
        caption: "Pairplot multivariado de las variables numericas.",
        note: "El pairplot resume patrones lineales y dispersiones diferenciadas entre precio, popularidad y configuracion tecnica."
    },
    {
        file: "fig11_heatmap_modelos.png",
        title: "Figura 14",
        caption: "Heatmap comparativo entre modelos.",
        note: "La visual evidencia perfiles distintos de producto, especialmente en precio, RAM, almacenamiento y popularidad."
    },
    {
        file: "fig12_bubble_multivariado.png",
        title: "Figura 15",
        caption: "Grafico de burbujas multivariado.",
        note: "Integra precio, popularidad y configuracion en una sola vista, util para identificar productos con mayor traccion comercial."
    },
    {
        file: "fig13_radar_segmento.png",
        title: "Figura 16",
        caption: "Radar comparativo por segmento.",
        note: "El radar resume diferencias relativas entre segmentos economico, medio y premium."
    },
    {
        file: "fa_fig1_screeplot.png",
        title: "Figura 17",
        caption: "Scree plot y varianza acumulada del AFE.",
        note: "El criterio de Kaiser retiene tres factores, cuya varianza acumulada alcanza 84.15%."
    },
    {
        file: "fa_fig2_cargas.png",
        title: "Figura 18",
        caption: "Heatmap de cargas factoriales rotadas.",
        note: "Las cargas resaltan la estructura de tres factores y muestran que varias variables comerciales se concentran en el primer componente."
    },
    {
        file: "fa_fig3_comunalidades.png",
        title: "Figura 19",
        caption: "Grafico de comunalidades.",
        note: "El script actual reporta comunalidades altas, aunque su lectura debe hacerse en conjunto con el KMO global bajo."
    },
    {
        file: "fa_fig4_biplot.png",
        title: "Figura 20",
        caption: "Biplot factorial de variables.",
        note: "La proyeccion bidimensional facilita la lectura conjunta de precio, almacenamiento, RAM, popularidad y calificacion."
    },
];

// -----------------------------------------------------------------------------
// 3. HELPERS DE ESTILO
// -----------------------------------------------------------------------------

function run(text, opts = {}) {
    return new TextRun({
        text,
        font: "Times New Roman",
        size: opts.size ?? 24,
        bold: opts.bold ?? false,
        italics: opts.italic ?? false,
        color: opts.color ?? C_TEXT,
        break: opts.break ?? 0,
    });
}

function p(text, opts = {}) {
    return new Paragraph({
        alignment: opts.align ?? AlignmentType.JUSTIFIED,
        spacing: { before: opts.before ?? 120, after: opts.after ?? 120, line: 360 },
        indent: opts.indent === false ? undefined : { firstLine: 720 },
        children: [run(text, opts)],
    });
}

function pMixed(runs, opts = {}) {
    return new Paragraph({
        alignment: opts.align ?? AlignmentType.JUSTIFIED,
        spacing: { before: opts.before ?? 120, after: opts.after ?? 120, line: 360 },
        indent: opts.indent === false ? undefined : { firstLine: 720 },
        children: runs.map((item) => run(item.text, item)),
    });
}

function H1(text) {
    return new Paragraph({
        heading: HeadingLevel.HEADING_1,
        alignment: AlignmentType.CENTER,
        spacing: { before: 360, after: 180 },
        children: [run(text.toUpperCase(), { size: 28, bold: true, color: C_PRIMARY })],
    });
}

function H2(text) {
    return new Paragraph({
        heading: HeadingLevel.HEADING_2,
        spacing: { before: 260, after: 120 },
        children: [run(text, { size: 26, bold: true, color: C_PRIMARY })],
    });
}

function bullet(text) {
    return new Paragraph({
        alignment: AlignmentType.LEFT,
        spacing: { before: 60, after: 60, line: 360 },
        indent: { left: 720, hanging: 360 },
        children: [run(`• ${text}`)],
    });
}

function centered(text, opts = {}) {
    return new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: opts.before ?? 60, after: opts.after ?? 60, line: 360 },
        children: [run(text, opts)],
    });
}

function headerCell(text, width) {
    return new TableCell({
        width: { size: width, type: WidthType.DXA },
        borders: tableBorder,
        shading: { fill: C_PRIMARY, type: ShadingType.CLEAR },
        verticalAlign: VerticalAlign.CENTER,
        margins: { top: 100, bottom: 100, left: 120, right: 120 },
        children: [
            new Paragraph({
                alignment: AlignmentType.CENTER,
                children: [run(text, { size: 21, bold: true, color: C_WHITE })],
            }),
        ],
    });
}

function dataCell(text, width, fill, align = AlignmentType.LEFT) {
    return new TableCell({
        width: { size: width, type: WidthType.DXA },
        borders: tableBorder,
        shading: { fill, type: ShadingType.CLEAR },
        verticalAlign: VerticalAlign.CENTER,
        margins: { top: 90, bottom: 90, left: 120, right: 120 },
        children: [
            new Paragraph({
                alignment: align,
                children: [run(String(text), { size: 21 })],
            }),
        ],
    });
}

function simpleTable(rows) {
    return new Table({
        width: { size: CONTENT_WIDTH, type: WidthType.DXA },
        rows: [
            new TableRow({
                children: [
                    headerCell("Indicador", CONTENT_WIDTH * 0.42),
                    headerCell("Valor", CONTENT_WIDTH * 0.58),
                ],
            }),
            ...rows.map((row, index) => {
                const fill = index % 2 === 0 ? C_WHITE : C_LIGHT;
                return new TableRow({
                    children: [
                        dataCell(row.label, CONTENT_WIDTH * 0.42, fill),
                        dataCell(row.value, CONTENT_WIDTH * 0.58, fill),
                    ],
                });
            }),
        ],
    });
}

function genericTable(headers, rows, widths) {
    return new Table({
        width: { size: CONTENT_WIDTH, type: WidthType.DXA },
        rows: [
            new TableRow({
                children: headers.map((header, index) => headerCell(header, CONTENT_WIDTH * widths[index])),
            }),
            ...rows.map((row, rowIndex) => {
                const fill = rowIndex % 2 === 0 ? C_WHITE : C_LIGHT;
                return new TableRow({
                    children: row.map((value, colIndex) =>
                        dataCell(
                            value,
                            CONTENT_WIDTH * widths[colIndex],
                            fill,
                            colIndex === 0 ? AlignmentType.LEFT : AlignmentType.CENTER
                        )
                    ),
                });
            }),
        ],
    });
}

function getImageDimensions(filePath, maxWidthPx = 560, maxHeightPx = 700) {
    const { width, height } = sizeOf.imageSize(filePath);
    if (!width || !height) {
        return { width: maxWidthPx, height: Math.round(maxWidthPx * 0.7) };
    }

    const ratio = Math.min(maxWidthPx / width, maxHeightPx / height);
    return {
        width: Math.max(100, Math.round(width * ratio)),
        height: Math.max(100, Math.round(height * ratio)),
    };
}

function figureBlock(meta) {
    const filePath = path.join(IMG_DIR, meta.file);

    if (!fs.existsSync(filePath)) {
        return [
            centered(meta.title, { bold: true, size: 24, color: C_PRIMARY, before: 180, after: 60 }),
            p(`No se encontro la imagen ${meta.file}.`, { indent: false, italic: true, color: C_ACCENT }),
        ];
    }

    const buffer = fs.readFileSync(filePath);
    const dims = getImageDimensions(filePath);

    return [
        centered(meta.title, { bold: true, size: 24, color: C_PRIMARY, before: 240, after: 60 }),
        centered(meta.caption, { italic: true, size: 22, color: C_TEXT, before: 0, after: 120 }),
        new Paragraph({
            alignment: AlignmentType.CENTER,
            spacing: { before: 60, after: 120 },
            children: [
                new ImageRun({
                    data: buffer,
                    transformation: {
                        width: dims.width,
                        height: dims.height,
                    },
                }),
            ],
        }),
        pMixed(
            [
                { text: "Nota. ", italic: true, bold: true, size: 22 },
                { text: meta.note, italic: true, size: 22 },
            ],
            { indent: false, before: 0, after: 180 }
        ),
    ];
}

// -----------------------------------------------------------------------------
// 4. CONSTRUCCION DEL CONTENIDO
// -----------------------------------------------------------------------------

const children = [
    centered("ANALISIS EXPLORATORIO Y FACTORIAL DEL DATASET APPLE PRODUCTS", {
        size: 32,
        bold: true,
        color: C_PRIMARY,
        before: 900,
        after: 280,
    }),
    centered("Informe academico tipo SPSS con EDA, AFE y figuras del proyecto", {
        size: 24,
        italic: true,
        color: C_SECONDARY,
        before: 0,
        after: 440,
    }),
    centered("Proyecto: apple_products", { size: 24, before: 0, after: 80 }),
    centered("Dataset base: iphone_listo_para_spss.csv", { size: 24, before: 0, after: 80 }),
    centered("Autor: [Nombre del estudiante]", { size: 24, before: 0, after: 80 }),
    centered("Institucion: [Universidad o institucion]", { size: 24, before: 0, after: 80 }),
    centered("Curso: [Nombre del curso]", { size: 24, before: 0, after: 80 }),
    centered("Fecha: 27 de abril de 2026", { size: 24, before: 0, after: 600 }),
    new Paragraph({ children: [new PageBreak()] }),

    H1("Resumen"),
    p("El presente informe documenta el analisis exploratorio de datos y el analisis factorial exploratorio aplicado al dataset de productos Apple iPhone comercializados en un entorno de e-commerce. La base contiene 62 registros y 19 variables, sin valores nulos, con 12 modelos unicos y predominio de segmentos medio y premium. En el plano descriptivo, los precios y la popularidad comercial muestran dispersion elevada y fuerte heterogeneidad entre productos."),
    p("Desde el enfoque factorial, se trabajaron ocho variables numericas vinculadas con precio, descuento, popularidad, calificacion, RAM y almacenamiento. La prueba de Bartlett resulto significativa, lo que confirma la existencia de estructura correlacional apta para un AFE. No obstante, la medida KMO global fue 0.5864, por lo que la solucion de tres factores debe interpretarse como una aproximacion util pero metodologicamente cautelosa. Los tres factores retenidos explican 84.15% de la varianza total."),

    H1("Descripcion Del Dataset"),
    p("El archivo preparado para el analisis en SPSS integra variables originales y derivadas del catalogo de iPhones. Entre ellas se incluyen precio de venta, precio de lista, porcentaje de descuento, numero de calificaciones, numero de resenas, estrellas, memoria RAM, almacenamiento, indicadores de popularidad y metricas de valor comercial."),
    simpleTable(datasetSummary),

    H1("Variables Del AFE"),
    p("Para el analisis factorial se seleccionaron unicamente variables numericas con significado comercial y tecnico. Las variables categoricas, identificadores y nombres de producto fueron excluidos del modelo factorial por no cumplir el supuesto de medicion cuantitativa directa."),
    simpleTable(afeVariables),

    H1("Hallazgos Principales"),
    ...keyFindings.map((item) => bullet(item)),

    H1("Procedimiento En SPSS"),
    p("El procedimiento replicable en SPSS corresponde a Analyze > Dimension Reduction > Factor. La extraccion puede ejecutarse con Componentes Principales y la rotacion recomendada para este informe es Varimax con normalizacion Kaiser. Tambien conviene solicitar KMO, Bartlett, matriz de correlaciones y supresion de cargas menores a 0.40."),
    ...methodologicalNotes.map((item) => bullet(item)),

    H1("Resultados Del AFE"),
    H2("Adecuacion Muestral"),
    p("La adecuacion factorial del conjunto es mixta. La prueba de Bartlett confirma correlaciones suficientes para modelar una estructura latente; sin embargo, el KMO global se ubica por debajo de 0.60, lo que indica una base util para exploracion inicial, aunque no especialmente robusta para sostener una solucion factorial estable sin reservas."),
    genericTable(
        ["Indicador", "Valor", "Interpretacion"],
        adequacyRows.map((row) => [row.indicador, row.valor, row.interpretacion]),
        [0.28, 0.16, 0.56]
    ),

    H2("Varianza Explicada"),
    p("El criterio de Kaiser retuvo tres factores con autovalores mayores a 1. En conjunto, estos factores explican 84.15% de la varianza total, lo que ofrece una reduccion dimensional informativa para fines descriptivos y de segmentacion posterior."),
    genericTable(
        ["Factor", "Autovalor", "% Varianza", "% Acumulado"],
        factorVarianceRows.map((row) => [row.factor, row.eigen, row.variance, row.cumulative]),
        [0.16, 0.22, 0.28, 0.34]
    ),

    H2("Matriz Rotada"),
    p("La solucion rotada Varimax concentra la mayor parte de las cargas en el primer factor, con aportes secundarios en los factores segundo y tercero. Esto sugiere que el mercado observado esta dominado por una dimension principal que combina precio, traccion comercial y parte de la configuracion tecnica."),
    genericTable(
        ["Variable", "Factor 1", "Factor 2", "Factor 3"],
        rotatedLoadingsRows.map((row) => [row.variable, row.f1, row.f2, row.f3]),
        [0.34, 0.22, 0.22, 0.22]
    ),

    H2("Interpretacion Factorial"),
    ...factorInterpretation.map((item) => p(item)),
    p("Debe destacarse que la correlacion casi perfecta entre num_ratings y num_reviews incrementa el peso del primer factor y reduce la independencia real entre indicadores de popularidad. En un refinamiento futuro convendria eliminar una de estas dos variables o trabajar con un indice compuesto para mejorar la parsimonia del modelo."),

    H1("Interpretacion Gerencial"),
    p("Desde una perspectiva de negocio, el dataset sugiere que la posicion competitiva de los iPhones en el catalogo esta determinada por una combinacion de precio premium, volumen de interaccion del mercado y configuracion tecnica. Los modelos con mayor precio no solo se diferencian por su posicionamiento, sino tambien por su volumen de visibilidad y respuesta del consumidor."),
    p("El tercer factor sugiere una relacion entre estrategia promocional y configuraciones de RAM, lo que puede interpretarse como un ajuste comercial para movilizar ciertas variantes. En consecuencia, el AFE ofrece una base razonable para continuar con analisis de clustering, mapas de posicionamiento o modelos de pricing intelligence."),

    H1("Figuras Del Proyecto"),
];

figures.forEach((figure, index) => {
    children.push(...figureBlock(figure));
    if ((index + 1) % 2 === 0 && index !== figures.length - 1) {
        children.push(new Paragraph({ children: [new PageBreak()] }));
    }
});

children.push(
    new Paragraph({ children: [new PageBreak()] }),
    H1("Conclusiones"),
    p("El analisis exploratorio confirma que el dataset apple_products es consistente y suficientemente informativo para describir patrones de precio, popularidad y configuracion tecnica dentro del catalogo de iPhones. La ausencia de valores nulos y la diversidad de modelos respaldan su uso en analisis descriptivos y de segmentacion."),
    p("El analisis factorial exploratorio retuvo tres factores que explican 84.15% de la varianza total. Pese a ello, el KMO de 0.5864 indica que la solucion debe interpretarse con cautela y como un resultado exploratorio inicial. La evidencia apunta a tres dimensiones utiles para negocio: valor premium, satisfaccion/configuracion y estrategia promocional-capacidad tecnica."),
    p("Como siguiente paso metodologico, se recomienda estimar un modelo refinado reduciendo colinealidad entre variables de popularidad y posteriormente aplicar clustering sobre puntajes factoriales o sobre variables estandarizadas seleccionadas.", { after: 220 }),
    H1("Referencias"),
    p("IBM Corp. (2026). IBM SPSS Statistics documentation.", { indent: false }),
    p("Hair, J. F., Black, W. C., Babin, B. J., & Anderson, R. E. (2019). Multivariate data analysis (8th ed.). Cengage.", { indent: false }),
    p("Jolliffe, I. T., & Cadima, J. (2016). Principal component analysis: A review and recent developments. Philosophical Transactions of the Royal Society A, 374(2065).", { indent: false }),
    p("Dataset interno del proyecto apple_products procesado en Python para su posterior analisis en SPSS.", { indent: false })
);

// -----------------------------------------------------------------------------
// 5. DOCUMENTO WORD
// -----------------------------------------------------------------------------

const doc = new Document({
    styles: {
        default: {
            document: {
                run: {
                    font: "Times New Roman",
                    size: 24,
                    color: C_TEXT,
                },
            },
        },
    },
    sections: [
        {
            properties: {
                page: {
                    size: { width: PAGE_WIDTH, height: PAGE_HEIGHT },
                    margin: { top: MARGIN, right: MARGIN, bottom: MARGIN, left: MARGIN },
                },
            },
            headers: {
                default: new Header({
                    children: [
                        new Paragraph({
                            alignment: AlignmentType.RIGHT,
                            spacing: { after: 60 },
                            border: {
                                bottom: { style: BorderStyle.SINGLE, size: 4, color: C_PRIMARY },
                            },
                            children: [
                                run("Apple Products · EDA + AFE", {
                                    size: 18,
                                    color: "666666",
                                }),
                            ],
                        }),
                    ],
                }),
            },
            footers: {
                default: new Footer({
                    children: [
                        new Paragraph({
                            alignment: AlignmentType.CENTER,
                            spacing: { before: 60 },
                            border: {
                                top: { style: BorderStyle.SINGLE, size: 4, color: C_PRIMARY },
                            },
                            children: [
                                run("Documento generado automaticamente con Node.js y docx", {
                                    size: 18,
                                    color: "666666",
                                }),
                            ],
                        }),
                    ],
                }),
            },
            children,
        },
    ],
});

// -----------------------------------------------------------------------------
// 6. EXPORTACION
// -----------------------------------------------------------------------------

Packer.toBuffer(doc)
    .then((buffer) => {
        fs.writeFileSync(OUTPUT_FILE, buffer);
        console.log(`Documento generado exitosamente: ${OUTPUT_FILE}`);
    })
    .catch((error) => {
        console.error("Error al generar el documento:", error);
        process.exit(1);
    });
