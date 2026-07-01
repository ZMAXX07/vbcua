import streamlit as st

def render_doc_help_page():
    """Renders the guidelines and user guides documentation page."""
    with st.container(border=True):
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 20px; border-bottom: 1px solid rgba(148, 163, 184, 0.15); padding-bottom: 12px;" class="animate-fade-in">
            <span style="font-size: 24px; background: rgba(59, 130, 246, 0.15); padding: 6px; border-radius: 10px; display: inline-flex; align-items: center; justify-content: center;">❓</span>
            <h3 style="margin: 0; font-weight: 800; color: inherit;">VBCUA Speaking Guidelines</h3>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        Welcome to the **Voice-Based Concept Understanding Analyser (VBCUA)**! 
        Use this workspace to verify your comprehension of technical ideas and improve your presentation skills.
        
        #### 💡 How to achieve high scores:
        1. 🎯 **Content Completeness**: Make sure you describe the reference concept fully. Attempt to cover all key aspects of the definition.
        2. 🔑 **Core Keywords**: Ensure your speech incorporates standard terms and key concepts.
        3. 🗣️ **Fluency & Delivery**: Speak at an optimal, steady pace (100–150 WPM is ideal). Minimize filler words like *'like'*, *'um'*, *'uh'*, *'basically'*, or *'actually'*.
        4. ⏱️ **Pause & Cadence**: Maintain a continuous rhythm. Avoid long silent intervals.
        
        #### 📊 Speaking Scoring Breakdown:
        * **Overall Score**: Weighted metric combining 60% semantic accuracy + 40% delivery characteristics.
        * **Speech Delivery**: Calculated from speech rhythm (WPM rate), pause ratios, filler frequency, and sentiment compound.
        * **Concept Similarity**: Matches vector word embeddings of your explanation to seeded templates.
        """)
