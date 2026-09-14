import sys

sys.path.append(
    r"C:\Users\v-stevjacobs\Projects"
)


import json
import streamlit as st
from datetime import datetime
from services.sql import get_assignments
from services.dataverse_crud import get_engagements, get_engagement
from services.esxp import get_labor, get_route
from concurrent.futures import ThreadPoolExecutor






# ==================================================
# Session State Initialization
# ==================================================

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

# ==================================================
# Helper Functions
# ==================================================


today = datetime.today().date()
from datetime import datetime, date

def attention_icon(
    status,
    schedule_departure
):

    if status == "Complete":
        return "✅ COMPLETE"

    if status == "On-Site":
        return "🟡 ON-SITE"
    if schedule_departure is None:
        return ""

    # Handle string values
    if isinstance(schedule_departure, str):

        departure_date = (
            datetime.fromisoformat(
                schedule_departure
            ).date()
        )

    # Handle datetime values
    elif isinstance(schedule_departure, datetime):

        departure_date = (
            schedule_departure.date()
        )

    # Handle date values
    elif isinstance(schedule_departure, date):

        departure_date = (
            schedule_departure
        )

    else:
        raise TypeError(
            f"Unsupported type: "
            f"{type(schedule_departure)}"
        )

    days_until = (
        departure_date - today
    ).days


    days_until = (departure_date - today).days

    # 7+ days overdue

    if days_until <= -7:
        return "🚨 RISK OF CLOSURE"

    if days_until < 0:
        return "🔴 REPORTS PENDING"

    if days_until < 10:
        return "🟡 DISPATCH SOON"

    return "⚪ FUTURE"


def fmt_date(value):

    if not value:
        return ""

    try:
        return datetime.fromisoformat(value).strftime("%b %d, %Y")
    except Exception:
        return str(value)
    
def icon(value):
    return "✅" if value else "❌"

def calc_assignment_status(row):
    return attention_icon(
        row["RequestStatus"],
        row["scheduleDepature"]
    )




st.set_page_config(
    page_title="CE Workbench",
    layout="wide"
)

# ==================================================
# begin page
# ==================================================

st.title("CE Workbench")


assignements_tab, esxp_tab, dataverse_tab, raw_json_tab = st.tabs(
    ["My Assignments", "ESXP", "Dataverse", "Raw JSON"]
)

# ==================================================
# dataverse_tab
# ==================================================

with dataverse_tab:
   

    df_engagements = get_engagements()

    st.write(f"{len(df_engagements)} engagements")
    st.dataframe(
        df_engagements,
        width="stretch",
        height=1000,
        hide_index=True
    )

# ==================================================
# My Assignments Tab
# ==================================================
with assignements_tab:

    df = get_assignments()

    df["Assignment Status"] = df.apply(
        calc_assignment_status,
        axis=1
    )

    cols = list(df.columns)

    cols.remove("Assignment Status")

    id_idx = cols.index("RequestStatus")

    cols.insert(
        id_idx,
        "Assignment Status"
    )

    df = df[cols]

    col_slicers, col_datatable = st.columns([1, 7])

    with col_slicers:

        category = st.radio(
            "Assignment Category",
            ["All"] + sorted(df["assignmentCategory"].dropna().unique())
        )

        all_statuses = sorted(
            df["RequestStatus"].dropna().unique()
        )

        default_statuses = [
            status
            for status in all_statuses
            if status != "Complete"
        ]

        statuses = st.multiselect(
            "Request Status",
            options=all_statuses,
            default=default_statuses
        )

        # ------------------------------------
        # Filter for Customer Slicer
        # ------------------------------------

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
            ["All"] + sorted(
                customer_df["CustomerName"].dropna().unique()
            )
        )

    # -------------------------------------------------
    # Apply Filters
    # -------------------------------------------------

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

        selected_rows = event.selection.rows

        previous_tracking_number = st.session_state.get(
            "tracking_number"
        )

        if selected_rows:

            row_index = selected_rows[0]

            # IMPORTANT:
            # Use filtered_df, not df
            selected_assignment = filtered_df.iloc[row_index]

            tracking_number = (
                selected_assignment["RequestTrackingNumber"]
            )

            if (
                previous_tracking_number is not None
                and tracking_number != previous_tracking_number
            ):
                st.session_state["details_loaded"] = False

            st.session_state["selected_assignment"] = (
                selected_assignment
            )

            st.session_state["tracking_number"] = (
                tracking_number
            )

