import os
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

def parse_inline_markdown_simple(text):
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    text = re.sub(r'_(.*?)_', r'<i>\1</i>', text)
    text = re.sub(r'`(.*?)`', r'<font name="Courier">\1</font>', text)
    return text

def parse_inline_markdown(text):
    """
    Converts markdown inline formatting to ReportLab XML tags.
    e.g., **bold** -> <b>bold</b>, *italic* -> <i>italic</i>, [text](url) -> <a href="url">text</a>
    """
    if not text:
        return ""
    # Escape simple XML entities (except those we generate)
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    
    # 1. Tokenize links to avoid matching inside URLs
    links = []
    def save_link(match):
        label = match.group(1)
        url = match.group(2)
        placeholder = f"{{{{LINK_{len(links)}}}}}"
        links.append((label, url))
        return placeholder
        
    text = re.sub(r'\[(.*?)\]\((.*?)\)', save_link, text)
    
    # 2. Parse inline formats
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    text = re.sub(r'_(.*?)_', r'<i>\1</i>', text)
    text = re.sub(r'`(.*?)`', r'<font name="Courier" color="#1e293b"><b>\1</b></font>', text)
    
    # 3. Restore links
    for idx, (label, url) in enumerate(links):
        formatted_label = parse_inline_markdown_simple(label)
        link_html = f'<a href="{url}" color="#4f46e5"><u>{formatted_label}</u></a>'
        text = text.replace(f"{{{{LINK_{idx}}}}}", link_html)
    
    # Re-enable standard formatting tags if they were escaped
    text = text.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")
    text = text.replace("&lt;i&gt;", "<i>").replace("&lt;/i&gt;", "</i>")
    text = text.replace("&lt;u&gt;", "<u>").replace("&lt;/u&gt;", "</u>")
    text = text.replace("&lt;br&gt;", "<br/>").replace("&lt;br/&gt;", "<br/>")
    text = text.replace("&lt;font", "<font").replace("&lt;/font&gt;", "</font>")
    text = text.replace("&quot;", "\"")
    
    return text


