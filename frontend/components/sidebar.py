import streamlit as st
import requests

def render_sidebar(backend_online: bool) -> str:
    """Renders the left sidebar. Returns the selected navigation page name."""
    
    # Sidebar branding header
    st.sidebar.markdown("""
    <div class="sidebar-brand-container">
        <h2 style="color: #FFFFFF; font-weight: 800; margin: 0 0 5px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 28px;">🎙️</span> VBCUA
        </h2>
        <p style="color: #94A3B8; font-size: 11px; font-weight: 700; margin: 0; letter-spacing: 1.5px; text-transform: uppercase;">Speaking Analytics Workspace</p>
    </div>
    """, unsafe_allow_html=True)
    
    page_sel = "Authentication"
    
    if st.session_state.token:
        # Navigation items
        page_sel = st.sidebar.radio(
            "Navigation Workspace",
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
        
        # User details and indicators
        username = st.session_state.user.get('username') if st.session_state.user else "User"
        st.sidebar.markdown(f"👤 **Active Profile**: `{username}`")
        
        if backend_online:
            st.sidebar.markdown("🟢 **Backend Status**: `Connected`")
        else:
            st.sidebar.markdown("🔴 **Backend Status**: `Offline`")
            
        st.sidebar.markdown("🏷️ **Version**: `v1.2.0-SaaS`")
        
        st.sidebar.write("---")
        
        # Theme Toggle
        theme_label = "Light Mode" if st.session_state.theme == "dark" else "Dark Mode"
        if st.sidebar.button(f"🌓 Switch to {theme_label}", use_container_width=True, key="theme_toggle_btn"):
            st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
            st.rerun()
            
        # Log Out Button
        if st.sidebar.button("🚪 Log Out of Platform", use_container_width=True, key="logout_btn"):
            st.session_state.token = None
            st.session_state.user = None
            st.session_state.eval_result = None
            st.rerun()
            
    return page_sel
