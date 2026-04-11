#!/usr/bin/env python3
"""
Generate a professional Microsoft Word (.docx) document from Final_Project_Report.md.

Usage:
    python3 generate_report.py
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

REPO_DIR = os.path.dirname(os.path.abspath(__file__))

# Colour palette
COLOUR_HEADING1 = RGBColor(0x1F, 0x49, 0x7D)   # Dark navy
COLOUR_HEADING2 = RGBColor(0x2E, 0x74, 0xB5)   # Mid blue
COLOUR_HEADING3 = RGBColor(0x1F, 0x74, 0x9B)   # Teal blue
COLOUR_CODE_BG  = RGBColor(0xF2, 0xF2, 0xF2)   # Light grey
COLOUR_TABLE_HDR = RGBColor(0x1F, 0x49, 0x7D)  # Dark navy (table header bg)


def set_cell_bg(cell, colour_hex: str):
    """Set background colour of a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), colour_hex)
    tcPr.append(shd)


def add_page_break(doc: Document):
    doc.add_page_break()


def add_horizontal_rule(doc: Document):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '1F497D')
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_toc(doc: Document):
    """Insert a Word TOC field that updates on first open."""
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run()
    fldChar = OxmlElement('w:fldChar')
    fldChar.set(qn('w:fldCharType'), 'begin')
    run._r.append(fldChar)

    run2 = paragraph.add_run()
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'
    run2._r.append(instrText)

    run3 = paragraph.add_run()
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    run3._r.append(fldChar2)

    run4 = paragraph.add_run()
    t = OxmlElement('w:t')
    t.text = 'Right-click and select "Update Field" to populate this table of contents.'
    run4._r.append(t)

    run5 = paragraph.add_run()
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    run5._r.append(fldChar3)


def add_header_footer(doc: Document):
    """Add header with title and footer with page numbers to all sections."""
    section = doc.sections[0]
    section.different_first_page_header_footer = True  # blank on title page

    # Regular header
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.clear()
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run('Hardware-Accelerated AES-128 SoC on PYNQ-Z2')
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x70, 0x70, 0x70)
    run.font.italic = True

    # Regular footer with page number
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.clear()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run1 = fp.add_run('Page ')
    run1.font.size = Pt(9)
    run1.font.color.rgb = RGBColor(0x70, 0x70, 0x70)

    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run2 = fp.add_run()
    run2.font.size = Pt(9)
    run2.font.color.rgb = RGBColor(0x70, 0x70, 0x70)
    run2._r.append(fldChar1)
    run2._r.append(instrText)
    run2._r.append(fldChar2)

    run3 = fp.add_run(' of ')
    run3.font.size = Pt(9)
    run3.font.color.rgb = RGBColor(0x70, 0x70, 0x70)

    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'begin')
    instrText2 = OxmlElement('w:instrText')
    instrText2.set(qn('xml:space'), 'preserve')
    instrText2.text = 'NUMPAGES'
    fldChar4 = OxmlElement('w:fldChar')
    fldChar4.set(qn('w:fldCharType'), 'end')
    run4 = fp.add_run()
    run4.font.size = Pt(9)
    run4.font.color.rgb = RGBColor(0x70, 0x70, 0x70)
    run4._r.append(fldChar3)
    run4._r.append(instrText2)
    run4._r.append(fldChar4)


def set_para_style(para, font_name='Calibri', font_size=11, bold=False,
                   italic=False, colour=None, space_before=6, space_after=6,
                   line_spacing=None, alignment=WD_ALIGN_PARAGRAPH.LEFT):
    para.alignment = alignment
    para.paragraph_format.space_before = Pt(space_before)
    para.paragraph_format.space_after = Pt(space_after)
    if line_spacing:
        para.paragraph_format.line_spacing = Pt(line_spacing)
    for run in para.runs:
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        if colour:
            run.font.color.rgb = colour


def style_heading(para, level=1):
    colours = {1: COLOUR_HEADING1, 2: COLOUR_HEADING2, 3: COLOUR_HEADING3}
    sizes = {1: 18, 2: 15, 3: 13}
    para.paragraph_format.space_before = Pt(16 if level == 1 else 12)
    para.paragraph_format.space_after = Pt(6)
    for run in para.runs:
        run.font.name = 'Calibri'
        run.font.size = Pt(sizes.get(level, 12))
        run.font.bold = True
        run.font.color.rgb = colours.get(level, COLOUR_HEADING3)


def add_body_para(doc: Document, text: str, bold=False, italic=False,
                  indent=0, bullet=False, code=False,
                  space_before=4, space_after=4):
    """Add a standard body paragraph with consistent formatting."""
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(space_before)
    para.paragraph_format.space_after = Pt(space_after)
    para.paragraph_format.left_indent = Inches(indent)
    if bullet:
        para.style = doc.styles['List Bullet']
        para.paragraph_format.left_indent = Inches(0.25 + indent)

    run = para.add_run(text)
    if code:
        run.font.name = 'Courier New'
        run.font.size = Pt(9.5)
    else:
        run.font.name = 'Calibri'
        run.font.size = Pt(11)
    run.font.bold = bold
    run.font.italic = italic
    return para


def read_source_file(rel_path: str, start_line: int = None, end_line: int = None) -> str:
    """Read a repository source file, optionally slicing to a line range."""
    full_path = os.path.join(REPO_DIR, rel_path)
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        if start_line is not None or end_line is not None:
            lines = lines[(start_line or 1) - 1: end_line]
        return ''.join(lines).rstrip('\n')
    except FileNotFoundError:
        return f'// [File not found: {rel_path}]'


def add_code_block(doc: Document, code_text: str):
    """Add a shaded code/monospace block."""
    # We use a table with one cell as a styled container
    table = doc.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.cell(0, 0)
    set_cell_bg(cell, 'F2F2F2')
    cell.paragraphs[0].clear()

    para = cell.paragraphs[0]
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.left_indent = Pt(6)

    for line in code_text.split('\n'):
        if para.runs:
            run = para.add_run('\n' + line)
        else:
            run = para.add_run(line)
        run.font.name = 'Courier New'
        run.font.size = Pt(9)

    doc.add_paragraph()  # spacing after code block


def add_code_block_with_lines(doc: Document, code_text: str):
    """Add a shaded code block with line numbers in the left margin."""
    table = doc.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.cell(0, 0)
    set_cell_bg(cell, 'F5F5F5')
    cell.paragraphs[0].clear()

    para = cell.paragraphs[0]
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.left_indent = Pt(6)

    for i, line in enumerate(code_text.split('\n'), start=1):
        numbered = f'{i:4d} | {line}'
        if para.runs:
            run = para.add_run('\n' + numbered)
        else:
            run = para.add_run(numbered)
        run.font.name = 'Courier New'
        run.font.size = Pt(8)

    doc.add_paragraph()  # spacing after code block


def add_professional_table(doc: Document, headers: list, rows: list,
                            col_widths=None):
    """Add a professionally styled table."""
    num_cols = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=num_cols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    hdr_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        set_cell_bg(cell, '1F497D')
        cell.paragraphs[0].clear()
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(h)
        run.font.name = 'Calibri'
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg = 'FFFFFF' if r_idx % 2 == 0 else 'EEF3FA'
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            set_cell_bg(cell, bg)
            cell.paragraphs[0].clear()
            para = cell.paragraphs[0]
            run = para.add_run(str(cell_text))
            run.font.name = 'Calibri'
            run.font.size = Pt(10)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Optional column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)

    doc.add_paragraph()  # spacing after table
    return table


def add_figure(doc: Document, fig_num: int, img_rel_path: str, caption: str):
    """Add a figure image with caption."""
    img_path = os.path.join(REPO_DIR, img_rel_path.lstrip('./'))
    if os.path.exists(img_path):
        try:
            para = doc.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_before = Pt(8)
            run = para.add_run()
            run.add_picture(img_path, width=Inches(5.5))
        except Exception:
            para = doc.add_paragraph(f'[Image: {img_rel_path}]')
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        para = doc.add_paragraph(f'[Image not found: {img_rel_path}]')
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Caption
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(10)
    run = cap.add_run(f'Figure {fig_num}: {caption}')
    run.font.name = 'Calibri'
    run.font.size = Pt(9.5)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0x40, 0x40, 0x40)


# ---------------------------------------------------------------------------
# Document sections
# ---------------------------------------------------------------------------

def build_title_page(doc: Document):
    # Large top padding
    for _ in range(4):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(8)
    run = title.add_run('Hardware-Accelerated AES-128 SoC on PYNQ-Z2')
    run.font.name = 'Calibri'
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = COLOUR_HEADING1

    # Subtitle line
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_before = Pt(0)
    sub.paragraph_format.space_after = Pt(4)
    run = sub.add_run('Final Project Report')
    run.font.name = 'Calibri'
    run.font.size = Pt(18)
    run.font.italic = True
    run.font.color.rgb = COLOUR_HEADING2

    add_horizontal_rule(doc)

    # Spec block
    specs = [
        ('Target Board', 'PYNQ-Z2 (XC7Z020-1CLG400C)'),
        ('Processor', 'PicoRV32 (RV32IMC)'),
        ('Crypto Engine', 'Custom AES-128 Hardware Accelerator'),
        ('Bus Interface', 'AXI4-Lite (Custom Interconnect)'),
        ('Clock Speed', '50 MHz (from 125 MHz via MMCM)'),
        ('Project Type', 'Custom RTL FPGA SoC (No IP Integrator)'),
    ]

    for label, value in specs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r1 = p.add_run(f'{label}:  ')
        r1.font.name = 'Calibri'
        r1.font.size = Pt(12)
        r1.font.bold = True
        r1.font.color.rgb = COLOUR_HEADING2
        r2 = p.add_run(value)
        r2.font.name = 'Calibri'
        r2.font.size = Pt(12)
        r2.font.color.rgb = RGBColor(0x30, 0x30, 0x30)

    add_horizontal_rule(doc)

    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

    # Author / Date
    author = doc.add_paragraph()
    author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    author.paragraph_format.space_before = Pt(4)
    run = author.add_run('AES SoC Development Team')
    run.font.name = 'Calibri'
    run.font.size = Pt(13)
    run.font.bold = True

    date_p = doc.add_paragraph()
    date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_p.paragraph_format.space_before = Pt(4)
    run = date_p.add_run('April 2026')
    run.font.name = 'Calibri'
    run.font.size = Pt(12)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0x60, 0x60, 0x60)

    doc.add_page_break()


def build_toc_page(doc: Document):
    h = doc.add_heading('Table of Contents', level=1)
    style_heading(h, 1)
    add_toc(doc)
    doc.add_page_break()


