import streamlit as st

def inject_custom_styles():
    """Injects high-fidelity custom CSS styles tailored to the active theme (light or dark)."""
    # Default to dark mode if not set
    if "theme" not in st.session_state:
        st.session_state.theme = "dark"
        
    theme = st.session_state.theme
    
    # Common variables
    font_import = "@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');"
    
    if theme == "dark":
        bg_color = "#0B0F19"
        card_bg = "#111827"
        card_border = "#1F2937"
        text_color = "#F3F4F6"
        sub_text = "#9CA3AF"
        sidebar_bg = "linear-gradient(180deg, #030712 0%, #0F172A 100%)"
        sidebar_border = "#1E293B"
        input_bg = "#1F2937"
        input_border = "#374151"
        input_focus_border = "#3B82F6"
        navbar_bg = "#111827"
        navbar_border = "#1F2937"
        kpi_card_bg = "#111827"
        kpi_card_border = "#1F2937"
        shadow = "rgba(0, 0, 0, 0.25)"
        highlight_shadow = "rgba(59, 130, 246, 0.2)"
        table_header_bg = "#1F2937"
        table_row_bg = "#111827"
        table_row_hover = "#1F2937"
        uploader_bg = "#111827"
        alert_success_bg = "rgba(16, 185, 129, 0.1)"
        alert_info_bg = "rgba(59, 130, 246, 0.1)"
        alert_warning_bg = "rgba(245, 158, 11, 0.1)"
        alert_error_bg = "rgba(239, 68, 68, 0.1)"
    else:
        bg_color = "#F8FAFC"
        card_bg = "#FFFFFF"
        card_border = "#E2E8F0"
        text_color = "#0F172A"
        sub_text = "#64748B"
        sidebar_bg = "linear-gradient(180deg, #0F172A 0%, #1E293B 100%)"
        sidebar_border = "#1E293B"
        input_bg = "#FFFFFF"
        input_border = "#CBD5E1"
        input_focus_border = "#2563EB"
        navbar_bg = "#FFFFFF"
        navbar_border = "#E2E8F0"
        kpi_card_bg = "#FFFFFF"
        kpi_card_border = "#E2E8F0"
        shadow = "rgba(0, 0, 0, 0.02)"
        highlight_shadow = "rgba(37, 99, 235, 0.1)"
        table_header_bg = "#F1F5F9"
        table_row_bg = "#FFFFFF"
        table_row_hover = "#F8FAFC"
        uploader_bg = "#F8FAFC"
        alert_success_bg = "#ECFDF5"
        alert_info_bg = "#EFF6FF"
        alert_warning_bg = "#FFFBEB"
        alert_error_bg = "#FEF2F2"

    css_rules = f"""
    <style>
        {font_import}
        
        /* Reset & Base Elements */
        html, body, [class*="css"], [data-testid="stAppViewContainer"] {{
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            background-color: {bg_color} !important;
            color: {text_color} !important;
            transition: background-color 0.3s ease, color 0.3s ease;
        }}
        
        /* Remove Default Headers & Lines */
        [data-testid="stHeader"] {{
            background-color: transparent !important;
        }}
        [data-testid="stDecoration"] {{
            display: none !important;
        }}
        
        /* Sidebar Styling Override */
        [data-testid="stSidebar"] {{
            background: {sidebar_bg} !important;
            color: #F8FAFC !important;
            border-right: 1px solid {sidebar_border} !important;
            padding-top: 10px;
        }}
        [data-testid="stSidebar"] p, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, 
        [data-testid="stSidebar"] h3, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span {{
            color: #F1F5F9 !important;
        }}
        
        .sidebar-brand-container {{
            padding: 20px 10px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            margin-bottom: 20px;
        }}
        
        /* Custom Premium Cards styling (Streamlit block containers) */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {card_bg} !important;
            border: 1px solid {card_border} !important;
            border-radius: 20px !important;
            box-shadow: 0 4px 20px {shadow} !important;
            padding: 24px !important;
            margin-bottom: 24px !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
            box-shadow: 0 12px 30px {highlight_shadow} !important;
            transform: translateY(-2px);
        }}
        
        /* Custom SaaS Navbar */
        .top-navbar {{
            background: {navbar_bg};
            border: 1px solid {navbar_border};
            border-radius: 20px;
            padding: 16px 28px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 28px;
            box-shadow: 0 4px 12px {shadow};
            transition: all 0.3s ease;
        }}
        .top-navbar-title {{
            margin: 0;
            font-size: 20px;
            font-weight: 800;
            color: {text_color};
            letter-spacing: -0.5px;
        }}
        .top-navbar-subtitle {{
            margin: 0;
            font-size: 12px;
            color: {sub_text};
        }}
        
        /* Hero Banner */
        .dashboard-header-banner {{
            background: linear-gradient(135deg, #1E1B4B 0%, #312E81 100%);
            border-radius: 20px;
            padding: 32px 36px;
            color: white;
            margin-bottom: 30px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 8px 30px rgba(49, 46, 129, 0.3);
        }}
        .dashboard-header-banner::after {{
            content: '';
            position: absolute;
            width: 320px;
            height: 320px;
            background: radial-gradient(circle, rgba(59, 130, 246, 0.2) 0%, transparent 70%);
            top: -100px;
            right: -50px;
        }}
        
        /* Metric/KPI Grid */
        .kpi-container {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 28px;
        }}
        .kpi-card {{
            background: {kpi_card_bg};
            border: 1px solid {kpi_card_border};
            border-radius: 20px;
            padding: 24px;
            box-shadow: 0 4px 12px {shadow};
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }}
        .kpi-card::before {{
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: 4px;
            background: transparent;
            border-radius: 4px 0 0 4px;
        }}
        .kpi-card.kpi-primary::before {{ background: #3B82F6; }}
        .kpi-card.kpi-success::before {{ background: #10B981; }}
        .kpi-card.kpi-violet::before {{ background: #8B5CF6; }}
        .kpi-card.kpi-indigo::before {{ background: #4F46E5; }}
        .kpi-card.kpi-amber::before {{ background: #F59E0B; }}
        .kpi-card.kpi-pink::before {{ background: #EC4899; }}
        .kpi-card.kpi-red::before {{ background: #EF4444; }}

        .kpi-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 12px 28px {highlight_shadow};
        }}
        
        .kpi-icon-container {{
            width: 46px;
            height: 46px;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            margin-bottom: 16px;
        }}
        .kpi-icon-container.bg-primary {{ background: rgba(59, 130, 246, 0.15); color: #3B82F6; }}
        .kpi-icon-container.bg-success {{ background: rgba(16, 185, 129, 0.15); color: #10B981; }}
        .kpi-icon-container.bg-violet {{ background: rgba(139, 92, 246, 0.15); color: #8B5CF6; }}
        .kpi-icon-container.bg-indigo {{ background: rgba(79, 70, 229, 0.15); color: #4F46E5; }}
        .kpi-icon-container.bg-amber {{ background: rgba(245, 158, 11, 0.15); color: #F59E0B; }}
        .kpi-icon-container.bg-pink {{ background: rgba(236, 72, 153, 0.15); color: #EC4899; }}
        .kpi-icon-container.bg-red {{ background: rgba(239, 68, 68, 0.15); color: #EF4444; }}
        
        .kpi-value {{
            font-size: 32px;
            font-weight: 800;
            margin: 6px 0;
            color: {text_color};
            letter-spacing: -0.5px;
        }}
        .kpi-label {{
            font-size: 11px;
            font-weight: 700;
            color: {sub_text};
            text-transform: uppercase;
            letter-spacing: 0.8px;
        }}
        .kpi-desc {{
            font-size: 12px;
            color: {sub_text};
            margin-top: 8px;
        }}
        
        /* Modern Buttons */
        div.stButton > button {{
            background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            font-size: 14px !important;
            border: none !important;
            padding: 12px 24px !important;
            border-radius: 14px !important;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.2) !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
            width: 100%;
        }}
        div.stButton > button:hover {{
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.35) !important;
            background: linear-gradient(135deg, #60A5FA 0%, #3B82F6 100%) !important;
        }}
        div.stButton > button:active {{
            transform: translateY(0px) !important;
        }}
        
        .stDownloadButton > button {{
            background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            font-size: 14px !important;
            border: none !important;
            padding: 12px 24px !important;
            border-radius: 14px !important;
            box-shadow: 0 4px 14px rgba(16, 185, 129, 0.2) !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
            width: 100%;
        }}
        .stDownloadButton > button:hover {{
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 20px rgba(16, 185, 129, 0.35) !important;
            background: linear-gradient(135deg, #34D399 0%, #10B981 100%) !important;
        }}
        
        /* Secondary or Warning Button styling */
        div.stButton button[key*="logout"], div.stButton button[key*="del"], div.stButton button[key*="clear"] {{
            background: transparent !important;
            border: 1px solid #EF4444 !important;
            color: #EF4444 !important;
            box-shadow: none !important;
        }}
        div.stButton button[key*="logout"]:hover, div.stButton button[key*="del"]:hover, div.stButton button[key*="clear"]:hover {{
            background: rgba(239, 68, 68, 0.08) !important;
            transform: translateY(-1px) !important;
        }}
        
        /* Report Cards */
        .report-card {{
            background-color: {card_bg};
            border: 1px solid {card_border};
            border-radius: 18px;
            padding: 22px;
            margin-bottom: 16px;
            box-shadow: 0 4px 12px {shadow};
            transition: all 0.2s ease;
        }}
        .report-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 24px {highlight_shadow};
            border-color: #CBD5E1;
        }}
        .report-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid {card_border};
            padding-bottom: 12px;
            margin-bottom: 14px;
        }}
        
        /* Transcript Box styling */
        .transcript-box {{
            background-color: #0B0F19;
            color: #E5E7EB;
            font-family: 'JetBrains Mono', monospace;
            font-size: 14px;
            line-height: 1.6;
            padding: 20px;
            border-radius: 14px;
            border: 1px solid #1F2937;
            max-height: 280px;
            overflow-y: auto;
            white-space: pre-wrap;
            box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.4);
        }}
        .transcript-box::-webkit-scrollbar {{
            width: 8px;
        }}
        .transcript-box::-webkit-scrollbar-track {{
            background: #111827;
            border-radius: 14px;
        }}
        .transcript-box::-webkit-scrollbar-thumb {{
            background: #374151;
            border-radius: 14px;
        }}
        
        /* Interactive Tabs */
        div[data-testid="stTabBar"] {{
            gap: 12px !important;
        }}
        div[data-testid="stTabBar"] button {{
            background-color: {card_bg} !important;
            border: 1px solid {card_border} !important;
            border-radius: 12px !important;
            padding: 8px 20px !important;
            font-weight: 600 !important;
            color: {sub_text} !important;
            transition: all 0.25s ease !important;
        }}
        div[data-testid="stTabBar"] button[aria-selected="true"] {{
            background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%) !important;
            color: #FFFFFF !important;
            border-color: transparent !important;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.2) !important;
        }}
        
        /* Modern Inputs Override */
        div[data-baseweb="input"] {{
            border-radius: 12px !important;
            border: 1px solid {input_border} !important;
            background-color: {input_bg} !important;
            color: {text_color} !important;
            transition: all 0.2s ease !important;
        }}
        div[data-baseweb="input"]:focus-within {{
            border-color: {input_focus_border} !important;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2) !important;
        }}
        div[data-baseweb="select"] {{
            border-radius: 12px !important;
        }}
        
        /* Premium File Uploader */
        div[data-testid="stFileUploader"] {{
            background-color: {card_bg} !important;
            border: 2px dashed {input_border} !important;
            border-radius: 18px !important;
            padding: 24px !important;
            transition: all 0.2s ease !important;
        }}
        div[data-testid="stFileUploader"]:hover {{
            border-color: #3B82F6 !important;
            background-color: {uploader_bg} !important;
        }}
        
        /* Alerts styling */
        .premium-alert {{
            padding: 16px 20px;
            border-radius: 14px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 14px;
            border: 1px solid transparent;
            font-size: 14px;
            font-weight: 500;
            line-height: 1.5;
            animation: fadeIn 0.4s ease;
        }}
        .premium-alert-success {{
            background-color: {alert_success_bg};
            border-color: #10B981;
            color: #10B981;
        }}
        .premium-alert-info {{
            background-color: {alert_info_bg};
            border-color: #3B82F6;
            color: #3B82F6;
        }}
        .premium-alert-warning {{
            background-color: {alert_warning_bg};
            border-color: #F59E0B;
            color: #F59E0B;
        }}
        .premium-alert-error {{
            background-color: {alert_error_bg};
            border-color: #EF4444;
            color: #EF4444;
        }}
        
        /* Premium Timeline */
        .timeline-card {{
            border-left: 3px solid #3B82F6;
            padding-left: 24px;
            margin-bottom: 28px;
            position: relative;
        }}
        .timeline-dot {{
            position: absolute;
            left: -9px;
            top: 2px;
            width: 15px;
            height: 15px;
            border-radius: 50%;
            background-color: #3B82F6;
            border: 3px solid {bg_color};
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
            transition: border-color 0.3s ease;
        }}
        
        /* Form Tooltips */
        .tooltip {{
            position: relative;
            display: inline-block;
            cursor: pointer;
            margin-left: 6px;
            color: #94A3B8;
        }}
        
        /* Keyframe Animations */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(6px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .animate-fade-in {{
            animation: fadeIn 0.4s ease forwards;
        }}
    </style>
    """
    st.markdown(css_rules, unsafe_allow_html=True)

def render_premium_alert(message: str, category: str = "info"):
    """Displays a custom styled SaaS alert box based on the active theme."""
    icon = "ℹ️"
    if category == "success":
        icon = "✅"
    elif category == "warning":
        icon = "⚠️"
    elif category == "error":
        icon = "❌"
        
    st.markdown(f"""
    <div class="premium-alert premium-alert-{category}">
        <span style="font-size: 20px; display: flex; align-items: center;">{icon}</span>
        <div>{message}</div>
    </div>
    """, unsafe_allow_html=True)
