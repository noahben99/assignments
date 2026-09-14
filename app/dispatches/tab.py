
import streamlit as st

# Import the component modules used by this tab
# from components.<folder>.<module> import <function>

# Example:
from dispatches.dispatch_view import render_dispatch_view



def render_dispatches_tab():
    """
    Render the dispatches tab.
    This function should contain ONLY layout orchestration:
    - containers
    - columns
    - expanders
    - calls to component modules
    """

    st.subheader("Dispatches")

    # Example layout structure
    render_dispatch_view()

    