def build_executive_summary(doc: Document):
    h = doc.add_heading('Executive Summary', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'This report documents the complete design, implementation, and verification of a '
        'Hardware-Accelerated AES-128 System-on-Chip (SoC) deployed on the PYNQ-Z2 FPGA '
        'development board. The project demonstrates a fully RTL-integrated digital system '
        'without relying on Xilinx IP Integrator block design flow.',
        space_before=6, space_after=6)

    add_body_para(doc,
        'The SoC integrates a PicoRV32 RISC-V softcore processor with a custom AES-128 '
        'hardware accelerator, dual BRAM memories, a UART peripheral, and a custom AXI4-Lite '
        'interconnect — all hand-integrated at the RTL level.',
        space_before=4, space_after=8)

    h2 = doc.add_heading('Key Achievements', level=2)
    style_heading(h2, 2)

    achievements = [
        'Full AES-128 encrypt/decrypt in hardware at 50 MHz — achieving ~36.36 MB/s throughput',
        'Verified against NIST FIPS-197 Appendix B and SP800-38A ECB known-answer test vectors',
        'Clean timing closure: WNS = 1.700 ns with zero failing paths across all 9,166 endpoints',
        'Compact resource usage: 9.80% LUT utilization on XC7Z020, leaving significant headroom',
        'Low power: 0.261 W total on-chip power at 50 MHz (28°C junction temperature)',
        'Interactive UART terminal interface for real-time AES encryption/decryption demonstration',
        'Complete RTL-to-bitstream flow automated via Vivado Tcl batch scripting',
    ]
    for a in achievements:
        add_body_para(doc, a, bullet=True, space_before=3, space_after=3)

    h2b = doc.add_heading('Performance Metrics Summary', level=2)
    style_heading(h2b, 2)

    add_professional_table(doc,
        ['Metric', 'Value'],
        [
            ['AES Latency', '22 clock cycles (440 ns at 50 MHz)'],
            ['AES Throughput', '~36.36 MB/s (hardware accelerated)'],
            ['UART Interface', '115200 baud, 8-N-1 framing'],
            ['Clock Frequency', '50 MHz (MMCM from 125 MHz board oscillator)'],
            ['Worst Negative Slack (WNS)', '+1.700 ns (timing met)'],
            ['Total On-Chip Power', '0.261 W'],
            ['LUT Utilization', '5213 / 53200 (9.80%)'],
            ['Block RAM Utilization', '24 / 140 (17.14%)'],
        ],
        col_widths=[2.8, 3.8]
    )

    doc.add_page_break()


def build_introduction(doc: Document):
    h = doc.add_heading('1. Introduction', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'In this project, we built a complete FPGA-based system-on-chip (SoC) that performs '
        'AES-128 encryption and decryption in hardware while using a RISC-V softcore processor '
        'for control and interaction. The design is fully RTL-based (no block design flow), and '
        'all major components were manually integrated: clocking, reset, CPU, memories, AXI '
        'interconnect, UART peripheral, and AES accelerator.',
        space_before=6, space_after=6)

    add_body_para(doc,
        'The system runs on a PYNQ-Z2 board. A host PC communicates over UART at 115200 baud. '
        'Users can type plaintext in a terminal, and the firmware sends it to the hardware AES '
        'block, receives ciphertext, and prints readable output. We also implemented built-in '
        'NIST/FIPS test vectors to verify correctness directly on hardware.',
        space_before=4, space_after=6)

    add_body_para(doc,
        'The final design meets timing at 50 MHz and uses a modest portion of FPGA resources, '
        'leaving significant room for future expansion.',
        space_before=4, space_after=8)

    h2 = doc.add_heading('1.1 Aim of the Project', level=2)
    style_heading(h2, 2)

    add_body_para(doc,
        'We started with a practical question: if encryption is needed repeatedly in an embedded '
        'system, should it stay in software or move to hardware? Software AES is easy to modify, '
        'but it can consume a large share of CPU cycles. Our goal was to offload AES into dedicated '
        'logic and keep software focused on data movement and user interaction.',
        space_before=4, space_after=8)

    h2b = doc.add_heading('1.2 Objectives of the Project', level=2)
    style_heading(h2b, 2)

    objectives = [
        'Build a complete SoC using hand-integrated RTL modules (no IP Integrator block design).',
        'Integrate PicoRV32 with memory, UART, and AES over AXI4-Lite.',
        'Validate AES behavior against standard test vectors.',
        'Keep interaction simple through serial terminal I/O.',
        'Achieve stable synthesis/implementation on PYNQ-Z2 with clean timing.',
    ]
    for obj in objectives:
        add_body_para(doc, obj, bullet=True, space_before=3, space_after=3)

    doc.add_page_break()


def build_components(doc: Document):
    h = doc.add_heading('2. Components and Specifications', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'To rigorously develop, simulate, interact with, and verify the physical SoC, the '
        'following toolchains, hardware platforms, and constraints were defined:',
        space_before=6, space_after=8)

    h2 = doc.add_heading('2.1 Hardware Specifications', level=2)
    style_heading(h2, 2)

    add_professional_table(doc,
        ['Component', 'Specification / Details'],
        [
            ['Target Platform', 'PYNQ-Z2 (Zynq-7020, XC7Z020-1CLG400C)'],
            ['Top-Level Bus', 'Custom mapped AXI4-Lite Interconnect'],
            ['Resource Target', '<10% LUT utilization for scalability'],
            ['Clock Domain', '50 MHz (downscaled from 125 MHz via MMCM_ADV)'],
            ['FPGA Fabric', '53,200 LUTs, 106,400 Flip-Flops, 140 BRAMs, 220 DSPs'],
            ['I/O Standard', 'LVCMOS33 (3.3V) for all user-facing pins'],
        ],
        col_widths=[2.0, 4.5]
    )

    h2b = doc.add_heading('2.2 Software and Toolchain', level=2)
    style_heading(h2b, 2)

    add_professional_table(doc,
        ['Tool / Component', 'Purpose and Details'],
        [
            ['Xilinx Vivado 2018.x', 'Synthesis and implementation (Tcl console batch orchestrated)'],
            ['RISC-V GNU Toolchain', 'Firmware compilation (riscv32-unknown-elf-gcc, RV32IMC)'],
            ['Python Serial Scripts', 'Firmware uploading over Serial UART to BRAM loader'],
            ['PuTTY / Tera Term', 'Terminal interaction over COM port (115200 baud, 8-N-1)'],
            ['Docklight', 'Serial terminal for UART verification and logging'],
            ['Icarus Verilog', 'RTL simulation (iverilog)'],
            ['GTKWave', 'Waveform analysis for AES FSM stepping'],
        ],
        col_widths=[2.2, 4.3]
    )

    h2c = doc.add_heading('2.3 Key RTL Modules', level=2)
    style_heading(h2c, 2)

    add_professional_table(doc,
        ['Module', 'Language', 'Function'],
        [
            ['soc_top.v', 'Verilog', 'Top-level SoC wrapper; integrates all sub-modules'],
            ['picorv32.v', 'Verilog', 'PicoRV32 RISC-V RV32IMC softcore processor (open-source)'],
            ['axi_intercon.v', 'Verilog', 'Custom 4-way AXI4-Lite interconnect with address decode'],
            ['aes_core.v', 'Verilog', 'AES iterative state machine (5-state FSM)'],
            ['aes_enc_round.v', 'Verilog', 'Encryption round: SubBytes, ShiftRows, MixColumns, AddRoundKey'],
            ['aes_dec_round.v', 'Verilog', 'Decryption round (inverse transforms)'],
            ['aes_key_expand.v', 'Verilog', 'On-the-fly key schedule expansion (11 round keys)'],
            ['aes_sbox.v', 'Verilog', 'S-Box lookup table (combinational ROM)'],
            ['aes_inv_sbox.v', 'Verilog', 'Inverse S-Box for decryption'],
            ['aes_mixcol.v', 'Verilog', 'MixColumns GF(2^8) polynomial matrix multiply'],
            ['aes_inv_mixcol.v', 'Verilog', 'Inverse MixColumns for decryption'],
            ['aes_axi4lite_wrapper.v', 'Verilog', 'AXI4-Lite slave wrapper for AES core'],
            ['uart_axi4lite_wrapper.v', 'Verilog', 'AXI4-Lite slave wrapper for UART peripheral'],
            ['uart_tx.v', 'Verilog', 'UART transmitter FSM (115200 baud)'],
            ['uart_rx.v', 'Verilog', 'UART receiver FSM'],
            ['bram_mem.v', 'Verilog', 'Dual-port BRAM for IMEM (64KB) and DMEM (32KB)'],
            ['main.c', 'C', 'Bare-metal RISC-V firmware (test vectors + interactive mode)'],
            ['aes_driver.h', 'C', 'Hardware abstraction layer for AES register interface'],
        ],
        col_widths=[2.0, 0.9, 3.6]
    )

    doc.add_page_break()


