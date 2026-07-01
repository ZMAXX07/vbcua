import streamlit as st
from frontend import api

def render_dashboard_page():
    """Renders the user dashboard containing summaries, speaking statistics, and quick navigation."""
    # Fetch history to compute statistics
    try:
        history = api.get_evaluation_history(st.session_state.token)
    except Exception:
        history = []
        
    username = st.session_state.user.get('username') if st.session_state.user else "User"
    
    # Hero Welcome Banner
    st.markdown(f"""
    <div class="dashboard-header-banner animate-fade-in">
        <h2 style="margin: 0 0 10px 0; font-weight: 800; color: white; border: none; padding: 0;">Welcome back, {username}! 👋</h2>
        <p style="margin: 0; font-size: 15px; color: #E2E8F0; font-weight: 500; opacity: 0.95;">Review your verbal concept summaries, track communication fluency, and download comprehensive PDF reports.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Workspace metrics container
    with st.container(border=True):
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;" class="animate-fade-in">
            <span style="font-size: 24px; background: rgba(59, 130, 246, 0.15); padding: 8px; border-radius: 12px; display: inline-flex; align-items: center; justify-content: center;">📊</span>
            <h3 style="margin: 0; font-weight: 800; color: inherit;">Workspace Speaking Statistics</h3>
        </div>
        """, unsafe_allow_html=True)
        
        if not history:
            st.markdown("""
            <div style="text-align: center; padding: 50px 20px;" class="animate-fade-in">
                <span style="font-size: 50px; display: block; margin-bottom: 15px;">📊</span>
                <h4 style="margin: 0 0 6px 0; color: inherit; font-weight: 700;">No evaluations recorded</h4>
                <p style="margin: 0; font-size: 14px; color: #64748B;">Upload your first speech file to compile speaking metrics.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            total_runs = len(history)
            overall_scores = [item["overall_score"] for item in history]
            avg_score = sum(overall_scores) / total_runs
            best_score = max(overall_scores)
            
            # Cards grid
            st.markdown(f"""
            <div class="kpi-container animate-fade-in">
                <div class="kpi-card kpi-primary">
                    <div class="kpi-icon-container bg-primary">📁</div>
                    <div class="kpi-label">Total Submissions</div>
                    <div class="kpi-value">{total_runs} runs</div>
                    <div class="kpi-desc">Recorded speech binaries</div>
                </div>
                <div class="kpi-card kpi-success">
                    <div class="kpi-icon-container bg-success">📈</div>
                    <div class="kpi-label">Average Score</div>
                    <div class="kpi-value">{avg_score:.1f}%</div>
                    <div class="kpi-desc">Across all concepts</div>
                </div>
                <div class="kpi-card kpi-violet">
                    <div class="kpi-icon-container bg-violet">🏆</div>
                    <div class="kpi-label">Highest Score</div>
                    <div class="kpi-value">{best_score:.1f}%</div>
                    <div class="kpi-desc">Your personal record</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.write("---")
            
            # Recent history preview list
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;">
                <span style="font-size: 20px; display: inline-flex; align-items: center; justify-content: center;">🔥</span>
                <h4 style="margin: 0; font-weight: 800; color: inherit;">Recent Evaluation History Overview</h4>
            </div>
            """, unsafe_allow_html=True)
            
            # Take the 5 most recent runs
            for item in history[:5]:
                dt = item.get("created_at", "Unknown Date")[:16].replace("T", " ")
                score = item['overall_score']
                level = item.get('understanding_level', 'Basic')
                
                # Colors matching scores
                badge_color = "#EF4444" if score < 50 else ("#F59E0B" if score < 75 else "#10B981")
                
                st.markdown(f"""
                <div class="report-card animate-fade-in" style="padding: 16px; border-radius: 14px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                        <div>
                            <strong style="font-size: 15px; color: inherit;">Concept Target: #{item['reference_concept_id']}</strong>
                            <span style="font-size: 12px; color: #64748B; margin-left: 10px;">📅 {dt}</span>
                        </div>
                        <div style="display: flex; gap: 10px; align-items: center;">
                            <span style="background-color: {badge_color}1a; color: {badge_color}; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 8px;">
                                {score:.1f}% Score
                            </span>
                            <span style="background-color: #8B5CF61a; color: #8B5CF6; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 8px;">
                                {level}
                            </span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
