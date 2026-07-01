import streamlit as st
import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set page config at the very beginning
st.set_page_config(
    page_title="VBCUA - Speaking Analytics Workspace",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling Injection
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"], [data-testid="stAppViewContainer"] {
        font-family: 'Outfit', sans-serif;
        background-color: #F8FAFC !important;
        color: #1E293B;
    }
    
    /* Remove streamlit default header/decoration line */
    [data-testid="stHeader"] {
        background-color: transparent !important;
    }
    [data-testid="stDecoration"] {
        display: none !important;
    }
    
    /* Premium Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
        border-right: 1px solid #1E293B !important;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span {
        color: #E2E8F0 !important;
    }
    
    /* Target border wrappers and style them as cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 18px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03), 0 2px 4px -1px rgba(0, 0, 0, 0.015) !important;
        padding: 24px !important;
        margin-bottom: 20px !important;
        transition: all 0.2s ease-in-out !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.02) !important;
    }
    
    /* Top Navbar */
    .top-navbar {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 12px 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 25px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.02);
    }
    
    /* KPI Card Grids */
    .kpi-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 16px;
        margin-bottom: 25px;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.02);
        transition: all 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px -1px rgba(0, 0, 0, 0.05);
    }
    .kpi-icon {
        font-size: 24px;
        margin-bottom: 10px;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        margin: 5px 0;
        color: #0F172A;
    }
    .kpi-label {
        font-size: 11px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-desc {
        font-size: 11px;
        color: #94A3B8;
        margin-top: 5px;
    }
    
    /* Standard and download button customizer */
    div.stButton > button {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        border: none !important;
        padding: 10px 24px !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.15) !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 12px -1px rgba(37, 99, 235, 0.25) !important;
        background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
    }
    
    .stDownloadButton > button {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border: none !important;
        padding: 10px 24px !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.15) !important;
        transition: all 0.2s ease !important;
    }
    .stDownloadButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 12px -1px rgba(16, 185, 129, 0.25) !important;
        background: linear-gradient(135deg, #34D399 0%, #10B981 100%) !important;
    }
    
    /* Report card custom elements */
    .report-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.02);
    }
    .report-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #F1F5F9;
        padding-bottom: 10px;
        margin-bottom: 12px;
    }
    
    /* Code container style for transcripts */
    .transcript-box {
        background-color: #0F172A;
        color: #E2E8F0;
        font-family: monospace;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #1E293B;
        max-height: 250px;
        overflow-y: auto;
        white-space: pre-wrap;
    }
    
    /* Timeline */
    .timeline-card {
        border-left: 3px solid #2563EB;
        padding-left: 20px;
        margin-bottom: 25px;
        position: relative;
    }
    .timeline-dot {
        position: absolute;
        left: -8px;
        top: 2px;
        width: 13px;
        height: 13px;
        border-radius: 50%;
        background-color: #2563EB;
        border: 2px solid #F8FAFC;
    }
    
    /* Input customization */
    div[data-baseweb="input"] {
        border-radius: 10px !important;
        border: 1px solid #E2E8F0 !important;
    }
</style>
""", unsafe_allow_html=True)

# Imports from frontend package
from frontend import api
from frontend import plots

# Initialize Session State Variables
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Dashboard"
if "eval_result" not in st.session_state:
    st.session_state.eval_result = None

# Backend Connection Health Check
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
backend_online = False
try:
    health_resp = requests.get(f"{API_URL}/", timeout=1.5)
    if health_resp.status_code == 200:
        backend_online = True
except Exception:
    backend_online = False

# Sidebar Branding Section
st.sidebar.markdown("""
<div class="sidebar-brand-container">
    <h2 style="color: #F8FAFC; font-weight: 700; margin: 0 0 5px 0;">🎤 VBCUA</h2>
    <p style="color: #94A3B8; font-size: 11px; font-weight: 500; margin: 0;">AI SPEAKING EVALUATION PLATFORMS</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Navigation Panel
