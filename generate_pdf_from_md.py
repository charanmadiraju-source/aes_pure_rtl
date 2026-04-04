import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether, Image
)
from reportlab.platypus.flowables import Flowable
from reportlab.lib.colors import HexColor, white, black

# Color palette - Forced Black/White
NAVY   = white
BLUE   = white
LBLUE  = white
DKGRAY = black
MGRAY  = black
LGRAY  = white
BGRAY  = black
CODE_BG = white
CODE_FG = black
ACCENT = white
GREEN  = black
PASS_BG = white

PAGE_W, PAGE_H = A4

MD_FILE = r"d:\AES final 2\aes_pure_rtl\Final_Project_Report.md"
PDF_FILE = r"d:\AES final 2\aes_pure_rtl\Final_Project_Report.pdf"
IMAGE_DIRS = [r"d:\AES final 2\aes_pure_rtl\screenshots", r"d:\AES final 2\aes_pure_rtl\photos"]

def get_image_path(filename):
    """Resolve image path with underscored filename."""
    # First deal with url encoded spaces
    filename = filename.replace('%20', '_').replace(' ', '_').strip('./')
    base_name = os.path.basename(filename)
    
    # Check if the path is already modified locally in the filesystem
    for d in IMAGE_DIRS:
        full_path = os.path.join(d, base_name)
        if os.path.exists(full_path):
            return full_path
    
    # Specifically resolve the (x) issue. E.g. Screenshot_(7).png might be exactly what the file is named
    for d in IMAGE_DIRS:
        for f in os.listdir(d):
            if f.replace(' ', '_') == base_name or f == base_name:
                return os.path.join(d, f)

    return None

def build_styles():
    base = getSampleStyleSheet()
    styles = {}

    styles['h1'] = ParagraphStyle('h1',
        fontName='Helvetica-Bold', fontSize=16, textColor=black,
        spaceBefore=18, spaceAfter=8, leading=20,
        borderPad=4)

    styles['h2'] = ParagraphStyle('h2',
        fontName='Helvetica-Bold', fontSize=13, textColor=black,
        spaceBefore=16, spaceAfter=8, leading=17)

    styles['h3'] = ParagraphStyle('h3',
        fontName='Helvetica-Bold', fontSize=11, textColor=black,
        spaceBefore=12, spaceAfter=6, leading=15)

    styles['h4'] = ParagraphStyle('h4',
        fontName='Helvetica-BoldOblique', fontSize=10, textColor=black,
        spaceBefore=10, spaceAfter=4, leading=14)

    styles['body'] = ParagraphStyle('body',
        fontName='Helvetica', fontSize=9.5, textColor=black,
        leading=16, spaceAfter=12, alignment=TA_JUSTIFY)

    styles['bullet'] = ParagraphStyle('bullet',
        fontName='Helvetica', fontSize=9.5, textColor=black,
        leading=15, spaceAfter=6, leftIndent=16, firstLineIndent=0)

    styles['code'] = ParagraphStyle('code',
        fontName='Courier', fontSize=8, textColor=black,
        leading=12, spaceAfter=0, leftIndent=8,
        backColor=white)

    styles['fig_caption'] = ParagraphStyle('fig_caption',
        fontName='Helvetica-Oblique', fontSize=8.5, textColor=black,
        leading=12, spaceAfter=8, spaceBefore=2, alignment=TA_CENTER)

    styles['table_header'] = ParagraphStyle('table_header',
        fontName='Helvetica-Bold', fontSize=8.5, textColor=black,
        leading=12, alignment=TA_LEFT)

    styles['table_cell'] = ParagraphStyle('table_cell',
        fontName='Helvetica', fontSize=8.5, textColor=black,
        leading=12, alignment=TA_LEFT)

    styles['table_code'] = ParagraphStyle('table_code',
        fontName='Courier', fontSize=8, textColor=black,
        leading=12, alignment=TA_LEFT)

    styles['checklist'] = ParagraphStyle('checklist',
        fontName='Helvetica', fontSize=9.5, textColor=black,
        leading=14, spaceAfter=2, leftIndent=12)

    return styles

class SectionDivider(Flowable):
    """Decorative section divider."""
    def __init__(self, width):
        super().__init__()
        self.width = width
        self.height = 3

    def draw(self):
        c = self.canv
        c.setFillColor(BLUE)
        c.rect(0, 1, self.width * 0.15, 2, fill=1, stroke=0)
        c.setFillColor(BGRAY)
        c.rect(self.width * 0.15 + 4, 1, self.width * 0.85 - 4, 2, fill=1, stroke=0)

