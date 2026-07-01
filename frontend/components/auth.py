import streamlit as st
import textwrap
from frontend import api
from frontend.components.styles import render_premium_alert

def render_auth_page(backend_online: bool):
    """Renders the split-screen authentication workspace."""
    if not backend_online:
        st.error("⚠️ Connection Error: The VBCUA core API backend is currently offline. Please start the FastAPI backend first.")
        st.stop()
        
    # Split screen columns
    auth_col1, auth_col2 = st.columns([1.2, 1], gap="large")
    
    with auth_col1:
        st.markdown(textwrap.dedent("""
        <div style="background: linear-gradient(135deg, #0F172A 0%, #1E1B4B 100%); padding: 50px 40px; border-radius: 24px; color: white; height: 100%; min-height: 570px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.3), 0 10px 10px -5px rgba(0,0,0,0.2); position: relative; overflow: hidden;" class="animate-fade-in">
            <div style="position: absolute; top: -50px; left: -50px; width: 180px; height: 180px; background: rgba(59, 130, 246, 0.08); border-radius: 50%;"></div>
            <div style="position: absolute; bottom: -50px; right: -50px; width: 220px; height: 220px; background: rgba(139, 92, 246, 0.08); border-radius: 50%;"></div>
            <div>
                <h1 style="color: #3B82F6; font-size: 42px; margin-bottom: 5px; font-weight: 800; border: none; padding: 0; display: flex; align-items: center; gap: 10px;">🎙️ VBCUA</h1>
                <p style="color: #94A3B8; font-size: 16px; font-weight: 600; letter-spacing: 0.5px;">Voice-Based Concept Understanding Analyser</p>
                <div style="margin-top: 40px;">
                    <div style="display: flex; align-items: flex-start; margin-bottom: 25px;">
                        <span style="background-color: rgba(59, 130, 246, 0.15); padding: 12px; border-radius: 12px; margin-right: 18px; color: #3B82F6; font-size: 20px;">🗣️</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 16px; font-weight: 700;">Speech-to-Text Transcription</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">High-precision OpenAI Whisper audio transcription with confidence statistics and timing breakdown.</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: flex-start; margin-bottom: 25px;">
                        <span style="background-color: rgba(16, 185, 129, 0.15); padding: 12px; border-radius: 12px; margin-right: 18px; color: #10B981; font-size: 20px;">🧠</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 16px; font-weight: 700;">Semantic Concepts Analysis</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">AI-driven semantic comparison mapping verbal descriptions to reference definitions using SentenceTransformers.</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: flex-start; margin-bottom: 25px;">
                        <span style="background-color: rgba(245, 158, 11, 0.15); padding: 12px; border-radius: 12px; margin-right: 18px; color: #F59E0B; font-size: 20px;">📊</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 16px; font-weight: 700;">Acoustic Speech Dynamics</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">Extract speech rates (WPM), silences, and pauses natively using Librosa features.</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: flex-start;">
                        <span style="background-color: rgba(139, 92, 246, 0.15); padding: 12px; border-radius: 12px; margin-right: 18px; color: #8B5CF6; font-size: 20px;">🤖</span>
                        <div>
                            <h4 style="margin: 0 0 5px 0; color: #F1F5F9; font-size: 16px; font-weight: 700;">Gemini Mentor Report</h4>
                            <p style="margin: 0; color: #94A3B8; font-size: 13px; line-height: 1.5;">Receive actionable qualitative coaching, detailed gap analysis, and tailored recommendations.</p>
                        </div>
                    </div>
                </div>
            </div>
            <div style="padding-top: 25px; border-top: 1px solid rgba(255, 255, 255, 0.08); font-size: 13px; color: #64748B; font-weight: 500;">
                VBCUA Speaking Evaluation System • Enterprise Core v1.2
            </div>
        </div>
        """), unsafe_allow_html=True)
        
    with auth_col2:
        # Wrap authorization panel in custom Streamlit container card
        with st.container(border=True):
            st.markdown("""
            <div style="text-align: center; margin-bottom: 25px;" class="animate-fade-in">
                <span style="font-size: 40px; background: rgba(59, 130, 246, 0.1); padding: 12px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; width: 68px; height: 68px; margin-bottom: 12px;">🔑</span>
                <h3 style="margin: 5px 0; font-weight: 800; color: inherit;">Access Workspace</h3>
                <p style="margin: 0; font-size: 13.5px; color: #64748B;">Sign in or create a profile to start speaking evaluations.</p>
            </div>
            """, unsafe_allow_html=True)
            
            auth_tab1, auth_tab2 = st.tabs(["🔐 Sign In", "📝 Create Account"])
            
            with auth_tab1:
                st.write("")
                login_username = st.text_input("Username", key="login_uname", placeholder="Enter username", help="Enter your registered username")
                login_password = st.text_input("Password", type="password", key="login_pwd", placeholder="••••••••", help="Enter your account password")
                st.write("")
                
                if st.button("Log In to Dashboard", use_container_width=True, key="submit_login_btn"):
                    if not login_username or not login_password:
                        render_premium_alert("Please fill out both username and password fields.", "warning")
                    else:
                        with st.spinner("Authorizing credentials..."):
                            try:
                                auth_data = api.login_user(login_username, login_password)
                                st.session_state.token = auth_data["access_token"]
                                st.toast("Successfully authenticated!", icon="🔑")
                                st.rerun()
                            except Exception as e:
                                render_premium_alert(f"Authentication failed: {str(e)}", "error")
                                
            with auth_tab2:
                st.write("")
                reg_username = st.text_input("Username", key="reg_uname", placeholder="Choose username", help="Choose a unique username identifier")
                reg_email = st.text_input("Email Address", key="reg_email", placeholder="you@example.com", help="We will use this address to bind reports to your identity")
                reg_password = st.text_input("Password (min 6 characters)", type="password", key="reg_pwd", placeholder="••••••••", help="Make it secure with mixed characters")
                st.write("")
                
                if st.button("Register profile", use_container_width=True, key="submit_register_btn"):
                    if not reg_username or not reg_email or not reg_password:
                        render_premium_alert("Please fill out all fields.", "warning")
                    elif len(reg_password) < 6:
                        render_premium_alert("Password must be at least 6 characters long.", "warning")
                    else:
                        with st.spinner("Creating profile..."):
                            try:
                                api.register_user(reg_username, reg_email, reg_password)
                                render_premium_alert("Profile created successfully! Please log in on the Sign In tab.", "success")
                            except Exception as e:
                                render_premium_alert(f"Registration failed: {str(e)}", "error")
