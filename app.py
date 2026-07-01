import streamlit as st
import os
import requests
from dotenv import load_dotenv

# 1. Initialize environment variables
load_dotenv()

# 2. Set page config at the very beginning
st.set_page_config(
    page_title="VBCUA - Premium Speaking Analytics",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 3. Initialize Session State Variables
if "theme" not in st.session_state:
    st.session_state.theme = "dark"
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "eval_result" not in st.session_state:
    st.session_state.eval_result = None
if "api_url" not in st.session_state:
    st.session_state.api_url = os.getenv("API_URL", "http://127.0.0.1:8000")

# Import modular frontend components
from frontend.components.styles import inject_custom_styles
from frontend.components.sidebar import render_sidebar
from frontend.components.navbar import render_navbar
from frontend.components.auth import render_auth_page
from frontend.components.dashboard import render_dashboard_page
from frontend.components.evaluation import render_evaluation_page
from frontend.components.reports import render_reports_page
from frontend.components.timeline import render_timeline_page
from frontend.components.profile import render_profile_page
from frontend.components.settings import render_settings_page
from frontend.components.doc_help import render_doc_help_page

# 4. Inject Dynamic CSS Themes (Light/Dark mode responsive)
inject_custom_styles()

# 5. Fetch Profile if Authenticated but profile info not cached
if st.session_state.token and not st.session_state.user:
    from frontend import api
    try:
        st.session_state.user = api.get_current_user_profile(st.session_state.token)
    except Exception:
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()

# 6. Backend Connection Health Check
API_URL = st.session_state.api_url
backend_online = False
try:
    health_resp = requests.get(f"{API_URL}/", timeout=1.5)
    if health_resp.status_code == 200:
        backend_online = True
except Exception:
    backend_online = False

# 7. Render Sidebar navigation workspace
page_sel = render_sidebar(backend_online)

# 8. Main App Router Layout routing
if not st.session_state.token:
    render_auth_page(backend_online)
else:
    if page_sel == "🏠 Dashboard Summary":
        render_navbar("System Performance Dashboard Summary", backend_online)
        render_dashboard_page()
        
    elif page_sel == "🎙️ New Evaluation":
        render_navbar("Evaluate New Concept Explanation", backend_online)
        render_evaluation_page()
        
    elif page_sel == "📄 Generated Reports":
        render_navbar("Historical PDF Reports Database", backend_online)
        render_reports_page()
        
    elif page_sel == "📜 Timeline History":
        render_navbar("Chronological Evaluation Timeline", backend_online)
        render_timeline_page()
        
    elif page_sel == "👤 User Profile":
        render_navbar("User Settings & Profile Details", backend_online)
        render_profile_page()
        
    elif page_sel == "⚙️ Configurations":
        render_navbar("Platform Configurations & AI Models", backend_online)
        render_settings_page()
        
    elif page_sel == "❓ Documentation Help":
        render_navbar("Documentation Guide & Help", backend_online)
        render_doc_help_page()
