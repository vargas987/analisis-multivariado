# components/sidebar.py
import streamlit as st
from utils.theme import ACCENT, ACCENT2, TEXT_MUTED


def render_logo():
    st.markdown(f"""
    <div style="padding: 12px 0 20px 0; text-align:center;">
        <div style="display:inline-flex; align-items:center; gap:10px;">
            <div style="width:36px;height:36px;background:linear-gradient(135deg,{ACCENT2},{ACCENT});
                        border-radius:10px;display:flex;align-items:center;justify-content:center;
                        font-size:18px;">📊</div>
            <div>
                <div style="font-size:1.1rem;font-weight:700;line-height:1.1;color:white;">
                    Smart Data Lab
                </div>
                <div style="font-size:0.65rem;color:{TEXT_MUTED};text-transform:uppercase;
                             letter-spacing:0.1em;">Analytics Dashboard</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_data_status():
    df = st.session_state.get("df")
    if df is not None:
        n, c = df.shape
        st.markdown(f"""
        <div style="background:rgba(0,212,255,0.08);border:1px solid rgba(0,212,255,0.25);
                    border-radius:10px;padding:12px 14px;margin-bottom:12px;">
            <div style="font-size:0.7rem;color:{TEXT_MUTED};text-transform:uppercase;
                        letter-spacing:0.08em;margin-bottom:6px;">Dataset activo</div>
            <div style="font-size:0.85rem;font-weight:600;color:white;">
                {st.session_state.get('filename','archivo.csv')}
            </div>
            <div style="font-size:0.75rem;color:{TEXT_MUTED};margin-top:4px;">
                {n:,} filas · {c} columnas
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background:rgba(255,61,87,0.08);border:1px solid rgba(255,61,87,0.25);
                    border-radius:10px;padding:12px 14px;margin-bottom:12px;">
            <div style="font-size:0.75rem;color:#FF6B7A;">⚠ Sin dataset cargado</div>
            <div style="font-size:0.7rem;color:{TEXT_MUTED};margin-top:4px;">
                Ir a "Cargar Datos"
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_section_header(icon, title):
    st.markdown(f"""
    <div style="font-size:0.65rem;color:{TEXT_MUTED};text-transform:uppercase;
                letter-spacing:0.12em;padding:16px 0 6px 0;font-weight:600;">
        {icon} {title}
    </div>
    """, unsafe_allow_html=True)
