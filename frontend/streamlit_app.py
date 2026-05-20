"""
AI Execution Companion - Streamlit Frontend
Main application entry point for user dashboard
"""

import streamlit as st
import requests
import json
from datetime import datetime, timedelta
from typing import Optional

# Configuration
API_BASE_URL = "http://localhost:8000/api"
TIMEOUT = 30

# Page config
st.set_page_config(
    page_title="AI Execution Companion",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Session state management
if "jwt_token" not in st.session_state:
    st.session_state.jwt_token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "login"


# Helper functions
def get_headers() -> dict:
    """Get headers with JWT token for API requests"""
    headers = {"Content-Type": "application/json"}
    if st.session_state.jwt_token:
        headers["Authorization"] = f"Bearer {st.session_state.jwt_token}"
    return headers


def api_request(method: str, endpoint: str, data: Optional[dict] = None) -> tuple[bool, dict]:
    """Make API request with error handling"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        headers = get_headers()
        
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=TIMEOUT)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=TIMEOUT)
        elif method == "PUT":
            response = requests.put(url, json=data, headers=headers, timeout=TIMEOUT)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers, timeout=TIMEOUT)
        else:
            return False, {"error": "Invalid method"}
        
        if response.status_code in [200, 201]:
            return True, response.json()
        else:
            try:
                error_data = response.json()
            except:
                error_data = {"error": response.text}
            return False, error_data
    except requests.exceptions.Timeout:
        return False, {"error": "Request timeout - API server may be down"}
    except requests.exceptions.ConnectionError:
        return False, {"error": "Cannot connect to API server. Make sure backend is running on http://localhost:8000"}
    except Exception as e:
        return False, {"error": str(e)}


# Authentication pages
def show_login_page():
    """Display login page"""
    st.title("🎯 AI Execution Companion")
    st.subheader("Login")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.write("Log in to access your goals and progress tracking")
        
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        
        col_login, col_signup = st.columns(2)
        
        with col_login:
            if st.button("Login", use_container_width=True):
                if email and password:
                    success, response = api_request("POST", "/auth/login", {
                        "email": email,
                        "password": password
                    })
                    
                    if success:
                        st.session_state.jwt_token = response.get("access_token")
                        # Construct user object from response fields
                        st.session_state.user = {
                            "id": response.get("user_id"),
                            "email": response.get("email"),
                            "full_name": response.get("full_name")
                        }
                        st.session_state.current_page = "dashboard"
                        st.success("✅ Logged in successfully!")
                        st.rerun()
                    else:
                        st.error(f"❌ Login failed: {response.get('detail', 'Unknown error')}")
                else:
                    st.warning("Please enter email and password")
        
        with col_signup:
            if st.button("Create Account", use_container_width=True):
                st.session_state.current_page = "signup"
                st.rerun()


def show_signup_page():
    """Display signup page"""
    st.title("🎯 AI Execution Companion")
    st.subheader("Create Account")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.write("Create a new account to start tracking your goals")
        
        full_name = st.text_input("Full Name", key="signup_name")
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm")
        
        col_signup, col_back = st.columns(2)
        
        with col_signup:
            if st.button("Create Account", use_container_width=True):
                if not all([full_name, email, password, confirm_password]):
                    st.warning("Please fill in all fields")
                elif password != confirm_password:
                    st.error("Passwords do not match")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    success, response = api_request("POST", "/auth/signup", {
                        "email": email,
                        "password": password,
                        "full_name": full_name
                    })
                    
                    if success:
                        st.session_state.jwt_token = response.get("access_token")
                        # Construct user object from response fields
                        st.session_state.user = {
                            "id": response.get("user_id"),
                            "email": response.get("email"),
                            "full_name": response.get("full_name")
                        }
                        st.session_state.current_page = "dashboard"
                        st.success("✅ Account created and logged in!")
                        st.rerun()
                    else:
                        st.error(f"❌ Signup failed: {response.get('detail', 'Unknown error')}")
        
        with col_back:
            if st.button("Back to Login", use_container_width=True):
                st.session_state.current_page = "login"
                st.rerun()


# Main dashboard pages
def show_dashboard_page():
    """Display main dashboard"""
    user_name = st.session_state.user.get('full_name', 'User') if st.session_state.user else 'User'
    st.title(f"🎯 Welcome, {user_name}")
    
    # Sidebar with navigation
    with st.sidebar:
        st.subheader("Navigation")
        page = st.radio(
            "Select page:",
            ["Dashboard", "My Goals", "Check-in", "Analytics", "Profile"],
            key="nav_page"
        )
        
        st.divider()
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.jwt_token = None
            st.session_state.user = None
            st.session_state.current_page = "login"
            st.rerun()
    
    # Route to selected page
    if page == "Dashboard":
        show_home_dashboard()
    elif page == "My Goals":
        show_goals_page()
    elif page == "Check-in":
        show_checkin_page()
    elif page == "Analytics":
        show_analytics_page()
    elif page == "Profile":
        show_profile_page()


def show_home_dashboard():
    """Display home dashboard with quick stats"""
    col1, col2, col3, col4 = st.columns(4)
    
    success, response = api_request("GET", "/goals")
    
    if success:
        goals = response.get("goals", [])
        active_goals = [g for g in goals if g.get("status") == "active"]
        completed_goals = [g for g in goals if g.get("status") == "completed"]
        
        with col1:
            st.metric("Total Goals", len(goals))
        with col2:
            st.metric("Active Goals", len(active_goals))
        with col3:
            st.metric("Completed Goals", len(completed_goals))
        with col4:
            st.metric("Success Rate", f"{int(len(completed_goals) / max(len(goals), 1) * 100)}%")
    
    st.divider()
    
    # Recent check-ins
    st.subheader("📊 Recent Activity")
    
    success, response = api_request("GET", "/checkins")
    
    if success:
        checkins = response.get("checkins", [])
        
        if checkins:
            for checkin in checkins[:5]:
                with st.container(border=True):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**Goal:** {checkin.get('goal_title', 'N/A')}")
                        st.write(f"**Progress:** {checkin.get('progress_description', 'No description')}")
                    with col2:
                        energy = checkin.get("energy_level", 5)
                        st.write(f"**Energy:** {energy}/10")
        else:
            st.info("No check-ins yet. Start by creating a goal and submitting your first check-in!")
    else:
        st.error("Failed to load recent activity")


def show_goals_page():
    """Display goals management page"""
    st.subheader("📋 My Goals")
    
    # Create new goal
    with st.expander("➕ Create New Goal", expanded=False):
        goal_title = st.text_input("Goal Title", key="new_goal_title")
        goal_description = st.text_area("Goal Description", key="new_goal_description")
        goal_type = st.selectbox("Goal Type", ["short-term", "long-term", "habit"], key="new_goal_type")
        
        if st.button("Create Goal"):
            if goal_title and goal_description:
                success, response = api_request("POST", "/goals", {
                    "title": goal_title,
                    "description": goal_description,
                    "goal_type": goal_type
                })
                
                if success:
                    st.success("✅ Goal created!")
                    st.rerun()
                else:
                    st.error(f"Failed to create goal: {response.get('detail', 'Unknown error')}")
            else:
                st.warning("Please fill in all fields")
    
    # List goals
    success, response = api_request("GET", "/goals")
    
    if success:
        goals = response.get("goals", [])
        
        if not goals:
            st.info("No goals yet. Create one to get started!")
        else:
            # Filter by status
            status_filter = st.selectbox("Filter by status:", ["all", "active", "completed", "paused"])
            
            if status_filter != "all":
                goals = [g for g in goals if g.get("status") == status_filter]
            
            for goal in goals:
                with st.container(border=True):
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.write(f"### {goal.get('title')}")
                        st.write(goal.get('description', 'No description'))
                        st.caption(f"Type: {goal.get('goal_type')} | Status: {goal.get('status')}")
                    
                    with col2:
                        status = goal.get("status")
                        new_status = st.selectbox(
                            "Change status:",
                            ["active", "completed", "paused"],
                            index=["active", "completed", "paused"].index(status) if status in ["active", "completed", "paused"] else 0,
                            key=f"status_{goal.get('id')}"
                        )
                        
                        if new_status != status:
                            success, _ = api_request("PUT", f"/goals/{goal.get('id')}", {
                                "status": new_status
                            })
                            if success:
                                st.success("Status updated!")
                                st.rerun()
                    
                    with col3:
                        if st.button("🗑️", key=f"delete_{goal.get('id')}"):
                            success, _ = api_request("DELETE", f"/goals/{goal.get('id')}")
                            if success:
                                st.success("Goal deleted!")
                                st.rerun()
    else:
        st.error("Failed to load goals")


def show_checkin_page():
    """Display check-in submission page"""
    st.subheader("✅ Daily Check-in")
    
    # Get user's goals
    success, response = api_request("GET", "/goals")
    
    if success:
        goals = response.get("goals", [])
        active_goals = [g for g in goals if g.get("status") == "active"]
        
        if not active_goals:
            st.warning("No active goals. Create a goal first to submit a check-in.")
            return
        
        goal_options = {g.get('title'): g.get('id') for g in active_goals}
        selected_goal_title = st.selectbox("Select Goal", list(goal_options.keys()))
        goal_id = goal_options[selected_goal_title]
        
        # Check-in form
        progress_description = st.text_area(
            "What progress did you make today?",
            placeholder="Describe your progress, achievements, or challenges..."
        )
        
        energy_level = st.slider("Energy Level", 1, 10, 5)
        
        obstacles = st.text_area(
            "What obstacles did you face?",
            placeholder="List any challenges or barriers..."
        )
        
        next_steps = st.text_area(
            "What are your next steps?",
            placeholder="Describe what you'll do next..."
        )
        
        if st.button("Submit Check-in", type="primary"):
            if progress_description:
                success, response = api_request("POST", "/checkins", {
                    "goal_id": goal_id,
                    "progress_description": progress_description,
                    "energy_level": energy_level,
                    "obstacles": obstacles or None,
                    "next_steps": next_steps or None
                })
                
                if success:
                    st.success("✅ Check-in submitted!")
                    st.write("**AI Feedback:**")
                    feedback = response.get("ai_feedback", {})
                    if feedback:
                        st.write(feedback.get("feedback", "No feedback available"))
                    st.rerun()
                else:
                    st.error(f"Failed to submit check-in: {response.get('detail', 'Unknown error')}")
            else:
                st.warning("Please describe your progress")
    else:
        st.error("Failed to load goals")


def show_analytics_page():
    """Display analytics and insights"""
    st.subheader("📈 Analytics & Insights")
    
    # Get analytics summary
    success, response = api_request("GET", "/checkins/analytics/summary")
    
    if success:
        analytics = response.get("analytics", {})
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Check-ins", analytics.get("total_checkins", 0))
        with col2:
            st.metric("Avg Energy Level", f"{analytics.get('average_energy_level', 0):.1f}/10")
        with col3:
            st.metric("Current Streak", f"{analytics.get('current_streak', 0)} days")
        with col4:
            st.metric("Consistency Score", f"{analytics.get('consistency_score', 0):.0f}%")
        
        st.divider()
        
        # Recent obstacles
        st.write("**Common Obstacles:**")
        obstacles = analytics.get("recent_obstacles", [])
        if obstacles:
            for obstacle in obstacles[:5]:
                st.write(f"• {obstacle}")
        else:
            st.info("No obstacles recorded yet")
        
        # Progress trend
        st.write("**Progress Trend:**")
        trend = analytics.get("progress_trend", [])
        if trend:
            st.write(trend)
        else:
            st.info("Not enough data for trend analysis yet")
    else:
        st.error("Failed to load analytics")


def show_profile_page():
    """Display user profile"""
    st.subheader("👤 Profile")
    
    user = st.session_state.user
    
    if user and isinstance(user, dict):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Full Name:** {user.get('full_name', 'N/A')}")
            st.write(f"**Email:** {user.get('email', 'N/A')}")
            st.write(f"**User ID:** {user.get('id', 'N/A')}")
        
        with col2:
            # Get user metrics
            success, response = api_request("GET", "/goals")
            if success:
                goals = response.get("goals", [])
                st.write(f"**Total Goals:** {len(goals)}")
                st.write(f"**Active Goals:** {len([g for g in goals if g.get('status') == 'active'])}")
                st.write(f"**Completed Goals:** {len([g for g in goals if g.get('status') == 'completed'])}")
    else:
        st.error("User information not available")


# Main app logic
def main():
    """Main application entry point"""
    
    if st.session_state.jwt_token is None:
        # Show authentication pages
        if st.session_state.current_page == "login":
            show_login_page()
        elif st.session_state.current_page == "signup":
            show_signup_page()
        else:
            st.session_state.current_page = "login"
            st.rerun()
    else:
        # Show main dashboard
        show_dashboard_page()


if __name__ == "__main__":
    main()
