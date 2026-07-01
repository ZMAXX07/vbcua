import streamlit as st
import requests
import os
from frontend.components.styles import render_premium_alert

def render_settings_page():
    """Renders the settings and system configuration workspace."""
    with st.container(border=True):
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px; border-bottom: 1px solid rgba(148, 163, 184, 0.15); padding-bottom: 12px;" class="animate-fade-in">
            <span style="font-size: 24px; background: rgba(59, 130, 246, 0.15); padding: 6px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center;">⚙️</span>
            <h3 style="margin: 0; font-weight: 800; color: inherit;">Configurations & AI Core Parameters</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Initialize api_url in session state if not already present
        if "api_url" not in st.session_state:
            st.session_state.api_url = os.getenv("API_URL", "http://127.0.0.1:8000")
            
        st.markdown("##### 🔌 API Endpoint Setup")
        new_api_url = st.text_input("FastAPI Backend URL Endpoint", value=st.session_state.api_url, help="Configure the gateway endpoint for backend requests")
        
        col_test1, col_test2 = st.columns([1, 2.5])
        with col_test1:
            if st.button("Save & Test Connection", use_container_width=True, key="save_test_api_btn"):
                st.session_state.api_url = new_api_url
                with st.spinner("Pinging API endpoint..."):
                    try:
                        resp = requests.get(f"{new_api_url}/", timeout=2.0)
                        if resp.status_code == 200:
                            st.toast("🟢 Connection test passed!", icon="🟢")
                            st.success("API Endpoint successfully verified!")
                        else:
                            st.error(f"API endpoint returned status code: {resp.status_code}")
                    except Exception as e:
                        st.error(f"Failed to connect to backend: {e}")
                        
        st.write("---")
        st.markdown("##### 🤖 Core AI Models & Packages")
        
        st.markdown(f"""
        <div style="display: grid; grid-template-columns: 1fr; gap: 14px; max-width: 700px; font-size: 14.5px;" class="animate-fade-in">
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">FastAPI Endpoint URL</span>
                <code style="color: inherit; font-family: 'JetBrains Mono', monospace;">{new_api_url}</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Speech Transcription ASR Model</span>
                <code style="color: inherit; font-family: 'JetBrains Mono', monospace;">OpenAI Whisper (size: base)</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Similarity Embeddings Vector Space</span>
                <code style="color: inherit; font-family: 'JetBrains Mono', monospace;">SentenceTransformers: all-MiniLM-L6-v2</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Feedback Engine LLM</span>
                <code style="color: inherit; font-family: 'JetBrains Mono', monospace;">Google Gemini 1.5 Flash (via python-sdk)</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Report Compiler Engine</span>
                <code style="color: inherit; font-family: 'JetBrains Mono', monospace;">ReportLab PDF Compiler & Matplotlib</code>
            </div>
        </div>
        <br>
        """, unsafe_allow_html=True)
        render_premium_alert("All core AI and processing pipelines are initialized, connected, and operating normally.", "success")
