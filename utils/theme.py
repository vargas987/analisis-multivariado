# utils/theme.py

PRIMARY = "#0A0F1E"
SECONDARY = "#0D1B2A"
ACCENT = "#00D4FF"
ACCENT2 = "#7C3AED"
SUCCESS = "#00E676"
WARNING = "#FFB300"
DANGER = "#FF3D57"
TEXT = "#E8EDF5"
TEXT_MUTED = "#7A8BA0"
CARD_BG = "#111827"
BORDER = "#1E2D3D"

PLOTLY_TEMPLATE = "plotly_dark"

PLOTLY_COLORS = [
    "#00D4FF", "#7C3AED", "#00E676", "#FFB300",
    "#FF3D57", "#FF6B35", "#A78BFA", "#34D399",
    "#F472B6", "#FBBF24"
]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {{
    font-family: 'Space Grotesk', sans-serif;
    background-color: {PRIMARY};
    color: {TEXT};
}}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: {SECONDARY} !important;
    border-right: 1px solid {BORDER};
}}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label {{
    color: {TEXT_MUTED} !important;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}}

/* Metrics */
[data-testid="stMetric"] {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 20px;
    transition: border-color 0.2s;
}}
[data-testid="stMetric"]:hover {{
    border-color: {ACCENT};
}}
[data-testid="stMetricLabel"] {{
    color: {TEXT_MUTED} !important;
    font-size: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}}
[data-testid="stMetricValue"] {{
    color: {TEXT} !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
}}
[data-testid="stMetricDelta"] {{
    font-size: 0.8rem !important;
}}

/* Tabs */
[data-testid="stTabs"] [data-baseweb="tab-list"] {{
    background: {CARD_BG};
    border-radius: 10px;
    padding: 4px;
    border: 1px solid {BORDER};
    gap: 4px;
}}
[data-testid="stTabs"] [data-baseweb="tab"] {{
    background: transparent;
    border-radius: 8px;
    color: {TEXT_MUTED};
    font-weight: 500;
    font-size: 0.85rem;
    padding: 8px 16px;
    border: none;
}}
[data-testid="stTabs"] [aria-selected="true"] {{
    background: {ACCENT2} !important;
    color: white !important;
}}

/* Headers */
h1 {{ 
    font-weight: 700; 
    font-size: 1.9rem !important;
    color: {TEXT} !important;
    letter-spacing: -0.02em;
}}
h2 {{ 
    font-weight: 600; 
    font-size: 1.3rem !important;
    color: {TEXT} !important;
}}
h3 {{ 
    font-weight: 500; 
    font-size: 1.05rem !important;
    color: {TEXT_MUTED} !important;
}}

/* Dataframe */
[data-testid="stDataFrame"] {{
    border: 1px solid {BORDER};
    border-radius: 10px;
    overflow: hidden;
}}

/* Buttons */
.stButton > button {{
    background: linear-gradient(135deg, {ACCENT2}, {ACCENT});
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.85rem;
    padding: 10px 20px;
    transition: opacity 0.2s, transform 0.1s;
}}
.stButton > button:hover {{
    opacity: 0.9;
    transform: translateY(-1px);
}}

/* Upload */
[data-testid="stFileUploader"] {{
    background: {CARD_BG};
    border: 2px dashed {BORDER};
    border-radius: 12px;
    padding: 20px;
    transition: border-color 0.2s;
}}
[data-testid="stFileUploader"]:hover {{
    border-color: {ACCENT};
}}

/* Divider */
hr {{
    border-color: {BORDER} !important;
    margin: 1rem 0 !important;
}}

/* Expander */
[data-testid="stExpander"] {{
    background: {CARD_BG};
    border: 1px solid {BORDER} !important;
    border-radius: 10px;
}}

/* Info / Warning / Success boxes */
[data-testid="stInfo"] {{
    background: rgba(0,212,255,0.08);
    border-left: 3px solid {ACCENT};
    border-radius: 8px;
}}
[data-testid="stSuccess"] {{
    background: rgba(0,230,118,0.08);
    border-left: 3px solid {SUCCESS};
    border-radius: 8px;
}}
[data-testid="stWarning"] {{
    background: rgba(255,179,0,0.08);
    border-left: 3px solid {WARNING};
    border-radius: 8px;
}}

/* Scrollbar */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: {PRIMARY}; }}
::-webkit-scrollbar-thumb {{ background: {BORDER}; border-radius: 3px; }}
::-webkit-scrollbar-thumb:hover {{ background: {TEXT_MUTED}; }}

/* Hide Streamlit branding */
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
[data-testid="stDecoration"] {{display: none;}}
</style>
"""
