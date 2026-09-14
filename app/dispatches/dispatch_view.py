import sys

sys.path.append(
    r"C:\Users\v-stevjacobs\Projects"
)
import streamlit as st
from services.sql import get_assignments
from utils.utils import calc_assignment_status

def get_assignments_cached():
    if "assignments_df" not in st.session_state:
        st.session_state["assignments_df"] = get_assignments()
    return st.session_state["assignments_df"]

def _prepare_assignments_df():
    df = get_assignments_cached().copy()

    # Add derived status column
    df["Assignment Status"] = df.apply(calc_assignment_status, axis=1)

    # Reorder columns so Assignment Status appears after RequestStatus
    cols = list(df.columns)
    cols.remove("Assignment Status")

    insert_at = cols.index("RequestStatus")
    cols.insert(insert_at, "Assignment Status")

    return df[cols]


def _render_slicers(df):
    # Assignment Category slicer
    category = st.radio(
        "Assignment Category",
        ["All"] + sorted(df["assignmentCategory"].dropna().unique())
    )

    # Request Status slicer
    all_statuses = sorted(df["RequestStatus"].dropna().unique())
    default_statuses = [s for s in all_statuses if s != "Complete"]

    statuses = st.multiselect(
        "Request Status",
        options=all_statuses,
        default=default_statuses
    )

    # Customer slicer depends on category + status
    customer_df = df.copy()

    if category != "All":
        customer_df = customer_df[
            customer_df["assignmentCategory"] == category
        ]

    customer_df = customer_df[
        customer_df["RequestStatus"].isin(statuses)
    ]

    customer_name = st.radio(
        "Customer Name",
        ["All"] + sorted(customer_df["CustomerName"].dropna().unique())
    )

    return category, statuses, customer_name


def _apply_filters(df, category, statuses, customer_name):
    filtered_df = df.copy()

    if category != "All":
        filtered_df = filtered_df[
            filtered_df["assignmentCategory"].str.lower() == category.lower()
        ]

    if customer_name != "All":
        filtered_df = filtered_df[
            filtered_df["CustomerName"] == customer_name
        ]

    filtered_df = filtered_df[
        filtered_df["RequestStatus"].isin(statuses)
    ]

    return filtered_df


def _handle_selection(filtered_df, event):
    selected_rows = event.selection.rows
    previous_tracking_number = st.session_state.get("tracking_number")

    if not selected_rows:
        return

    row_index = selected_rows[0]
    selected_assignment = filtered_df.iloc[row_index]
    tracking_number = selected_assignment["RequestTrackingNumber"]

    if (
        previous_tracking_number is not None
        and tracking_number != previous_tracking_number
    ):
        st.session_state["details_loaded"] = False

    st.session_state["selected_assignment"] = selected_assignment
    st.session_state["tracking_number"] = tracking_number


def render_dispatch_view():
    df = _prepare_assignments_df()

    col_slicers, col_datatable = st.columns([1, 7])

    with col_slicers:
        category, statuses, customer_name = _render_slicers(df)

    filtered_df = _apply_filters(df, category, statuses, customer_name)

    with col_datatable:
        st.write(f"{len(filtered_df)} assignments")

        event = st.dataframe(
            filtered_df,
            width="stretch",
            on_select="rerun",
            height=1000,
            selection_mode="single-row",
            hide_index=True
        )

        _handle_selection(filtered_df, event)
