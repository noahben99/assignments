import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Layout Test",
    layout="wide"
)

st.title("Assignment Details Layout Experiment")

# ==================================================
# Assignment Summary
# ==================================================

with st.container():

    st.header("Assignment Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Customer", "Contoso")

    with col2:
        st.metric("Status", "Active")

    with col3:
        st.metric("Days Remaining", "12")

    with col4:
        st.metric("Priority", "High")

# ==================================================
# Row 1
# ==================================================

with st.container():

    col1, col2, col3 = st.columns([1,1,1])

    with col1:

        st.subheader("Customer Details")
        st.write("**Product**: Power BI Upskilling")

        st.write("**Delivery Manager**: Steven Jacobs")

        st.write("**Assignment Type**:")
        st.write("Reactive")
       
    with col2:

        st.subheader("Details")

        st.write("**Product**: Power BI Upskilling")

        st.write("**Delivery Manager**: Steven Jacobs")

        st.write("**Assignment Type**:")
        st.write("Reactive")

    with col3:

        st.subheader("Quick Checks")

        st.write("✅ Kickoff Complete")
        st.write("⚠️ Customer Email Due")
        st.write("✅ Workspace Exists")

# ==================================================
# Row 2
# ==================================================

with st.container():

    left, right = st.columns(2)

    with left:

        st.subheader("Timeline")

        timeline = pd.DataFrame(
            [
                {"Date": "2026-08-01", "Event": "Kickoff"},
                {"Date": "2026-08-10", "Event": "Workshop"},
                {"Date": "2026-08-20", "Event": "Review"}
            ]
        )

        st.dataframe(
            timeline,
            use_container_width=True
        )

    with right:

        st.subheader("Resources")

        resources = pd.DataFrame(
            [
                {"Name": "Steven", "Role": "CE"},
                {"Name": "Rachel", "Role": "Customer"},
                {"Name": "Raj", "Role": "Architect"}
            ]
        )

        st.dataframe(
            resources,
            use_container_width=True
        )

# ==================================================
# Row 3
# ==================================================

with st.container():

    st.subheader("Deliverables")

    deliverables = pd.DataFrame(
        [
            {"Deliverable": "Kickoff Deck", "Status": "Complete"},
            {"Deliverable": "Workshop Notes", "Status": "In Progress"},
            {"Deliverable": "Closeout Summary", "Status": "Not Started"}
        ]
    )

    st.dataframe(
        deliverables,
        use_container_width=True
    )

# ==================================================
# Raw JSON
# ==================================================

with st.expander("Raw JSON"):

    st.json(
        {
            "assignmentId": 12345,
            "customer": "Contoso",
            "status": "Active",
            "owner": "Steven Jacobs"
        }
    )

if st.button("Load Details"):
    st.write("Clicked!")    


event = st.dataframe(
    deliverables,
    use_container_width=True,
    on_select="rerun",
    selection_mode="single-row"
)    

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Days Remaining", 12)

with col2:
    st.metric("Emails", 4)

with col3:
    st.metric("Documents", 8)

st.success("Kickoff complete")
st.warning("Customer email overdue")
st.error("Closeout document missing")
st.info("Assignment recently updated")    


with st.expander("Raw Details JSON"):
    st.json( {
                "assignmentId": 12345,
                "customer": "Contoso",
                "status": "Active",
                "owner": "Steven Jacobs"
            })

notes = st.text_area(
    "Investigation Notes"
)

show_json = st.checkbox(
    "Show Raw JSON"
)    

if show_json:
    st.json(
        {
            "assignmentId": 12345,
            "customer": "Contoso",
            "status": "Active",
            "owner": "Steven Jacobs"
        }
    )

route = st.radio(
    "Route",
    [
        "Details",
        "Resources",
        "Timeline"
    ]
)    

suffix = st.selectbox(
    "Route",
    [
        "Details",
        "Resources",
        "Deliverables"
    ]
)

# st.download_button(
#     "Download Details JSON",
#     data=st.json.dumps(
#         {
#             "assignmentId": 12345,
#             "customer": "Contoso",
#             "status": "Active",
#             "owner": "Steven Jacobs"
#         },
#         indent=2
#     ),
#     file_name="details.json"
# )


# st.code(
#     st.json.dumps(
#         {
#             "assignmentId": 12345,
#             "customer": "Contoso",
#             "status": "Active",
#             "owner": "Steven Jacobs"
#         },
#         indent=2
#     ),
#     language="json"
# )


st.link_button(
    "Open ESXP Assignment",
    "https://contoso.com"
)

st.markdown(
    """
    <atps://contoso.com
       Open Assignment
    </a>
    """,
    unsafe_allow_html=True
)


tracking_number = (
    "111"
)

url = (
    f"https://esxp.contoso.com/"
    f"request/{tracking_number}"
)