def convert_md_to_pdf(md_file_path, pdf_file_path, logo_path):
    print(f"Converting {md_file_path} to {pdf_file_path}...")
    
    # Read Markdown
    with open(md_file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    # Setup document
    doc = SimpleDocTemplate(
        pdf_file_path,
        pagesize=letter,
        rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#0f172a"),
        alignment=TA_CENTER,
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        fontName='Helvetica-Oblique',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#475569"),
        alignment=TA_CENTER,
        spaceAfter=25
    )
    
    h1_style = ParagraphStyle(
        'H1',
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=18,
        spaceAfter=10,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'H2',
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#334155"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    
    h3_style = ParagraphStyle(
        'H3',
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#475569"),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body',
        fontName='Helvetica',
        fontSize=10,
        leading=14.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=10
    )
    
    bullet_style = ParagraphStyle(
        'BulletText',
        parent=body_style,
        leftIndent=20,
        bulletIndent=8,
        spaceAfter=5
    )
    
    code_text_style = ParagraphStyle(
        'CodeText',
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a")
    )
    
    cell_style = ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#334155")
    )
    
    cell_header_style = ParagraphStyle(
        'TableCellHeader',
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#0f172a")
    )

    story = []
    
    i = 0
    num_lines = len(lines)
    
    # To keep track of running blocks
    in_code_block = False
    code_block_lines = []
    
    in_table = False
    table_rows = []
    
    while i < num_lines:
        line = lines[i]
        stripped = line.strip()
        
        # 1. Handle Code Blocks
        if stripped.startswith("```"):
            if in_code_block:
                # End of code block, compile it
                code_content = "\n".join(code_block_lines)
                # Escape code content for ReportLab Paragraph
                escaped_code = code_content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                escaped_code = escaped_code.replace("\n", "<br/>").replace(" ", "&nbsp;")
                
                # Shaded box for code
                p_code = Paragraph(f"<font face='Courier'>{escaped_code}</font>", code_text_style)
                t_code = Table([[p_code]], colWidths=[500])
                t_code.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
                    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
                    ('TOPPADDING', (0,0), (-1,-1), 8),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                    ('LEFTPADDING', (0,0), (-1,-1), 8),
                    ('RIGHTPADDING', (0,0), (-1,-1), 8),
                ]))
                story.append(t_code)
                story.append(Spacer(1, 10))
                
                in_code_block = False
                code_block_lines = []
            else:
                in_code_block = True
            i += 1
            continue
            
        if in_code_block:
            # We want to preserve spaces/newlines for code
            # Keep original line but strip the trailing newline
            code_block_lines.append(line.rstrip('\n'))
            i += 1
            continue
            
        # 2. Handle Tables
        if stripped.startswith("|"):
            # Check if this is a separator line (e.g. | :--- | :--- |)
            if re.match(r'^\|\s*[:\-]+\s*\|', stripped):
                # Just skip separator lines
                i += 1
                continue
                
            in_table = True
            # Split by | and strip elements, ignoring the outer empty splits
            cols = [col.strip() for col in stripped.split("|")]
            if cols[0] == "":
                cols = cols[1:]
            if cols and cols[-1] == "":
                cols = cols[:-1]
                
            table_rows.append(cols)
            i += 1
            continue
        else:
            if in_table:
                # End of table, compile it
                if table_rows:
                    formatted_rows = []
                    # First row is header
                    is_header = True
                    for row in table_rows:
                        formatted_row = []
                        for cell in row:
                            cell_text = parse_inline_markdown(cell)
                            if is_header:
                                formatted_row.append(Paragraph(cell_text, cell_header_style))
                            else:
                                formatted_row.append(Paragraph(cell_text, cell_style))
                        formatted_rows.append(formatted_row)
                        is_header = False
                        
                    # Calculate equal col widths
                    num_cols = len(table_rows[0])
                    col_width = 500.0 / num_cols
                    
                    t = Table(formatted_rows, colWidths=[col_width]*num_cols)
                    t.setStyle(TableStyle([
                        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
                        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
                        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
                        ('VALIGN', (0,0), (-1,-1), 'TOP'),
                        ('TOPPADDING', (0,0), (-1,-1), 6),
                        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                        ('LEFTPADDING', (0,0), (-1,-1), 6),
                        ('RIGHTPADDING', (0,0), (-1,-1), 6),
                    ]))
                    story.append(t)
                    story.append(Spacer(1, 12))
                    
                in_table = False
                table_rows = []
                # Fall through to process the current line
                
        # 3. Handle HTML Centered Headers & Logo
        if "<p align=\"center\">" in line:
            # We want to scan ahead to find details
            logo_img = None
            title_text = ""
            subtitle_text = ""
            
            while i < num_lines and "</p>" not in lines[i]:
                current_line = lines[i]
                if "<img" in current_line:
                    # It references the logo. Set logo image
                    if os.path.exists(logo_path):
                        logo_img = Image(logo_path, width=80, height=80)
                elif "<b>" in current_line:
                    # Title
                    title_match = re.search(r'<b>(.*?)</b>', current_line)
                    if title_match:
                        title_text = title_match.group(1)
                elif "<i>" in current_line:
                    # Subtitle
                    sub_match = re.search(r'<i>(.*?)</i>', current_line)
                    if sub_match:
                        subtitle_text = sub_match.group(1)
                i += 1
            
            # Add them to story
            if logo_img:
                story.append(logo_img)
                story.append(Spacer(1, 10))
            if title_text:
                story.append(Paragraph(title_text, title_style))
            if subtitle_text:
                story.append(Paragraph(subtitle_text, subtitle_style))
                
            i += 1
            continue
            
        # 4. Handle Horizontal Rules
        if stripped == "<hr>" or stripped == "---":
            # Render a line using a table with height 1 and border
            t_hr = Table([[""]], colWidths=[500], rowHeights=[1])
            t_hr.setStyle(TableStyle([
                ('LINEABOVE', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
                ('TOPPADDING', (0,0), (-1,-1), 0),
                ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ]))
            story.append(t_hr)
            story.append(Spacer(1, 15))
            i += 1
            continue
            
        # 5. Handle Page Breaks
        if "page-break-after: always" in stripped:
            story.append(PageBreak())
            i += 1
            continue
            
        # 6. Skip running header footers HTML (will be handled by page template)
        if "border-bottom: 1px solid" in stripped:
            # Skip until closed div
            while i < num_lines and "</div>" not in lines[i]:
                i += 1
            i += 1
            continue
            
        # 7. Handle Markdown Headers
        if stripped.startswith("#"):
            header_level = len(line) - len(line.lstrip('#'))
            header_text = parse_inline_markdown(stripped.lstrip('#').strip())
            
            if header_level == 1:
                story.append(Paragraph(header_text, h1_style))
            elif header_level == 2:
                story.append(Paragraph(header_text, h2_style))
            else:
                story.append(Paragraph(header_text, h3_style))
                
            i += 1
            continue
            
        # 8. Handle Bullet Lists
        if stripped.startswith("* ") or stripped.startswith("- "):
            bullet_text = parse_inline_markdown(stripped[2:])
            # bullet char unicode
            story.append(Paragraph(f"&bull; {bullet_text}", bullet_style))
            i += 1
            continue
            
        # 9. Handle Numbered Lists
        num_list_match = re.match(r'^(\d+)\.\s+(.*)', stripped)
        if num_list_match:
            num = num_list_match.group(1)
            list_text = parse_inline_markdown(num_list_match.group(2))
            story.append(Paragraph(f"{num}. {list_text}", bullet_style))
            i += 1
            continue
            
        # 10. Handle Regular Paragraphs
        if stripped:
            paragraph_text = parse_inline_markdown(stripped)
            story.append(Paragraph(paragraph_text, body_style))
            
        i += 1
        
    # Running headers/footers callback
    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor("#64748b"))
        # Header
        canvas.drawString(54, 750, "Voice-Based Concept Understanding Analyzer (VBCUA) - Project Report")
        canvas.setStrokeColor(colors.HexColor("#e2e8f0"))
        canvas.setLineWidth(0.5)
        canvas.line(54, 742, 558, 742)
        
        # Footer
        page_num = canvas.getPageNumber()
        canvas.drawRightString(558, 40, f"Page {page_num}")
        canvas.restoreState()
        
    # Build Document
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Successfully compiled PDF: {pdf_file_path}")

