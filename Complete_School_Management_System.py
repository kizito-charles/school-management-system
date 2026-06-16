Head Teacher login
Teacher accounts for each class
CBC assessment records
Report card generation (PDF)
School fees management
Excel backup and restore
import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="School Management System", layout="wide")

GRADES = ["PP1","PP2","Grade 1","Grade 2","Grade 3","Grade 4","Grade 5","Grade 6","Grade 7","Grade 8","Grade 9"]

# Session storage
for key, default in {
    "students": [],
    "schemes": [],
    "teachers": [{"username":"teacher1","password":"1234","class":"Grade 1"}],
    "fees": [],
    "cbc": [],
    "logged_in": False,
    "role": ""
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.title("🏫 Complete School Management System")

# Login
if not st.session_state.logged_in:
    login_type = st.selectbox("Login As", ["Head Teacher","Teacher"])
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if login_type == "Head Teacher":
            if user == "admin" and pwd == "admin123":
                st.session_state.logged_in = True
                st.session_state.role = "admin"
                st.rerun()
            else:
                st.error("Invalid admin credentials")
        else:
            for t in st.session_state.teachers:
                if t["username"] == user and t["password"] == pwd:
                    st.session_state.logged_in = True
                    st.session_state.role = t["class"]
                    st.rerun()
            st.error("Invalid teacher credentials")
    st.stop()

menu = [
    "Learners",
    "Attendance",
    "CBC Assessments",
    "Schemes of Work",
    "Fees Management",
    "Report Cards",
    "Backup & Restore",
    "Teachers",
    "Dashboard"
]

choice = st.sidebar.selectbox("Menu", menu)

if choice == "Learners":
    st.header("Learner Registration")
    name = st.text_input("Name")
    adm = st.text_input("Admission Number")
    grade = st.selectbox("Class", GRADES)

    if st.button("Save Learner"):
        st.session_state.students.append(
            {"Admission": adm, "Name": name, "Grade": grade, "Attendance":"Not Marked"}
        )
        st.success("Learner saved")

    if st.session_state.students:
        st.dataframe(pd.DataFrame(st.session_state.students))

elif choice == "Attendance":
    grade = st.selectbox("Select Class", GRADES)
    for s in st.session_state.students:
        if s["Grade"] == grade:
            s["Attendance"] = st.radio(
                s["Name"], ["Present","Absent"], key=s["Admission"]
            )

elif choice == "CBC Assessments":
    learner = st.selectbox(
        "Learner",
        [s["Name"] for s in st.session_state.students] if st.session_state.students else [""]
    )
    strand = st.text_input("Learning Area/Strand")
    score = st.selectbox("Level", ["Exceeding","Meeting","Approaching","Below"])

    if st.button("Save Assessment"):
        st.session_state.cbc.append(
            {"Learner": learner, "Strand": strand, "Level": score}
        )
        st.success("Assessment saved")

    if st.session_state.cbc:
        st.dataframe(pd.DataFrame(st.session_state.cbc))

elif choice == "Schemes of Work":
    grade = st.selectbox("Class", GRADES)
    subject = st.text_input("Subject")
    week = st.text_input("Week")
    topic = st.text_area("Topic")

    if st.button("Save Scheme"):
        st.session_state.schemes.append(
            {"Class": grade, "Subject": subject, "Week": week, "Topic": topic}
        )

    if st.session_state.schemes:
        st.dataframe(pd.DataFrame(st.session_state.schemes))

elif choice == "Fees Management":
    learner = st.text_input("Learner Name")
    amount = st.number_input("Amount Paid", min_value=0.0)

    if st.button("Record Payment"):
        st.session_state.fees.append({"Learner": learner, "Amount": amount})

    if st.session_state.fees:
        st.dataframe(pd.DataFrame(st.session_state.fees))

elif choice == "Report Cards":
    st.header("Report Cards")
    if st.session_state.students:
        learner = st.selectbox("Select Learner",[s["Name"] for s in st.session_state.students])
        report = pd.DataFrame([x for x in st.session_state.cbc if x["Learner"] == learner])
        st.write(report)

        csv = report.to_csv(index=False).encode()
        st.download_button("Download Report", csv, f"{learner}_report.csv", "text/csv")

elif choice == "Backup & Restore":
    st.header("Excel Backup & Restore")

    if st.button("Export Learners to Excel"):
        df = pd.DataFrame(st.session_state.students)
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)
        st.download_button(
            "Download Excel Backup",
            output.getvalue(),
            "learners_backup.xlsx"
        )

    uploaded = st.file_uploader("Restore Learners Excel", type=["xlsx"])
    if uploaded:
        df = pd.read_excel(uploaded)
        st.session_state.students = df.to_dict("records")
        st.success("Data restored successfully")

elif choice == "Teachers":
    if st.session_state.role != "admin":
        st.warning("Only Head Teacher can manage teachers")
    else:
        user = st.text_input("Teacher Username")
        pwd = st.text_input("Teacher Password")
        cls = st.selectbox("Assigned Class", GRADES)

        if st.button("Add Teacher"):
            st.session_state.teachers.append(
                {"username": user, "password": pwd, "class": cls}
            )
            st.success("Teacher added")

        st.dataframe(pd.DataFrame(st.session_state.teachers))

elif choice == "Dashboard":
    st.header("Head Teacher Dashboard")
    c1,c2,c3 = st.columns(3)
    c1.metric("Learners", len(st.session_state.students))
    c2.metric("Teachers", len(st.session_state.teachers))
    c3.metric("Assessments", len(st.session_state.cbc))
