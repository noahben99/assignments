import streamlit as st
from services.esxp import get_labor, get_route
from concurrent.futures import ThreadPoolExecutor
def fetch_dispatch():
    tracking_number = st.session_state["selected_assignment"]["RequestTrackingNumber"]
    st.session_state["raw_json"] = {}


    with st.spinner(f"Fetching dispatch details for tracking number: {tracking_number}"):
           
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
                st.session_state["raw_json"]["CustomerDetails"] = customer_details
                st.session_state["raw_json"]["Details"] = details
                st.session_state["raw_json"]["IssueDetails"] = issue_details
                st.session_state["raw_json"]["AgreementDetails"] = agreement_details
                st.session_state["raw_json"]["ResourceDetails"] = resource_details
                st.session_state["raw_json"]["Contacts"] = contact_details