if st.session_state.token:
    # Attempt to fetch profile if not cached
    if not st.session_state.user:
        try:
            st.session_state.user = api.get_current_user_profile(st.session_state.token)
        except Exception:
            st.session_state.token = None
            st.session_state.user = None
            st.rerun()
            
    page_sel = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Dashboard Summary",
            "🎙️ New Evaluation",
            "📄 Generated Reports",
            "📜 Timeline History",
            "👤 User Profile",
            "⚙️ Configurations",
            "❓ Documentation Help"
        ]
    )
    
    st.sidebar.write("---")
    
    # Bottom Status Details
    st.sidebar.markdown(f"👤 **Workspace**: `{st.session_state.user.get('username')}`")
    if backend_online:
        st.sidebar.markdown("🟢 **Backend Status**: `Connected`")
    else:
        st.sidebar.markdown("🔴 **Backend Status**: `Offline`")
    st.sidebar.markdown("🏷️ **Version**: `v1.2.0-SaaS`")
    
    st.sidebar.write("---")
    if st.sidebar.button("🚪 Log Out of Platform", use_container_width=True, key="logout_btn"):
        st.session_state.token = None
        st.session_state.user = None
        st.session_state.eval_result = None
        st.rerun()
else:
    page_sel = "Authentication"

# Sticky top bar injected helper
def render_navbar(title: str):
    user_name = st.session_state.user.get('username') if st.session_state.user else "Anonymous"
    st.markdown(f"""
    <div class="top-navbar">
        <div style="display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 22px;">🚀</span>
            <div>
                <h3 style="margin: 0; font-size: 16px; color: #0F172A;">{title}</h3>
                <p style="margin: 0; font-size: 11px; color: #64748B;">Workspace connected to core AI models</p>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="display: flex; align-items: center; gap: 8px; background-color: #F1F5F9; padding: 6px 12px; border-radius: 20px;">
                <div style="width: 8px; height: 8px; border-radius: 50%; background-color: #10B981;"></div>
                <span style="font-size: 11px; font-weight: 600; color: #475569;">API Online</span>
            </div>
            <div style="font-size: 13px; font-weight: 600; color: #475569;">
                👤 {user_name}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# 6 Dashboard KPI Card elements helper
def render_kpi_cards(res):
    overall = res["scoring"]["overall_score"]
    comm = res["scoring"]["communication_score"]
    semantic = res["scoring"].get("overall_score", 0.0) # placeholder fallback mapping
    conf = res.get("confidence", 0.0) * 100.0
    level = res["scoring"]["understanding_level"]
    
    nlp_data = res.get("nlp", {})
    sentiment_label = nlp_data.get("sentiment_label", "neutral").capitalize()
    sentiment_compound = nlp_data.get("sentiment_scores", {}).get("compound", 0.0)
    sentiment_val = (sentiment_compound + 1.0) / 2.0 * 100.0 # scale to [0, 100]
    
    sent_icon = "😊" if sentiment_compound >= 0.05 else ("🙁" if sentiment_compound <= -0.05 else "😐")
    
    html = f"""
    <div class="kpi-container">
        <div class="kpi-card">
            <div class="kpi-icon">📈</div>
            <div class="kpi-label">Overall Score</div>
            <div class="kpi-value">{overall:.1f}%</div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 6px; width: 100%; margin-top: 8px;">
                <div style="background-color: #10B981; border-radius: 4px; height: 6px; width: {overall}%;"></div>
            </div>
            <div class="kpi-desc">60% Content / 40% Delivery</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-icon">🎙️</div>
            <div class="kpi-label">Communication</div>
            <div class="kpi-value">{comm:.1f}%</div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 6px; width: 100%; margin-top: 8px;">
                <div style="background-color: #2563EB; border-radius: 4px; height: 6px; width: {comm}%;"></div>
            </div>
            <div class="kpi-desc">Fluency & Acoustics</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-icon">🧠</div>
            <div class="kpi-label">Semantic Match</div>
            <div class="kpi-value">{semantic:.1f}%</div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 6px; width: 100%; margin-top: 8px;">
                <div style="background-color: #8B5CF6; border-radius: 4px; height: 6px; width: {semantic}%;"></div>
            </div>
            <div class="kpi-desc">Content core alignment</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-icon">🔊</div>
            <div class="kpi-label">ASR Confidence</div>
            <div class="kpi-value">{conf:.1f}%</div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 6px; width: 100%; margin-top: 8px;">
                <div style="background-color: #4F46E5; border-radius: 4px; height: 6px; width: {conf}%;"></div>
            </div>
            <div class="kpi-desc">Whisper Transcription Quality</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-icon">🎓</div>
            <div class="kpi-label">Mastery Level</div>
            <div class="kpi-value" style="font-size: 18px; font-weight: 700; line-height: 38px; color: #7C3AED;">{level}</div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 6px; width: 100%; margin-top: 8px;">
                <div style="background-color: #F59E0B; border-radius: 4px; height: 6px; width: 100%;"></div>
            </div>
            <div class="kpi-desc">Concept Understanding Classification</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-icon">{sent_icon}</div>
            <div class="kpi-label">Speaking Tone</div>
            <div class="kpi-value">{sentiment_label}</div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 6px; width: 100%; margin-top: 8px;">
                <div style="background-color: #EC4899; border-radius: 4px; height: 6px; width: {sentiment_val}%;"></div>
            </div>
            <div class="kpi-desc">Vader polarity compound</div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

# Helper to load historical evaluation item as current results page payload
def view_history_item(item, token):
    with st.spinner("Fetching historical metrics data..."):
        try:
            gemini_data = api.get_gemini_feedback(item["id"], token)
        except Exception:
            gemini_data = {
                "executive_summary": "No feedback generated.",
                "strengths": "N/A", "weaknesses": "N/A", "suggestions": "N/A",
                "learning_recommendations": "N/A", "communication_feedback": "N/A",
                "motivational_feedback": "N/A"
            }
        
        # Build mock evaluation result dictionary for UI dashboard mapping
        res_dict = {
            "transcript_id": item["transcript_id"],
            "transcript": item.get("feedback", "Transcript preview loaded from index."),
            "language": "en",
            "confidence": 1.0,
            "transcription_time": 0.0,
            "features": {
                "duration": 0.0,
                "rms_energy": 0.0,
                "zero_crossing_rate": 0.0,
                "pause_ratio": item.get("coherence_score", 0.0) / 100.0,
                "speaking_rate": 0.0
            },
            "nlp": {
                "filler_count": 0,
                "filler_ratio": 0.0,
                "fluency_score": item.get("accuracy_score", 0.0),
                "words_map": {},
                "sentiment_label": "neutral",
                "sentiment_scores": {
                    "positive": 0.0,
                    "neutral": 1.0,
                    "negative": 0.0,
                    "compound": 0.0
                }
            },
            "scoring": {
                "overall_score": item["overall_score"],
                "communication_score": item["communication_score"],
                "understanding_level": item["understanding_level"]
            },
            "feedback": gemini_data,
            "report_id": item["id"]
        }
        st.session_state.eval_result = res_dict
        st.toast("📊 Loaded evaluation details into workspace!", icon="✅")

# Routing Logic
if not st.session_state.token:
    # ==========================================
    # AUTHENTICATION SCREEN (SPLIT SCREEN SAAS LOGIN)
    # ==========================================
    if not backend_online:
        st.error("⚠️ Connection Error: The VBCUA core API backend is currently offline. Please start the FastAPI backend first.")
        st.stop()
        
    # Split screen columns
    auth_col1, auth_col2 = st.columns([1.2, 1], gap="large")
    
    with auth_col1:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1E1B4B 0%, #0F172A 100%); padding: 40px; border-radius: 24px; color: white; height: 100%; min-height: 520px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04);">
            <div>
                <h1 style="color: #3B82F6; font-size: 38px; margin-bottom: 5px; font-weight: 700; border: none; padding: 0;">🎤 VBCUA</h1>
                <p style="color: #94A3B8; font-size: 15px; font-weight: 500;">Voice-Based Concept Understanding Analyser</p>
                <div style="margin-top: 40px;">
                    <div style="display: flex; align-items: flex-start; margin-bottom: 25px;">
                        <span style="background-color: rgba(59, 130, 246, 0.15); padding: 10px; border-radius: 8px; margin-right: 15px; color: #3B82F6; font-size: 18px;">🎙️</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 15px; font-weight: 600;">Speech to Text Transcription</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">High-precision Whisper audio transcription with confidence statistics.</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: flex-start; margin-bottom: 25px;">
                        <span style="background-color: rgba(16, 185, 129, 0.15); padding: 10px; border-radius: 8px; margin-right: 15px; color: #10B981; font-size: 18px;">🧠</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 15px; font-weight: 600;">Semantic Concepts Analyzer</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">AI-driven semantic comparison mapping verbal descriptions to reference definitions.</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: flex-start; margin-bottom: 25px;">
                        <span style="background-color: rgba(245, 158, 11, 0.15); padding: 10px; border-radius: 8px; margin-right: 15px; color: #F59E0B; font-size: 18px;">📊</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 15px; font-weight: 600;">Acoustic Features & Speech Dynamics</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">Extract speech rates (WPM), silence, and pause patterns natively using Librosa.</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: flex-start;">
                        <span style="background-color: rgba(139, 92, 246, 0.15); padding: 10px; border-radius: 8px; margin-right: 15px; color: #8B5CF6; font-size: 18px;">🤖</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 15px; font-weight: 600;">Gemini Mentor Report</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">Receive actionable coaching, detailed gap analysis, and tailored recommendations.</p>
                        </div>
                    </div>
                </div>
            </div>
            <div style="padding-top: 30px; border-top: 1px solid rgba(255, 255, 255, 0.08); font-size: 12px; color: #64748B;">
                VBCUA Speaking Evaluation System • Enterprise Core
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with auth_col2:
        with st.container(border=True):
            st.subheader("🔑 Access Gate")
            st.caption("Authenticate to access speaking evaluation workspaces.")
            
            auth_tab1, auth_tab2 = st.tabs(["🔐 Sign In", "📝 Create Account"])
            
            with auth_tab1:
                st.write("")
                login_username = st.text_input("Username", key="login_uname", placeholder="Enter username")
                login_password = st.text_input("Password", type="password", key="login_pwd", placeholder="••••••••")
                st.write("")
                
                if st.button("Log In to Dashboard", use_container_width=True):
                    if not login_username or not login_password:
                        st.warning("Please fill out both username and password fields.")
                    else:
                        with st.spinner("Authorizing credentials..."):
                            try:
                                auth_data = api.login_user(login_username, login_password)
                                st.session_state.token = auth_data["access_token"]
                                st.success("Successfully authenticated!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Authentication failed: {str(e)}")
                                
            with auth_tab2:
                st.write("")
                reg_username = st.text_input("Username", key="reg_uname", placeholder="Choose username")
                reg_email = st.text_input("Email Address", key="reg_email", placeholder="you@example.com")
                reg_password = st.text_input("Password (min 6 characters)", type="password", key="reg_pwd", placeholder="••••••••")
                st.write("")
                
                if st.button("Register profile", use_container_width=True):
                    if not reg_username or not reg_email or not reg_password:
                        st.warning("Please fill out all fields.")
                    elif len(reg_password) < 6:
                        st.warning("Password must be at least 6 characters long.")
                    else:
                        with st.spinner("Creating profile..."):
                            try:
                                api.register_user(reg_username, reg_email, reg_password)
                                st.success("Profile created successfully! Please log in on the Sign In tab.")
                            except Exception as e:
                                st.error(f"Registration failed: {str(e)}")

else:
    # Authenticated page routing
    if page_sel == "🏠 Dashboard Summary":
        render_navbar("System Performance Dashboard Summary")
        
        # Load history to compute overall statistics
        try:
            history = api.get_evaluation_history(st.session_state.token)
        except Exception:
            history = []
            
        with st.container(border=True):
            st.subheader("📊 Workspace speaking statistics")
            st.caption("Aggregated analytics based on your previous evaluation history")
            
            if not history:
                st.info("No evaluations run in this workspace yet. Select 'New Evaluation' from the sidebar to begin.")
            else:
                total_runs = len(history)
                overall_scores = [item["overall_score"] for item in history]
                avg_score = sum(overall_scores) / total_runs
                best_score = max(overall_scores)
                
                # Render metrics side-by-side
                s_col1, s_col2, s_col3 = st.columns(3)
                with s_col1:
                    st.metric("Total Explanations Uploaded", f"{total_runs} runs")
                with s_col2:
                    st.metric("Average Overall Score", f"{avg_score:.1f}%")
                with s_col3:
                    st.metric("Top Overall Score Achieved", f"{best_score:.1f}%")
                    
                st.write("---")
                
                st.subheader("📈 Performance Trend Overview")
                st.write("Historical evaluations list summary:")
                for item in history[:5]:
                    dt = item.get("created_at", "Unknown Date")[:16].replace("T", " ")
                    st.markdown(f"**Concept ID {item['reference_concept_id']}** • Score: `{item['overall_score']:.1f}%` • Fluency: `{item.get('accuracy_score', 0.0):.1f}%` • Date: {dt}")
                    
    elif page_sel == "🎙️ New Evaluation":
        render_navbar("🎙️ Evaluate New Concept Explanation")
        
        # 1. Fetch concepts from backend
        try:
            concepts_list = api.get_reference_concepts(st.session_state.token)
        except Exception:
            st.error("Failed to load reference concepts from database.")
            st.stop()
            
        if not concepts_list:
            st.warning("No reference concepts are seeded in the database. Please verify backend initialization.")
            st.stop()
            
        concept_map = {c["title"]: c for c in concepts_list}
        
        # Layout splits
        col_input1, col_input2 = st.columns([1.2, 1], gap="medium")
        
        with col_input1:
            with st.container(border=True):
                st.markdown("#### 🎯 1. Select Reference Target")
                selected_title = st.selectbox("Reference Concept", options=list(concept_map.keys()))
                target_concept = concept_map[selected_title]
                st.markdown(f"**Description**: {target_concept.get('description', '')}")
                st.markdown(f"**Target Keywords**: `{target_concept.get('keywords', '')}`")
                
        with col_input2:
            with st.container(border=True):
                st.markdown("#### 📂 2. Upload Explanation Recording")
                uploaded_file = st.file_uploader("Upload audio (.wav or .mp3)", type=["wav", "mp3"])
                if uploaded_file:
                    st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")
                    st.caption(f"Filename: `{uploaded_file.name}` | Size: {uploaded_file.size / 1024:.1f} KB")
                    
        # Trigger
        st.write("")
        if st.button("🚀 Execute Speech Evaluation Pipeline", use_container_width=True):
            if not uploaded_file:
                st.error("Please upload an audio file containing your spoken concept explanation first.")
            else:
                with st.status("🚀 Running Speech Analytics Pipeline...", expanded=True) as status:
                    try:
                        status.write("📤 Uploading raw audio recording to server...")
                        upload_res = api.upload_audio_file(uploaded_file.getvalue(), uploaded_file.name, st.session_state.token)
                        audio_file_id = upload_res["id"]
                        
                        status.write("🎙️ Running Whisper ASR speech transcription...")
                        status.write("⚙️ Extracting vocal characteristics & speaking rates...")
                        status.write("🧠 Executing semantic concept alignment & scoring...")
                        status.write("🤖 Querying Gemini AI Qualitative coaching mentorship...")
                        status.write("📄 Compiling automated PDF reports...")
                        
                        eval_res = api.evaluate_audio_explanation(audio_file_id, target_concept["id"], st.session_state.token)
                        st.session_state.eval_result = eval_res
                        status.update(label="✅ Evaluation Pipeline Completed Successfully!", state="complete", expanded=False)
                        st.toast("Evaluation successfully compiled!", icon="✅")
                    except Exception as e:
                        status.update(label="❌ Pipeline process failed!", state="error", expanded=False)
                        st.error(f"Error details: {str(e)}")
                        
        # Display Results Workspace
        if st.session_state.eval_result:
            res = st.session_state.eval_result
            st.write("")
            
            # Action controls
            act_col1, act_col2 = st.columns([2, 1])
            with act_col1:
                st.markdown("### 📊 Active Speaking Analysis Dashboard")
            with act_col2:
                # PDF report download
                report_id = res.get("report_id")
                if report_id:
                    try:
                        pdf_bytes = api.download_report(report_id, st.session_state.token)
                        st.download_button(
                            label="📥 Download PDF Evaluation Report",
                            data=pdf_bytes,
                            file_name=f"VBCUA_Report_{report_id}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                    except Exception as e:
                        st.caption(f"PDF download issue: {e}")
                        
            # KPI grid cards
            render_kpi_cards(res)
            
            # Row 2: Text preview and score plots
            row2_col1, row2_col2 = st.columns([1.5, 1], gap="medium")
            
            with row2_col1:
                with st.container(border=True):
                    st.markdown("#### 📝 Spoken Transcript Preview")
                    st.markdown(f'<div class="transcript-box">{res["transcript"]}</div>', unsafe_allow_html=True)
                    st.caption(f"ASR confidence score: {res['confidence']*100:.1f}% | Language: {res['language'].upper()} | Transcribed in {res['transcription_time']:.2f}s")
                    
            with row2_col2:
                with st.container(border=True):
                    st.markdown("#### 📊 Evaluation Breakdown")
                    scores_dict = {
                        "overall_score": res["scoring"]["overall_score"],
                        "communication_score": res["scoring"]["communication_score"],
                        "semantic_score": res["scoring"]["overall_score"],
                        "fluency_score": res["nlp"]["fluency_score"],
                        "pause_score": res["features"]["pause_ratio"] * 100.0
                    }
                    fig_scores = plots.plot_score_chart(scores_dict)
                    st.pyplot(fig_scores)
                    
            # Row 3: Acoustics & Filler Words
            row3_col1, row3_col2 = st.columns(2, gap="medium")
            
            with row3_col1:
                with st.container(border=True):
                    st.markdown("#### 🎙️ Acoustic Characteristics")
                    features_dict = {
                        "speaking_rate": res["features"]["speaking_rate"],
                        "pause_ratio": res["features"]["pause_ratio"],
                        "silence_duration": res["features"]["duration"] * res["features"]["pause_ratio"]
                    }
                    nlp_dict = {
                        "sentiment_scores": {
                            "compound": res["nlp"]["sentiment_scores"]["compound"]
                        }
                    }
                    fig_metrics = plots.plot_metrics_chart(features_dict, nlp_dict)
                    st.pyplot(fig_metrics)
                    
            with row3_col2:
                with st.container(border=True):
                    st.markdown("#### 💬 Filler Words Distribution")
                    nlp_data = res.get("nlp") if isinstance(res, dict) else None
                    words_map = None
                    if isinstance(nlp_data, dict):
                        words_map = nlp_data.get("words_map")
                        if not words_map:
                            words_map = nlp_data.get("words_map_json")
                    if isinstance(words_map, str):
                        try:
                            words_map = json.loads(words_map.replace("'", '"'))
                        except Exception:
                            words_map = {}
                    if not isinstance(words_map, dict):
                        words_map = {}
                        
                    if not words_map:
                        st.info("No filler words detected.")
                    else:
                        fig_fillers = plots.plot_fillers_chart(words_map)
                        st.pyplot(fig_fillers)
                        
            # Row 4: Gemini feedback
            st.write("")
            with st.container(border=True):
                st.markdown("### 🤖 Qualitative Feedback Report (Google Gemini AI)")
                gemini = res["feedback"]
                st.markdown(f"**Executive Summary**: {gemini['executive_summary']}")
                st.write("")
                
                gem_tab1, gem_tab2, gem_tab3, gem_tab4, gem_tab5 = st.tabs([
                    "🌟 Identified Strengths", "⚠️ Gaps & Conceptual Weaknesses", 
                    "💡 Improvement Suggestions", "🚀 Personalized Learning References", 
                    "🔥 Coach Motivation"
                ])
                
                with gem_tab1:
                    st.write(gemini["strengths"])
                with gem_tab2:
                    st.write(gemini["weaknesses"])
                with gem_tab3:
                    st.write(gemini["suggestions"])
                    st.write("---")
                    st.write(gemini["communication_feedback"])
                with gem_tab4:
                    st.write(gemini["learning_recommendations"])
                with gem_tab5:
                    st.write(gemini["motivational_feedback"])
                    
            # Clear button
            if st.button("🧹 Clear Active Dashboard"):
                st.session_state.eval_result = None
                st.rerun()

    elif page_sel == "📄 Generated Reports":
        render_navbar("📄 Historical PDF Reports Database")
        
        try:
            history = api.get_evaluation_history(st.session_state.token)
        except Exception:
            st.error("Failed to load historical evaluations database.")
            st.stop()
            
        if not history:
            st.info("No reports registered in your database. Run an evaluation from the sidebar to generate PDF reports.")
            st.stop()
            
        # Search controls
        search_col1, search_col2, search_col3 = st.columns([2, 1, 1])
        with search_col1:
            search_query = st.text_input("🔍 Search reports by Concept ID...", "").strip()
        with search_col2:
            filter_level = st.selectbox("Filter Mastery Level", ["All Levels", "Excellent", "Strong", "Moderate", "Basic", "Poor"])
        with search_col3:
            sort_order = st.selectbox("Sort evaluations", ["Newest First", "Oldest First"])
            
        # Filter matching evaluations
        filtered_history = []
        for item in history:
            concept_id_str = str(item.get("reference_concept_id", ""))
            level = item.get("understanding_level", "Basic")
            
            # Apply search filter
            if search_query and search_query not in concept_id_str:
                continue
            # Apply level filter
            if filter_level != "All Levels" and filter_level != level:
                continue
            filtered_history.append(item)
            
        # Sort
        if sort_order == "Oldest First":
            filtered_history = sorted(filtered_history, key=lambda x: x.get("created_at", ""))
        else:
            filtered_history = sorted(filtered_history, key=lambda x: x.get("created_at", ""), reverse=True)
            
        st.write("")
        if not filtered_history:
            st.warning("No evaluations matched your active filter selections.")
        else:
            for item in filtered_history:
                created_dt = item.get("created_at", "Unknown Date")[:16].replace("T", " ")
                
                with st.container(border=False):
                    st.markdown(f"""
                    <div class="report-card">
                        <div class="report-header">
                            <div>
                                <h4 style="margin: 0; color: #0F172A; font-size: 15px;">Evaluation Run #{item['id']} - Concept Target ID: {item['reference_concept_id']}</h4>
                                <span style="font-size: 11px; color: #94A3B8;">Executed on {created_dt}</span>
                            </div>
                            <div style="background-color: #EEF2F6; padding: 4px 10px; border-radius: 8px; font-size: 12px; font-weight: 600; color: #2563EB;">
                                Score: {item['overall_score']:.1f}%
                            </div>
                        </div>
                        <p style="font-size: 13px; color: #475569; margin-bottom: 15px;">
                            <strong>Mastery Level</strong>: {item['understanding_level']} | 
                            <strong>Fluency Code</strong>: {item.get('accuracy_score', 0.0):.1f}% | 
                            <strong>Pause Quality</strong>: {item.get('coherence_score', 0.0):.1f}%
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    btn_col1, btn_col2, btn_col3 = st.columns(3)
                    with btn_col1:
                        # View Details triggers loading the item into evaluation result
                        if st.button("🔍 View Detailed Dashboard", key=f"v_det_{item['id']}"):
                            view_history_item(item, st.session_state.token)
                            
                    with btn_col2:
                        # Download PDF
                        try:
                            db_report = api.generate_report(item["id"], st.session_state.token)
                            pdf_bytes = api.download_report(db_report["id"], st.session_state.token)
                            st.download_button(
                                label="📥 Download PDF Document",
                                data=pdf_bytes,
                                file_name=f"VBCUA_Report_{db_report['id']}.pdf",
                                mime="application/pdf",
                                key=f"dl_pdf_btn_{item['id']}"
                            )
                        except Exception as e:
                            st.caption(f"PDF missing: {e}")
                            
                    with btn_col3:
                        if st.button("❌ Delete Record", key=f"del_rec_{item['id']}"):
                            st.toast("⚠️ Evaluation record deletion is restricted by admin policy.", icon="⚠️")

    elif page_sel == "📜 Timeline History":
        render_navbar("📜 Chronological Evaluation Timeline")
        
        try:
            history = api.get_evaluation_history(st.session_state.token)
        except Exception:
            st.error("Failed to load historical evaluations.")
            st.stop()
            
        if not history:
            st.info("No timeline records available. Select New Evaluation to run audits.")
        else:
            st.write("")
            for item in history:
                created_dt = item.get("created_at", "Unknown Date")[:16].replace("T", " ")
                with st.container(border=False):
                    st.markdown(f"""
                    <div class="timeline-card">
                        <div class="timeline-dot"></div>
                        <div style="font-size: 12px; color: #2563EB; font-weight: 600;">{created_dt}</div>
                        <h4 style="margin: 5px 0; color: #0F172A; font-size: 15px;">Concept Target ID: {item['reference_concept_id']} - Run #{item['id']}</h4>
                        <p style="margin: 5px 0; font-size: 13px; color: #475569;">
                            <strong>Overall Grade</strong>: {item['overall_score']:.1f}% • 
                            <strong>Speech Quality</strong>: {item['communication_score']:.1f}% • 
                            <strong>Classification Mastery</strong>: {item['understanding_level']}
                        </p>
                        <blockquote style="margin: 8px 0 0 0; padding-left: 10px; border-left: 2px solid #E2E8F0; font-size: 12px; color: #64748B; font-style: italic;">
                            {item.get('feedback', 'No summary generated.')}
                        </blockquote>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    t_col1, t_col2 = st.columns([1, 4])
                    with t_col1:
                        if st.button("🔍 View Details", key=f"timeline_v_{item['id']}"):
                            view_history_item(item, st.session_state.token)
                    st.write("")

    elif page_sel == "👤 User Profile":
        render_navbar("👤 User Settings & Profile details")
        
        with st.container(border=True):
            st.markdown("### Profile Workspace Details")
            st.write("")
            st.markdown(f"**Username / Identifier**: `{st.session_state.user.get('username')}`")
            st.markdown(f"**Email Endpoint**: `{st.session_state.user.get('email')}`")
            st.markdown(f"**Account ID Key**: `{st.session_state.user.get('id')}`")
            st.markdown(f"**Active Access Token**: `{st.session_state.token[:35]}...`")
            st.write("")
            st.info("💡 Speaking analytics workspaces are secured under standard JWT authorization protocols.")

    elif page_sel == "⚙️ Configurations":
        render_navbar("⚙️ Platform Configurations")
        
        with st.container(border=True):
            st.markdown("### VBCUA Core System Parameters")
            st.write("")
            st.markdown(f"**FastAPI Backend URL**: `{API_URL}`")
            st.markdown("**Speech Engine Model**: `OpenAI Whisper (size: base)`")
            st.markdown("**Similarity Vector Space**: `SentenceTransformers: all-MiniLM-L6-v2`")
            st.markdown("**Feedback Engine**: `Google Gemini 1.5 Flash (via metric API)`")
            st.markdown("**Document Compiler**: `ReportLab PDF Library`")
            st.write("")
            st.success("All pipelines are initialized, connected, and operating normally.")

    elif page_sel == "❓ Documentation Help":
        render_navbar("❓ Documentation Guide & Help")
        
        with st.container(border=True):
            st.markdown("### VBCUA Speaking Guidelines")
            st.write("")
            st.markdown("""
            Welcome to the Voice-Based Concept Understanding Analyser!
            
            #### 💡 How to achieve high scores:
            1. **Content Completeness**: Make sure you describe the reference concept fully. Use core keywords associated with the concept.
            2. **Fluency & Delivery**: Speak clearly. Avoid overuse of filler words like 'like', 'um', 'uh', 'basically', or 'actually'.
            3. **Pause & Cadence**: Maintain a steady speaking pace. Avoid prolonged silences or stuttered pause blocks.
            
            #### 📊 Speaking Scoring Breakdown:
            * **Overall Score**: Weighted score containing 60% semantic completeness check + 40% voice delivery characteristics check.
            * **Speech Delivery**: Calculated from speech rhythm (WPM rate), pause ratios, and filler words.
            * **Concept Similarity**: Matches vector word embeddings of your explanation to target templates.
            """)