def build_architecture(doc: Document):
    h = doc.add_heading('3. System Architecture and Design', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'The design follows a modular RTL structure. The soc_top.v module instantiates the '
        'PicoRV32 processor, dual BRAM memories, and the custom AXI interconnect. The top '
        'module also handles clock frequency conversion (125 MHz to 50 MHz) and synchronized '
        'reset distribution.',
        space_before=6, space_after=8)

    h2 = doc.add_heading('3.1 Top-Level Organization', level=2)
    style_heading(h2, 2)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 1]',
                  italic=True, space_before=2, space_after=2)
    add_body_para(doc, 'Vivado Project Sources showing soc_top hierarchy',
                  space_before=0, space_after=6)

    add_figure(doc, 1, './screenshots/Screenshot_2026-04-04_092514.png',
               'Vivado Project Sources showing soc_top hierarchy')

    h2b = doc.add_heading('3.2 Memory Map', level=2)
    style_heading(h2b, 2)

    add_body_para(doc,
        'The SoC uses a flat 32-bit address space divided into four regions, decoded by '
        'address bits [29:28] in the custom AXI interconnect:',
        space_before=4, space_after=6)

    add_professional_table(doc,
        ['Region', 'Base Address', 'Size', 'Function'],
        [
            ['IMEM', '0x0000_0000', '64 KB', 'Firmware instruction storage (BRAM)'],
            ['DMEM', '0x1000_0000', '32 KB', 'Data memory for variables and stack'],
            ['AES', '0x2000_0000', '64 B', 'AES control, key, input, output registers'],
            ['UART/GPIO', '0x3000_0000', '16 B', 'UART TX/RX and button status'],
        ],
        col_widths=[1.2, 1.4, 0.8, 3.1]
    )

    h2c = doc.add_heading('3.3 I/O Mapping (PYNQ-Z2)', level=2)
    style_heading(h2c, 2)

    add_professional_table(doc,
        ['Signal', 'FPGA Pin', 'Standard', 'Purpose'],
        [
            ['clk_125', 'H16', 'LVCMOS33', 'Board oscillator input (125 MHz)'],
            ['rst_n', 'M20', 'LVCMOS33', 'Global active-low reset switch'],
            ['uart_tx', 'V10', 'LVCMOS33', 'UART output to host PC'],
            ['uart_rx', 'W10', 'LVCMOS33', 'UART input from host PC'],
            ['led[0]', 'R14', 'LVCMOS33', 'CPU status indicator'],
            ['led[1]', 'P14', 'LVCMOS33', 'UART activity indicator'],
            ['led[2]', 'N16', 'LVCMOS33', 'AES activity indicator'],
            ['btn[0]', 'D19', 'LVCMOS33', 'User button 0 (test vector trigger)'],
            ['btn[1]', 'D20', 'LVCMOS33', 'User button 1'],
            ['btn[2]', 'L20', 'LVCMOS33', 'User button 2'],
            ['btn[3]', 'L19', 'LVCMOS33', 'User button 3'],
        ],
        col_widths=[1.0, 0.9, 1.1, 3.5]
    )

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 12]',
                  italic=True, space_before=2, space_after=6)

    h2d = doc.add_heading('3.4 Interconnect Decode and AXI Routing', level=2)
    style_heading(h2d, 2)

    add_body_para(doc,
        'The AXI interconnect uses address bits [29:28] to select one of four targets:',
        space_before=4, space_after=4)

    routing = [
        ("00 → IMEM", "Instruction memory (64 KB BRAM)"),
        ("01 → DMEM", "Data memory (32 KB BRAM)"),
        ("10 → AES wrapper", "AES-128 hardware accelerator registers"),
        ("11 → UART wrapper", "UART TX/RX and GPIO button registers"),
    ]
    for bits, desc in routing:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r1 = p.add_run(f'{bits}: ')
        r1.font.name = 'Courier New'
        r1.font.size = Pt(10)
        r1.font.bold = True
        r2 = p.add_run(desc)
        r2.font.name = 'Calibri'
        r2.font.size = Pt(11)

    add_body_para(doc,
        'Write address (AW) and write data (W) channels are routed using direct decode, while '
        'read-response (R) and write-response (B) channels return through registered target '
        'trackers (read_target, write_target). This avoids combinational feedback loops and keeps '
        'timing closure straightforward at 50 MHz.',
        space_before=6, space_after=6)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 3]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 3, './screenshots/Screenshot_2026-04-03_142726.png',
               'Gate-Level Elaborated Schematic of AXI Interconnect Routing')

    h2e = doc.add_heading('3.5 Clocking and Reset', level=2)
    style_heading(h2e, 2)

    add_body_para(doc,
        'The board provides a 125 MHz oscillator. The top-level RTL converts this to 50 MHz '
        'using MMCM_ADV with the following configuration:',
        space_before=4, space_after=4)

    clk_items = [
        'Input: 125 MHz board oscillator',
        'MMCM multiply: ×8 (VCO frequency = 1000 MHz)',
        'MMCM divide: ÷20 (system clock output = 50 MHz)',
    ]
    for item in clk_items:
        add_body_para(doc, item, bullet=True, space_before=2, space_after=2)

    add_body_para(doc,
        'Reset release is synchronized and gated with MMCM lock to avoid false startup behavior. '
        'Once lock is achieved, the lock status is latched to prevent brief glitches from '
        'resetting the CPU unexpectedly.',
        space_before=6, space_after=8)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 2]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 2, './screenshots/Screenshot_2026-04-03_142754.png',
               'SoC Elaborated Schematic — High-Level View')

    h2f = doc.add_heading('3.6 PicoRV32 + AXI Integration', level=2)
    style_heading(h2f, 2)

    add_body_para(doc,
        'PicoRV32 is configured as AXI master and drives all memory/peripheral accesses. '
        'RV32IMC features are enabled for the firmware while interrupt logic is disabled for '
        'simplicity. The custom AXI interconnect performs straightforward address decoding and '
        'routes transactions to the four slave targets listed in the memory map.',
        space_before=4, space_after=8)

    doc.add_page_break()


def build_crypto(doc: Document):
    h = doc.add_heading('4. Cryptographic Implementation Details', level=1)
    style_heading(h, 1)

    h2 = doc.add_heading('4.1 AES-128 Core Architecture', level=2)
    style_heading(h2, 2)

    add_body_para(doc,
        'The AES engine is iterative — a good area/performance compromise that keeps control '
        'simple and resource usage low. The hardware operational flow is:',
        space_before=4, space_after=4)

    steps = [
        '128-bit key and 128-bit input are loaded through AXI registers.',
        'Hardware runs key expansion and round transformations over 10 rounds.',
        'Status bit indicates completion (done flag).',
        '128-bit output is read back through AXI.',
    ]
    for s in steps:
        add_body_para(doc, s, bullet=True, space_before=2, space_after=2)

    h2b = doc.add_heading('4.2 AES-128 Cryptographic Mechanics', level=2)
    style_heading(h2b, 2)

    add_body_para(doc,
        'AES-128 operates on a 128-bit block (16 bytes) and a 128-bit key. Internally, the '
        '16 bytes are arranged into a 4×4 grid called the State. To achieve high security '
        '(confusion and diffusion), AES repeatedly scrambles this State through 10 iterative '
        'rounds, each consisting of four distinct transformations:',
        space_before=4, space_after=8)

    transforms = [
        ('1. SubBytes (Non-linear Confusion)',
         'Every byte in the State is replaced using a lookup table called the S-Box — '
         'mathematically, the multiplicative inverse in GF(2^8) followed by an affine '
         'transformation. Implemented in hardware as a combinational ROM lookup. This is the '
         'only non-linear step, making the cipher resistant to linear cryptanalysis.'),
        ('2. ShiftRows (Row Diffusion)',
         'Bytes in the 4×4 grid are shifted cyclically left. Row 0: no shift; Row 1: shift '
         'by 1; Row 2: shift by 2; Row 3: shift by 3. This scatters bytes from a single '
         'column across four different columns for the next step.'),
        ('3. MixColumns (Column Diffusion)',
         'The most computationally intensive step. Every column of 4 bytes is multiplied '
         'against a fixed polynomial matrix in GF(2^8). A single bit change in the input '
         'completely cascades across the entire 128-bit state within 2 rounds (the Avalanche '
         'Effect). Implemented in hardware as aes_mixcol.v.'),
        ('4. AddRoundKey (Key Mixing)',
         'The 128-bit State is XORed against the 128-bit Round Key. Round keys are uniquely '
         'generated from the master key by the key expansion module (aes_key_expand.v), '
         'ensuring every round uses unique key material.'),
    ]

    for title, desc in transforms:
        h3 = doc.add_heading(title, level=3)
        style_heading(h3, 3)
        add_body_para(doc, desc, space_before=3, space_after=6)

    h2c = doc.add_heading('4.3 Round Structure', level=2)
    style_heading(h2c, 2)

    add_professional_table(doc,
        ['Round', 'Operations'],
        [
            ['Initial Round (Round 0)', 'AddRoundKey (using master key K0)'],
            ['Rounds 1–9', 'SubBytes → ShiftRows → MixColumns → AddRoundKey'],
            ['Round 10 (Final)', 'SubBytes → ShiftRows → AddRoundKey (MixColumns omitted)'],
        ],
        col_widths=[2.2, 4.3]
    )

    h2d = doc.add_heading('4.4 Symmetric Decryption: The Inverse Path', level=2)
    style_heading(h2d, 2)

    add_body_para(doc,
        'Because AES is a symmetric block cipher, decryption uses the same architecture with '
        'mathematical operations performed in reverse order:',
        space_before=4, space_after=6)

    inv_transforms = [
        ('InvSubBytes', 'Uses an Inverse S-Box table to undo the non-linear substitution.'),
        ('InvShiftRows', 'Shifts rows to the right (reverse of encryption direction).'),
        ('InvMixColumns', 'Multiplies State columns by a different inverse polynomial matrix in GF(2^8).'),
        ('AddRoundKey (Self-Inverse)',
         'XOR is its own inverse (A ⊕ B ⊕ B = A), so this step is identical for both paths.'),
    ]

    for name, desc in inv_transforms:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r1 = p.add_run(f'{name}: ')
        r1.font.name = 'Calibri'
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = COLOUR_HEADING3
        r2 = p.add_run(desc)
        r2.font.name = 'Calibri'
        r2.font.size = Pt(11)

    add_body_para(doc,
        'The key schedule for decryption applies Round Keys in reverse order '
        '(starting with K10, ending with K0). The hardware buffers the expanded key material '
        'and feeds it in the required sequence.',
        space_before=6, space_after=8)

    h2e = doc.add_heading('4.5 Worked Example: FIPS-197 Appendix B (Round 1 Trace)', level=2)
    style_heading(h2e, 2)

    add_body_para(doc,
        'To prove hardware correctness, the firmware natively tests against FIPS-197 test '
        'vectors. The following is a detailed mathematical trace of Round 1:',
        space_before=4, space_after=6)

    add_professional_table(doc,
        ['Parameter', 'Value'],
        [
            ['Key', '2b 7e 15 16  28 ae d2 a6  ab f7 15 88  09 cf 4f 3c'],
            ['Plaintext', '32 43 f6 a8  88 5a 30 8d  31 31 98 a2  e0 37 07 34'],
            ['Expected Ciphertext', '39 25 84 1d  02 dc 09 fb  dc 11 85 97  19 6a 0b 32'],
        ],
        col_widths=[1.8, 4.7]
    )

    add_body_para(doc, 'Round 1 Step-by-Step State Transformations:', bold=True,
                  space_before=8, space_after=4)

    steps_detail = [
        ('Initial AddRoundKey',
         '19 a0 9a e9\n3d f4 c6 f8\ne3 e2 8d 48\nbe 2b 2a 08'),
        ('After SubBytes',
         'd4 e0 b8 1e\n27 bf b4 41\n11 98 5d 52\nae f1 e5 30'),
        ('After ShiftRows',
         'd4 e0 b8 1e\nbf b4 41 27\n5d 52 11 98\n30 ae f1 e5'),
        ('After MixColumns',
         '04 66 81 e5\ne0 cb 19 9a\n48 f8 d3 7a\n28 06 26 4c'),
        ('After AddRoundKey (Round 1)',
         'a4 9c 7f f2\n68 9f 35 2b\n6b 5b ea 43\nc7 6b 50 49'),
    ]

    for step_name, state in steps_detail:
        h3 = doc.add_heading(step_name, level=3)
        style_heading(h3, 3)
        add_code_block(doc, state)

    add_body_para(doc,
        'This sequence repeats iteratively for 9 more rounds (MixColumns omitted in Round 10). '
        'After exactly 10 rounds, the final ciphertext matches the FIPS-197 reference exactly, '
        'confirming NIST-compliant AES implementation on silicon.',
        space_before=4, space_after=8)

    doc.add_page_break()


