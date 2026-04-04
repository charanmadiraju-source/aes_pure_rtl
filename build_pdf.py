import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, HRFlowable
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# File paths
MD_FILE = r"d:\AES final 2\aes_pure_rtl\Final_Project_Report.md"
PDF_FILE = r"d:\AES final 2\aes_pure_rtl\Final_Project_Report.pdf"
IMAGE_DIRS = [r"d:\AES final 2\aes_pure_rtl\screenshots", r"d:\AES final 2\aes_pure_rtl\photos"]

def get_image_path(filename):
    """Resolve image path with underscored filename."""
    filename = filename.replace('%20', '_').replace(' ', '_').strip('./')
    for d in IMAGE_DIRS:
        full_path = os.path.join(d, os.path.basename(filename))
        if os.path.exists(full_path):
            return full_path
    return None

def create_pdf():
    # Setup styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=24, spaceAfter=20, alignment=TA_CENTER, textColor=colors.black)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=18, spaceBefore=20, spaceAfter=12, textColor=colors.black)
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=14, spaceBefore=15, spaceAfter=10, textColor=colors.black)
    h3_style = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=12, spaceBefore=10, spaceAfter=8, textColor=colors.black)
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14, spaceAfter=6, textColor=colors.black)
    code_style = ParagraphStyle('Code', parent=styles['Code'], fontSize=9, leading=11, leftIndent=20, rightIndent=20, backgroundColor=colors.white, borderPadding=10, borderWeight=0, borderRadius=5, textColor=colors.black)
    caption_style = ParagraphStyle('Caption', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER, textColor=colors.black, spaceBefore=5, spaceAfter=15)

    story = []

    # Custom Title Page
    story.append(Spacer(1, 2*inch))
    story.append(Paragraph("Hardware-Accelerated AES-128 SoC", title_style))
    story.append(Paragraph("Design, Implementation and Verification Report", h2_style))
    story.append(Spacer(1, 0.5*inch))
    story.append(HRFlowable(width="80%", thickness=1, color=colors.black))
    story.append(Spacer(1, 1*inch))
    
    story.append(PageBreak())

    # Load and Parse MD
    with open(MD_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_code_block = False
    code_buffer = []
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Code block handling
        if line.startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_buffer = []
            else:
                in_code_block = False
                story.append(Paragraph("<br/>".join(code_buffer), code_style))
                story.append(Spacer(1, 12))
            i += 1
            continue
        
        if in_code_block:
            # Escape HTML in code blocks
            safe_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace(' ', '&nbsp;')
            code_buffer.append(safe_line)
            i += 1
            continue

        # Headers
        if line.startswith('# '):
            story.append(Paragraph(line[2:], title_style if "AES" in line else h1_style))
        elif line.startswith('## '):
            story.append(Paragraph(line[3:], h1_style))
        elif line.startswith('### '):
            story.append(Paragraph(line[4:], h2_style))
        elif line.startswith('#### '):
            story.append(Paragraph(line[5:], h3_style))
            
        # Images
        elif line.startswith('![') or (line.startswith('**Figure') and '![' in (lines[i+1] if i+1 < len(lines) else "")):
            # Catch standalone captions or direct links
            match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
            if not match and i+1 < len(lines): # Try next line if current is just caption
                 match = re.search(r'!\[(.*?)\]\((.*?)\)', lines[i+1])
                 if match: i += 1
            
            if match:
                caption, path = match.groups()
                abs_path = get_image_path(path)
                if abs_path:
                    img = Image(abs_path)
                    img.drawHeight = 3.5*inch * img.drawHeight / img.drawWidth
                    img.drawWidth = 3.5*inch
                    story.append(img)
                    story.append(Paragraph(f"Figure: {caption}", caption_style))
            
        # Tables
        elif line.startswith('|'):
            table_data = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row_raw = lines[i].strip().strip('|').split('|')
                row = [r.strip() for r in row_raw]
                # Skip divider line |---|---|
                if not all(c == '-' or c == ':' for c in "".join(row)):
                    table_data.append(row)
                i += 1
            if table_data:
                t = Table(table_data, hAlign='LEFT')
                t.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                story.append(t)
                story.append(Spacer(1, 12))
            continue # Already advanced i

        # Lists
        elif line.startswith('- ') or re.match(r'^\d+\.', line.strip()):
            story.append(Paragraph(f"&bull; {line.lstrip('- 1234567890. ')}", body_style))

        # Horizontal Rule
        elif line.startswith('---'):
            story.append(HRFlowable(width="100%", thickness=1, color=colors.black))
            story.append(Spacer(1, 12))

        # Standard Paragraph
        elif line.strip():
            # Basic MD to HTML conversion for bold/italic/links
            p_text = line
            p_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', p_text)
            p_text = re.sub(r'_(.*?)_', r'<i>\1</i>', p_text)
            p_text = re.sub(r'\[(.*?)\]\(.*?\)', r'<u color="black">\1</u>', p_text)
            story.append(Paragraph(p_text, body_style))

        i += 1

    # Final PDF Build
    doc = SimpleDocTemplate(PDF_FILE, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)

    def header_footer(canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setFillColor(colors.white)
        canvas.rect(0, h - 22, w, 22, fill=1, stroke=0)
        canvas.setFillColor(colors.black)
        canvas.setFont('Helvetica-Bold', 8)
        canvas.drawString(18, h - 14, 'Hardware-Accelerated AES-128 SoC on PYNQ-Z2')
        canvas.setFont('Helvetica', 8)
        canvas.drawRightString(w - 18, h - 14, 'Final Project Report')
        canvas.setFillColor(colors.white)
        canvas.rect(0, 0, w, 16, fill=1, stroke=0)
        canvas.setFillColor(colors.black)
        canvas.setFont('Helvetica', 7.5)
        canvas.drawRightString(w - 18, 4, f'Page {doc.page}')
        canvas.restoreState()

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Success: PDF generated at {PDF_FILE}")

if __name__ == "__main__":
    create_pdf()
