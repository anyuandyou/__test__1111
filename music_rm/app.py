"""RM — The Rap Poet's Archive & Sonic Lineage (Streamlit entrypoint)."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="RM — The Rap Poet's Archive",
    page_icon=":material/album:",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.html(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background-color: #09131B;
        background-image:
            linear-gradient(108deg, transparent 42%, rgba(226, 236, 248, 0.06) 49%, rgba(232, 242, 255, 0.18) 54%, rgba(210, 226, 246, 0.07) 59%, transparent 66%),
            radial-gradient(ellipse 46% 68% at 64% 12%, rgba(226, 238, 252, 0.24) 0%, rgba(165, 192, 232, 0.11) 36%, transparent 72%),
            radial-gradient(ellipse 58% 55% at 15% 88%, rgba(64, 96, 158, 0.16) 0%, transparent 68%),
            linear-gradient(165deg, #071018 0%, #09151F 50%, #0D1C28 100%);
        background-attachment: fixed;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, #060D14 0%, #0A1621 60%, #0D1B27 100%);
    }
    h1 {
        color: #C9A25D !important;
    }
    [class*="st-key-actions_"] button,
    [class*="st-key-actions_"] a,
    [class*="st-key-actions_"] button span,
    [class*="st-key-actions_"] a span {
        color: #C9A25D !important;
    }
    [class*="st-key-actions_"] button,
    [class*="st-key-actions_"] a {
        border-color: rgba(201, 162, 93, 0.45) !important;
    }
    [class*="st-key-actions_"] button:hover,
    [class*="st-key-actions_"] a:hover {
        border-color: #C9A25D !important;
        background-color: rgba(201, 162, 93, 0.12) !important;
    }
    </style>
    """
)

if "selected_rm_track_id" not in st.session_state:
    st.session_state["selected_rm_track_id"] = "indigo_closer"

with st.sidebar:
    st.markdown("### :material/album: RM · Midnight Gallery")
    st.caption(
        "*\"The last archive of my twenties — blue like denim, vast like sky.\"* "
        "— A midnight gallery of RM's solo chronicle and sonic kinship."
    )
    st.divider()

discography_page = st.Page(
    "app_pages/discography.py",
    title="Discography archive",
    icon=":material/library_music:",
    default=True,
)
lineage_page = st.Page(
    "app_pages/sonic_lineage.py",
    title="Sonic lineage & echoes",
    icon=":material/explore:",
)

pg = st.navigation([discography_page, lineage_page])
pg.run()
