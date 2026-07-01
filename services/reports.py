import os
import json
import time
from datetime import datetime, timezone
from sqlalchemy.orm import Session
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from backend import models
from backend.core.config import settings
from backend.core.logging import logger

# Import plots to reuse chart rendering
from frontend.plots import plot_waveform, plot_score_chart, plot_fillers_chart, plot_metrics_chart

def generate_pdf_report(db: Session, evaluation_result_id: int) -> models.Report:
    """
    Generates a professional PDF evaluation report using ReportLab.
    Embeds Matplotlib charts (waveform, scores, fillers) and stores report metadata in the DB.
    """
    logger.info(f"Generating PDF Report for Evaluation ID: {evaluation_result_id}")
    
    # 1. Retrieve all necessary records from DB
    eval_result = db.query(models.EvaluationResult).filter(models.EvaluationResult.id == evaluation_result_id).first()
    if not eval_result:
        raise ValueError(f"Evaluation result with ID {evaluation_result_id} not found")
        
    transcript = db.query(models.Transcript).filter(models.Transcript.id == eval_result.transcript_id).first()
    audio_file = db.query(models.AudioFile).filter(models.AudioFile.id == transcript.audio_file_id).first()
    user = db.query(models.User).filter(models.User.id == audio_file.user_id).first()
    concept = db.query(models.ReferenceConcept).filter(models.ReferenceConcept.id == eval_result.reference_concept_id).first()
    
    features = db.query(models.AudioFeature).filter(models.AudioFeature.audio_file_id == audio_file.id).first()
    filler = db.query(models.FillerWordStats).filter(models.FillerWordStats.transcript_id == transcript.id).first()
    sentiment = db.query(models.Sentiment).filter(models.Sentiment.transcript_id == transcript.id).first()
    gemini = db.query(models.GeminiFeedback).filter(models.GeminiFeedback.evaluation_result_id == eval_result.id).first()
    
    # Ensure reports directory exists
    settings.REPORT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 2. Setup temp chart images
    temp_waveform_path = settings.REPORT_DIR / f"temp_wave_{evaluation_result_id}.png"
    temp_scores_path = settings.REPORT_DIR / f"temp_scores_{evaluation_result_id}.png"
    temp_fillers_path = settings.REPORT_DIR / f"temp_fillers_{evaluation_result_id}.png"
    
    try:
        # A. Save Waveform
        fig_wave = plot_waveform(audio_file.file_path)
        fig_wave.savefig(temp_waveform_path, dpi=120, bbox_inches='tight')
        plt.close(fig_wave)
        
        # B. Save Scores Breakdown
        scores_dict = {
            "overall_score": eval_result.overall_score,
            "communication_score": eval_result.communication_score,
            "semantic_score": eval_result.completeness_score,
            "fluency_score": eval_result.accuracy_score,
            "pause_score": eval_result.coherence_score
        }
        fig_scores = plot_score_chart(scores_dict)
        fig_scores.savefig(temp_scores_path, dpi=120, bbox_inches='tight')
        plt.close(fig_scores)
        
        # C. Save Filler Distribution
        words_map = {}
        if filler and filler.words_map_json:
            try:
                words_map = json.loads(filler.words_map_json.replace("'", '"'))
            except Exception:
                words_map = {}
        fig_fillers = plot_fillers_chart(words_map)
        fig_fillers.savefig(temp_fillers_path, dpi=120, bbox_inches='tight')
        plt.close(fig_fillers)
    except Exception as e:
        logger.error(f"Error drawing matplotlib charts for PDF: {e}")
        # Make sure files are initialized to empty or standard dummy if drawing fails
        pass

    # 3. Setup PDF document layout
    report_filename = f"report_{evaluation_result_id}_{int(time.time())}.pdf"
    pdf_path = settings.REPORT_DIR / report_filename
    
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )
    
    # Custom stylesheet elements
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0f172a"),
        alignment=0, # Left aligned
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#334155")
    )
    
    bold_label = ParagraphStyle(
        'BoldLabel',
        parent=body_style,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor("#0f172a")
    )

    story = []
    
    # Header Banner
    story.append(Paragraph("VOICE-BASED CONCEPT UNDERSTANDING ANALYSER (VBCUA)", title_style))
    story.append(Paragraph(f"<b>Comprehensive Evaluation Report</b> — Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body_style))
    story.append(Spacer(1, 10))
    
    # Meta Section Table
    meta_data = [
        [Paragraph("User details:", bold_label), Paragraph(f"{user.username} ({user.email})", body_style),
         Paragraph("Target Concept:", bold_label), Paragraph(concept.title if concept else "None", body_style)],
        [Paragraph("Audio Filename:", bold_label), Paragraph(audio_file.filename, body_style),
         Paragraph("Format & Size:", bold_label), Paragraph(f"{audio_file.format.upper()} | {audio_file.file_size / 1024:.1f} KB", body_style)]
    ]
    t_meta = Table(meta_data, colWidths=[100, 160, 100, 160])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 15))
    
    # Row 1: Scores Table and Breakdown Image
    story.append(Paragraph("1. Performance Metrics Breakdown", h2_style))
    scores_data = [
        [Paragraph("<b>Metric Name</b>", bold_label), Paragraph("<b>Score Value</b>", bold_label)],
        [Paragraph("Overall Understanding Score", body_style), Paragraph(f"<b>{eval_result.overall_score:.1f}%</b>", body_style)],
        [Paragraph("Delivery & Communication Score", body_style), Paragraph(f"{eval_result.communication_score:.1f}%", body_style)],
        [Paragraph("Semantic Similarity Match", body_style), Paragraph(f"{eval_result.completeness_score:.1f}%", body_style)],
        [Paragraph("Speech Fluency Score", body_style), Paragraph(f"{eval_result.accuracy_score:.1f}%", body_style)],
        [Paragraph("Coherence (Pause Quality)", body_style), Paragraph(f"{eval_result.coherence_score:.1f}%", body_style)],
        [Paragraph("Mastery Understanding Level", bold_label), Paragraph(f"<b>{eval_result.understanding_level}</b>", bold_label)]
    ]
    t_scores = Table(scores_data, colWidths=[200, 100])
    t_scores.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e2e8f0")),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#f1f5f9")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE')
    ]))
    
    # Embed Matplotlib scores chart side by side if file exists
    chart_elements = []
    if os.path.exists(temp_scores_path):
        # Scale to fit neatly (3.2 inches wide, 2.2 inches high)
        chart_img = Image(str(temp_scores_path), width=3.3*inch, height=2.2*inch)
        chart_elements.append(chart_img)
        
    # Table layout for metrics section
    row1_data = [[t_scores, chart_elements[0] if chart_elements else ""]]
    t_row1 = Table(row1_data, colWidths=[310, 210])
    t_row1.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(t_row1)
    story.append(Spacer(1, 10))
    
    # Row 2: Speech Characteristics & Fillers Image
    story.append(Paragraph("2. Speech Delivery & Filler Words Statistics", h2_style))
    delivery_data = [
        [Paragraph("Acoustic Duration:", bold_label), Paragraph(f"{features.duration:.2f} seconds" if features else "N/A", body_style),
         Paragraph("Silence duration:", bold_label), Paragraph(f"{features.silence_duration:.2f} seconds" if features else "N/A", body_style)],
        [Paragraph("Speaking Rate:", bold_label), Paragraph(f"{features.speaking_rate:.1f} WPM" if features else "N/A", body_style),
         Paragraph("Pause Ratio:", bold_label), Paragraph(f"{features.pause_ratio * 100:.1f}%" if features else "N/A", body_style)],
        [Paragraph("Filler Words Count:", bold_label), Paragraph(f"{filler.count} fillers" if filler else "0", body_style),
         Paragraph("Fluency Score:", bold_label), Paragraph(f"{filler.fluency_score:.1f}%" if filler else "N/A", body_style)],
        [Paragraph("Sentiment Label:", bold_label), Paragraph(sentiment.sentiment_label.capitalize() if sentiment else "Neutral", body_style),
         Paragraph("Compound Score:", bold_label), Paragraph(f"{sentiment.compound:.2f}" if sentiment else "0.00", body_style)]
    ]
    t_delivery = Table(delivery_data, colWidths=[110, 140, 110, 140])
    t_delivery.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE')
    ]))
    story.append(t_delivery)
    story.append(Spacer(1, 10))
    
    # Insert Filler words chart and Waveform side-by-side or stacked
    img_row_data = []
    if os.path.exists(temp_fillers_path):
        img_row_data.append(Image(str(temp_fillers_path), width=2.6*inch, height=1.6*inch))
    if os.path.exists(temp_waveform_path):
        img_row_data.append(Image(str(temp_waveform_path), width=4.0*inch, height=1.6*inch))
        
    if len(img_row_data) > 0:
        t_images = Table([img_row_data], colWidths=[200, 310])
        t_images.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(t_images)
        story.append(Spacer(1, 10))
        
    # Transcript text
    story.append(Paragraph("3. Spoken Explanation Transcript", h2_style))
    transcript_text = f"\"{transcript.text}\"" if transcript and transcript.text else "\"No transcript text available.\""
    story.append(Paragraph(transcript_text, body_style))
    story.append(Spacer(1, 15))
    
    # Page Break for qualitative feedback if it feels crowded
    story.append(PageBreak())
    
    # Section 4: Qualitative Gemini AI Feedback
    if gemini:
        story.append(Paragraph("4. AI Mentor Mentorship & Recommendations Report", title_style))
        story.append(Paragraph("Detailed feedback evaluation generated by Google Gemini 1.5 Flash based on spoken performance.", body_style))
        story.append(Spacer(1, 10))
        
        # Executive Summary
        story.append(Paragraph("<b>Executive Summary</b>", h2_style))
        story.append(Paragraph(gemini.executive_summary, body_style))
        story.append(Spacer(1, 10))
        
        # Strengths & Weaknesses side-by-side or stacked
        feedback_data = [
            [Paragraph("<b>🌟 Identified Strengths</b>", bold_label), Paragraph("<b>⚠️ Gaps & Weaknesses</b>", bold_label)],
            [Paragraph(gemini.strengths, body_style), Paragraph(gemini.weaknesses, body_style)]
        ]
        t_feedback = Table(feedback_data, colWidths=[255, 255])
        t_feedback.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(t_feedback)
        story.append(Spacer(1, 10))
        
        # Improvement recommendations
        story.append(Paragraph("<b>💡 Improvement Recommendations & Speech Feedback</b>", h2_style))
        rec_data = [
            [Paragraph("Actionable Suggestions:", bold_label), Paragraph(gemini.suggestions, body_style)],
            [Paragraph("Personalized Reading:", bold_label), Paragraph(gemini.learning_recommendations, body_style)],
            [Paragraph("Acoustic Communication:", bold_label), Paragraph(gemini.communication_feedback, body_style)]
        ]
        t_recs = Table(rec_data, colWidths=[150, 360])
        t_recs.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_recs)
        story.append(Spacer(1, 10))
        
        # Motivational Coaching
        story.append(Paragraph("<b>🚀 Motivational Coaching</b>", h2_style))
        story.append(Paragraph(gemini.motivational_feedback, body_style))
        story.append(Spacer(1, 10))

    # Build Document
    try:
        doc.build(story)
        logger.info("PDF document successfully compiled by ReportLab.")
    except Exception as e:
        logger.error(f"Failed to build PDF template: {e}")
        raise

    # 4. Clean up temp images
    for temp_p in [temp_waveform_path, temp_scores_path, temp_fillers_path]:
        if os.path.exists(temp_p):
            try:
                os.remove(temp_p)
            except Exception:
                pass
                
    # 5. Store metadata in the REPORT table
    # Link to a session for the user
    session = db.query(models.Session).filter(models.Session.user_id == user.id).first()
    if not session:
        session = models.Session(user_id=user.id, title="Default Evaluation Session")
        db.add(session)
        db.commit()
        db.refresh(session)
        
    db_report = models.Report(
        session_id=session.id,
        file_path=str(pdf_path),
        generated_at=datetime.now(timezone.utc)
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    # Store dynamic relation mapping in app state if desired, but we can query it easily.
    logger.info(f"Report entry created in database with ID: {db_report.id}")
    return db_report
