import streamlit as st
import cv2
import face_recognition
import numpy as np
import pandas as pd
import datetime
import time
from database.connection import get_db
from database.models import Student, Attendance

st.set_page_config(page_title="Take Attendance", page_icon="📸")
st.title("Take Attendance")

db = next(get_db())
students_in_db = db.query(Student).all()

if not students_in_db:
    st.warning("No students registered. Please register students first.")
    st.stop()

# Select date for attendance
today = datetime.date.today()
date = st.date_input("Select Date", today)

# Ensure all students have an attendance record for this date (default Absent)
existing_attendances = db.query(Attendance).filter(Attendance.date == date).all()
existing_student_ids = {a.student_id for a in existing_attendances}

for student in students_in_db:
    if student.student_id not in existing_student_ids:
        new_attendance = Attendance(
            student_id=student.student_id,
            date=date,
            status="Absent",
            time=""
        )
        db.add(new_attendance)
db.commit()

# Fetch updated attendance for the day
attendances_in_db = db.query(Attendance).filter(Attendance.date == date).all()
attendance_data = []
for att in attendances_in_db:
    student_info = next((s for s in students_in_db if s.student_id == att.student_id), None)
    if student_info:
        attendance_data.append({
            "student_id": att.student_id,
            "name": student_info.name,
            "department": student_info.department,
            "status": att.status,
            "time": att.time
        })
attendance_df = pd.DataFrame(attendance_data)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Capture Attendance")

    if "camera_active" not in st.session_state:
        st.session_state.camera_active = False

    start_camera = st.button("Start Camera")
    stop_camera = st.button("Stop Camera")

    if start_camera:
        st.session_state.camera_active = True
    if stop_camera:
        st.session_state.camera_active = False

    placeholder = st.empty()

    if st.session_state.camera_active:
        cap = cv2.VideoCapture(0)
        
        # Prepare known encodings
        known_face_encodings = []
        known_student_ids = []
        for student in students_in_db:
            encoding = np.frombuffer(student.face_encoding, dtype=np.float64)
            known_face_encodings.append(encoding)
            known_student_ids.append(student.student_id)
            
        known_face_encodings = np.array(known_face_encodings)
        recognized_students = set()

        while st.session_state.camera_active:
            ret, frame = cap.read()
            if not ret or frame is None:
                st.error("Failed to capture image from camera.")
                break

            if frame.dtype != np.uint8:
                frame = frame.astype(np.uint8)
            if len(frame.shape) != 3 or frame.shape[2] != 3:
                st.error("Camera frame is not a valid color image.")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)

            if face_locations:
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                for face_encoding, (top, right, bottom, left) in zip(face_encodings, face_locations):
                    matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.6)
                    if True in matches:
                        match_index = matches.index(True)
                        student_id = known_student_ids[match_index]
                        student_info = next(s for s in students_in_db if s.student_id == student_id)
                        student_name = student_info.name
                        
                        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                        cv2.putText(frame, student_name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                        
                        if student_id not in recognized_students:
                            current_time = datetime.datetime.now().strftime("%H:%M:%S")
                            
                            # Update DB
                            att_record = db.query(Attendance).filter(
                                Attendance.student_id == student_id, 
                                Attendance.date == date
                            ).first()
                            
                            if att_record and att_record.status != "Present":
                                att_record.status = "Present"
                                att_record.time = current_time
                                db.commit()
                                
                            recognized_students.add(student_id)
                            st.sidebar.success(f"Attendance marked for {student_name}")
                    else:
                        cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
                        cv2.putText(frame, "Unknown", (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

            placeholder.image(frame, channels="BGR", use_container_width=True)
            time.sleep(0.1)
            
            if not st.session_state.camera_active:
                break

        cap.release()
        st.rerun()

with col2:
    st.subheader("Attendance Register")
    
    filter_option = st.selectbox("Filter by Status", ["All", "Present", "Absent"])
    
    filtered_df = attendance_df
    if filter_option != "All":
        filtered_df = attendance_df[attendance_df["status"] == filter_option]
    
    st.dataframe(filtered_df)
    
    st.subheader("Mark Attendance Manually")
    
    absent_students = attendance_df[attendance_df["status"] == "Absent"]
    if not absent_students.empty:
        selected_students = st.multiselect(
            "Select students to mark as present",
            absent_students["student_id"].tolist(),
            format_func=lambda x: f"{x} - {absent_students[absent_students['student_id'] == x]['name'].values[0]}"
        )
        
        if selected_students and st.button("Mark Selected as Present"):
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            for student_id in selected_students:
                att_record = db.query(Attendance).filter(
                    Attendance.student_id == student_id,
                    Attendance.date == date
                ).first()
                if att_record:
                    att_record.status = "Present"
                    att_record.time = current_time
            
            db.commit()
            st.success(f"Marked {len(selected_students)} students as present.")
            if hasattr(st, "rerun"):
                st.rerun()
            else:
                st.experimental_rerun()