class CoverPage(Flowable):
    def wrap(self, aw, ah):
        self.width = aw
        self.height = ah
        return aw, ah

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        c.setFillColor(white)
        c.rect(0, 0, w, h, fill=1, stroke=0)
        c.setFillColor(black)
        c.setFont('Helvetica-Bold', 26)
        c.drawCentredString(w/2, h * 0.62, 'AES Accelerator with RISC-V')
        c.setFont('Helvetica', 14)
        c.drawCentredString(w/2, h * 0.50, 'AP25122210006')
        c.rect(w*0.3, h*0.47, w*0.4, 1.5, fill=1, stroke=0)
        c.setFillColor(white)
        c.rect(0, 0, w, 35, fill=1, stroke=0)
        c.setFillColor(black)
        c.setFont('Helvetica', 7.5)
        c.drawCentredString(w/2, 12, 'Custom RTL Design  ·  Vivado 2018  ·  PicoRV32 + AES-128  ·  PYNQ-Z2')

def header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    
    # Draw 4-side black border
    canvas.setStrokeColor(black)
    canvas.setLineWidth(1)
    canvas.rect(36, 36, w - 72, h - 72, stroke=1, fill=0)

    # Header bar
    canvas.setFillColor(white)
    canvas.rect(36, h - 58, w - 72, 22, fill=1, stroke=0)
    canvas.setFillColor(black)
    canvas.setFont('Helvetica-Bold', 8)
    canvas.drawString(46, h - 50, 'AES Accelerator with RISC-V')
    canvas.setFont('Helvetica', 8)
    canvas.drawRightString(w - 46, h - 50, 'AP25122210006')
    # Footer
    canvas.setFillColor(white)
    canvas.rect(36, 36, w - 72, 16, fill=1, stroke=0)
    canvas.setFillColor(black)
    canvas.setFont('Helvetica', 7.5)
    canvas.drawRightString(w - 46, 42, f'Page {doc.page}')
    canvas.restoreState()

def code_block(lines, styles, usable_w):
    """Render a code block with dark background."""
    story = []
    padding = 10
    inner_w = usable_w - 2 * padding

    code_paras = []
    for line in lines:
        # Escape XML chars
        safe = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        code_paras.append(Paragraph(safe if safe else ' ', styles['code']))

    class CodeBlock(Flowable):
        def __init__(self, paras, width, pad):
            super().__init__()
            self.paras = paras
            self.width = width
            self.pad = pad
            self._height = None

        def wrap(self, aw, ah):
            total = self.pad
            for p in self.paras:
                w, h = p.wrap(self.width - 2*self.pad, ah)
                total += h
            total += self.pad
            self._height = total
            return self.width, self._height

        def draw(self):
            c = self.canv
            c.setFillColor(CODE_BG)
            c.roundRect(0, 0, self.width, self._height, 5, fill=1, stroke=0)
            y = self._height - self.pad
            for p in self.paras:
                _, ph = p.wrap(self.width - 2*self.pad, 9999)
                y -= ph
                p.drawOn(c, self.pad, y)

    story.append(Spacer(1, 4))
    story.append(CodeBlock(code_paras, usable_w, padding))
    story.append(Spacer(1, 6))
    return story

def make_table(headers, rows, styles, usable_w, col_widths=None):
    header_row = [Paragraph(h, styles['table_header']) for h in headers]
    body_rows = []
    for row in rows:
        body_rows.append([Paragraph(str(c), styles['table_code'] if c.startswith('0x') or c.startswith('`') else styles['table_cell']) for c in row])
    data = [header_row] + body_rows
    
    # Calculate widths if not provided dynamically from usable_width
    if not col_widths:
        if len(headers) == 3:
            col_widths = [usable_w * 0.20, usable_w * 0.30, usable_w * 0.50]
        elif len(headers) == 4:
            col_widths = [usable_w * 0.20, usable_w * 0.25, usable_w * 0.25, usable_w * 0.30]
        elif len(headers) == 2:
            col_widths = [usable_w * 0.40, usable_w * 0.60]
        else:
            eq = usable_w / len(headers)
            col_widths = [eq] * len(headers)

    t = Table(data, colWidths=col_widths, repeatRows=1)
    
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), white),
        ('TEXTCOLOR', (0,0), (-1,-1), black),
        ('GRID', (0,0), (-1,-1), 0.4, black),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 7),
        ('RIGHTPADDING', (0,0), (-1,-1), 7),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    return t

