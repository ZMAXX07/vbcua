import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import librosa
import librosa.display
import numpy as np
import os
from backend.core.logging import logger

def get_current_theme() -> str:
    """Detects the active UI theme from Streamlit session state."""
    try:
        import streamlit as st
        return st.session_state.get("theme", "dark")
    except Exception:
        return "dark"

def apply_plot_theme(fig, ax, theme: str):
    """Dynamically updates Matplotlib plot aesthetics to match light/dark modes."""
    if theme == "dark":
        fig_face = '#111827'
        ax_face = '#0F172A'
        edge_color = '#374151'
        text_color = '#F3F4F6'
        sub_text = '#9CA3AF'
        grid_color = '#1F2937'
    else:
        fig_face = '#F8FAFC'
        ax_face = '#FFFFFF'
        edge_color = '#E2E8F0'
        text_color = '#0F172A'
        sub_text = '#64748B'
        grid_color = '#F1F5F9'
        
    fig.patch.set_facecolor(fig_face)
    ax.set_facecolor(ax_face)
    
    # Spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    for spine in ['left', 'bottom']:
        if spine in ax.spines:
            ax.spines[spine].set_color(edge_color)
            
    # Labels & Ticks
    ax.xaxis.label.set_color(sub_text)
    ax.yaxis.label.set_color(sub_text)
    ax.title.set_color(text_color)
    ax.tick_params(colors=sub_text, which='both', labelsize=9)
    
    return text_color, grid_color

def plot_waveform(audio_path: str):
    """Generates audio waveform plot using Librosa."""
    theme = get_current_theme()
    fig, ax = plt.subplots(figsize=(10, 2.5), dpi=100)
    text_color, grid_color = apply_plot_theme(fig, ax, theme)
    
    if not audio_path or not os.path.exists(audio_path):
        ax.text(0.5, 0.5, "Waveform Unavailable\n(Audio File Not Accessible)", 
                va='center', ha='center', color='#94A3B8', fontsize=10, style='italic')
        ax.set_axis_off()
        plt.tight_layout()
        return fig
        
    try:
        y, sr = librosa.load(audio_path, sr=None)
        wave_color = '#3B82F6' if theme == 'dark' else '#2563EB'
        librosa.display.waveshow(y, sr=sr, ax=ax, color=wave_color, alpha=0.85, linewidth=1.2)
        ax.set_title("Speech Signal Waveform", fontsize=11, fontweight='bold', pad=12)
        ax.set_xlabel("Time (seconds)", fontsize=9, labelpad=6)
        ax.set_ylabel("Amplitude", fontsize=9, labelpad=6)
        ax.grid(True, linestyle=':', alpha=0.6, color=grid_color)
        plt.tight_layout()
    except Exception as e:
        logger.error(f"Failed to plot waveform: {e}")
        ax.text(0.5, 0.5, "Error loading audio waveform", va='center', ha='center', color='#EF4444')
        ax.set_axis_off()
    return fig

def plot_score_chart(scores_dict: dict):
    """Creates a horizontal comparison bar chart of evaluation metrics."""
    theme = get_current_theme()
    labels = ['Overall Score', 'Communication', 'Semantic Similarity', 'Fluency', 'Pause Score']
    values = [
        scores_dict.get('overall_score', 0.0),
        scores_dict.get('communication_score', 0.0),
        scores_dict.get('semantic_score', 0.0),
        scores_dict.get('fluency_score', 0.0),
        scores_dict.get('pause_score', 0.0)
    ]
    
    # Modern premium colors
    colors = ['#6366F1', '#3B82F6', '#10B981', '#F59E0B', '#EF4444'] if theme == 'dark' else ['#4F46E5', '#2563EB', '#10B981', '#F59E0B', '#EF4444']
    fig, ax = plt.subplots(figsize=(8, 3.5), dpi=100)
    text_color, grid_color = apply_plot_theme(fig, ax, theme)
    
    # Render horizontal bars with thin width
    bars = ax.barh(labels, values, color=colors, height=0.5, edgecolor='none')
    
    # Add annotations at the end of each bar
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 1.8, bar.get_y() + bar.get_height() / 2, f'{width:.1f}%', 
                va='center', ha='left', fontsize=9, fontweight='bold', color=text_color)
                
    ax.set_xlim(0, 115)
    ax.set_title("Performance Breakdown", fontsize=11, fontweight='bold', pad=12)
    ax.spines['bottom'].set_visible(False)
    ax.grid(True, axis='x', linestyle=':', alpha=0.6, color=grid_color)
    plt.tight_layout()
    return fig

def plot_fillers_chart(words_map: dict):
    """Creates a vertical bar chart displaying filler word counts."""
    theme = get_current_theme()
    fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
    text_color, grid_color = apply_plot_theme(fig, ax, theme)
    
    if not words_map:
        ax.text(0.5, 0.5, "No filler words detected!", va='center', ha='center', color='#10B981', fontsize=11, fontweight='bold')
        ax.set_axis_off()
        plt.tight_layout()
        return fig
        
    labels = list(words_map.keys())
    values = list(words_map.values())
    
    x = np.arange(len(labels))
    bar_color = '#F59E0B' if theme == 'dark' else '#D97706'
    bars = ax.bar(x, values, color=bar_color, edgecolor='none', width=0.4)
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=15, fontsize=9)
    ax.set_ylabel("Frequencies", fontsize=9, labelpad=6)
    ax.set_title("Filler Words Distribution", fontsize=11, fontweight='bold', pad=12)
    ax.grid(True, axis='y', linestyle=':', alpha=0.6, color=grid_color)
    
    # Add height annotations
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=8, fontweight='bold', color=text_color)
                    
    plt.tight_layout()
    return fig

def plot_metrics_chart(features_dict: dict, nlp_dict: dict):
    """Creates a bar chart showcasing custom audio/NLP physical characteristics."""
    theme = get_current_theme()
    metrics = ['WPM Speed', 'Pause Ratio %', 'Silence (s)', 'Sentiment Compound']
    
    sentiment_score = nlp_dict.get('sentiment_scores', {}).get('compound', 0.0) * 100.0
    
    values = [
        features_dict.get('speaking_rate', 0.0),
        features_dict.get('pause_ratio', 0.0) * 100.0,
        features_dict.get('silence_duration', 0.0),
        sentiment_score
    ]
    
    fig, ax = plt.subplots(figsize=(8, 3), dpi=100)
    text_color, grid_color = apply_plot_theme(fig, ax, theme)
    
    colors = ['#3B82F6', '#EF4444', '#10B981', '#8B5CF6'] if theme == 'dark' else ['#2563EB', '#EF4444', '#10B981', '#8B5CF6']
    x = np.arange(len(metrics))
    
    bars = ax.bar(x, values, color=colors, width=0.35, edgecolor='none')
    
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=9)
    ax.set_title("Speech Delivery Characteristics", fontsize=11, fontweight='bold', pad=12)
    ax.grid(True, axis='y', linestyle=':', alpha=0.6, color=grid_color)
    
    # Value labels
    for bar in bars:
        yval = bar.get_height()
        va_side = 'bottom' if yval >= 0 else 'top'
        offset = 3 if yval >= 0 else -12
        ax.annotate(f'{yval:.1f}',
                    xy=(bar.get_x() + bar.get_width() / 2, yval),
                    xytext=(0, offset),
                    textcoords="offset points",
                    ha='center', va=va_side, fontsize=8, fontweight='bold', color=text_color)
                    
    plt.tight_layout()
    return fig
