import os
import re
from docx import Document
from docx.shared import Pt, Inches, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.shared import OxmlElement, qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

MD_FILE = r"d:\AES final 2\aes_pure_rtl\Final_Project_Report.md"
DOCX_FILE = r"d:\AES final 2\aes_pure_rtl\Final_Project_Report_DOC.docx"
IMAGE_DIRS = [r"d:\AES final 2\aes_pure_rtl\screenshots", r"d:\AES final 2\aes_pure_rtl\photos"]

def get_image_path(filename):
    filename = filename.replace('%20', '_').replace(' ', '_').strip('./')
    base_name = os.path.basename(filename)
    for d in IMAGE_DIRS:
        full_path = os.path.join(d, base_name)
        if os.path.exists(full_path):
            return full_path
    for d in IMAGE_DIRS:
        for f in os.listdir(d):
            if f.replace(' ', '_') == base_name or f == base_name:
                return os.path.join(d, f)
    return None

def add_page_number(run):
    """Injects a w:fldChar PAGE field directly into the run XML to represent a native Word Page Number."""
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def set_page_borders(doc):
    sec_pr = doc.sections[0]._sectPr
    pg_borders = OxmlElement('w:pgBorders')
    pg_borders.set(qn('w:offsetFrom'), 'page')
    for border_name in ('top', 'left', 'bottom', 'right'):
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '12') # 1.5 pt thick
        border.set(qn('w:space'), '24') # 24 points from edge
        border.set(qn('w:color'), '000000')
        pg_borders.append(border)
    sec_pr.append(pg_borders)

def parse_inline_markdown(para, text):
    """Parses strict **bold**, _italic_, and `code` natively into the paragraph."""
    # Split by standard token matchers
    tokens = re.split(r'(\*\*.*?\*\*|_.*?_|`.*?`|\[.*?\]\(.*?\))', text)
    for t in tokens:
        if not t: continue
        if t.startswith('**') and t.endswith('**'):
            run = para.add_run(t[2:-2])
            run.bold = True
        elif t.startswith('_') and t.endswith('_'):
            run = para.add_run(t[1:-1])
            run.italic = True
        elif t.startswith('`') and t.endswith('`'):
            run = para.add_run(t[1:-1])
            run.font.name = 'Courier New'
        elif t.startswith('[') and '](' in t and t.endswith(')'):
            match = re.match(r'\[(.*?)\]\((.*?)\)', t)
            if match:
                txt, url = match.groups()
                run = para.add_run(txt)
                run.underline = True
        else:
            para.add_run(t)