# ==================================================
# esxp_tab
# ==================================================

with esxp_tab:
    if not selected_rows:

        st.caption(
            "Select an assignment in the Assignments tab."
        )

    elif not st.session_state["details_loaded"]:
        print("Loading ESXP Details...")
        if st.button("Load ESXP Details"):
            
            st.session_state["raw_json"] = {}
    
            print("Fetching engagement details...")
            print(tracking_number)
            engagement_details = get_engagement(tracking_number)
            print("Engagement details fetched.")
            print(engagement_details)
            
            with st.spinner("Loading..."):

                with ThreadPoolExecutor(max_workers=6) as executor:

                    futures = {
                        "customer": executor.submit(
                            get_route,
                            tracking_number,
                            "CustomerDetails"
                        ),
                        "details": executor.submit(
                            get_route,
                            tracking_number,
                            "Details"
                        ),
                        "issue": executor.submit(
                            get_route,
                            tracking_number,
                            "IssueDetails"
                        ),
                        "agreement": executor.submit(
                            get_route,
                            tracking_number,
                            "AgreementDetails"
                        ),
                        "resource": executor.submit(
                            get_route,
                            tracking_number,
                            "ResourceDetails"
                        ),
                        "contacts": executor.submit(
                            get_route,
                            tracking_number,
                            "Contacts"
                        ),
                    }

                    customer_details = futures["customer"].result()
                    details = futures["details"].result()
                    issue_details = futures["issue"].result()
                    agreement_details = futures["agreement"].result()
                    resource_details = futures["resource"].result()
                    contact_details = futures["contacts"].result()

                    labor = get_labor(details["requestId"])

                    assignment_hours = {}

                    valid_statuses = {
                        "Approved",
                        "Submitted"
                    }

                    for row in labor:

                        if row.get("laborStatus") not in valid_statuses:
                            continue

                        assignment_id = row["assignmentId"]

                        hh, mm, ss = map(
                            int,
                            row["laborHours"].split(":")
                        )

                        hours = hh + (mm / 60)

                        assignment_hours[assignment_id] = (
                            assignment_hours.get(
                                assignment_id,
                                0.0
                            )
                            + hours
                        )

                    st.session_state["raw_json"]["LaborAssignmentTotals"] = assignment_hours
                    st.session_state["raw_json"]["Labor"] = labor

            st.session_state["details_loaded"] = True
            st.session_state["loaded_tracking_number"] = tracking_number
            st.session_state["customer_details"] = customer_details
            st.session_state["details"] = details
            st.session_state["issue_details"] = issue_details
            st.session_state["agreement_details"] = agreement_details
            st.session_state["resource_details"] = resource_details
            st.session_state["contact_details"] = contact_details
            st.session_state["engagement_details"] = engagement_details
            st.rerun()

            

    else:

        customer_details = st.session_state["customer_details"]
        details = st.session_state["details"]
        issue_details = st.session_state["issue_details"]
        agreement_details = st.session_state["agreement_details"]
        resource_details = st.session_state["resource_details"]
        contact_details = st.session_state["contact_details"]
        engagement_details = st.session_state["engagement_details"]
        print(st.session_state["engagement_details"])
        print("Engagement details loaded into session state.")
        print(f"Engagement Details: {engagement_details}")
        # print(json.dumps(st.session_state["engagement_details"], indent=4))
        security_ok = details["securityClearanceRequired"] == "N"
        secure_env_ok = details["secureEnvironment"] == "N"
        federal_ok = details["isFederal"] is False
        english_ok = issue_details.get("primaryLanguage") == "English"
        proactive_ok = agreement_details["isProactiveCredit"] is False
        st.session_state["raw_json"]["CustomerDetails"] = customer_details
        st.session_state["raw_json"]["Details"] = details
        st.session_state["raw_json"]["IssueDetails"] = issue_details
        st.session_state["raw_json"]["AgreementDetails"] = agreement_details
        st.session_state["raw_json"]["ResourceDetails"] = resource_details
        st.session_state["raw_json"]["ContactDetails"] = contact_details
        st.session_state["raw_json"]["EngagementDetails"] = engagement_details




        start_date = fmt_date(
            details.get("requestedStartDate")
        )

        end_date = fmt_date(
            details.get("requestedEndDate")
        )

        pkg_end_date = fmt_date(
            agreement_details.get("packageEndDate")
        )

        product_component = (
            issue_details.get("productComponent")
            or {}
        )