st.link_button(
    "Open in ESXP",
    url
)


st.dataframe(
    deliverables,
    column_config={
        "assignmentId":
            st.column_config.LinkColumn(
                "Open"
            )
    },
    use_container_width=True
)



from datetime import date

st.title("Streamlit Input Controls Sandbox")

# ==================================================
# Text Input
# ==================================================

customer_name = st.text_input(
    "Customer Name",
    value="Contoso"
)

st.write("Value:", customer_name)

# ==================================================
# Password Input
# ==================================================

api_key = st.text_input(
    "API Key",
    type="password"
)

# ==================================================
# Text Area (multiline)
# ==================================================

notes = st.text_area(
    "Assignment Notes",
    value="Enter notes here...",
    height=120
)

st.write("Notes:", notes)

# ==================================================
# Select Box (dropdown)
# ==================================================

status = st.selectbox(
    "Assignment Status",
    [
        "Dispatched",
        "Reports Pending",
        "Complete"
    ]
)

st.write("Selected:", status)

# ==================================================
# Multi Select
# ==================================================

skills = st.multiselect(
    "Skills",
    [
        "Power BI",
        "Fabric",
        "SQL",
        "Python",
        "Copilot"
    ],
    default=["Power BI", "Python"]
)

st.write("Skills:", skills)

# ==================================================
# Radio Buttons
# ==================================================

priority = st.radio(
    "Priority",
    [
        "Low",
        "Medium",
        "High"
    ]
)

st.write("Priority:", priority)

# ==================================================
# Checkbox
# ==================================================

is_federal = st.checkbox(
    "Federal Engagement"
)

st.write("Federal:", is_federal)

# ==================================================
# Toggle
# ==================================================

show_raw_json = st.toggle(
    "Show Raw JSON"
)

st.write("Show JSON:", show_raw_json)

# ==================================================
# Date Input
# ==================================================

requested_date = st.date_input(
    "Requested Start Date",
    value=date.today()
)

st.write("Date:", requested_date)

# ==================================================
# Number Input
# ==================================================

estimated_hours = st.number_input(
    "Estimated Hours",
    min_value=0,
    max_value=1000,
    value=8
)

st.write("Hours:", estimated_hours)

# ==================================================
# Slider
# ==================================================

completion = st.slider(
    "Completion %",
    min_value=0,
    max_value=100,
    value=50
)

st.write("Completion:", completion)

# ==================================================
# Buttons
# ==================================================

col1, col2, col3 = st.columns(3)

with col1:

    if st.button("Refresh Assignment"):
        st.success("Refresh clicked")

with col2:

    if st.button(
        "Load Details"
        ,key="unique_key"
        ):
        st.success("Load Details clicked")

with col3:

    if st.button("Generate Draft Email"):
        st.success("Generate Draft Email clicked")

# ==================================================
# Link Button
# ==================================================

st.link_button(
    "Open Microsoft",
    "https://www.microsoft.com"
)

# ==================================================
# Form Example
# ==================================================

st.markdown("---")
st.header("Form Example")

with st.form("assignment_form"):

    form_status = st.selectbox(
        "Status",
        [
            "Dispatched",
            "Reports Pending",
            "Complete"
        ]
    )

    form_notes = st.text_area(
        "Notes"
    )

    submitted = st.form_submit_button(
        "Save Assignment"
    )

if submitted:

    payload = {
        "status": form_status,
        "notes": form_notes
    }

    st.success("Form Submitted")

    st.json(payload)

# ==================================================
# File Upload
# ==================================================

uploaded_file = st.file_uploader(
    "Upload File"
)

if uploaded_file:

    st.write(
        "File:",
        uploaded_file.name
    )

# ==================================================
# Color Picker
# ==================================================

color = st.color_picker(
    "Pick a Color",
    "#00FF00"
)

st.write("Color:", color)






st.header("Edit Form Example")

# =====================================
# Simulated API Response
# =====================================

data = {
    "Q1": "Sometimes",
    "Q2": "Always",
    "Q3": "Never"
}

choices = [
    "Always",
    "Most of the time",
    "Sometimes",
    "Rarely",
    "Never"
]

# =====================================
# Edit Form
# =====================================

with st.form("survey_form"):

    q1 = st.selectbox(
        "Q1",
        choices,
        index=choices.index(data["Q1"])
    )

    q2 = st.selectbox(
        "Q2",
        choices,
        index=choices.index(data["Q2"])
    )

    q3 = st.selectbox(
        "Q3",
        choices,
        index=choices.index(data["Q3"])
    )

    submitted = st.form_submit_button(
        "Save Changes"
    )

# =====================================
# Simulated POST Payload
# =====================================

if submitted:

    payload = {
        "Q1": q1,
        "Q2": q2,
        "Q3": q3
    }

    st.success("Ready to send to REST API")

    st.json(payload)