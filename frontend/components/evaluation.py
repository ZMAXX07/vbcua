import streamlit as st
import json
from frontend import api
from frontend import plots
from frontend.components.styles import render_premium_alert

def render_kpi_cards(res):
    """Renders the metrics KPI cards block with visual meters."""
    overall = res["scoring"]["overall_score"]
    comm = res["scoring"]["communication_score"]
    semantic = res["scoring"].get("semantic_score", res["scoring"].get("overall_score", 0.0))
    conf = res.get("confidence", 0.0) * 100.0
    level = res["scoring"]["understanding_level"]
    
    nlp_data = res.get("nlp", {})
    sentiment_label = nlp_data.get("sentiment_label", "neutral").capitalize()
    sentiment_compound = nlp_data.get("sentiment_scores", {}).get("compound", 0.0)
    sentiment_val = (sentiment_compound + 1.0) / 2.0 * 100.0 # scale to [0, 100]
    
    sent_icon = "😊" if sentiment_compound >= 0.05 else ("🙁" if sentiment_compound <= -0.05 else "😐")
    
    html = f"""
    <div class="kpi-container animate-fade-in">
        <div class="kpi-card kpi-primary">
            <div class="kpi-icon-container bg-primary">📈</div>
            <div class="kpi-label">Overall Score</div>
            <div class="kpi-value">{overall:.1f}%</div>
            <div style="background-color: rgba(148, 163, 184, 0.2); border-radius: 4px; height: 6px; width: 100%; margin-top: 10px;">
                <div style="background: linear-gradient(90deg, #3B82F6 0%, #2563EB 100%); border-radius: 4px; height: 6px; width: {overall}%;"></div>
            </div>
            <div class="kpi-desc">60% Content / 40% Delivery</div>
        </div>
        <div class="kpi-card kpi-indigo">
            <div class="kpi-icon-container bg-indigo">🎙️</div>
            <div class="kpi-label">Communication</div>
            <div class="kpi-value">{comm:.1f}%</div>
            <div style="background-color: rgba(148, 163, 184, 0.2); border-radius: 4px; height: 6px; width: 100%; margin-top: 10px;">
                <div style="background: linear-gradient(90deg, #4F46E5 0%, #3B82F6 100%); border-radius: 4px; height: 6px; width: {comm}%;"></div>
            </div>
            <div class="kpi-desc">Fluency & Acoustics</div>
        </div>
        <div class="kpi-card kpi-violet">
            <div class="kpi-icon-container bg-violet">🧠</div>
            <div class="kpi-label">Semantic Match</div>
            <div class="kpi-value">{semantic:.1f}%</div>
            <div style="background-color: rgba(148, 163, 184, 0.2); border-radius: 4px; height: 6px; width: 100%; margin-top: 10px;">
                <div style="background: linear-gradient(90deg, #8B5CF6 0%, #4F46E5 100%); border-radius: 4px; height: 6px; width: {semantic}%;"></div>
            </div>
            <div class="kpi-desc">Content core alignment</div>
        </div>
        <div class="kpi-card kpi-primary">
            <div class="kpi-icon-container bg-primary">🔊</div>
            <div class="kpi-label">ASR Confidence</div>
            <div class="kpi-value">{conf:.1f}%</div>
            <div style="background-color: rgba(148, 163, 184, 0.2); border-radius: 4px; height: 6px; width: 100%; margin-top: 10px;">
                <div style="background: linear-gradient(90deg, #3B82F6 0%, #60A5FA 100%); border-radius: 4px; height: 6px; width: {conf}%;"></div>
            </div>
            <div class="kpi-desc">ASR Transcription Confidence</div>
        </div>
        <div class="kpi-card kpi-amber">
            <div class="kpi-icon-container bg-amber">🎓</div>
            <div class="kpi-label">Mastery Level</div>
            <div class="kpi-value" style="font-size: 20px; font-weight: 800; line-height: 38px; color: #D97706;">{level}</div>
            <div style="background-color: rgba(148, 163, 184, 0.2); border-radius: 4px; height: 6px; width: 100%; margin-top: 10px;">
                <div style="background: linear-gradient(90deg, #F59E0B 0%, #D97706 100%); border-radius: 4px; height: 6px; width: 100%;"></div>
            </div>
            <div class="kpi-desc">Concept Understanding level</div>
        </div>
        <div class="kpi-card kpi-pink">
            <div class="kpi-icon-container bg-pink">{sent_icon}</div>
            <div class="kpi-label">Speaking Tone</div>
            <div class="kpi-value">{sentiment_label}</div>
            <div style="background-color: rgba(148, 163, 184, 0.2); border-radius: 4px; height: 6px; width: 100%; margin-top: 10px;">
                <div style="background: linear-gradient(90deg, #EC4899 0%, #F472B6 100%); border-radius: 4px; height: 6px; width: {sentiment_val}%;"></div>
            </div>
            <div class="kpi-desc">Polarity Compound Score</div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def render_evaluation_page():
    """Renders the AI Speaking Evaluation pipeline tab."""
    # 1. Fetch concepts from backend
    try:
        concepts_list = api.get_reference_concepts(st.session_state.token)
    except Exception:
        render_premium_alert("Failed to load reference concepts from database.", "error")
        st.stop()
        
    if not concepts_list:
        render_premium_alert("No reference concepts are seeded in the database. Please verify backend initialization.", "warning")
        st.stop()
        
    concept_map = {c["title"]: c for c in concepts_list}
    
    # Layout splits
    col_input1, col_input2 = st.columns([1.2, 1], gap="medium")
    
    with col_input1:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px;">
                <span style="font-size: 20px;">🎯</span>
                <h4 style="margin: 0; font-weight: 800; color: inherit;">1. Choose Target Concept</h4>
            </div>
            """, unsafe_allow_html=True)
            
            selected_title = st.selectbox("Reference Concept", options=list(concept_map.keys()), label_visibility="collapsed")
            target_concept = concept_map[selected_title]
            
            st.markdown(f"""
            <div style="background-color: rgba(148, 163, 184, 0.08); border: 1px solid rgba(148, 163, 184, 0.15); border-radius: 12px; padding: 16px; margin-top: 15px;">
                <div style="font-size: 11px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px;">Concept Definition</div>
                <p style="font-size: 14px; color: inherit; margin: 0 0 12px 0; line-height: 1.5;">{target_concept.get('description', '')}</p>
                <div style="font-size: 11px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px;">Evaluation Keywords</div>
                <code style="font-size: 13px; color: #3B82F6; font-family: 'JetBrains Mono', monospace; font-weight: 600;">{target_concept.get('keywords', '')}</code>
            </div>
            """, unsafe_allow_html=True)
            
    with col_input2:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px;">
                <span style="font-size: 20px;">📂</span>
                <h4 style="margin: 0; font-weight: 800; color: inherit;">2. Upload Audio Recording</h4>
            </div>
            """, unsafe_allow_html=True)
            
            uploaded_file = st.file_uploader("Upload audio (.wav or .mp3)", type=["wav", "mp3"], label_visibility="collapsed")
            if uploaded_file:
                st.write("")
                st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")
                st.markdown(f"""
                <div style="margin-top: 12px; font-size: 12.5px; color: inherit; opacity: 0.85;">
                    📄 Filename: <code>{uploaded_file.name}</code><br>
                    💾 File Size: <code>{uploaded_file.size / 1024:.1f} KB</code>
                </div>
                """, unsafe_allow_html=True)
                
    st.write("")
    
    # Execute Pipeline Button
    if st.button("🚀 Execute Speech Evaluation Pipeline", use_container_width=True, key="exec_pipeline_btn"):
        if not uploaded_file:
            render_premium_alert("Please upload an audio file containing your spoken concept explanation first.", "error")
        else:
            with st.status("🚀 Initializing Voice-Based Concept Understanding Analyser...", expanded=True) as status:
                try:
                    status.write("📤 Uploading raw audio recording to backend server...")
                    upload_res = api.upload_audio_file(uploaded_file.getvalue(), uploaded_file.name, st.session_state.token)
                    audio_file_id = upload_res["id"]
                    
                    status.write("🎙️ Processing OpenAI Whisper Automatic Speech Recognition (ASR)...")
                    status.write("📈 Extracting acoustic vocal metrics (pitch, speaking rate, silence ratios)...")
                    status.write("🧠 Mapping semantic concepts using SentenceTransformers vector space...")
                    status.write("🤖 Soliciting qualitative coaching summaries from Google Gemini 1.5 Flash...")
                    status.write("📄 Auto-generating ReportLab PDF document...")
                    
                    eval_res = api.evaluate_audio_explanation(audio_file_id, target_concept["id"], st.session_state.token)
                    st.session_state.eval_result = eval_res
                    status.update(label="✅ Evaluation Completed Successfully!", state="complete", expanded=False)
                    st.toast("Evaluation successfully compiled!", icon="✅")
                except Exception as e:
                    status.update(label="❌ Pipeline process encountered an error!", state="error", expanded=False)
                    st.error(f"Error details: {str(e)}")
                    
    # Display Results Workspace
    if st.session_state.eval_result:
        res = st.session_state.eval_result
        st.write("")
        st.write("---")
        
        # Results headers & Action grid split
        res_col1, res_col2 = st.columns([1.5, 1], gap="medium")
        
        with res_col1:
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px;" class="animate-fade-in">
                <span style="font-size: 26px; background: rgba(59, 130, 246, 0.15); padding: 8px; border-radius: 12px; display: inline-flex; align-items: center; justify-content: center;">📊</span>
                <h2 style="margin: 0; font-weight: 800; color: inherit; border: none; padding: 0;">Speaking Report Workspace</h2>
            </div>
            """, unsafe_allow_html=True)
            
        with res_col2:
            # Styled PDF download card
            report_id = res.get("report_id")
            if report_id:
                try:
                    pdf_bytes = api.download_report(report_id, st.session_state.token)
                    st.download_button(
                        label="📥 Download PDF Evaluation Report",
                        data=pdf_bytes,
                        file_name=f"VBCUA_Report_{report_id}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key="evaluation_download_btn"
                    )
                except Exception as e:
                    st.caption(f"PDF download issue: {e}")
                    
        # KPI grid cards display
        render_kpi_cards(res)
        
        # Row 2: Text preview and score plots
        row2_col1, row2_col2 = st.columns([1.2, 1], gap="medium")
        
        with row2_col1:
            with st.container(border=True):
                st.markdown(f"""
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <h4 style="margin: 0; font-weight: 800; color: inherit;">📝 Spoken Transcript Preview</h4>
                    <span style="font-size: 12px; color: #3B82F6; background: rgba(59, 130, 246, 0.15); padding: 4px 10px; border-radius: 8px; font-weight: 700;">
                        Confidence: {int(res['confidence']*100)}%
                    </span>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f'<div class="transcript-box">{res["transcript"]}</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div style="margin-top: 12px; display: flex; justify-content: space-between; font-size: 12px; color: #64748B; font-weight: 500;">
                    <span>🌐 Language: <code>{res['language'].upper()}</code></span>
                    <span>⏱️ Speech Duration: <code>{res['features']['duration']:.1f}s</code></span>
                    <span>⚡ ASR Latency: <code>{res['transcription_time']:.2f}s</code></span>
                </div>
                """, unsafe_allow_html=True)
                
        with row2_col2:
            with st.container(border=True):
                st.markdown("<h4 style='margin: 0 0 15px 0; font-weight: 800; color: inherit;'>📊 Performance Breakdown</h4>", unsafe_allow_html=True)
                scores_dict = {
                    "overall_score": res["scoring"]["overall_score"],
                    "communication_score": res["scoring"]["communication_score"],
                    "semantic_score": res["scoring"].get("semantic_score", res["scoring"].get("overall_score", 0.0)),
                    "fluency_score": res["nlp"]["fluency_score"],
                    "pause_score": res["features"]["pause_ratio"] * 100.0
                }
                fig_scores = plots.plot_score_chart(scores_dict)
                st.pyplot(fig_scores)
                
        # Row 3: Acoustics & Filler Words
        row3_col1, row3_col2 = st.columns(2, gap="medium")
        
        with row3_col1:
            with st.container(border=True):
                st.markdown("<h4 style='margin: 0 0 15px 0; font-weight: 800; color: inherit;'>🎙️ Acoustic & Delivery Characteristics</h4>", unsafe_allow_html=True)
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
                st.markdown("<h4 style='margin: 0 0 15px 0; font-weight: 800; color: inherit;'>💬 Filler Words Distribution</h4>", unsafe_allow_html=True)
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
                    st.info("No filler words detected in your audio.")
                else:
                    fig_fillers = plots.plot_fillers_chart(words_map)
                    st.pyplot(fig_fillers)
                    
        # Row 4: Gemini feedback
        st.write("")
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px; border-bottom: 1px solid rgba(148, 163, 184, 0.15); padding-bottom: 12px;">
                <span style="font-size: 24px; background: rgba(139, 92, 246, 0.15); padding: 6px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center;">🤖</span>
                <h3 style="margin: 0; font-weight: 800; color: inherit;">AI Qualitative Feedback & Mentorship</h3>
            </div>
            """, unsafe_allow_html=True)
            
            gemini = res["feedback"]
            st.markdown(f"""
            <div style="background-color: rgba(59, 130, 246, 0.08); border: 1px solid rgba(59, 130, 246, 0.15); border-radius: 12px; padding: 18px; margin-bottom: 20px;">
                <strong style="color: #3B82F6; display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px;">Executive Summary</strong>
                <p style="margin: 0; font-size: 14.5px; color: inherit; line-height: 1.6; font-weight: 500;">{gemini['executive_summary']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            gem_tab1, gem_tab2, gem_tab3, gem_tab4, gem_tab5 = st.tabs([
                "🌟 Strengths", "⚠️ Gaps / Weaknesses", 
                "💡 Suggestions", "📖 Resources", 
                "🔥 Motivation"
            ])
            
            with gem_tab1:
                st.markdown(f"""
                <div style="padding: 10px 0;">
                    <h5 style="color: #10B981; font-weight: 700; margin-bottom: 10px;">Key Strengths Identified</h5>
                    <p style="line-height: 1.6; font-size: 14.5px; color: inherit;">{gemini["strengths"]}</p>
                </div>
                """, unsafe_allow_html=True)
            with gem_tab2:
                st.markdown(f"""
                <div style="padding: 10px 0;">
                    <h5 style="color: #EF4444; font-weight: 700; margin-bottom: 10px;">Gaps & Weaknesses in Explanation</h5>
                    <p style="line-height: 1.6; font-size: 14.5px; color: inherit;">{gemini["weaknesses"]}</p>
                </div>
                """, unsafe_allow_html=True)
            with gem_tab3:
                st.markdown(f"""
                <div style="padding: 10px 0;">
                    <h5 style="color: #F59E0B; font-weight: 700; margin-bottom: 10px;">Actionable Advice</h5>
                    <p style="line-height: 1.6; font-size: 14.5px; color: inherit; margin-bottom: 18px;">{gemini["suggestions"]}</p>
                    <hr style="border-color: rgba(148, 163, 184, 0.15);">
                    <h5 style="color: #3B82F6; font-weight: 700; margin-top: 15px; margin-bottom: 10px;">Acoustic Fluency Feedback</h5>
                    <p style="line-height: 1.6; font-size: 14.5px; color: inherit;">{gemini["communication_feedback"]}</p>
                </div>
                """, unsafe_allow_html=True)
            with gem_tab4:
                st.markdown(f"""
                <div style="padding: 10px 0;">
                    <h5 style="color: #8B5CF6; font-weight: 700; margin-bottom: 10px;">Learning Recommendations</h5>
                    <p style="line-height: 1.6; font-size: 14.5px; color: inherit;">{gemini["learning_recommendations"]}</p>
                </div>
                """, unsafe_allow_html=True)
            with gem_tab5:
                st.markdown(f"""
                <div style="padding: 10px 0;">
                    <h5 style="color: #EC4899; font-weight: 700; margin-bottom: 10px;">Motivational Summary</h5>
                    <p style="line-height: 1.6; font-size: 14.5px; color: inherit; font-style: italic;">"{gemini["motivational_feedback"]}"</p>
                </div>
                """, unsafe_allow_html=True)
                
        # Clear button
        st.write("")
        if st.button("🧹 Clear Active Dashboard", key="clear_dashboard_btn"):
            st.session_state.eval_result = None
            st.rerun()