# ==================================================
# HEADER
# ==================================================



        with st.container():
            st.markdown(
                f"""
            <div style="
                font-size:1rem;margin-bottom:15px;
            ">

            <div style="
                font-size:2rem;
                font-weight:700;
                line-height:1;
                margin-bottom:8px;
            ">
                {customer_details['customerFriendlyName']}
            </div>

            <div style="
                display:grid;
                grid-template-columns:80px auto;
                row-gap:4px;
            ">

            <div><b>Request</b></div>
            <div>
                <a href="https://esxp.microsoft.com/#/supportdelivery/requestdetails/{tracking_number}"
                target="_blank"
                style="color:inherit;">
                {tracking_number}
                </a>
            </div>

            <div><b>CSAM</b></div>
            <div>
                <a href="mailto:{contact_details['tamAlias']}"
                style="color:inherit;">
                {contact_details['tamFirstName']} {contact_details['tamLastName']}
                </a>
            </div>

            <div><b>RC</b></div>
            <div>
                <a href="mailto:{contact_details['resourceManagerAlias']}"
                style="color:inherit;">
                {contact_details['resourceManagerFirstName']} {contact_details['resourceManagerLastName']}
                </a>
            </div>

            </div>
            </div>
            """,
                unsafe_allow_html=True
            )





      


#########################
## Two Column layout
#########################                                    
            esxp_details_column, dataverse_column= st.columns([2, 3])
                        
            with esxp_details_column:

##################################################
# dispatch status bar
##################################################
                current_status = details["status"]

                normal_statuses = [
                    "Dispatched",
                    "On-Site",
                    "Reports Pending",
                    "Pending Billing",
                    "Complete"
                ]

                with st.container():

                    # ----------------------------------------
                    # Terminal States
                    # ----------------------------------------

                    if current_status in ["Suspended", "Cancelled"]:

                        st.markdown(
                            f"""
                            <span style="
                                background:#d13438;
                                color:white;
                                padding:6px 14px;
                                border-radius:14px;
                                font-weight:600;
                                font-size:.95rem;
                            ">
                            {current_status.upper()}
                            </span>
                            """,
                            unsafe_allow_html=True
                        )

                    # ----------------------------------------
                    # Normal Lifecycle
                    # ----------------------------------------

                    else:

                        current_index = normal_statuses.index(current_status)

                        html = '<div style="margin-top:15px; display:grid;grid-template-columns:repeat(5, 160px);gap:6px;">'

                        for i, status in enumerate(normal_statuses):

                            # Highlight current AND all prior states
                            if i <= current_index:

                                html += f"""<span style="
                                        background:#e8f9ee;
                                        color:#333;
                                        border:1px solid #333;
                                        padding:4px 10px;
                                        border-radius:4px;
                                        font-weight:600;
                                        text-align:center;
                                        display:flex;
                                        align-items:center;
                                        justify-content:center;
                                    ">{status}</span>"""

                            else:

                                html += f"""<span style="
                                    border:1px solid #c8c8c8;
                                    color:#666;
                                    padding:4px 10px;
                                    border-radius:4px;
                                    text-align:center;
                                    display:flex;
                                    align-items:center;
                                    justify-content:center;
                                ">{status}</span>
                                """

                        html += "</div>"

                        st.markdown(
                            html,
                            unsafe_allow_html=True
                        )



####################################
# Assignments Table
####################################
           
    
                import pandas as pd
                assignment_hours = (
                        st.session_state["raw_json"]
                        ["LaborAssignmentTotals"]
                    )
                                
        
                resource_df = pd.DataFrame([
        
                {
                    "_sort_date": r.get("scheduleDepature"),
        
                "Assignment Status": attention_icon(
                        r.get("assignmentStatus"),
                    r.get("scheduleDepature")
                ),
                
                
                "Schedule Departure": fmt_date(r.get("scheduleDepature")),
                
                "Assigned To": (r.get("resource") or {}).get("firstName") + " " + (r.get("resource") or {}).get("lastName"),
        
                "ID": r.get("assignmentId"),
                "Labor Hours": assignment_hours.get(
                        r.get("assignmentId"),
                        0.0
                    ),

                "Labor Assist Assignees": "; ".join(
                    rd.get("researchEngineerAlias", "")
                    for rd in (r.get("assignmentResearchDetails") or [])
                    if rd.get("researchEngineerAlias")
                )
        
                }
                for r in resource_details
                ])
        
                resource_df = resource_df.sort_values(
                    "_sort_date",
                    ascending=True,
                    na_position="last"
                )
        
                resource_df = resource_df.drop(
                    columns=["_sort_date"]
                )
        

                details = st.session_state["raw_json"]["Details"]
                estimated_hours = (
                    (details.get("estimatedDays") or 0) * 8
                    + (details.get("estimatedHours") or 0)
                )

                actual_hours = sum(
                    assignment_hours.values()
                )

                remaining_hours = (
                    estimated_hours
                    - actual_hours
                )
                st.session_state["labor_summary"] = {
                    "estimated_hours": estimated_hours,
                    "actual_hours": actual_hours,
                    "remaining_hours": remaining_hours
                }      


