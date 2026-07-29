import streamlit as st
import cv2
import face_recognition
import numpy as np
import pandas as pd
import os
from PIL import Image
from database.connection import get_db
from database.models import Student

st.set_page_config(page_title="Student Registration", page_icon="📝")

st.title("Student Registration")

# Connect to Database
db = next(get_db())

# Load existing student data
students_in_db = db.query(Student).all()
students_data = []
for student in students_in_db:
    students_data.append({
        "Student ID": student.student_id,
        "Name": student.name,
        "Graduate": student.graduate,
        "Department": student.department,
        "Year": student.year
    })

if students_data:
    st.subheader("Registered Students")
    st.dataframe(pd.DataFrame(students_data))

# Form for adding new students
st.subheader("Add New Student")

col1, col2 = st.columns(2)

with col1:
    student_id = st.text_input("Student ID")
    name = st.text_input("Full Name")
    graduate = st.selectbox("Graduation", ['UG', 'PG'])
    
    if graduate == 'UG':
        department = st.selectbox("Department", ['Physics', 'Chemistry', 'Mathematics', 'Botany', 'Zoology', 'Physiology', 'Microbiology', 'Statistics', 'Computer Science & Application', 'Nutrition', 'Electronics', 'Economics', 'Tourism & Aviation Management', 'Bengali', 'English', 'Sanskrit', 'Hindi', 'History', 'Geography', 'Political Science', 'Philosophy', 'Sociology', 'Education', 'Physical Education & Sports', 'Yoga'])
    else:
        department = st.selectbox("Department", ['Botany', 'Chemistry', 'Physics', 'Computer Science', 'Geography', 'Mathematics', 'Zoology', 'Physiology', 'Bengali', 'English', 'Sanskrit', 'History', 'Political Science', 'Philosophy'])
    
    year = st.selectbox("Year", [1, 2, 3, 4])

with col2:
    st.write("Capture Face Image")
    img_file_buffer = st.camera_input("Take a picture")
    
    if img_file_buffer is not None:
        img = Image.open(img_file_buffer).convert("RGB")
        img_array = np.ascontiguousarray(np.array(img, dtype=np.uint8))

        st.image(img_array, caption="Captured Image", use_container_width=True)
        
        face_locations = face_recognition.face_locations(img_array)
        
        if len(face_locations) == 0:
            st.error("No face detected. Please try again.")
        elif len(face_locations) > 1:
            st.error("Multiple faces detected. Please ensure only one face is in the frame.")
        else:
            st.success("Face detected successfully!")
            face_encoding = face_recognition.face_encodings(img_array, face_locations)[0]
            
            if st.button("Register Student"):
                if student_id and name and department:
                    # Check if student ID already exists
                    existing_student = db.query(Student).filter(Student.student_id == student_id).first()
                    if existing_student:
                        st.error(f"Student ID {student_id} already exists.")
                    else:
                        # Convert numpy array to bytes for Postgres LargeBinary
                        face_encoding_bytes = face_encoding.tobytes()
                        
                        new_student = Student(
                            student_id=student_id,
                            name=name,
                            graduate=graduate,
                            department=department,
                            year=year,
                            face_encoding=face_encoding_bytes
                        )
                        
                        db.add(new_student)
                        db.commit()
                        
                        # Save face image locally
                        img.save(f"data/faces/{student_id}.jpg")
                        
                        st.success(f"Student {name} registered successfully!")
                        if hasattr(st, "rerun"):
                            st.rerun()
                        else:
                            st.experimental_rerun()
                else:
                    st.warning("Please fill all required fields: Student ID, Name, and Department.")
