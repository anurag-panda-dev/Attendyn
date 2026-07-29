# 🎓 Facial Recognition Attendance System

A modern, touch-free solution to track and manage student attendance using state-of-the-art facial recognition technology. Built with Streamlit and powered by a PostgreSQL database.

## 🌟 Key Features

* **Student Registration:** Quickly register new students by capturing their facial encodings via webcam.
* **Real-time Attendance:** Automatically detect faces and mark attendance in real-time.
* **Manual Override:** Option to manually mark students present in case of camera issues.
* **Comprehensive Reports:** View detailed attendance statistics, filter by date, and export records to CSV.
* **Database Integration:** Securely stores all data including facial encodings directly into a PostgreSQL database (Aiven).

## 🚀 How to Run Locally

Follow these steps to set up and run the application on your local machine:

### 1. Set up the Environment
Make sure you have Python installed. It's recommended to create a virtual environment:

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
Install all required packages from `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

*(Note: Installing `dlib` and `face-recognition` might require CMake and a C++ compiler installed on your system).*

### 3. Configure the Database
Create a `.env` file in the root directory (you can use the provided `.env` template if you have one) and add your PostgreSQL connection URI:

```env
DATABASE_URL=postgresql://<user>:<password>@<host>:<port>/<dbname>?sslmode=require
```

### 4. Start the Application
Run the Streamlit application:

```bash
python -m streamlit run app.py
```
The application will automatically initialize the database tables on startup. Navigate to the local URL provided in the terminal (usually `http://localhost:8501`).

---

## 🌍 How to Share Globally using Pinggy.io

If you want to share your locally running application with others over the internet, you can easily expose it using [Pinggy.io](https://pinggy.io/) without installing any extra software.

### Step 1: Run your Streamlit App
Ensure your Streamlit app is running locally (e.g., on port 8501 or 8502):
```bash
streamlit run app.py
```
*(Check the terminal output to confirm the exact port Streamlit is using).*

### Step 2: Open a Pinggy Tunnel
Open a **new terminal window/tab** (leave Streamlit running in the first one) and run the following SSH command. Replace `8501` if your Streamlit app is running on a different port:

```bash
ssh -p 443 -R0:127.0.0.1:8501 qr@free.pinggy.io
```

### Step 3: Access the Public URL
After running the command, Pinggy will generate a secure public URL (e.g., `https://random-string.a.free.pinggy.link`). 

You can copy this URL and share it with anyone in the world to let them interact with your Face Attendance System!