#####################################
#           Labor Summary Metrics
#####################################
            
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Estimated Hours",
                        f"{estimated_hours:.2f}"
                    )

                with col2:
                    st.metric(
                        "Actual Hours Logged",
                        f"{actual_hours:.2f}"
                    )

                with col3:
                    st.metric(
                        "Remaining Hours",
                        f"{remaining_hours:.2f}"
                    )   

                st.dataframe(
                    resource_df,
                    use_container_width=True,
                    hide_index=True
                )                          

#############################################
#           Technical Issue Section
#############################################
                        
                st.subheader("Technical Issue")
                st.markdown(
                    f"""
                    <div style="
                        margin-top:0px;
                        background-color: rgb(243, 243, 239);
                        padding: 15px;
                        border-radius: 4px;
                    ">
                        <b>{details['deliveryTitle']}</b><br>
                        {issue_details.get('technicalIssue')}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.subheader("Customer")

                st.markdown(
                    f"""
                    <div style="display:grid;grid-template-columns:120px auto;row-gap:4px;">
                        <div><b>TPOC</b></div>
                        <div>{customer_details['technicalContactFirstName']} {customer_details['technicalContactLastName']} &lt;{customer_details['technicalContactEmail']}&gt;</div>
                        <div><b>Time Zone</b></div>
                        <div>{customer_details['timeZone']}</div>
                        <div><b>Agreement</b></div>
                        <div>{agreement_details['agreementName']}</div>
                        <div><b>Component</b></div>
                        <div>{agreement_details['componentCodeName']}</div>
                        <div><b>Package</b></div>
                        <div>[{agreement_details['packageId']}] {agreement_details['packageName']}</div>
                        <div><b>Pkg End Date</b></div>
                        <div>{pkg_end_date}</div>
                        </div>"""
                        ,
                    unsafe_allow_html=True
                )  

                st.subheader("Pursuit Insight")

                st.markdown(
                    f"""
                <div style="display:grid;grid-template-columns:120px auto;row-gap:4px;">
                    <div><b>Workshop Type</b></div>
                    <div>{details['workshopType']}</div>
                    <div><b>When?</b></div>
                    <div>between {start_date} and {end_date}</div>
                    <div><b>Est Time</b></div>
                    <div>{(details.get("estimatedDays") or 0)} days, {(details.get("estimatedHours") or 0)} hours</div>
                    <div><b>Pre-ID Resource</b></div>
                    <div>{details['preIdentifiedResourceAlias']}</div>
                    <div><b>Skill</b></div>
                    <div>[{product_component.get('oneProfileJobSkillId')}] {product_component.get('oneProfileSkillName')}, proficiency {product_component.get('proficiencyLevel')}</div>
                </div>
                <div><b>Acceptance Criteria</b></div>
                <div style="display:flex;gap:20px;">
                    <div>No Security {icon(security_ok)}</div>
                    <div>No Secure Env {icon(secure_env_ok)}</div>
                    <div>Not Federal {icon(federal_ok)}</div>
                    <div>Is English {icon(english_ok)}</div>
                    <div>No Proactive Credits {icon(proactive_ok)}</div>
                </div>
                """,
                    unsafe_allow_html=True
                )                       

        with dataverse_column:
            raw_json = st.session_state["raw_json"]["EngagementDetails"]     
            st.json(raw_json)
           
# ==================================================
# raw_json_tab
# ==================================================
with raw_json_tab:

    raw_json = st.session_state["raw_json"]

    for name, payload in raw_json.items():

        with st.expander(name):

            st.json(payload)    