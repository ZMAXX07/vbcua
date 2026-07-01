import streamlit as st

def render_navbar(title: str, backend_online: bool):
    """Renders the horizontal top navigation banner with indicators."""
    user_name = st.session_state.user.get('username') if st.session_state.user else "Anonymous"
    theme = st.session_state.theme
    
    # Theme-specific variables
    user_bg = "#1F2937" if theme == "dark" else "#F1F5F9"
    user_color = "#F3F4F6" if theme == "dark" else "#475569"
    border_left = "#374151" if theme == "dark" else "#E2E8F0"
    
    status_label = "API Online" if backend_online else "API Offline"
    status_color = "#10B981" if backend_online else "#EF4444"
    
    st.markdown(f"""
    <div class="top-navbar animate-fade-in">
        <div style="display: flex; align-items: center; gap: 14px;">
            <span style="font-size: 24px; background: rgba(59, 130, 246, 0.15); padding: 8px; border-radius: 12px; display: flex; align-items: center; justify-content: center;">🚀</span>
            <div>
                <h3 class="top-navbar-title">{title}</h3>
                <p class="top-navbar-subtitle">Core Speech Engine Connected</p>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 16px;">
            <div style="display: flex; align-items: center; gap: 8px; background-color: {user_bg}; padding: 8px 16px; border-radius: 20px; transition: all 0.3s ease;">
                <div style="width: 8px; height: 8px; border-radius: 50%; background-color: {status_color}; box-shadow: 0 0 8px {status_color};"></div>
                <span style="font-size: 11px; font-weight: 700; color: {user_color}; text-transform: uppercase; letter-spacing: 0.5px;">{status_label}</span>
            </div>
            <div style="font-size: 14px; font-weight: 700; color: {user_color}; border-left: 1px solid {border_left}; padding-left: 16px; transition: all 0.3s ease; display: flex; align-items: center; gap: 6px;">
                👤 {user_name}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