def parse_markdown(md_file, styles, usable_w):
    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    story = [CoverPage(), PageBreak()]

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
                story.extend(code_block(code_buffer, styles, usable_w))
            i += 1
            continue
        
        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue

        # Headers
        if line.startswith('# '):
            if "Hardware" not in line:  # Skip the top title block in MD since we have Cover Page
                story.append(SectionDivider(usable_w))
                story.append(Spacer(1, 4))
                story.append(Paragraph(line[2:], styles['h1']))
        elif line.startswith('## '):
            if "Final Project Report" not in line:
                story.append(Paragraph(line[3:], styles['h2']))
        elif line.startswith('### '):
            story.append(Paragraph(line[4:], styles['h3']))
        elif line.startswith('#### '):
            story.append(Paragraph(line[5:], styles['h4']))
            
        # Images
        elif line.startswith('![') or (line.startswith('**Figure') and '![' in (lines[i+1] if i+1 < len(lines) else "")):
            # Catch standalone captions or direct links
            match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
            is_figure_line = False
            figure_text = ""
            if line.startswith('**Figure'):
                is_figure_line = True
                figure_text = line.replace('**', '')

            if not match and i+1 < len(lines): 
                 match = re.search(r'!\[(.*?)\]\((.*?)\)', lines[i+1])
                 if match: i += 1
            
            if match:
                caption, path = match.groups()
                if not figure_text:
                    figure_text = caption
                abs_path = get_image_path(path)
                if abs_path:
                    try:
                        img = Image(abs_path)
                        # Reduce image size constraint to 70% of available width to prevent them from getting too big
                        available_width = (PAGE_W - 144) * 0.70  
                        if img.drawWidth > available_width:
                            ratio = available_width / float(img.drawWidth)
                            img.drawWidth = available_width
                            img.drawHeight = img.drawHeight * ratio
                        
                        story.append(img)
                        story.append(Spacer(1, 4))
                        story.append(Paragraph(f'<b>{figure_text}</b>', styles['fig_caption']))
                        story.append(Spacer(1, 10))
                    except Exception as e:
                        print("Failed to load image:", abs_path, e)
        # Tables
        elif line.startswith('|'):
            table_data = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row_raw = lines[i].strip().strip('|').split('|')
                row = [r.strip() for r in row_raw if r.strip() != '']
                # Skip divider line |---|---|
                if row and not all(c == '-' or c == ':' for c in "".join(row)):
                    table_data.append(row)
                i += 1
            if table_data and len(table_data) > 1:
                headers = table_data[0]
                rows = table_data[1:]
                t = make_table(headers, rows, styles, usable_w)
                story.append(t)
                story.append(Spacer(1, 12))
            continue # Already advanced i

        # Checklists
        elif line.startswith('- [x]') or line.startswith('- [ ]'):
            text = line[5:].strip()
            # Basic bold parsing for lists
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            story.append(Paragraph(f'✓  {text}', styles['checklist']))

        # Lists
        elif line.startswith('- ') or re.match(r'^\d+\.', line.strip()):
            text = line.lstrip('- 1234567890. ')
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            story.append(Paragraph(f'&bull;  {text}', styles['bullet']))

        # Horizontal Rule
        elif line.startswith('---'):
            pass # Skipping HR since Header separates content well 

        # Standard Paragraph
        elif line.strip():
            # Basic MD to HTML conversion for bold/italic/links
            p_text = line
            p_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', p_text)
            p_text = re.sub(r'_(.*?)_', r'<i>\1</i>', p_text)
            p_text = re.sub(r'\[(.*?)\]\(.*?\)', r'<u color="black">\1</u>', p_text)
            story.append(Paragraph(p_text, styles['body']))

        i += 1
    
    return story

def main():
    L_MARGIN = R_MARGIN = 2.4*cm
    T_MARGIN = B_MARGIN = 2.0*cm

    doc = SimpleDocTemplate(
        PDF_FILE,
        pagesize=A4,
        leftMargin=L_MARGIN, rightMargin=R_MARGIN,
        topMargin=T_MARGIN + 22,   # +22 for header bar
        bottomMargin=B_MARGIN + 16,  # +16 for footer bar
        title='AES Accelerator with RISC-V — AP25122210006',
        author='AP25122210006',
    )

    # Frame 'Normal' has exactly 6pt left/right padding automatically applied by SimpleDocTemplate
    # We subtract an extra 12 points for absolute safety bounds to avoid floating point limits on grids
    usable_w = PAGE_W - L_MARGIN - R_MARGIN - 24
    styles = build_styles()
    story = parse_markdown(MD_FILE, styles, usable_w)

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f'PDF written to: {PDF_FILE}')

if __name__ == "__main__":
    main()
