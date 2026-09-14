
import streamlit as st
from components.dispatch_details.fetch_dispatch import fetch_dispatch as _fetch_dispatch
# Import the component modules used by this tab
# from components.<folder>.<module> import <function>

# Example:
# from components.dispatches.dispatches_datatable import render_dispatches_datatable


def render_dispatch_details_tab():
    """
    Render the dispatch details tab.
    This function should contain ONLY layout orchestration:
    - containers
    - columns
    - expanders
    - calls to component modules
    """

    st.subheader("Dispatch Details")

    if st.session_state['selected_assignment'] is None:
        st.write("No assignment selected.")
        return
    # # # Example layout structure
    # container = st.container()
    print(f"Fetching dispatch details for tracking number: {st.session_state['selected_assignment']['RequestTrackingNumber']}")
    container = st.container()
    with container:
        # Call component functions here
        # render_dispatches_datatable()
        _fetch_dispatch()
        st.json(st.session_state["raw_json"]["CustomerDetails"])
        st.json(st.session_state["raw_json"]["Details"])
        st.json(st.session_state["raw_json"]["IssueDetails"])
        st.json(st.session_state["raw_json"]["AgreementDetails"])
        st.json(st.session_state["raw_json"]["ResourceDetails"])
        st.json(st.session_state["raw_json"]["Contacts"])
        st.json(st.session_state["raw_json"]["Labor"])
        st.json(st.session_state["raw_json"]["LaborAssignmentTotals"])