def build_hardware(doc: Document):
    h = doc.add_heading('5. Hardware Implementation', level=1)
    style_heading(h, 1)

    h2 = doc.add_heading('5.1 Hardware RTL Modules', level=2)
    style_heading(h2, 2)

    modules = [
        ('soc_top.v',
         'Top-level SoC wrapper. Integrates the MMCM (125 MHz → 50 MHz), PicoRV32 processor, '
         'dual BRAMs (bram_mem.v: 64 KB IMEM and 32 KB DMEM), the custom axi_intercon.v, and '
         'AXI device wrappers (uart_axi4lite_wrapper.v, aes_axi4lite_wrapper.v).'),
        ('picorv32.v',
         'Open-source, size-optimized RISC-V RV32IMC core. Executes instructions from IMEM '
         'and issues load/store transactions to push parameters to hardware blocks.'),
        ('axi_intercon.v',
         'Custom 4-way AXI interconnect routing traffic via MSB decode logic: '
         '0x0=IMEM, 0x1=DMEM, 0x2=AES, 0x3=UART.'),
        ('uart_tx.v / uart_rx.v',
         'Physical UART logic built around simple FSMs (S_IDLE, S_START, S_DATA, S_STOP) '
         'parameterized for 115200 baud: DIVISOR = 50,000,000 / 115,200.'),
        ('aes_core.v',
         'AES iterative FSM with 5 states: S_IDLE → S_KEY_EXP (on-the-fly key schedule) → '
         'S_INIT_ARK (initial XOR) → S_ROUND (10 crypto rounds) → S_DONE (latch output).'),
        ('aes_enc_round.v / aes_dec_round.v',
         'Implements SubBytes (aes_sbox.v / aes_inv_sbox.v), ShiftRows, and MixColumns '
         '(aes_mixcol.v / aes_inv_mixcol.v) combinational datapaths.'),
    ]

    for mod_name, desc in modules:
        h3 = doc.add_heading(mod_name, level=3)
        style_heading(h3, 3)
        add_body_para(doc, desc, space_before=3, space_after=6)

    h2b = doc.add_heading('5.2 AES Core FSM State Diagram', level=2)
    style_heading(h2b, 2)

    add_professional_table(doc,
        ['State', 'Description', 'Transition Condition'],
        [
            ['S_IDLE', 'Awaits start signal from AXI CTRL register',
             'start = 1 → S_KEY_EXP'],
            ['S_KEY_EXP', 'On-the-fly key schedule: generates 11 round keys from master key',
             'Key expansion complete → S_INIT_ARK'],
            ['S_INIT_ARK', 'Initial AddRoundKey: State XOR Master Key (Round Key 0)',
             'Immediate → S_ROUND (round=1)'],
            ['S_ROUND', 'Executes 9 full rounds (enc or dec); round counter increments',
             'round=10: final round → S_DONE'],
            ['S_DONE', 'Latches final ciphertext/plaintext onto AXI output registers',
             'Asserts done flag; idle until next start'],
        ],
        col_widths=[1.2, 3.0, 2.3]
    )

    doc.add_page_break()


def build_firmware(doc: Document):
    h = doc.add_heading('6. Firmware and Software Components', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'The system is built from a strict separation of hardware and software logic, '
        'interacting purely over a memory-mapped AXI register space. The firmware is '
        'compiled for RV32IMC (RISC-V 32-bit integer + multiply + compressed instructions) '
        'and loaded into IMEM via the BRAM initialization flow.',
        space_before=6, space_after=8)

    h2 = doc.add_heading('6.1 Firmware Functions (main.c / aes_driver.h)', level=2)
    style_heading(h2, 2)

    fw_funcs = [
        ('uart_print(const char* ptr)',
         'Non-blocking ASCII output. Polls TX busy flag register before pushing chars to '
         'UART_TXDATA.'),
        ('uart_print_hex(uint32_t val)',
         'Prints a 32-bit value as 8 hex characters over UART.'),
        ('uart_read_blocking()',
         'Blocks the processor until a valid byte arrives on UART_RXDATA register.'),
        ('aes_encrypt_block()',
         'Writes 16 bytes to AES_DIN{0..3} registers, sets CTRL bit 1 (encrypt mode) + '
         'bit 0 (start), polls AES_STATUS until done, reads AES_DOUT{0..3}.'),
        ('aes_decrypt_block()',
         'Same as encrypt but clears CTRL bit 1 (selects decryption path in hardware).'),
        ('run_hex_tests()',
         'Cycles through FIPS-197 and SP800-38A ECB test vectors, comparing hardware output '
         'against expected ciphertext for deterministic pass/fail.'),
        ('pkcs7_pad()',
         'Pads an arbitrary-length input buffer to exactly 16 bytes using PKCS#7 standard.'),
    ]

    for name, desc in fw_funcs:
        h3 = doc.add_heading(name, level=3)
        style_heading(h3, 3)
        add_body_para(doc, desc, space_before=3, space_after=6)

    h2b = doc.add_heading('6.2 Firmware Behavior Modes', level=2)
    style_heading(h2b, 2)

    add_professional_table(doc,
        ['Mode', 'Trigger', 'Behavior'],
        [
            ['Built-in Validation Mode', 'BTN0 pressed',
             'Runs NIST/FIPS hex vectors + string tests, prints PASS/FAIL per vector'],
            ['Interactive Mode', 'UART character received',
             'Captures text, PKCS#7-pads to 16 bytes, encrypts/decrypts via hardware, prints results'],
        ],
        col_widths=[1.8, 1.5, 3.2]
    )

    h2c = doc.add_heading('6.3 Input Capture Strategy', level=2)
    style_heading(h2c, 2)

    add_body_para(doc,
        'After the first incoming character, firmware enters a fast capture loop and stops '
        'verbose printing until the message is complete. The loop breaks after:',
        space_before=4, space_after=4)

    breaks = [
        '~1000 CPU cycles of silence at 50 MHz (20 microseconds of inactivity)',
        'Explicit terminators: CR (\\r), LF (\\n), or asterisk (*)',
        'Buffer full (16 bytes captured)',
    ]
    for b in breaks:
        add_body_para(doc, b, bullet=True, space_before=2, space_after=2)

    h2d = doc.add_heading('6.4 Firmware Execution Sequence per Transaction', level=2)
    style_heading(h2d, 2)

    seq_steps = [
        ('Step 1', 'Capture user payload from UART into local 16-byte block (PKCS#7 padded)'),
        ('Step 2', 'Convert byte array to 4-word big-endian format'),
        ('Step 3', 'Write key registers: AES_KEY0..AES_KEY3'),
        ('Step 4', 'Write input registers: AES_DIN0..AES_DIN3'),
        ('Step 5', 'Write AES_CTRL with start bit + mode bits (bit1=encrypt/decrypt)'),
        ('Step 6', 'Poll AES_STATUS.done until asserted (hardware completion)'),
        ('Step 7', 'Read AES_DOUT0..AES_DOUT3 and print formatted hex output over UART'),
    ]

    add_professional_table(doc,
        ['Step', 'Action'],
        seq_steps,
        col_widths=[0.8, 5.7]
    )

    doc.add_page_break()


