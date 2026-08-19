# 🛰️ Mine Watch – Illegal Mining Detection System

> An AI-powered web application for detecting potential illegal mining activities by analyzing and comparing images captured at different points in time.

## 📌 Overview

**Mine Watch** is a full-stack AI-powered application designed to assist in the detection and monitoring of potential illegal mining activities.

The system compares two images of the same geographical area captured at different time periods — a **baseline image** and a **current image** — and uses an AI-based image processing pipeline powered by **CTM-Net** to identify significant changes in the terrain.

The detected changes are processed and presented through a web-based dashboard, allowing authorized users to analyze suspicious mining activities and generate reports.

The project combines the **MERN stack** for the complete web application with a dedicated **AI image-processing module** for change detection.

---

## 🎯 Objectives

- Detect potential illegal mining activities through image comparison.
- Compare geographical images captured at different time periods.
- Identify significant changes in land and terrain.
- Use AI-based image processing to generate change-detection masks.
- Provide an intuitive dashboard for monitoring detected activities.
- Generate reports based on detected changes.
- Provide an interface for reviewing and managing suspicious cases.
- Demonstrate the integration of AI with a modern full-stack web application.

---

## 🏗️ System Architecture

The application consists of three major components:

```text
                   ┌──────────────────────────┐
                   │      React Frontend      │
                   │                          │
                   │  Dashboard / Login / UI  │
                   └────────────┬─────────────┘
                                │
                                │ REST API
                                ▼
                   ┌──────────────────────────┐
                   │     Node.js Backend      │
                   │       Express.js         │
                   │                          │
                   │ Authentication / Reports │
                   │ File Handling / Database  │
                   └────────────┬─────────────┘
                                │
                ┌───────────────┴────────────────┐
                │                                │
                ▼                                ▼
      ┌──────────────────┐            ┌────────────────────┐
      │   PostgreSQL DB  │            │   AI Image Module  │
      │                  │            │                    │
      │ Users / Reports  │            │     CTM-Net        │
      │ Application Data │            │ Image Processing   │
      └──────────────────┘            └─────────┬──────────┘
                                                │
                                                ▼
                                      ┌────────────────────┐
                                      │ Change Detection   │
                                      │      Mask          │
                                      └────────────────────┘

🧠 AI-Based Change Detection

The core intelligence of Mine Watch is based on CTM-Net, which is used for image-based change detection.

The system takes two images representing the same geographical region:

Baseline Image
       +
Current Image
       │
       ▼
   CTM-Net Model
       │
       ▼
Change Detection
       │
       ▼
Change Mask
       │
       ▼
Potential Mining Activity
Input
Baseline image – image captured at an earlier time.
Current image – image captured at a later time.
Processing

The two images are processed using the CTM-Net-based image processing pipeline to identify changes between the two time periods.

Output

The system generates a change-detection mask, which highlights areas where significant changes have occurred.

These changes can then be analyzed to identify areas that may indicate potential mining activity.

Note: Change detection indicates significant visual/terrain changes. The output should be treated as an indicator for further investigation rather than definitive proof of illegal mining.

💻 Technology Stack
Frontend
React.js
JavaScript
HTML5
CSS3
Vite

The frontend provides:

User authentication interface
Dashboard
Image analysis interface
Report visualization
Change-detection result display
Monitoring interface
Backend
Node.js
Express.js
REST APIs
JWT Authentication
File upload and processing
Report management
Email notification/dispatch functionality
Database
PostgreSQL

The database is used for storing application-related information such as:

User information
Authentication data
Detection reports
Analysis results
Report metadata
Artificial Intelligence
Python
CTM-Net
Image Processing
Change Detection
Deep Learning

The AI module processes the baseline and current images and generates change-detection results.

📁 Project Structure
CTMNet_Project/
│
├── illicit-mine-watch-frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Login.jsx
│   │   │   └── ReportPanel.jsx
│   │   │
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── config.js
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── illicit-mine-watch-backend/
│   ├── data/
│   │   └── reports/
│   │
│   ├── db.js
│   ├── server.js
│   ├── package.json
│   └── package-lock.json
│
├── models/
│   └── modules.py
│
├── .gitignore
└── README.md
🔄 Application Workflow
1. User Authentication

The user logs into the Mine Watch application through the React frontend.

Authentication is handled using JWT-based authentication.

2. Image Selection

The user provides two images representing the same geographical region:

Previous/Baseline image
Recent/Current image
3. Image Processing

The images are sent through the backend and processed using the AI image-processing module.

4. Change Detection

CTM-Net analyzes the images to identify changes between the two time periods.

5. Mask Generation

A change-detection mask is generated to highlight areas where changes have been detected.

6. Result Analysis

The results are displayed on the Mine Watch dashboard.

The user can examine:

Baseline image
Current image
Detected changes
Generated mask
Detection information
7. Report Generation

The detected activity can be converted into a report for further analysis or investigation.

📊 Example Detection Flow
        BEFORE
   ┌───────────────┐
   │ Baseline      │
   │ Satellite     │
   │ Image         │
   └───────┬───────┘
           │
           │
           ▼
      ┌─────────┐
      │ CTM-Net │
      └────┬────┘
           │
           │
           ▼
        AFTER
   ┌───────────────┐
   │ Current       │
   │ Satellite     │
   │ Image         │
   └───────┬───────┘
           │
           ▼
   ┌─────────────────┐
   │ Change Detection│
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │ Change Mask     │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │ Mine Watch      │
   │ Dashboard       │
   └─────────────────┘
🔐 Security

The project implements basic application security mechanisms including:

JWT-based authentication
Environment variables for sensitive configuration
Password protection
Backend API validation
Separation of frontend and backend configuration

Sensitive information such as database credentials, JWT secrets, email credentials, and API keys should never be committed to GitHub.

⚙️ Environment Variables

Create a .env file inside the backend directory.

Example:

PORT=5000


DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_DATABASE=illicit_mine_watch


JWT_SECRET=your_jwt_secret


EMAIL_USER=your_email
EMAIL_PASS=your_email_app_password
POLICE_EMAIL=recipient_email

A .env.example file should be included in the repository with placeholder values.

Never upload the actual .env file.

🚀 Installation & Setup
Prerequisites

Make sure the following are installed:

Node.js
npm
Python 3.x
PostgreSQL
Git
1. Clone the Repository
git clone https://github.com/YOUR_USERNAME/mine-watch.git
cd mine-watch
2. Setup PostgreSQL

Create a PostgreSQL database:

illicit_mine_watch

Configure the database credentials in the backend .env file.

3. Setup Backend

Navigate to the backend:

cd illicit-mine-watch-backend

Install dependencies:

npm install

Create the .env file:

PORT=5000
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_DATABASE=illicit_mine_watch
JWT_SECRET=your_jwt_secret
EMAIL_USER=your_email
EMAIL_PASS=your_email_password
POLICE_EMAIL=recipient_email

Start the backend:

npm start

or, if the project uses a development script:

npm run dev
4. Setup Frontend

Open another terminal:

cd illicit-mine-watch-frontend

Install dependencies:

npm install

Start the frontend:

npm run dev

The Vite development server will provide the local frontend URL.

5. Setup AI Module

Navigate to the AI/model directory:

cd models

Install the required Python dependencies according to the AI module configuration.

Example:

pip install -r requirements.txt

Run the AI processing module according to the project's model configuration.

Make sure the required CTM-Net model weights/checkpoints are available locally if they are not included in the repository.

📡 Backend API

The backend provides REST APIs for communication between the frontend, database, and AI processing components.

Typical operations include:

Authentication
      │
      ├── Login
      └── User Verification


Image Processing
      │
      ├── Upload Images
      ├── Process Images
      └── Generate Detection Result


Reports
      │
      ├── Create Report
      ├── Retrieve Reports
      └── View Detection Results
📷 Detection Results

Mine Watch produces multiple outputs during the analysis process, including:

Baseline Image

The image representing the geographical area at an earlier point in time.

Current Image

The latest image of the same geographical area.

Change Mask

The generated mask highlights regions where changes have been detected.

These outputs allow users to visually compare the original images with the AI-generated detection result.

🌍 Real-World Application

Mine Watch can potentially assist authorities and monitoring organizations in:

Monitoring mining-prone regions
Identifying suspicious land changes
Supporting environmental monitoring
Detecting unauthorized land excavation
Prioritizing areas for field inspection
Maintaining digital records of detected activities

The system is intended to support human investigation and decision-making rather than replace official verification processes.

🔮 Future Enhancements

Possible future improvements include:

Integration with live satellite imagery APIs
Automatic periodic monitoring of selected regions
Geographic Information System (GIS) integration
Interactive maps
GPS-based location tracking
Improved AI model accuracy
Automated severity classification
Multi-region monitoring
Cloud deployment
Real-time notifications
Advanced analytics and historical trends
Role-based access control
Automated report generation
Integration with government monitoring systems
👨‍💻 Key Technical Highlights

This project demonstrates the integration of:

React.js
    +
Node.js
    +
Express.js
    +
PostgreSQL
    +
Python
    +
CTM-Net
    =
AI-Powered Full-Stack Application
Major Skills Demonstrated
MERN-style full-stack development
REST API development
React component development
Backend development with Node.js and Express
PostgreSQL database integration
JWT authentication
File upload and processing
AI/ML integration
Image processing
Change detection
Frontend-backend integration
Python and JavaScript interoperability
Report generation
Environmental monitoring application development
⚠️ Disclaimer

Mine Watch is a research/prototype system intended to assist in identifying potentially suspicious changes in geographical areas.

AI-generated change detection should not be considered conclusive evidence of illegal mining. Detected areas should be verified using appropriate satellite data, geographical information, field inspection, and relevant authorities before taking official action.

📜 License

This project is developed for educational, research, and demonstration purposes.

Add an appropriate open-source license if you intend to distribute the project publicly.

⭐ Project

Mine Watch – AI-Powered Illegal Mining Detection System

Built using MERN technologies + Python + CTM-Net + Image Processing.

Detect changes. Monitor land. Support responsible mining surveillance.



### One important correction before you commit


Since you told me the **main thing you want recruiters to notice is the MERN stack**, I would make the GitHub README emphasize that even more.


Your GitHub repository description can be:


> **AI-powered full-stack web application built with React, Node.js, Express, PostgreSQL and CTM-Net for detecting potential illegal mining through multi-temporal image change detection.**


And your repository's topics can be:


```text
mern
react
nodejs
express
postgresql
python
artificial-intelligence
image-processing
computer-vision
change-detection
deep-learning
ctm-net
illegal-mining
satellite-imagery
environmental-monitoring