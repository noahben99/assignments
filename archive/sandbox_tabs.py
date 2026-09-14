import streamlit as st
import pandas as pd

st.set_page_config(
    layout="wide"
)
st.title("Assignment Details")

summary_tab, details_tab, resources_tab, raw_tab = st.tabs(
    ["Summary", "Details", "Resources", "Raw JSON"]
)

with summary_tab:
    st.subheader("Assignment Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Customer", "Contoso")

    with col2:
        st.metric("Status", "Active")

    with col3:
        st.metric("Days Remaining", 12)

    if st.button("Refresh Assignment", key="refresh_summary"):
        st.success("Assignment refreshed")

with details_tab:
    st.subheader("Delivery Details")

    left, right = st.columns(2)

    with left:
        st.write("**Product:** Power BI Upskilling")
        st.write("**Tracking Number:** RMOT2026042705224466")

    with right:
        st.write("**Assignment Type:** Reactive")
        st.write("**Delivery Manager:** Steven Jacobs")

with resources_tab:
    st.subheader("Resources")

    resources = pd.DataFrame(
        [
            {"Name": "Steven", "Role": "CE"},
            {"Name": "Rachel", "Role": "Customer"},
            {"Name": "Raj", "Role": "Architect"},
        ]
    )

    event = st.dataframe(
        resources,
        use_container_width=True,
        on_select="rerun",
        selection_mode="single-row",
    )

    if event.selection.rows:
        selected_resource = resources.iloc[event.selection.rows[0]]
        st.json(selected_resource.to_dict())

with raw_tab:
    st.subheader("Raw Responses")

    with st.expander("Details response", expanded=True):
        st.json(
            {
                "trackingNumber": "RMOT2026042705224466",
                "status": "Active",
                "customer": "Contoso",
            }
        )

    with st.expander("Resources response"):
        st.json(
            [
                {"name": "Steven", "role": "CE"},
                {"name": "Rachel", "role": "Customer"},
            ]
        )