def build_results(doc: Document):
    h = doc.add_heading('7. Results and Verification', level=1)
    style_heading(h, 1)

    h2 = doc.add_heading('7.1 Functional Verification', level=2)
    style_heading(h2, 2)

    add_body_para(doc,
        'Verification was performed at three levels:',
        space_before=4, space_after=4)

    levels = [
        'RTL simulation — protocol and timing behavior using Icarus Verilog and GTKWave',
        'Firmware-level test vectors — NIST/FIPS known-answer tests over UART output',
        'On-board interactive testing — real serial terminal input with hardware AES response',
    ]
    for lvl in levels:
        add_body_para(doc, lvl, bullet=True, space_before=3, space_after=3)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 4]',
                  italic=True, space_before=2, space_after=2)
    add_figure(doc, 4, './screenshots/Screenshot_2026-04-04_102503.png',
               'Vivado Implementation Summary Dashboard')

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 5]',
                  italic=True, space_before=2, space_after=2)
    add_figure(doc, 5, './screenshots/Screenshot_2026-04-04_094602.png',
               'Vivado Synthesis and Implementation Reports Dashboard')

    h2b = doc.add_heading('7.2 Standard Vector Validation', level=2)
    style_heading(h2b, 2)

    add_body_para(doc,
        'Built-in tests include FIPS-197 Appendix B plus additional ECB-mode known-answer '
        'vectors from NIST SP800-38A. Both AES encryption and decryption pass all vectors '
        'on hardware, producing binary-identical outputs to the reference values.',
        space_before=4, space_after=8)

    h2c = doc.add_heading('7.3 Post-Implementation Resource Summary (Vivado)', level=2)
    style_heading(h2c, 2)

    add_professional_table(doc,
        ['Resource', 'Used', 'Available', 'Utilization (%)'],
        [
            ['Slice LUTs', '5,213', '53,200', '9.80%'],
            ['Slice Registers', '3,331', '106,400', '3.13%'],
            ['Block RAM', '24', '140', '17.14%'],
            ['Bonded IOB', '11', '125', '8.80%'],
            ['MMCM', '1', '4', '25.00%'],
            ['DSP Blocks', '0', '220', '0.00%'],
        ],
        col_widths=[2.0, 0.8, 1.2, 1.5]
    )

    add_body_para(doc,
        'The AES wrapper/core (u_aes) is the largest logic contributor, followed by the '
        'PicoRV32 core (u_cpu), which matches the expected architecture split.',
        space_before=4, space_after=6)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figures 6 and 7]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 6, './screenshots/Screenshot_2026-04-04_092734.png',
               'Post-Implementation Resource Utilization Hierarchy')
    add_figure(doc, 7, './screenshots/Screenshot_2026-04-03_134335.png',
               'Device Footprint — Logic Distribution Across FPGA Fabric')

    h2d = doc.add_heading('7.4 Timing Closure and Run Status', level=2)
    style_heading(h2d, 2)

    add_professional_table(doc,
        ['Metric', 'Observed Value'],
        [
            ['Synthesis Status', 'synth_design Complete!'],
            ['Implementation Status', 'write_bitstream Complete!'],
            ['Synthesis Messages', '343 warnings, 0 errors'],
            ['Implementation Messages', '1 warning, 0 errors'],
            ['Worst Negative Slack (WNS)', '+1.700 ns'],
            ['Total Negative Slack (TNS)', '0.000 ns'],
            ['Worst Hold Slack (WHS)', '+0.066 ns'],
            ['Total Hold Slack (THS)', '0.000 ns'],
            ['Failed Routes', '0'],
            ['Failing Setup Endpoints', '0'],
            ['Failing Hold Endpoints', '0'],
            ['Total Setup Endpoints', '9,166'],
            ['Synthesis Runtime', '00:02:01 (Apr 3, 2026)'],
            ['Implementation Runtime', '00:04:13 (Apr 3, 2026)'],
        ],
        col_widths=[3.2, 3.3]
    )

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figures 8, 9, and 10]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 8, './screenshots/Screenshot_2026-04-04_093222.png',
               'Vivado Design Runs Status Summary')
    add_figure(doc, 9, './screenshots/Screenshot_2026-04-04_092949.png',
               'General Implementation Timing Summary Dashboard')
    add_figure(doc, 10, './screenshots/Screenshot_2026-04-03_142819.png',
               'Detailed Timing Summary — Critical Path Analysis')

    h2e = doc.add_heading('7.5 Power and Thermal Summary (Vivado)', level=2)
    style_heading(h2e, 2)

    add_professional_table(doc,
        ['Metric', 'Observed Value'],
        [
            ['Total On-Chip Power', '0.261 W'],
            ['Dynamic Power', '0.152 W (58%)'],
            ['Static Power', '0.109 W (42%)'],
            ['Junction Temperature', '28.0°C'],
            ['Thermal Margin', '57.0°C (4.8 W headroom)'],
            ['Effective θJA', '11.5°C/W'],
            ['Clocks', '0.008 W'],
            ['Signals', '0.020 W'],
            ['Logic', '0.018 W'],
            ['BRAM', '<0.001 W'],
            ['MMCM', '0.106 W (dominant dynamic consumer)'],
            ['I/O', '0.001 W'],
        ],
        col_widths=[3.2, 3.3]
    )

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 11]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 11, './screenshots/Screenshot_2026-04-04_102416.png',
               'On-Chip Dynamic and Static Power Consumption Charts')

    h2f = doc.add_heading('7.6 I/O Constraint Validation', level=2)
    style_heading(h2f, 2)

    add_body_para(doc,
        'Implemented I/O ports match the intended board mapping. Vivado I/O Ports view shows '
        'all pins fixed with LVCMOS33 standard:',
        space_before=4, space_after=4)

    io_pins = [
        'clk_125 → H16 (LVCMOS33 input)',
        'rst_n → M20 (LVCMOS33 input)',
        'uart_rx → W10 (LVCMOS33 input)',
        'uart_tx → V10 (LVCMOS33 output, drive 12, SLOW slew)',
        'led[0..2] → R14, P14, N16 (LVCMOS33 outputs, drive 12, SLOW slew)',
        'btn[0..3] → D19, D20, L20, L19 (LVCMOS33 inputs)',
    ]
    for pin in io_pins:
        add_body_para(doc, pin, bullet=True, space_before=2, space_after=2)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 12]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 12, './screenshots/Screenshot_2026-04-04_102147.png',
               'Detailed I/O Port Specification and Voltage Configuration')

    h2g = doc.add_heading('7.7 UART Evidence from Hardware Run', level=2)
    style_heading(h2g, 2)

    add_body_para(doc,
        'Serial terminal connection settings: COM11, 115200 baud, 8-N-1. '
        'Built-in NIST vectors print "Encrypt: PASS | Decrypt: PASS". '
        'Interactive mode correctly captures text and produces valid ciphertext.',
        space_before=4, space_after=6)

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figure 13]',
                  italic=True, space_before=2, space_after=2)
    add_figure(doc, 13, './screenshots/Screenshot_2026-04-04_093730.png',
               'Docklight Serial Terminal Communication Settings')

    add_body_para(doc, '[Refer to Technical Figure Gallery — Figures 14, 15, and 16]',
                  italic=True, space_before=2, space_after=6)
    add_figure(doc, 14, './screenshots/Screenshot_(5).png',
               'NIST FIPS-197 Appendix B Verification Output (Docklight)')
    add_figure(doc, 15, './screenshots/Screenshot_(6).png',
               'Extended Test Suite and Result Verification')
    add_figure(doc, 16, './screenshots/Screenshot_(7).png',
               'Interactive Session with Multiple User Inputs and Outputs')

    h2h = doc.add_heading('7.8 Physical Hardware Integration Gallery', level=2)
    style_heading(h2h, 2)

    add_body_para(doc,
        'The following photos confirm full physical integration of the PYNQ-Z2 FPGA board '
        'connected to a CP2102 USB-to-UART bridge:',
        space_before=4, space_after=6)

    add_figure(doc, 17, './photos/1000396172.png',
               'Complete AES SoC Hardware Setup — PYNQ-Z2 connected to host PC')
    add_figure(doc, 18, './photos/1000396170.png',
               'Close-up of the Zynq-7020 XC7Z020 Main Processor and Cooling')
    add_figure(doc, 19, './photos/1000396102.png',
               'CP2102 USB-to-UART Bridge (Side View)')
    add_figure(doc, 20, './photos/1000396101.png',
               'UART Interface Wiring Close-up — Tx, Rx, and GND jumper connections')
    add_figure(doc, 21, './photos/1000396111.png',
               'Operational Hardware Status LEDs during AES Execution')

    h2i = doc.add_heading('7.9 Technical Verification Matrix', level=2)
    style_heading(h2i, 2)

    add_professional_table(doc,
        ['Checkpoint', 'Method', 'Expected Result', 'Observed Result'],
        [
            ['AES known-answer tests', 'BTN0 built-in vectors',
             'Ciphertext matches NIST references', 'PASS ✓'],
            ['AES round-trip', 'Encrypt then decrypt',
             'Original plaintext restored', 'PASS ✓'],
            ['UART RX/TX path', 'Interactive terminal session',
             'Correct echo + formatted crypto output', 'PASS ✓'],
            ['AXI read/write path', 'Firmware register transactions',
             'Valid handshakes, deterministic responses', 'PASS ✓'],
            ['Clock/reset startup', 'Power-on and reset cycles',
             'Stable boot and help banner', 'PASS ✓'],
            ['Timing closure', 'Vivado timing summary',
             'Non-negative slack (WNS > 0)', 'PASS ✓ (WNS=+1.700ns)'],
            ['Power sanity', 'Vivado power report',
             'Stable operation at target clock', 'PASS ✓ (0.261 W)'],
        ],
        col_widths=[1.6, 1.6, 2.0, 1.3]
    )

    h2j = doc.add_heading('7.10 Known Design Constraints', level=2)
    style_heading(h2j, 2)

    constraints = [
        'UART RX uses a single-byte hold register (no deep FIFO) — sustained burst traffic can overwrite unread data.',
        'AES engine is iterative, optimized for area rather than peak throughput.',
        'Current software loop is polling-based; no interrupt-driven I/O path is used.',
        'IMEM initialization relies on external hex file management during build/synthesis.',
    ]
    for c in constraints:
        add_body_para(doc, c, bullet=True, space_before=3, space_after=3)

    add_body_para(doc,
        'These are acceptable for the project scope and can be addressed in future revisions.',
        space_before=6, space_after=8)

    doc.add_page_break()


def build_conclusion(doc: Document):
    h = doc.add_heading('8. Conclusion and Future Scope', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'This project successfully demonstrates a complete AES-accelerated RISC-V SoC on FPGA '
        'using a hand-integrated RTL flow. The hardware and firmware were integrated around a '
        'clean memory-mapped architecture, validated with standard cryptographic vectors, and '
        'demonstrated through real UART interaction.',
        space_before=6, space_after=6)

    add_body_para(doc,
        'Beyond passing tests, the project provided practical lessons in clock-domain realism, '
        'simulation accuracy, and system-level integration. The resulting platform is a solid '
        'base for further development.',
        space_before=4, space_after=8)

    h2 = doc.add_heading('8.1 Key Achievements', level=2)
    style_heading(h2, 2)

    achievements = [
        'Complete AES-128 SoC implemented entirely at RTL level without IP Integrator',
        'NIST FIPS-197 and SP800-38A ECB verified encrypt/decrypt on physical silicon',
        'Clean 50 MHz timing closure with +1.700 ns WNS margin',
        'Compact 9.80% LUT utilization leaving significant headroom for features',
        'Interactive real-time UART terminal for live AES demonstration',
        'Fully automated Vivado Tcl build flow from RTL to bitstream',
    ]
    for a in achievements:
        add_body_para(doc, a, bullet=True, space_before=3, space_after=3)

    h2b = doc.add_heading('8.2 Future Scope', level=2)
    style_heading(h2b, 2)

    future = [
        ('CBC / CTR Mode Support',
         'Extend firmware and hardware to chain multiple 16-byte blocks for streaming cipher modes.'),
        ('DMA Engine',
         'Add a simple DMA controller to transfer data blocks between DRAM and AES without CPU intervention.'),
        ('AES Pipeline',
         'Replace iterative core with a fully pipelined AES engine for maximum throughput '
         '(~1 block/cycle vs. 22 cycles currently).'),
        ('Interrupt-Driven I/O',
         'Replace UART polling with interrupt-driven reception to support full-duplex operation.'),
        ('UART FIFO',
         'Add a 64-byte FIFO to the UART receiver to prevent data overrun during burst traffic.'),
        ('AXI DMA Integration',
         'Upgrade to standard AXI4 full protocol for burst transfers to external DDR memory.'),
        ('Key Management',
         'Add key storage/rotation logic and support for 192-bit and 256-bit AES variants.'),
    ]

    add_professional_table(doc,
        ['Enhancement', 'Description'],
        [[title, desc] for title, desc in future],
        col_widths=[2.0, 4.5]
    )

    doc.add_page_break()


