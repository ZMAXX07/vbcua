import os
import sys
from pathlib import Path

# Add project base directory to python path
base_dir = Path(__file__).resolve().parents[2]
sys.path.append(str(base_dir))

def run_frontend_checks():
    print("=== VBCUA FRONTEND INTEGRATION CHECKS ===")
    
    # 1. Test Imports of frontend helpers
    try:
        from frontend import api
        from frontend import plots
        print("[PASS] Frontend API and Plotting modules imported successfully.")
    except Exception as e:
        print(f"[FAIL] Frontend module imports failed: {e}")
        sys.exit(1)
        
    # 2. Test rendering matplotlib figures with dummy data
    try:
        # Score Breakdown
        dummy_scores = {
            "overall_score": 82.5,
            "communication_score": 75.0,
            "semantic_score": 85.0,
            "fluency_score": 80.0,
            "pause_score": 70.0
        }
        fig_scores = plots.plot_score_chart(dummy_scores)
        assert fig_scores is not None, "Score chart generation failed"
        
        # Filler word stats
        dummy_fillers = {"um": 3, "like": 5, "you know": 2}
        fig_fillers = plots.plot_fillers_chart(dummy_fillers)
        assert fig_fillers is not None, "Filler words chart generation failed"
        
        # Audio metrics
        dummy_features = {"speaking_rate": 125.0, "pause_ratio": 0.12, "silence_duration": 1.5}
        dummy_nlp = {"sentiment_scores": {"compound": 0.65}}
        fig_metrics = plots.plot_metrics_chart(dummy_features, dummy_nlp)
        assert fig_metrics is not None, "Acoustic characteristics chart generation failed"
        
        # Waveform fallback
        fig_wave = plots.plot_waveform("nonexistent_file.wav")
        assert fig_wave is not None, "Waveform fallback plot failed"
        
        print("[PASS] Matplotlib plotting functions verified successfully.")
    except Exception as e:
        print(f"[FAIL] Visualization utilities validation failed: {e}")
        sys.exit(1)
        
    # 3. Test compilation of app.py
    try:
        app_path = base_dir / "app.py"
        with open(app_path, "r", encoding="utf-8") as f:
            source = f.read()
        compile(source, str(app_path), "exec")
        print("[PASS] app.py compiles without syntax errors.")
    except Exception as e:
        print(f"[FAIL] app.py compilation check failed: {e}")
        sys.exit(1)
        
    print("=========================================")
    print("ALL FRONTEND INTEGRATIONS PASSED!")
    print("=========================================")

if __name__ == "__main__":
    run_frontend_checks()
