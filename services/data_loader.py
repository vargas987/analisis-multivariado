# services/data_loader.py
import pandas as pd
import numpy as np
import streamlit as st
import io


NUMERIC_COLS = [
    "precio_venta", "precio_lista", "porcentaje_descuento",
    "numero_calificaciones", "numero_resenas", "calificacion_promedio",
    "memoria_ram_gb", "almacenamiento_gb", "indice_popularidad",
    "tasa_participacion_resenas", "ahorro_absoluto", "indice_valor_calidad",
    "tiene_descuento"
]

CATEGORICAL_COLS = [
    "familia_modelo", "segmento_precio", "generacion_iphone",
    "color_producto", "marca"
]


def load_file(uploaded_file) -> pd.DataFrame | None:
    """Lee CSV o Excel y retorna DataFrame."""
    try:
        name = uploaded_file.name.lower()
        if name.endswith(".csv"):
            # Intentar distintos separadores
            content = uploaded_file.read()
            for sep in [",", ";", "\t", "|"]:
                try:
                    df = pd.read_csv(io.BytesIO(content), sep=sep)
                    if df.shape[1] > 1:
                        return _postprocess(df)
                except Exception:
                    continue
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
            return _postprocess(df)
        else:
            st.error("Formato no soportado. Usa CSV o Excel (.xlsx/.xls)")
            return None
    except Exception as e:
        st.error(f"Error al cargar el archivo: {e}")
        return None


def _postprocess(df: pd.DataFrame) -> pd.DataFrame:
    """Limpieza básica post-carga."""
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Coercionar numéricas conocidas
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Eliminar duplicados
    df = df.drop_duplicates()

    # Reset index
    df = df.reset_index(drop=True)
    return df


def get_numeric_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include=[np.number]).columns.tolist()


def get_categorical_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include=["object", "category"]).columns.tolist()


def data_quality_report(df: pd.DataFrame) -> dict:
    total = len(df)
    nulls = df.isnull().sum()
    null_pct = (nulls / total * 100).round(2)
    duplicates = df.duplicated().sum()
    return {
        "total_rows": total,
        "total_cols": len(df.columns),
        "duplicates": int(duplicates),
        "null_report": pd.DataFrame({
            "Columna": nulls.index,
            "Nulos": nulls.values,
            "% Nulos": null_pct.values
        }).query("Nulos > 0").reset_index(drop=True)
    }
