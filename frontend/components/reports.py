import streamlit as st
from frontend import api
from frontend.components.styles import render_premium_alert
from frontend.components.utils import load_history_item_to_state

def render_reports_page():
    """Renders the historical PDF reports database tab."""
    try:
        history = api.get_evaluation_history(st.session_state.token)
    except Exception:
        render_premium_alert("Failed to load historical evaluations database.", "error")
        st.stop()
        
    if not history:
        st.markdown("""
        <div style="text-align: center; padding: 50px 20px;" class="animate-fade-in">
            <span style="font-size: 50px; display: block; margin-bottom: 15px;">📄</span>
            <h4 style="margin: 0 0 6px 0; color: inherit; font-weight: 700;">No PDF reports generated yet</h4>
            <p style="margin: 0; font-size: 14px; color: #64748B;">Upload your voice explanations to compile records.</p>
        </div>
        """, unsafe_allow_html=True)
        st.stop()
        
    # Search controls
    with st.container(border=True):
        st.markdown("<h5 style='margin: 0 0 15px 0; font-weight: 800; color: inherit;'>🔍 Search & Filters</h5>", unsafe_allow_html=True)
        search_col1, search_col2, search_col3 = st.columns([2, 1, 1])
        with search_col1:
            search_query = st.text_input("Search reports by Concept Target...", placeholder="Search concept keyword...", label_visibility="collapsed").strip()
        with search_col2:
            filter_level = st.selectbox("Mastery Level", ["All Levels", "Excellent", "Strong", "Moderate", "Basic", "Poor"], label_visibility="collapsed")
        with search_col3:
            sort_order = st.selectbox("Sort By", ["Newest First", "Oldest First"], label_visibility="collapsed")
            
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
        render_premium_alert("No evaluations matched your active filter selections.", "warning")
    else:
        for item in filtered_history:
            created_dt = item.get("created_at", "Unknown Date")[:16].replace("T", " ")
            score = item['overall_score']
            level = item['understanding_level']
            
            badge_color = "#EF4444" if score < 50 else ("#F59E0B" if score < 75 else "#10B981")
            
            st.markdown(f"""
            <div class="report-card animate-fade-in">
                <div class="report-header">
                    <div>
                        <h4 style="margin: 0; color: inherit; font-weight: 800; font-size: 16px;">Evaluation Run #{item['id']}</h4>
                        <span style="font-size: 12px; color: #94A3B8; font-weight: 500;">Executed on {created_dt}</span>
                    </div>
                    <div style="display: flex; gap: 10px;">
                        <span style="background-color: {badge_color}1a; color: {badge_color}; font-size: 12px; font-weight: 750; padding: 5px 12px; border-radius: 8px;">
                            Score: {score:.1f}%
                        </span>
                        <span style="background-color: #8B5CF61a; color: #8B5CF6; font-size: 12px; font-weight: 750; padding: 5px 12px; border-radius: 8px;">
                            Mastery: {level}
                        </span>
                    </div>
                </div>
                <div style="margin-bottom: 20px; font-size: 13.5px; color: inherit; opacity: 0.9;">
                    🎯 <strong>Concept Target ID</strong>: <code>{item['reference_concept_id']}</code> | 
                    🗣️ <strong>Fluency Score</strong>: <code>{item.get('accuracy_score', 0.0):.1f}%</code> | 
                    ⏱️ <strong>Pause Quality</strong>: <code>{item.get('coherence_score', 0.0):.1f}%</code>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Action controls row below report card details
            btn_col1, btn_col2, btn_col3 = st.columns([1, 1.2, 1])
            with btn_col1:
                if st.button("🔍 View Detailed Dashboard", key=f"v_det_{item['id']}"):
                    load_history_item_to_state(item, st.session_state.token)
                    st.rerun()
                    
            with btn_col2:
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
                if st.button("❌ Request Delete", key=f"del_rec_{item['id']}"):
                    st.toast("⚠️ Evaluation record deletion is restricted by admin policy.", icon="⚠️")
                    
            st.markdown("<br>", unsafe_allow_html=True)