def main():
    doc = Document()
    
    # 1. Page Layout
    section = doc.sections[0]
    section.page_width  = Mm(210)
    section.page_height = Mm(297)
    section.top_margin    = Mm(25)
    section.bottom_margin = Mm(25)
    section.left_margin   = Mm(25)
    section.right_margin  = Mm(25)
    
    # XML Page Borders (4 sides black frame)
    set_page_borders(doc)
    
    # 2. Header and Footer
    # Setting this to True leaves the Title/Index page clean, and begins numbers/headers on page 2
    section.different_first_page_header_footer = True
    
    header = section.header
    h_para = header.paragraphs[0]
    # Word's default header style has tab stops for center/right alignments natively
    h_para.text = "AES Accelerator with RISC-V\t\tAP25122210006"
    h_para.style = 'Header'

    # Footer
    footer = section.footer
    f_para = footer.paragraphs[0]
    f_para.text = "\t\tPage "
    if len(f_para.runs) > 0:
        add_page_number(f_para.runs[0])
    
    # 3. Default Typography & Styles
    # Let's adjust default spacing for normal style
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(12)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    # Custom Heading Styles
    h1_style = doc.styles['Heading 1']
    h1_style.font.name = 'Times New Roman'
    h1_style.font.size = Pt(20)
    h1_style.font.bold = True
    h1_style.font.color.rgb = RGBColor(0, 0, 0)
    h1_style.paragraph_format.space_before = Pt(18)
    h1_style.paragraph_format.space_after = Pt(12)

    h2_style = doc.styles['Heading 2']
    h2_style.font.name = 'Times New Roman'
    h2_style.font.size = Pt(16)
    h2_style.font.bold = True
    h2_style.font.color.rgb = RGBColor(0, 0, 0)
    h2_style.paragraph_format.space_before = Pt(12)
    h2_style.paragraph_format.space_after = Pt(8)

    h3_style = doc.styles['Heading 3']
    h3_style.font.name = 'Times New Roman'
    h3_style.font.size = Pt(13)
    h3_style.font.bold = True
    h3_style.font.color.rgb = RGBColor(0, 0, 0)
    h3_style.paragraph_format.space_before = Pt(8)
    h3_style.paragraph_format.space_after = Pt(6)
    
    with open(MD_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    in_code_block = False
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Code block handling
        if line.startswith('```'):
            if not in_code_block:
                in_code_block = True
            else:
                in_code_block = False
            i += 1
            continue
            
        if in_code_block:
            p = doc.add_paragraph(line)
            p.style = doc.styles['No Spacing']
            run = p.runs[0] if p.runs else p.add_run(line)
            run.font.name = 'Courier New'
            run.font.size = Pt(8.5)
            i += 1
            continue
            
        # Tables
        if line.startswith('|'):
            table_data = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row_raw = lines[i].strip().strip('|').split('|')
                row = [r.strip() for r in row_raw if r.strip() != '']
                if row and not all(c == '-' or c == ':' or c == '' for c in "".join(row)):
                    table_data.append(row)
                i += 1
            if table_data:
                table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
                table.style = 'Table Grid'
                # Fill cells
                for r_idx, row_data in enumerate(table_data):
                    for c_idx, cell_value in enumerate(row_data):
                        # Simple inline parse for bold/code in cells
                        cell = table.cell(r_idx, c_idx)
                        p = cell.paragraphs[0]
                        parse_inline_markdown(p, cell_value)
                        
                        # bold the header natively
                        if r_idx == 0:
                            for run in p.runs:
                                run.bold = True
                doc.add_paragraph() # explicit space
            continue

        # Headers
        if line.startswith('# '):
            doc.add_heading(line[2:], level=1)
        elif line.startswith('## 1. '):
            # Isolate the index perfectly!
            doc.add_page_break()
            doc.add_heading(line[3:], level=2)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=4)
        
        # Images
        elif line.startswith('![') or (line.startswith('**Figure') and '![' in (lines[i+1] if i+1 < len(lines) else "")):
            match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
            is_caption = False
            cap_text = ""
            if line.startswith('**Figure'):
                is_caption = True
                cap_text = line.replace('**', '')
            
            if not match and i+1 < len(lines):
                 match = re.search(r'!\[(.*?)\]\((.*?)\)', lines[i+1])
                 if match: i += 1
                 
            if match:
                caption, path = match.groups()
                if not cap_text: cap_text = caption
                abs_path = get_image_path(path)
                if abs_path:
                    try:
                        # Max constraint 5.5 Inches for A4 (leaving room for margins)
                        doc.add_picture(abs_path, width=Inches(5.0))
                        p = doc.add_paragraph()
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        run = p.add_run(cap_text)
                        run.font.italic = True
                        run.font.size = Pt(9)
                    except Exception as e:
                        print(f"Failed to load image: {abs_path} -> {e}")

        # Checklists
        elif line.startswith('- [x]') or line.startswith('- [ ]'):
            p = doc.add_paragraph(style='List Bullet')
            txt = line[5:].strip()
            parse_inline_markdown(p, f"✓  {txt}" if '[x]' in line else f"   {txt}")
            
        # Lists
        elif line.startswith('- ') or re.match(r'^\d+\.', line.strip()):
            is_num = not line.startswith('- ')
            p = doc.add_paragraph(style='List Number' if is_num else 'List Bullet')
            # Only remove the prefix, not every number in the line
            if is_num:
                raw = re.sub(r'^\d+\.\s*', '', line.strip())
            else:
                raw = re.sub(r'^-\s*', '', line.strip())
            parse_inline_markdown(p, raw)
            
        elif line.startswith('---'):
            pass # Word hr formatting ignored
            
        elif line.strip():
            p = doc.add_paragraph()
            # Standard paragraphs are already justified by Normal style update
            parse_inline_markdown(p, line.strip())

        i += 1

    doc.save(DOCX_FILE)
    print(f"Word document saved to {DOCX_FILE}")

if __name__ == "__main__":
    main()
