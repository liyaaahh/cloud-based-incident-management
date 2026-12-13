import json
import streamlit as st
import boto3
import uuid
from datetime import datetime

st.set_page_config(
    page_title="Cloud Incident Management",
    page_icon="🚨",
    layout="wide"
)

# Login System

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("Incident Management System")
    st.subheader("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        users = st.secrets["users"]

        if username in users and password == users[username]["password"]:

            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.role = users[username]["role"]

            st.success("Login successful!")
            st.rerun()

        else:
            st.error("Invalid username or password.")

    st.stop()


# Connect to AWS DynamoDB
dynamodb = boto3.resource(
    "dynamodb",
    region_name="ap-south-1"
)

table = dynamodb.Table("Incidents")
lambda_client = boto3.client(
    "lambda",
    region_name="ap-south-1"
)
s3 = boto3.client(
    "s3",
    region_name="ap-south-1"
)

BUCKET_NAME = "incident-management-files-847883042467"
st.title("🚨 Cloud-Based Incident Management")
st.write("Incident Reporting and Real-Time Operations Monitoring")

st.sidebar.title("Navigation")
st.sidebar.write(
    f"Logged in as: {st.session_state.username}"
)

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""
    st.rerun()

if st.session_state.role == "Administrator":
    pages = ["Dashboard", "Report Incident", "View Incidents"]
else:
    pages = ["Report Incident", "View Incidents"]

page = st.sidebar.radio("Go to", pages)
# Retrieve incidents from AWS
def get_incidents():
    response = table.scan()
    return response.get("Items", [])

try:
    incidents = get_incidents()

except Exception as e:
    st.error("Unable to connect to the AWS database.")
    st.error(str(e))
    st.stop()


# Dashboard
if page == "Dashboard":

    st.header("Operations Dashboard")
    st.caption("Real-time incident monitoring and analytics")

    total = len(incidents)

    open_count = sum(1 for i in incidents if i.get("status") == "Open")
    progress_count = sum(1 for i in incidents if i.get("status") == "In Progress")
    resolved_count = sum(1 for i in incidents if i.get("status") == "Resolved")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Incidents", total)
    col2.metric("Open", open_count)
    col3.metric("In Progress", progress_count)
    col4.metric("Resolved", resolved_count)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Incidents by Severity")

        severity_data = {}

        for incident in incidents:
            severity = incident.get("severity", "Unknown")
            severity_data[severity] = severity_data.get(severity, 0) + 1

        if severity_data:
            st.bar_chart(severity_data)
        else:
            st.info("No incident data available.")

    with col2:
        st.subheader("Incidents by Category")

        category_data = {}

        for incident in incidents:
            category = incident.get("category", "Other")
            category_data[category] = category_data.get(category, 0) + 1

        if category_data:
            st.bar_chart(category_data)
        else:
            st.info("No incident data available.")

    st.divider()

    st.subheader("Daily Incident Trends")

    daily_data = {}

    for incident in incidents:
        date = incident.get("created_at", "")[:10]

        if date:
            daily_data[date] = daily_data.get(date, 0) + 1

    if daily_data:
        daily_data = dict(sorted(daily_data.items()))
        st.line_chart(daily_data)
    else:
        st.info("No incident trends available.")

    st.divider()

    st.subheader("Average Resolution Time")

    resolution_times = []

    for incident in incidents:
        if incident.get("status") == "Resolved" and incident.get("resolved_at"):
            try:
                created = datetime.strptime(
                    incident["created_at"], "%Y-%m-%d %H:%M:%S"
                )

                resolved = datetime.strptime(
                    incident["resolved_at"], "%Y-%m-%d %H:%M:%S"
                )

                hours = (resolved - created).total_seconds() / 3600

                if hours >= 0:
                    resolution_times.append(hours)

            except (ValueError, KeyError, TypeError):
                pass

    if resolution_times:
        average_time = sum(resolution_times) / len(resolution_times)
        st.metric("Average Resolution Time", f"{average_time:.2f} hours")
    else:
        st.info("Resolution time will appear after incidents are resolved.")


# Report Incident
elif page == "Report Incident":

    st.header("Report a New Incident")

    with st.form("incident_form"):

        title = st.text_input("Incident Title")
        description = st.text_area("Description")

        category = st.selectbox(
            "Category",
            ["Hardware", "Software", "Network", "Security", "Other"]
        )

        severity = st.selectbox(
            "Severity",
            ["Low", "Medium", "High", "Critical"]
        )
        uploaded_file = st.file_uploader(
            "Attach a screenshot or document (optional)",
            type=["png", "jpg", "jpeg", "pdf", "txt"]
        )
        submitted = st.form_submit_button("Submit Incident")

        if submitted:

            if title.strip() and description.strip():

                incident = {
                    "incident_id": str(uuid.uuid4())[:8].upper(),
                    "title": title.strip(),
                    "description": description.strip(),
                    "category": category,
                    "severity": severity,
                    "status": "Open",
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }

                
           
            

                try:
                    if uploaded_file is not None:
                        s3_key = f"incidents/{incident['incident_id']}/{uploaded_file.name}"

                        s3.upload_fileobj(
                            uploaded_file,
                            BUCKET_NAME,
                            s3_key,
                            ExtraArgs={
                                "ContentType": uploaded_file.type or "application/octet-stream"
                            }
                        )

                        incident["attachment_key"] = s3_key

                    table.put_item(Item=incident)

                    lambda_client.invoke(
                        FunctionName="arn:aws:lambda:ap-south-1:847883042467:function:IncidentProcessor",
                        InvocationType="Event",
                        Payload=json.dumps(incident)
                    )

                    st.success(
                        f"Incident submitted successfully! ID: {incident['incident_id']}"
                    )

                except Exception as e:
                    st.error("Could not save incident to AWS.")
                    st.error(str(e))

            else:
                st.error("Please enter both title and description.")



# View and Manage Incidents
elif page == "View Incidents":

    st.header("Incident Management")

    search = st.text_input("Search by incident title")

    severity_filter = st.selectbox(
        "Filter by Severity",
        ["All", "Low", "Medium", "High", "Critical"]
    )

    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "Open", "In Progress", "Resolved"]
    )

    filtered = incidents

    if search:
        filtered = [
            i for i in filtered
            if search.lower() in i["title"].lower()
        ]

    if severity_filter != "All":
        filtered = [
            i for i in filtered
            if i["severity"] == severity_filter
        ]

    if status_filter != "All":
        filtered = [
            i for i in filtered
            if i["status"] == status_filter
        ]

    if not filtered:
        st.info("No matching incidents found.")

    for incident in filtered:

        with st.expander(
            f"{incident['title']} | {incident['severity']} | {incident['status']}"
        ):

            st.write("Incident ID:", incident["incident_id"])
            st.write("Description:", incident["description"])
            st.write("Category:", incident["category"])
            st.write("Severity:", incident["severity"])
            st.write("Created at:", incident["created_at"])

            if st.session_state.role == "Administrator":

                status_options = ["Open", "In Progress", "Resolved"]

                new_status = st.selectbox(
                    "Update Status",
                    status_options,
                    index=status_options.index(incident["status"]),
                    key=incident["incident_id"]
                )

                if st.button(
                    "Save Status",
                    key="save_" + incident["incident_id"]
                ):

                    try:

                        if new_status == "Resolved":
                            table.update_item(
                                Key={"incident_id": incident["incident_id"]},
                                UpdateExpression="SET #s = :status, resolved_at = :time",
                                ExpressionAttributeNames={"#s": "status"},
                                ExpressionAttributeValues={
                                    ":status": new_status,
                                    ":time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                }
                            )

                        else:
                            table.update_item(
                                Key={"incident_id": incident["incident_id"]},
                                UpdateExpression="SET #s = :status REMOVE resolved_at",
                                ExpressionAttributeNames={"#s": "status"},
                                ExpressionAttributeValues={
                                    ":status": new_status
                                }
                            )

                        st.success("Incident status updated!")
                        st.rerun()

                    except Exception as e:
                        st.error("Unable to update incident.")
                        st.error(str(e))

            else:
                st.write("Status:", incident["status"])
