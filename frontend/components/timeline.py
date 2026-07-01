import streamlit as st
from frontend import api
from frontend.components.styles import render_premium_alert
from frontend.components.utils import load_history_item_to_state

def render_timeline_page():
    """Renders the chronological timeline of speaking evaluations."""
    try:
        history = api.get_evaluation_history(st.session_state.token)
    except Exception:
        render_premium_alert("Failed to load historical evaluations.", "error")
        st.stop()
        
    if not history:
        render_premium_alert("No timeline records available. Select New Evaluation to run audits.", "info")
    else:
        st.write("")
        for item in history:
            created_dt = item.get("created_at", "Unknown Date")[:16].replace("T", " ")
            score = item['overall_score']
            badge_color = "#EF4444" if score < 50 else ("#F59E0B" if score < 75 else "#10B981")
            
            with st.container(border=False):
                st.markdown(f"""
                <div class="timeline-card animate-fade-in">
                    <div class="timeline-dot"></div>
                    <div style="font-size: 12.5px; color: #3B82F6; font-weight: 700; margin-bottom: 4px;">{created_dt}</div>
                    <h4 style="margin: 0 0 8px 0; color: inherit; font-weight: 800; font-size: 16px;">
                        Concept Target ID: #{item['reference_concept_id']}
                        <span style="font-weight: 500; font-size: 13px; color: #64748B; margin-left: 10px;">(Run #{item['id']})</span>
                    </h4>
                    <p style="margin: 0 0 12px 0; font-size: 13.5px; color: inherit; opacity: 0.9;">
                        <strong>Overall Grade</strong>: <span style="color: {badge_color}; font-weight: 700;">{score:.1f}%</span> • 
                        <strong>Speech Quality</strong>: <code>{item['communication_score']:.1f}%</code> • 
                        <strong>Classification Mastery</strong>: <code>{item['understanding_level']}</code>
                    </p>
                    <blockquote style="margin: 12px 0 0 0; padding: 12px 16px; border-radius: 10px; background-color: rgba(148, 163, 184, 0.08); border-left: 4px solid rgba(148, 163, 184, 0.3); font-size: 13px; color: inherit; font-style: italic; line-height: 1.5; opacity: 0.95;">
                        {item.get('feedback', 'No summary generated.')}
                    </blockquote>
                </div>
                """, unsafe_allow_html=True)
                
                t_col1, t_col2 = st.columns([1, 4])
                with t_col1:
                    if st.button("🔍 View Details", key=f"timeline_v_{item['id']}"):
                        load_history_item_to_state(item, st.session_state.token)
                        st.rerun()
                st.markdown("<br>", unsafe_allow_html=True)
