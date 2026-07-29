import streamlit as st
import os
from database.connection import init_db

# Set page configuration
st.set_page_config(
    page_title="Facial Recognition Attendance System",
    page_icon="📊",
    layout="wide"
)

# Initialize the database tables if they don't exist
init_db()

# Create necessary directories if they don't exist
if not os.path.exists("data"):
    os.makedirs("data")
if not os.path.exists("data/faces"):
    os.makedirs("data/faces")

st.title("🎓 Facial Recognition Attendance System")

st.markdown("""
### Welcome to the Face Attendance Maker!

This application uses state-of-the-art facial recognition technology to seamlessly track student attendance. 
It offers a modern, touch-free solution to manage classrooms efficiently.

---

#### 🌟 Key Features

*   **Student Registration:** Quickly register new students by capturing their facial encodings via webcam.
*   **Real-time Attendance:** Use a connected camera to automatically detect faces and mark attendance in real-time.
*   **Manual Override:** Option to manually mark students present in case of camera issues.
*   **Comprehensive Reports:** View detailed attendance statistics, filter by date, and export records to CSV.
*   **Department & Year Analytics:** Track attendance trends across different departments and academic years.

---

#### 🚀 How to Get Started

1.  Navigate to **Student Registration** from the sidebar menu.
2.  Fill in the student details and capture their photo to register them in the system.
3.  Go to **Attendance** to start the camera and begin automatically tracking registered students.
4.  Check the **Reports** section to view attendance logs and download CSV data.

> **Database Configuration:**
> Your data is securely managed and stored using an Aiven PostgreSQL database. The database tables are automatically initialized upon launching this application.

---

<div style="text-align: center; margin-top: 50px;">
    <p>Developed with ❤️ by <a href="https://github.com/anurag-panda-dev" target="_blank">Anurag Panda</a></p>
</div>
""", unsafe_allow_html=True)
