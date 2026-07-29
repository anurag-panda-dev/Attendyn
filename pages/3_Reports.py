import streamlit as st
import pandas as pd
from database.connection import get_db
from database.models import Student, Attendance
from sqlalchemy import func

st.set_page_config(page_title="Attendance Reports", page_icon="📋")
st.title("Attendance Reports")

db = next(get_db())

students_in_db = db.query(Student).all()
if not students_in_db:
    st.warning("No students registered. Please register students first.")
    st.stop()

# Get distinct dates from attendance
attendance_dates = db.query(Attendance.date).distinct().order_by(Attendance.date.desc()).all()
attendance_dates = [d[0] for d in attendance_dates]

if not attendance_dates:
    st.warning("No attendance records found.")
    st.stop()

selected_date = st.selectbox("Select Date", attendance_dates)

# Fetch data for selected date
attendances_in_db = db.query(Attendance).filter(Attendance.date == selected_date).all()
attendance_data = []
for att in attendances_in_db:
    student_info = next((s for s in students_in_db if s.student_id == att.student_id), None)
    if student_info:
        attendance_data.append({
            "student_id": att.student_id,
            "name": student_info.name,
            "department": student_info.department,
            "year": student_info.year,
            "status": att.status,
            "time": att.time
        })

attendance_df = pd.DataFrame(attendance_data)

st.subheader("Attendance Statistics")
col1, col2, col3 = st.columns(3)

total_students = len(students_in_db)
present_students = len(attendance_df[attendance_df["status"] == "Present"])
absent_students = total_students - present_students

with col1:
    st.metric("Total Students", total_students)
with col2:
    st.metric("Present", present_students)
with col3:
    st.metric("Absent", absent_students)

st.subheader("Attendance Register")
st.dataframe(attendance_df)

# Download CSV
csv = attendance_df.to_csv(index=False)
st.download_button(
    label="Download CSV",
    data=csv,
    file_name=f"attendance_{selected_date}.csv",
    mime="text/csv"
)

st.subheader("Department-wise Attendance")
dept_stats = attendance_df.groupby("department").agg(
    Total=("student_id", "count"),
    Present=("status", lambda x: (x == "Present").sum()),
    Absent=("status", lambda x: (x == "Absent").sum())
)
dept_stats["Percentage"] = (dept_stats["Present"] / dept_stats["Total"] * 100).round(2)
st.dataframe(dept_stats)

st.subheader("Year-wise Attendance")
year_stats = attendance_df.groupby("year").agg(
    Total=("student_id", "count"),
    Present=("status", lambda x: (x == "Present").sum()),
    Absent=("status", lambda x: (x == "Absent").sum())
)
year_stats["Percentage"] = (year_stats["Present"] / year_stats["Total"] * 100).round(2)
st.dataframe(year_stats)
