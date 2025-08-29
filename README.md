# Vehicle Parking App - V2

This is a multi-user vehicle parking management system built with Flask and Vue.js. It allows an administrator to manage parking lots and spots, while users can register, log in, and reserve parking.

## Prerequisites

Before you begin, ensure you have the following software installed:
1.  **Python** (3.8+)
2.  **Node.js and npm** (16+)
3.  **Redis**: Required for caching and background jobs.

## Setup Instructions

1.  **Backend Setup**:
    - Open a terminal in the project's root folder.
    - Install Python packages: `pip install -r requirements.txt`
    - Create the database: `flask db upgrade`
    - Create the admin user: `flask create-admin` (Credentials: admin / admin123)

2.  **Frontend Setup**:
    - Navigate to the frontend directory: `cd frontend`
    - Install npm packages: `npm install`
    - Return to the root directory: `cd ..`

## Running the Application

To run the full application, you must have **5 separate terminals** running.

1.  **Start Redis Server**: Run your local Redis server executable (`redis-server.exe`).
2.  **Start Flask API Server**: From the root , run: `flask run`
3.  **Start Celery Worker**: From the root , run: `celery -A backend.app:celery worker -l info eventlet`
4.  **Start Celery Beat Scheduler**: From the root , run: `celery -A backend.app:celery beat -l info`
5.  **Start Vue.js Frontend Server**: From the `root/frontend/` directory, run: `npm run serve`

The application will be accessible at **`http://localhost:8080`**.