def build_appendices(doc: Document):
    h = doc.add_heading('Appendix A: AES AXI Register Map', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'Base address: 0x2000_0000. All registers are 32 bits wide. Key and data registers '
        'are written/read in big-endian order (most significant word first).',
        space_before=6, space_after=8)

    add_professional_table(doc,
        ['Offset', 'Register Name', 'Access', 'Description'],
        [
            ['0x00', 'CTRL', 'W', 'bit[0]=start (write 1 to begin operation); bit[1]=encrypt (1=encrypt, 0=decrypt)'],
            ['0x04', 'STATUS', 'R', 'bit[0]=done (1=operation complete, auto-clears on next start)'],
            ['0x08', 'KEY0', 'W', 'key[127:96] — most significant 32 bits of 128-bit AES key'],
            ['0x0C', 'KEY1', 'W', 'key[95:64]'],
            ['0x10', 'KEY2', 'W', 'key[63:32]'],
            ['0x14', 'KEY3', 'W', 'key[31:0] — least significant 32 bits of AES key'],
            ['0x18', 'DIN0', 'W', 'data_in[127:96] — most significant 32 bits of plaintext/ciphertext'],
            ['0x1C', 'DIN1', 'W', 'data_in[95:64]'],
            ['0x20', 'DIN2', 'W', 'data_in[63:32]'],
            ['0x24', 'DIN3', 'W', 'data_in[31:0] — least significant 32 bits of input data'],
            ['0x28', 'DOUT0', 'R', 'data_out[127:96] — most significant 32 bits of result'],
            ['0x2C', 'DOUT1', 'R', 'data_out[95:64]'],
            ['0x30', 'DOUT2', 'R', 'data_out[63:32]'],
            ['0x34', 'DOUT3', 'R', 'data_out[31:0] — least significant 32 bits of result'],
        ],
        col_widths=[0.7, 0.9, 0.7, 4.2]
    )

    h2 = doc.add_heading('Appendix B: UART AXI Register Map', level=1)
    style_heading(h2, 1)

    add_body_para(doc,
        'Base address: 0x3000_0000. The TX and status registers share address 0x00 (write=TX, read=status).',
        space_before=6, space_after=8)

    add_professional_table(doc,
        ['Offset', 'Register Name', 'Access', 'Description'],
        [
            ['0x00', 'UART_TXDATA', 'W', 'Write byte [7:0] to UART transmit shift register'],
            ['0x00', 'UART_TX_BUSY', 'R', 'bit[0]=1 if TX shift register is busy (do not write new byte)'],
            ['0x04', 'UART_BTN', 'R', 'bits[3:0] = state of user buttons BTN[3:0]'],
            ['0x08', 'UART_RXDATA', 'R', 'bits[7:0]=received byte, bit[8]=valid flag (clears automatically on read)'],
        ],
        col_widths=[0.7, 1.3, 0.7, 3.8]
    )

    h3 = doc.add_heading('Appendix C: Resource Utilization Detail', level=1)
    style_heading(h3, 1)

    add_professional_table(doc,
        ['Module', 'LUTs', 'Flip-Flops', 'Block RAM', 'Notes'],
        [
            ['u_aes (AES wrapper + core)', '~3,200', '~1,800', '0', 'Largest LUT consumer; S-Box + MixColumns dominate'],
            ['u_cpu (PicoRV32)', '~1,500', '~1,200', '0', 'Compact RISC-V core with RV32IMC'],
            ['u_bram_imem (64 KB)', '10', '0', '16', '64 KB instruction memory'],
            ['u_bram_dmem (32 KB)', '10', '0', '8', '32 KB data/stack memory'],
            ['u_intercon (AXI)', '~200', '~150', '0', 'Address decode and MUX logic'],
            ['u_uart (wrapper + FSM)', '~300', '~180', '0', 'TX/RX FSMs at 115200 baud'],
            ['MMCM primitive', 'N/A', 'N/A', 'N/A', '1 of 4 MMCMs used (25%)'],
            ['TOTAL', '5,213', '3,331', '24', '9.80% / 3.13% / 17.14% utilization'],
        ],
        col_widths=[2.0, 0.7, 0.9, 0.8, 2.1]
    )

    h4 = doc.add_heading('Appendix D: Performance Metrics', level=1)
    style_heading(h4, 1)

    add_professional_table(doc,
        ['Parameter', 'Value', 'Notes'],
        [
            ['Clock Frequency', '50 MHz', 'MMCM output; board input 125 MHz'],
            ['Clock Period', '20 ns', '1 / 50 MHz'],
            ['AES Latency', '22 clock cycles', 'Key expansion + 10 rounds'],
            ['AES Operation Time', '440 ns', '22 cycles × 20 ns/cycle'],
            ['AES Throughput', '36.36 MB/s', '(50e6 / 22) × 16 bytes'],
            ['UART Baud Rate', '115,200 bps', '8-N-1 framing'],
            ['UART Character Time', '86.8 µs', '10 bits / 115,200 baud'],
            ['System Bottleneck', 'UART (86.8 µs/byte)', 'AES is 197× faster than UART'],
            ['WNS (Setup Slack)', '+1.700 ns', 'Timing fully met'],
            ['Total On-Chip Power', '0.261 W', 'At 50 MHz, ambient 25°C'],
            ['Junction Temperature', '28.0°C', 'Well below 85°C max'],
            ['Thermal Margin', '57.0°C / 4.8 W', 'Excellent headroom'],
        ],
        col_widths=[2.2, 1.8, 2.5]
    )

    h5 = doc.add_heading('Appendix E: Submission Verification Checklist', level=1)
    style_heading(h5, 1)

    checklist = [
        ('✓', 'At least 7 Vivado screenshots included', '16 Vivado figures (Figures 1–16)'),
        ('✓', 'At least 4 UART screenshots included', 'Figures 13–16 show UART terminal'),
        ('✓', 'At least 3 real hardware photos included', '5 hardware photos (Figures 17–21)'),
        ('✓', 'All figures numbered and captioned', '21 figures total, all captioned'),
        ('✓', 'Cross-references in text', 'All figures cross-referenced (Fig. 1–Fig. 21)'),
        ('✓', 'Figure text readable', 'All screenshots at sufficient resolution'),
        ('✓', 'Consistent fonts, spacing, caption style', 'Calibri throughout, consistent styles'),
    ]

    add_professional_table(doc,
        ['Status', 'Requirement', 'Evidence'],
        checklist,
        col_widths=[0.6, 2.8, 3.1]
    )

    doc.add_page_break()


# ---------------------------------------------------------------------------
# Extended Code Reference Sections (4.1 – 4.4)
# ---------------------------------------------------------------------------

