import streamlit as st
from frontend.components.styles import render_premium_alert

def render_profile_page():
    """Renders the user profile details view."""
    with st.container(border=True):
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px; border-bottom: 1px solid rgba(148, 163, 184, 0.15); padding-bottom: 12px;" class="animate-fade-in">
            <span style="font-size: 24px; background: rgba(59, 130, 246, 0.15); padding: 6px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center;">👤</span>
            <h3 style="margin: 0; font-weight: 800; color: inherit;">Profile Workspace Details</h3>
        </div>
        """, unsafe_allow_html=True)
        
        user = st.session_state.user or {}
        token_preview = st.session_state.token[:35] + "..." if st.session_state.token else "N/A"
        
        st.markdown(f"""
        <div style="display: grid; grid-template-columns: 1fr; gap: 14px; max-width: 600px; font-size: 14.5px;" class="animate-fade-in">
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Username / Identifier</span>
                <code style="font-weight: 700; color: inherit; font-family: 'JetBrains Mono', monospace;">{user.get('username', 'N/A')}</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Email Address</span>
                <code style="font-weight: 700; color: inherit; font-family: 'JetBrains Mono', monospace;">{user.get('email', 'N/A')}</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Account ID Key</span>
                <code style="font-weight: 700; color: inherit; font-family: 'JetBrains Mono', monospace;">{user.get('id', 'N/A')}</code>
            </div>
            <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.15);">
                <span style="color: #64748B; font-weight: 600;">Active Access Token</span>
                <code style="color: #3B82F6; font-family: 'JetBrains Mono', monospace; font-size: 13px;">{token_preview}</code>
            </div>
        </div>
        <br>
        """, unsafe_allow_html=True)
        
        render_premium_alert("Speaking analytics workspaces are secured under standard JWT authorization protocols.", "info")
