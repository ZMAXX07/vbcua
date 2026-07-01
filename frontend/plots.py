import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import librosa
import librosa.display
import numpy as np
import os
from backend.core.logging import logger

# Set global matplotlib parameters for clean, premium styling
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.facecolor'] = '#F8FAFC' # Light background
plt.rcParams['axes.facecolor'] = '#FFFFFF'   # White card feel
plt.rcParams['axes.edgecolor'] = '#E2E8F0'   # Slate-200 border
plt.rcParams['axes.linewidth'] = 1.0
plt.rcParams['text.color'] = '#1E293B'       # Slate-800 text
plt.rcParams['axes.labelcolor'] = '#475569'  # Slate-600 label
plt.rcParams['xtick.color'] = '#64748B'      # Slate-500 ticks
plt.rcParams['ytick.color'] = '#64748B'
plt.rcParams['grid.color'] = '#F1F5F9'       # Slate-100 grid line
plt.rcParams['grid.linestyle'] = '-'
plt.rcParams['grid.alpha'] = 1.0

def plot_waveform(audio_path: str):
    """Generates audio waveform plot using Librosa."""
    fig, ax = plt.subplots(figsize=(10, 2.5), dpi=100)
    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#FFFFFF')
    
    if not audio_path or not os.path.exists(audio_path):
        ax.text(0.5, 0.5, "Waveform Unavailable\n(Audio File Not Accessible)", 
                va='center', ha='center', color='#94A3B8', fontsize=10, style='italic')
        ax.set_axis_off()
        plt.tight_layout()
        return fig
        
    try:
        y, sr = librosa.load(audio_path, sr=None)
        librosa.display.waveshow(y, sr=sr, ax=ax, color='#3B82F6', alpha=0.85, linewidth=1.2)
        ax.set_title("Speech Signal Waveform", fontsize=11, fontweight='bold', pad=12, color='#1E293B')
        ax.set_xlabel("Time (seconds)", fontsize=9, labelpad=6)
        ax.set_ylabel("Amplitude", fontsize=9, labelpad=6)
        ax.grid(True, linestyle=':', alpha=0.6)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#E2E8F0')
        ax.spines['bottom'].set_color('#E2E8F0')
        plt.tight_layout()
    except Exception as e:
        logger.error(f"Failed to plot waveform: {e}")
        ax.text(0.5, 0.5, "Error loading audio waveform", va='center', ha='center', color='#EF4444')
        ax.set_axis_off()
    return fig

def plot_score_chart(scores_dict: dict):
    """Creates a horizontal comparison bar chart of evaluation metrics."""
    labels = ['Overall Score', 'Communication', 'Semantic Similarity', 'Fluency', 'Pause Score']
    values = [
        scores_dict.get('overall_score', 0.0),
        scores_dict.get('communication_score', 0.0),
        scores_dict.get('semantic_score', 0.0),
        scores_dict.get('fluency_score', 0.0),
        scores_dict.get('pause_score', 0.0)
    ]
    
    # Modern premium colors
    colors = ['#4F46E5', '#2563EB', '#10B981', '#F59E0B', '#EF4444']
    fig, ax = plt.subplots(figsize=(8, 3.5), dpi=100)
    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#FFFFFF')
    
    # Render horizontal bars with thin width
    bars = ax.barh(labels, values, color=colors, height=0.5, edgecolor='none')
    
    # Add annotations at the end of each bar
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 1.8, bar.get_y() + bar.get_height() / 2, f'{width:.1f}%', 
                va='center', ha='left', fontsize=9, fontweight='bold', color='#1E293B')
                
    ax.set_xlim(0, 115)
    ax.set_title("Performance Breakdown", fontsize=11, fontweight='bold', pad=12, color='#1E293B')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#E2E8F0')
    ax.spines['bottom'].set_visible(False)
    ax.grid(True, axis='x', linestyle=':', alpha=0.6)
    plt.tight_layout()
    return fig

def plot_fillers_chart(words_map: dict):
    """Creates a vertical bar chart displaying filler word counts."""
    fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#FFFFFF')
    
    if not words_map:
        ax.text(0.5, 0.5, "No filler words detected!", va='center', ha='center', color='#10B981', fontsize=11, fontweight='bold')
        ax.set_axis_off()
        plt.tight_layout()
        return fig
        
    labels = list(words_map.keys())
    values = list(words_map.values())
    
    x = np.arange(len(labels))
    bars = ax.bar(x, values, color='#F59E0B', edgecolor='none', width=0.4)
    
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=15, fontsize=9, color='#475569')
    ax.set_ylabel("Frequencies", fontsize=9, labelpad=6)
    ax.set_title("Filler Words Distribution", fontsize=11, fontweight='bold', pad=12, color='#1E293B')
    ax.grid(True, axis='y', linestyle=':', alpha=0.6)
    
    # Hide top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#E2E8F0')
    ax.spines['bottom'].set_color('#E2E8F0')
    
    # Add height annotations
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=8, fontweight='bold', color='#1E293B')
                    
    plt.tight_layout()
    return fig

def plot_metrics_chart(features_dict: dict, nlp_dict: dict):
    """Creates a bar chart showcasing custom audio/NLP physical characteristics."""
    metrics = ['WPM Speed', 'Pause Ratio %', 'Silence (s)', 'Sentiment Compound']
    
    # Normalize values for display
    # Sentiment is compound [-1.0, 1.0] scaled to [-100.0, 100.0]
    sentiment_score = nlp_dict.get('sentiment_scores', {}).get('compound', 0.0) * 100.0
    
    values = [
        features_dict.get('speaking_rate', 0.0),
        features_dict.get('pause_ratio', 0.0) * 100.0,
        features_dict.get('silence_duration', 0.0),
        sentiment_score
    ]
    
    fig, ax = plt.subplots(figsize=(8, 3), dpi=100)
    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#FFFFFF')
    
    colors = ['#3B82F6', '#EF4444', '#10B981', '#8B5CF6']
    x = np.arange(len(metrics))
    
    bars = ax.bar(x, values, color=colors, width=0.35, edgecolor='none')
    
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=9, color='#475569')
    ax.set_title("Speech Delivery Characteristics", fontsize=11, fontweight='bold', pad=12, color='#1E293B')
    ax.grid(True, axis='y', linestyle=':', alpha=0.6)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#E2E8F0')
    ax.spines['bottom'].set_color('#E2E8F0')
    
    # Value labels
    for bar in bars:
        yval = bar.get_height()
        va_side = 'bottom' if yval >= 0 else 'top'
        offset = 3 if yval >= 0 else -12
        ax.annotate(f'{yval:.1f}',
                    xy=(bar.get_x() + bar.get_width() / 2, yval),
                    xytext=(0, offset),
                    textcoords="offset points",
                    ha='center', va=va_side, fontsize=8, fontweight='bold', color='#1E293B')
                    
    plt.tight_layout()
    return fig