if __name__ == "__main__":
    docs_dir = r"c:\Users\aslam\OneDrive\Desktop\vbcua\Project Documentation"
    logo = os.path.join(docs_dir, "logo.png")
    
    # Mapping of (md_filename, target_subdir, target_pdf_name)
    mapping = [
        ("1_brainstorming_and_ideation", "1. Brainstorming & Ideation", "ideation_report.pdf"),
        ("2_requirement_analysis", "2. Requirement Analysis", "requirements_specification.pdf"),
        ("3_project_design", "3. Project Design Phase", "design_document.pdf"),
        ("4_project_planning", "4. Project Planning Phase", "planning_sheet.pdf"),
        ("5_project_development", "5. Project Development Phase", "development_phase_report.pdf"),
        ("6_project_testing", "6. Project Testing", "test_report.pdf"),
        ("7_project_documentation", "7. Project Documentation", "user_manual.pdf"),
        ("8_project_demonstration", "8. Project Demonstration", "demo_screenshots.pdf")
    ]
    
    # First convert all files
    converted_files = []
    for md_name, subdir, pdf_name in mapping:
        md_path = os.path.join(docs_dir, f"{md_name}.md")
        
        # Ensure target subdirectory exists
        target_dir = os.path.join(docs_dir, subdir)
        os.makedirs(target_dir, exist_ok=True)
        
        pdf_path = os.path.join(target_dir, pdf_name)
        
        if os.path.exists(md_path):
            try:
                convert_md_to_pdf(md_path, pdf_path, logo)
                converted_files.append(md_path)
            except Exception as e:
                print(f"Error converting {md_name}: {e}")
        else:
            print(f"File not found: {md_path}")
            
    # Then clean up all .md files (and any temporary flat PDFs if they exist)
    print("Cleaning up markdown source files...")
    for md_path in converted_files:
        try:
            os.remove(md_path)
            print(f"Removed markdown file: {md_path}")
        except Exception as e:
            print(f"Failed to remove {md_path}: {e}")
            
    # Clean up any leftover flat PDFs in the root of Project Documentation
    for md_name, _, _ in mapping:
        flat_pdf = os.path.join(docs_dir, f"{md_name}.pdf")
        if os.path.exists(flat_pdf):
            try:
                os.remove(flat_pdf)
                print(f"Removed leftover flat PDF: {flat_pdf}")
            except Exception as e:
                print(f"Failed to remove flat PDF {flat_pdf}: {e}")

