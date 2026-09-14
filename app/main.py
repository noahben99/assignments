import sys

sys.path.append(
    r"C:\Users\v-stevjacobs\Projects"
)


import streamlit as st

# --- Session State Initialization ---
if "selected_assignment" not in st.session_state:
    st.session_state["selected_assignment"] = None

if "tracking_number" not in st.session_state:
    st.session_state["tracking_number"] = None

if "details_loaded" not in st.session_state:
    st.session_state["details_loaded"] = False

if "loaded_tracking_number" not in st.session_state:
    st.session_state["loaded_tracking_number"] = None

if "details_loaded2" not in st.session_state:
    st.session_state["details_loaded2"] = False

if "raw_json" not in st.session_state:
    st.session_state["raw_json"] = {}


# --- Page Config ---

st.set_page_config(page_title="Assignments", layout="wide")
st.title("Assignments Dashboard")

# --- Import Tab Renderers ---
from dataverse.tab import render_dataverse_tab
from dispatches.tab import render_dispatches_tab
from dispatch_details.tab import render_dispatch_details_tab
from raw_data.tab import render_raw_data_tab

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    "Dataverse",
    "Dispatches",
    "Dispatch Details",
    "Raw Data"
])

with tab1:
    render_dataverse_tab()

with tab2:
    render_dispatches_tab()

with tab3:
    render_dispatch_details_tab()

with tab4:
    render_raw_data_tab()
    pass