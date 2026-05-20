# AI Execution Companion - Frontend

Streamlit-based web frontend for the AI Execution Companion application.

## Features

- **User Authentication**: Sign up and login with JWT tokens
- **Goal Management**: Create, view, and manage goals
- **Daily Check-ins**: Submit daily progress updates
- **AI Feedback**: Get AI-powered insights on your progress
- **Analytics Dashboard**: Track your progress and patterns
- **User Profile**: View your profile and statistics

## Setup

### Prerequisites

- Python 3.8+
- Backend API running on http://localhost:8000

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the App

Start the Streamlit app:

```bash
streamlit run streamlit_app.py
```

The app will open at `http://localhost:8501`

## Configuration

The app connects to the backend API at `http://localhost:8000/api`. 

To change the API endpoint, edit the `API_BASE_URL` variable in `streamlit_app.py`:

```python
API_BASE_URL = "http://localhost:8000/api"
```

## Pages

### Login/Signup
- Create a new account or log in with existing credentials
- JWT token is stored in session state

### Dashboard
- Quick overview of your goals and recent activity
- Navigate between different sections

### My Goals
- View all your goals
- Create new goals
- Change goal status (active/completed/paused)
- Delete goals

### Check-in
- Submit daily check-ins for active goals
- Receive AI-powered feedback
- Track energy levels and obstacles

### Analytics
- View your progress metrics
- See common obstacles and patterns
- Track consistency and streaks

### Profile
- View your account information
- See your goal statistics

## Architecture

The frontend uses Streamlit for the UI and communicates with the backend FastAPI server via REST API calls.

All API requests include the JWT token in the `Authorization` header:

```
Authorization: Bearer {jwt_token}
```

User context is maintained in Streamlit's `session_state`.