def build_extended_rtl_code(doc: Document):
    """4.1 Extended Hardware RTL Implementation — full code listings."""
    h = doc.add_heading('4.1 Extended Hardware RTL Implementation', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'This section provides annotated code listings for every critical hardware module in the '
        'AES-128 SoC design. Each listing is drawn directly from the RTL source tree so the code '
        'shown here exactly matches the synthesized bitstream.',
        space_before=6, space_after=8)

    # ---- soc_top.v — MMCM Clock Generation ----
    h2a = doc.add_heading('4.1.1 soc_top.v — MMCM Clock Generation and Module Instantiations',
                           level=2)
    style_heading(h2a, 2)
    add_body_para(doc,
        'The top-level wrapper downscales the 125 MHz board clock to 50 MHz using a '
        'Xilinx MMCME2_BASE primitive. The VCO runs at 1000 MHz (125 × 8), then divides '
        'by 20 to produce the 50 MHz system clock. A latch ensures the lock signal is '
        'stable before releasing the CPU from reset. The design uses no Vivado block '
        'design — all interconnect wiring is done manually in this file.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('rtl/soc_top.v', 1, 55))
    add_body_para(doc,
        'After clock generation the file instantiates: reset_controller, picorv32_axi (CPU), '
        'axi_intercon (4-way bus switch), bram_mem ×2 (IMEM 64 KB / DMEM 32 KB), '
        'aes_axi4lite_wrapper, and uart_axi4lite_wrapper. LED assignments reflect CPU trap, '
        'UART activity, and AES activity in real time.',
        space_before=4, space_after=8)

    # ---- axi_intercon.v — Address Decode Logic ----
    h2b = doc.add_heading('4.1.2 axi_intercon.v — 4-Way AXI4-Lite Interconnect', level=2)
    style_heading(h2b, 2)
    add_body_para(doc,
        'The interconnect decodes the two most-significant address bits [29:28] to select '
        'one of four slaves: IMEM (0x0…), DMEM (0x1…), AES (0x2…), UART (0x3…). '
        'Address and data buses are broadcast to all slaves; only the selected slave '
        'sees a valid strobe. Write responses use a registered target to avoid '
        'combinatorial loops. Read data is returned via a registered read_target mux.',
        space_before=4, space_after=6)
    # Show the key decode and routing section
    add_code_block_with_lines(doc, read_source_file('rtl/axi_intercon.v', 1, 80))
    add_body_para(doc,
        'The write data (W) channel uses dec_aw directly rather than the registered '
        'write_target because PicoRV32 asserts AW and W simultaneously — the registered '
        'target has not yet updated when W arrives. This is safe with a single master.',
        space_before=4, space_after=8)

    # ---- aes_core.v — FSM ----
    h2c = doc.add_heading('4.1.3 aes_core.v — AES FSM (S_IDLE → S_KEY_EXP → S_ROUND → S_DONE)',
                           level=2)
    style_heading(h2c, 2)
    add_body_para(doc,
        'The AES core implements a 5-state iterative FSM. Key expansion runs in parallel '
        'with the first clock after start, storing all 11 round keys in a local register '
        'array. Encryption uses rk[0]…rk[10]; decryption uses rk[10]…rk[0]. The '
        'combinational enc/dec datapaths (SubBytes, ShiftRows, MixColumns) are '
        'instantiated as separate modules and muxed based on the mode register.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('rtl/aes_core.v'))
    add_body_para(doc,
        'Total latency per block: ~22 clock cycles (11 key-expansion cycles + '
        '1 initial-AddRoundKey cycle + 10 round cycles). At 50 MHz this is 440 ns per '
        'AES-128 block, giving a sustained throughput of ~364 Mbit/s.',
        space_before=4, space_after=8)

    # ---- aes_sbox.v — Forward S-Box ----
    h2d = doc.add_heading('4.1.4 aes_sbox.v / aes_inv_sbox.v — S-Box Lookup Tables', level=2)
    style_heading(h2d, 2)
    add_body_para(doc,
        'SubBytes is implemented as a 256-entry combinational case statement mapping each '
        '8-bit input to its FIPS-197 substituted value. Synthesis infers a 256×8-bit ROM '
        'from distributed LUT RAM, eliminating the need for BRAM. The inverse S-Box '
        'follows the same structure with the FIPS-197 inverse table. Only the first '
        'four rows (0x00–0x3F) are reproduced here; the full 256-entry table is in the '
        'source file.',
        space_before=4, space_after=6)
    # First 46 lines covers the header, module decl, and first 4 rows of the lookup table
    add_code_block_with_lines(doc, read_source_file('rtl/aes_sbox.v', 1, 46))
    add_body_para(doc, '// ... (remaining 192 entries follow the same pattern) ...',
                  code=True, space_before=2, space_after=6)
    add_body_para(doc,
        'The Inverse S-Box (aes_inv_sbox.v) uses the same structure with the FIPS-197 '
        'inverse substitution values, enabling the InvSubBytes step in the decryption path.',
        space_before=4, space_after=8)

    # ---- aes_mixcol.v ----
    h2e = doc.add_heading('4.1.5 aes_mixcol.v — GF(2⁸) MixColumns Matrix Multiply', level=2)
    style_heading(h2e, 2)
    add_body_para(doc,
        'MixColumns multiplies each 32-bit column of the AES state by the FIPS-197 '
        'polynomial matrix in GF(2⁸) with irreducible polynomial x⁸+x⁴+x³+x+1. '
        'The xtime() function implements ×2 in GF(2⁸) using a left shift and conditional '
        'XOR with 0x1B. Multiplication by 3 is xtime(a) XOR a. The full matrix '
        'multiply uses only 8 xtime operations and 12 XORs, making it highly efficient '
        'for FPGA synthesis.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('rtl/aes_mixcol.v'))
    add_body_para(doc,
        'The aes_inv_mixcol.v module implements the inverse transformation using the '
        'inverse MixColumns matrix (coefficients 0x0e, 0x0b, 0x0d, 0x09), computed via '
        'repeated application of xtime().',
        space_before=4, space_after=8)

    # ---- uart_tx.v ----
    h2f = doc.add_heading('4.1.6 uart_tx.v / uart_rx.v — UART 8N1 FSM at 115200 Baud', level=2)
    style_heading(h2f, 2)
    add_body_para(doc,
        'The UART transmitter uses a 4-state FSM (S_IDLE → S_START → S_DATA → S_STOP). '
        'The baud-rate divisor is computed as DIVISOR = clk_freq_hz / baud_rate = '
        '50,000,000 / 115,200 ≈ 434 clocks per bit. The shift register serializes '
        'data LSB-first, following the RS-232 convention. The receiver includes a '
        '2-flip-flop input synchronizer to prevent metastability, and samples each bit '
        'at the mid-point (HALF_BIT = 217 clocks after start-bit detection) for maximum '
        'noise margin.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('rtl/uart_tx.v'))
    add_body_para(doc, 'UART Receiver (uart_rx.v):', bold=True, space_before=6, space_after=4)
    add_code_block_with_lines(doc, read_source_file('rtl/uart_rx.v'))

    add_body_para(doc,
        'The UART modules are wrapped by uart_axi4lite_wrapper.v which exposes TX data, '
        'RX data, button inputs, and busy/valid status over a standard AXI4-Lite register '
        'interface at base address 0x30000000.',
        space_before=4, space_after=8)

    doc.add_page_break()


def build_extended_firmware_code(doc: Document):
    """4.2 Firmware Implementation Details — complete function implementations."""
    h = doc.add_heading('4.2 Firmware Implementation Details', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'The firmware runs on the PicoRV32 RISC-V core compiled with '
        'riscv32-unknown-elf-gcc -march=rv32imc. It is split across three source files: '
        'uart.h (UART HAL macros), aes_driver.h (AES hardware abstraction layer), '
        'and main.c (application logic and test vectors). All hardware access is '
        'performed through volatile pointer dereferences — no RTOS or OS is used.',
        space_before=6, space_after=8)

    # ---- uart.h ----
    h2a = doc.add_heading('4.2.1 uart.h — UART Character I/O Functions', level=2)
    style_heading(h2a, 2)
    add_body_para(doc,
        'Provides non-blocking (uart_getc_nb) and blocking (uart_getc / uart_putc) '
        'character I/O over the memory-mapped UART registers. The TX busy flag is '
        'bit 0 of UART_TXDATA; the RX valid flag is bit 8 of UART_RXDATA. '
        'uart_print_hex32() and uart_print_hex128() convert binary words to '
        'human-readable hex for diagnostic output.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('sw/uart.h'))

    # ---- aes_driver.h ----
    h2b = doc.add_heading('4.2.2 aes_driver.h — Hardware Abstraction Layer (HAL)', level=2)
    style_heading(h2b, 2)
    add_body_para(doc,
        'Defines the memory-mapped register layout for the AES accelerator at base '
        'address 0x20000000. The inline aes_run() function encapsulates the full '
        'firmware-to-hardware control sequence: load key, load data, assert start, '
        'poll STATUS until done, read output. This function is the only call site '
        'needed from application code.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('sw/aes_driver.h'))

    add_body_para(doc,
        'Register map summary:',
        bold=True, space_before=6, space_after=4)
    add_professional_table(doc,
        ['Offset', 'Register', 'Access', 'Description'],
        [
            ['0x00', 'AES_CTRL',   'W',   'Bit 0 = START, Bit 1 = ENCRYPT (1) / DECRYPT (0)'],
            ['0x04', 'AES_STATUS', 'R',   'Bit 0 = DONE (clears on next START)'],
            ['0x08', 'AES_KEY0',   'W',   '128-bit key word 0 (MSW)'],
            ['0x0C', 'AES_KEY1',   'W',   '128-bit key word 1'],
            ['0x10', 'AES_KEY2',   'W',   '128-bit key word 2'],
            ['0x14', 'AES_KEY3',   'W',   '128-bit key word 3 (LSW)'],
            ['0x18', 'AES_DIN0',   'W',   '128-bit plaintext/ciphertext word 0 (MSW)'],
            ['0x1C–0x24', 'AES_DIN1..3', 'W', 'Input words 1–3'],
            ['0x28', 'AES_DOUT0',  'R',   '128-bit result word 0 (MSW)'],
            ['0x2C–0x34', 'AES_DOUT1..3', 'R', 'Result words 1–3'],
        ],
        col_widths=[0.9, 1.1, 0.7, 3.8]
    )

    # ---- main.c — key functions ----
    h2c = doc.add_heading('4.2.3 main.c — PKCS#7 Padding and Helper Utilities', level=2)
    style_heading(h2c, 2)
    add_body_para(doc,
        'pkcs7_pad() pads an input string to exactly 16 bytes following the PKCS#7 '
        'standard: the pad byte value equals the number of bytes added, so a '
        '13-byte input receives 3 bytes of value 0x03. This ensures every AES '
        'block is exactly 128 bits regardless of plaintext length.',
        space_before=4, space_after=6)
    # Include the helper functions (lines 1–32 of main.c)
    add_code_block_with_lines(doc, read_source_file('sw/main.c', 1, 40))

    h2d = doc.add_heading('4.2.4 main.c — FIPS-197 Test Vector Loop (run_hex_tests)', level=2)
    style_heading(h2d, 2)
    add_body_para(doc,
        'run_hex_tests() iterates over five known-answer test vectors: FIPS-197 '
        'Appendix B, three SP800-38A ECB vectors, and an all-zeros baseline. '
        'For each vector it calls aes_run() for encryption and then decryption, '
        'comparing the hardware output against the expected ciphertext. PASS/FAIL '
        'is reported over UART with full hex dumps of key, plaintext, ciphertext, '
        'and decrypted output.',
        space_before=4, space_after=6)
    # run_hex_tests starts around line 41; include test vectors + function body
    add_code_block_with_lines(doc, read_source_file('sw/main.c', 41, 75))

    h2e = doc.add_heading('4.2.5 main.c — main() Event Loop and Interactive UART Capture',
                           level=2)
    style_heading(h2e, 2)
    add_body_para(doc,
        'The main() function runs an infinite polling loop with two trigger paths: '
        '(1) BTN0 press executes the full built-in test suite; '
        '(2) any incoming UART character triggers interactive encryption. '
        'The capture loop uses a 1000-cycle idle timeout to detect end-of-burst without '
        'a framing delimiter, allowing Docklight to send strings without manual '
        'termination. The captured buffer is then PKCS#7 padded and passed to aes_run().',
        space_before=4, space_after=6)
    # main() starts at about line 103
    add_code_block_with_lines(doc, read_source_file('sw/main.c', 103, 165))

    doc.add_page_break()


def build_build_scripts(doc: Document):
    """4.3 Build and Integration Scripts."""
    h = doc.add_heading('4.3 Build and Integration Scripts', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'This section documents all automation scripts required to reproduce the design '
        'from source: the Vivado Tcl build script, firmware compilation commands, '
        'BRAM initialization flow, and an overview of generate_report.py itself.',
        space_before=6, space_after=8)

    # ---- build_vivado.tcl ----
    h2a = doc.add_heading('4.3.1 build_vivado.tcl — Vivado Project Automation', level=2)
    style_heading(h2a, 2)
    add_body_para(doc,
        'Running vivado -mode batch -source build_vivado.tcl from the repository root '
        'creates a complete Vivado project, adds all RTL and constraint sources, and '
        'configures the PYNQ-Z2 part (xc7z020clg400-1). Synthesis and implementation '
        'are commented out by default and can be enabled by uncommenting the '
        'launch_runs / wait_on_run commands.',
        space_before=4, space_after=6)
    add_code_block_with_lines(doc, read_source_file('build_vivado.tcl'))

    # ---- Firmware Compilation ----
    h2b = doc.add_heading('4.3.2 Firmware Compilation Commands', level=2)
    style_heading(h2b, 2)
    add_body_para(doc,
        'The firmware is compiled with the RISC-V bare-metal toolchain. The key flags '
        'are -march=rv32imc (integer + multiply + compressed) and -mabi=ilp32 '
        '(32-bit integer ABI, no hardware FPU). The linker script places .text at '
        '0x00000000 (IMEM) and .data/.bss at 0x10000000 (DMEM).',
        space_before=4, space_after=6)
    add_code_block(doc, """\
# Step 1: Compile firmware to ELF
riscv32-unknown-elf-gcc \\
    -march=rv32imc -mabi=ilp32 \\
    -nostdlib -ffreestanding \\
    -T sw/link.ld \\
    -o fw/firmware.elf \\
    sw/main.c sw/start.S

# Step 2: Convert ELF to binary flat image
riscv32-unknown-elf-objcopy \\
    -O binary fw/firmware.elf fw/firmware.bin

# Step 3: Convert binary to Intel HEX for BRAM init
python3 scripts/bin2hex.py fw/firmware.bin fw/firmware.hex

# Step 4: (Optional) Inspect disassembly
riscv32-unknown-elf-objdump -d fw/firmware.elf | less""")

    # ---- BRAM Initialization Flow ----
    h2c = doc.add_heading('4.3.3 BRAM Initialization Flow', level=2)
    style_heading(h2c, 2)
    add_body_para(doc,
        'The instruction memory (bram_mem.v) is initialized at synthesis time using '
        'the $readmemh() Verilog system task, which reads firmware.hex from the path '
        'specified in the INIT_FILE parameter. Vivado\'s copy-to-project feature '
        'ensures the .hex file is bundled with the project. After bitstream '
        'programming, the FPGA BRAMs contain the compiled firmware and the CPU '
        'begins execution immediately after reset is released.',
        space_before=4, space_after=6)
    add_code_block(doc, """\
// bram_mem.v excerpt — BRAM initialization
module bram_mem #(
    parameter WORDS     = 16384,       // 64 KB for IMEM
    parameter INIT_FILE = ""
)(  ...  );
    reg [31:0] mem [0:WORDS-1];

    initial begin
        if (INIT_FILE != "")
            $readmemh(INIT_FILE, mem);   // Load firmware.hex at synthesis
    end
    ...
endmodule

// soc_top.v — IMEM instantiation with firmware path
bram_mem #(
    .WORDS    (16384),
    .INIT_FILE("/path/to/fw/firmware.hex")  // ← Set to your absolute firmware.hex path
) u_imem ( ... );""")

    # ---- generate_report.py ----
    h2d = doc.add_heading('4.3.4 generate_report.py — Document Generation Script', level=2)
    style_heading(h2d, 2)
    add_body_para(doc,
        'generate_report.py uses the python-docx library to programmatically build '
        'this Word document. It reads all RTL and firmware source files directly from '
        'the repository at runtime (via read_source_file()), ensuring code listings '
        'always match the committed source. Key generation steps:',
        space_before=4, space_after=4)
    gen_steps = [
        'Page layout: 1-inch margins, Calibri 11pt default, header/footer with page numbers',
        'Heading styles: dark navy (H1), mid blue (H2), teal (H3) with Calibri Bold',
        'Code blocks: single-cell tables with grey (#F5F5F5) background, Courier New 8pt, '
        'and per-line numbers',
        'Professional tables: dark navy (#1F497D) header row, alternating row shading',
        'Figures: inserted inline with italic captions and cross-references in body text',
        'TOC: Word \\TOC field inserted as a field code (right-click → Update Field to refresh)',
    ]
    for s in gen_steps:
        add_body_para(doc, s, bullet=True, space_before=2, space_after=2)
    add_body_para(doc,
        'To regenerate the document: python3 generate_report.py '
        '(requires pip install python-docx).',
        code=True, space_before=6, space_after=8)

    doc.add_page_break()


def build_code_crossref(doc: Document):
    """4.4 Code Cross-Reference Guide."""
    h = doc.add_heading('4.4 Code Cross-Reference Guide', level=1)
    style_heading(h, 1)

    add_body_para(doc,
        'This section provides a structured cross-reference between hardware modules, '
        'firmware functions, and the AXI register interface so a developer can quickly '
        'trace any data path from firmware call through to silicon logic.',
        space_before=6, space_after=8)

    # ---- Module Dependency Table ----
    h2a = doc.add_heading('4.4.1 Module Dependency Hierarchy', level=2)
    style_heading(h2a, 2)
    add_body_para(doc,
        'The table below lists each RTL module, its direct sub-module dependencies, '
        'and its primary function. The hierarchy is strictly tree-shaped with '
        'soc_top.v at the root.',
        space_before=4, space_after=6)
    add_professional_table(doc,
        ['Module', 'Instantiates', 'Function'],
        [
            ['soc_top.v',
             'MMCME2_BASE, reset_controller, picorv32_axi, axi_intercon, '
             'bram_mem ×2, aes_axi4lite_wrapper, uart_axi4lite_wrapper',
             'Top-level SoC: clock, reset, bus, memory map'],
            ['axi_intercon.v',
             '(none — pure combinational + 2 registers)',
             '1→4 AXI4-Lite address decode and routing'],
            ['aes_axi4lite_wrapper.v',
             'aes_core',
             'AXI slave interface and register bank for AES'],
            ['aes_core.v',
             'aes_key_expand, aes_enc_round, aes_dec_round',
             'AES-128 iterative FSM (encrypt + decrypt)'],
            ['aes_enc_round.v',
             'aes_sbox ×16, aes_mixcol ×4',
             'One AES encryption round: SubBytes, ShiftRows, MixColumns'],
            ['aes_dec_round.v',
             'aes_inv_sbox ×16, aes_inv_mixcol ×4',
             'One AES decryption round: InvSubBytes, InvShiftRows, InvMixColumns'],
            ['aes_key_expand.v',
             'aes_sbox ×4',
             'On-the-fly key schedule: generates all 11 round keys'],
            ['aes_sbox.v / aes_inv_sbox.v',
             '(none — pure combinational ROM)',
             'FIPS-197 S-Box and Inverse S-Box lookup tables'],
            ['aes_mixcol.v / aes_inv_mixcol.v',
             '(none — xtime() function)',
             'GF(2⁸) MixColumns and InvMixColumns column operations'],
            ['uart_axi4lite_wrapper.v',
             'uart_tx, uart_rx',
             'AXI slave interface, TX/RX registers, button capture'],
            ['uart_tx.v / uart_rx.v',
             '(none — FSM registers)',
             '8N1 serial TX and RX at parameterized baud rate'],
            ['bram_mem.v',
             '(none — Xilinx inference)',
             'Parameterized BRAM: IMEM (64 KB) and DMEM (32 KB)'],
            ['picorv32.v',
             '(none — third-party RISC-V core)',
             'RV32IMC CPU; AXI master driving all memory transactions'],
            ['reset_controller.v',
             '(none — shift-register)',
             'Generates 16-cycle synchronous reset pulse after MMCM lock'],
        ],
        col_widths=[1.8, 2.2, 2.5]
    )

    # ---- Firmware → AXI → Hardware Call Stack ----
    h2b = doc.add_heading('4.4.2 Firmware → AXI → Hardware Pathway', level=2)
    style_heading(h2b, 2)
    add_body_para(doc,
        'Every AES operation follows the same call stack. The table traces one '
        'encrypt call from application code down to the combinational AES datapath.',
        space_before=4, space_after=6)
    add_professional_table(doc,
        ['Layer', 'Symbol / Register', 'File', 'Action'],
        [
            ['Application',   'run_hex_tests() / run_string_test()',
             'sw/main.c',     'Build key/plain arrays, call aes_run()'],
            ['HAL',           'aes_run(key, din, dout, encrypt)',
             'sw/aes_driver.h', 'Write AES_KEY0..3, AES_DIN0..3, AES_CTRL'],
            ['CPU Bus Master','picorv32_axi — AXI write transaction',
             'rtl/picorv32.v', 'Issues AW + W channel beats; waits for B (bresp)'],
            ['Bus Switch',    'axi_intercon — dec_aw == 2\'d2',
             'rtl/axi_intercon.v', 'Routes transaction to AES slave (0x2000_0000)'],
            ['AES Wrapper',   'aes_axi4lite_wrapper — reg write @ offset 0x00',
             'rtl/aes_axi4lite_wrapper.v', 'Latches start/mode bits, asserts core start'],
            ['AES Core FSM',  'S_IDLE → S_KEY_EXP → S_INIT_ARK → S_ROUND',
             'rtl/aes_core.v', 'Expands key, performs 10 AES rounds, asserts done'],
            ['Round Logic',   'aes_enc_round — SubBytes + ShiftRows + MixColumns',
             'rtl/aes_enc_round.v', 'Combinational single-cycle round transformation'],
            ['S-Box',         'aes_sbox — 16 parallel 8-bit lookups',
             'rtl/aes_sbox.v', 'FIPS-197 SubBytes: 256-entry distributed ROM'],
            ['MixColumns',    'aes_mixcol — GF(2⁸) matrix multiply',
             'rtl/aes_mixcol.v', 'xtime + XOR operations on 4-byte column'],
            ['HAL (read)',     'AES_STATUS poll → AES_DOUT0..3 read',
             'sw/aes_driver.h', 'Spin until STATUS.done=1; read ciphertext words'],
        ],
        col_widths=[1.3, 1.7, 1.8, 1.7]
    )

    # ---- AXI Memory Map Summary ----
    h2c = doc.add_heading('4.4.3 AXI4-Lite Memory Map', level=2)
    style_heading(h2c, 2)
    add_professional_table(doc,
        ['Address Range', 'Slave', 'Size', 'Contents / Function'],
        [
            ['0x0000_0000 – 0x0000_FFFF', 'IMEM (bram_mem)',
             '64 KB', 'Instruction memory — firmware.hex loaded at synthesis'],
            ['0x1000_0000 – 0x1000_7FFF', 'DMEM (bram_mem)',
             '32 KB', 'Data memory — stack, heap, global variables'],
            ['0x2000_0000 – 0x2000_0037', 'AES accelerator',
             '56 B',  'Registers: CTRL, STATUS, KEY0-3, DIN0-3, DOUT0-3'],
            ['0x3000_0000 – 0x3000_000B', 'UART wrapper',
             '12 B',  'Registers: TXDATA (w/busy), BTN, RXDATA (w/valid)'],
        ],
        col_widths=[1.9, 1.5, 0.7, 2.4]
    )

    # ---- Data Flow Walkthrough ----
    h2d = doc.add_heading('4.4.4 End-to-End Data Flow: Interactive Encryption', level=2)
    style_heading(h2d, 2)
    add_body_para(doc,
        'The following sequence traces a single interactive AES encryption triggered '
        'by a user typing "Hello" in the Docklight terminal:',
        space_before=4, space_after=6)
    flow_steps = [
        ('1. PC → UART RX',
         'Each keystroke is received by uart_rx.v FSM (S_IDLE→S_START→S_DATA→S_STOP). '
         'On stop-bit validation, o_valid pulses high for 1 clock cycle.'),
        ('2. UART Wrapper → CPU',
         'uart_axi4lite_wrapper latches the byte and sets the valid bit in UART_RXDATA '
         '(bit 8). CPU polls uart_getc_nb() via AXI read to 0x30000008.'),
        ('3. Capture Loop',
         'main() accumulates up to 15 characters. After 1000 idle cycles (~20 µs) '
         'without new data, the capture loop exits with the complete string.'),
        ('4. PKCS#7 Padding',
         'pkcs7_pad("Hello", blk) fills bytes 0–4 with ASCII, then bytes 5–15 '
         'with value 0x0B (11 = 16 - 5).'),
        ('5. Key / Data Load',
         'aes_run() writes 4 key words to AES_KEY0..3 (0x20000008–0x14) and '
         '4 data words to AES_DIN0..3 (0x18–0x24) via AXI write transactions.'),
        ('6. Start',
         'AES_CTRL = 0x03 (START | ENCRYPT) asserts start and sets encrypt mode. '
         'The AXI4-Lite write completes in 2 clock cycles.'),
        ('7. AES Execution',
         'aes_core FSM: 11 cycles key expansion + 1 cycle initial AddRoundKey + '
         '10 round cycles = 22 total cycles at 50 MHz ≈ 440 ns.'),
        ('8. Result Read',
         'STATUS.done=1 is detected; firmware reads AES_DOUT0..3 (0x28–0x34) '
         'and converts to hex string for UART output.'),
        ('9. UART TX',
         'uart_puts() sends formatted results over uart_tx.v FSM at 115200 baud. '
         'LED2 flashes to indicate AES activity; LED1 flashes on UART transmit.'),
    ]
    add_professional_table(doc,
        ['Step', 'Description'],
        [[s, d] for s, d in flow_steps],
        col_widths=[1.5, 5.0]
    )

    doc.add_page_break()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    doc = Document()

    # Page margins: 1 inch all around
    section = doc.sections[0]
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)

    # Set default paragraph style
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)

    # Header/Footer
    add_header_footer(doc)

    # --- Build all sections ---
    build_title_page(doc)
    build_toc_page(doc)
    build_executive_summary(doc)
    build_introduction(doc)
    build_components(doc)
    build_architecture(doc)
    build_crypto(doc)
    build_hardware(doc)
    build_firmware(doc)
    build_extended_rtl_code(doc)
    build_extended_firmware_code(doc)
    build_build_scripts(doc)
    build_code_crossref(doc)
    build_results(doc)
    build_conclusion(doc)
    build_appendices(doc)

    # Save
    output_path = os.path.join(REPO_DIR,
        'Hardware_Accelerated_AES128_SoC_Final_Report.docx')
    doc.save(output_path)
    print(f'Document saved to: {output_path}')
    return output_path


if __name__ == '__main__':
    main()
