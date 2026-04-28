# components/cards.py
import streamlit as st
from utils.theme import ACCENT, ACCENT2, SUCCESS, WARNING, DANGER, CARD_BG, BORDER, TEXT_MUTED


def kpi_card(label, value, delta=None, icon="📌", delta_color=None):
    delta_html = ""
    if delta is not None:
        color = delta_color or (SUCCESS if str(delta).startswith("+") else DANGER)
        delta_html = f'<div style="font-size:0.78rem;color:{color};margin-top:4px;">{delta}</div>'
    st.markdown(f"""
    <div style="background:{CARD_BG};border:1px solid {BORDER};border-radius:12px;
                padding:18px 20px;transition:border-color 0.2s;">
        <div style="font-size:1.4rem;margin-bottom:6px;">{icon}</div>
        <div style="font-size:0.7rem;color:{TEXT_MUTED};text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:4px;">{label}</div>
        <div style="font-size:1.6rem;font-weight:700;color:white;line-height:1.1;">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def section_title(title, subtitle=None, icon=""):
    sub = f'<p style="font-size:0.85rem;color:{TEXT_MUTED};margin:4px 0 0 0;">{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div style="margin: 8px 0 20px 0;">
        <h2 style="font-size:1.4rem;font-weight:700;color:white;margin:0;">
            {icon} {title}
        </h2>
        {sub}
    </div>
    """, unsafe_allow_html=True)


def insight_box(text, kind="info"):
    colors = {
        "info":    (ACCENT,   "rgba(0,212,255,0.08)"),
        "success": (SUCCESS,  "rgba(0,230,118,0.08)"),
        "warning": (WARNING,  "rgba(255,179,0,0.08)"),
        "danger":  (DANGER,   "rgba(255,61,87,0.08)"),
    }
    border, bg = colors.get(kind, colors["info"])
    icons = {"info": "💡", "success": "✅", "warning": "⚠️", "danger": "🔴"}
    icon = icons.get(kind, "💡")
    st.markdown(f"""
    <div style="background:{bg};border-left:3px solid {border};border-radius:0 8px 8px 0;
                padding:12px 16px;margin:8px 0;font-size:0.85rem;color:white;line-height:1.5;">
        {icon} {text}
    </div>
    """, unsafe_allow_html=True)


def no_data_warning():
    st.markdown(f"""
    <div style="background:rgba(255,61,87,0.08);border:1px solid rgba(255,61,87,0.3);
                border-radius:12px;padding:32px;text-align:center;margin:20px 0;">
        <div style="font-size:2.5rem;margin-bottom:12px;">📂</div>
        <div style="font-size:1.1rem;font-weight:600;color:white;margin-bottom:8px;">
            No hay datos cargados
        </div>
        <div style="font-size:0.85rem;color:{TEXT_MUTED};">
            Ve a la sección <strong style="color:white;">Cargar Datos</strong> 
            para subir tu archivo CSV o Excel.
        </div>
    </div>
    """, unsafe_allow_html=True)
