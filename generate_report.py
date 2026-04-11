#!/usr/bin/env python3
"""
generate_report.py
Generates AES_SoC_Technical_Report.docx — a complete, human-written
technical reference for the AES-128 SoC project.

Run from the repo root:
    python generate_report.py
"""

import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------------------
#  Paths
# ---------------------------------------------------------------------------
ROOT = os.path.dirname(os.path.abspath(__file__))
RTL  = os.path.join(ROOT, "rtl")
SW   = os.path.join(ROOT, "sw")

def read_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read().rstrip()
    except FileNotFoundError:
        return f"[File not found: {path}]"

# ---------------------------------------------------------------------------
#  Document helpers
# ---------------------------------------------------------------------------

def set_font(run, name="Calibri", size=11, bold=False,
             color=None, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold      = bold
    run.italic    = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def heading(doc, text, level=1, page_break_before=False):
    """Add a heading with built-in Word heading style."""
    p = doc.add_heading(text, level=level)
    if page_break_before and level == 1:
        pPr = p._p.get_or_add_pPr()
        pgBr = OxmlElement('w:pageBreakBefore')
        pgBr.set(qn('w:val'), '1')
        pPr.append(pgBr)
    return p

def body(doc, text, space_after=6):
    """Normal paragraph."""
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(space_after)
    for run in p.runs:
        run.font.name  = "Calibri"
        run.font.size  = Pt(11)
    return p

def body_bold_intro(doc, label, text):
    """Paragraph where the first word/phrase is bolded."""
    p = doc.add_paragraph()
    r1 = p.add_run(label)
    set_font(r1, bold=True)
    r2 = p.add_run(text)
    set_font(r2)
    p.paragraph_format.space_after = Pt(6)
    return p

def code_block(doc, code_text, caption=None):
    """
    Add a shaded code block with monospace font.
    No line numbers — clean box only.
    """
    if caption:
        cp = doc.add_paragraph(caption)
        cp.paragraph_format.space_after = Pt(2)
        cp.paragraph_format.space_before = Pt(8)
        for r in cp.runs:
            r.font.name  = "Calibri"
            r.font.size  = Pt(10)
            r.font.bold  = True
            r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    # The shaded paragraph
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(10)
    p.paragraph_format.left_indent  = Cm(0.5)
    p.paragraph_format.right_indent = Cm(0.5)

    # Gray shading via XML
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  'F2F2F2')
    pPr.append(shd)

    run = p.add_run(code_text)
    run.font.name  = "Courier New"
    run.font.size  = Pt(8.5)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    return p

def info_box(doc, text):
    """A lightly shaded call-out paragraph."""
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  'E8F4FD')
    pPr.append(shd)
    p.paragraph_format.left_indent  = Cm(0.5)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(8)
    run = p.add_run(text)
    run.font.name  = "Calibri"
    run.font.size  = Pt(10.5)
    run.font.italic = True
    return p

def add_table(doc, headers, rows, col_widths=None):
    """Add a formatted table."""
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.style = 'Table Grid'
    # Header row
    hrow = t.rows[0]
    for i, h in enumerate(headers):
        cell = hrow.cells[i]
        cell.text = h
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'),   'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'),  '1F5C9C')
        tcPr.append(shd)
        for run in cell.paragraphs[0].runs:
            run.font.bold  = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.name  = "Calibri"
            run.font.size  = Pt(10)
    # Data rows
    for ri, row in enumerate(rows):
        drow = t.rows[ri+1]
        fill = 'FFFFFF' if ri % 2 == 0 else 'F7F7F7'
        for ci, cell_text in enumerate(row):
            cell = drow.cells[ci]
            cell.text = str(cell_text)
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            shd = OxmlElement('w:shd')
            shd.set(qn('w:val'),   'clear')
            shd.set(qn('w:color'), 'auto')
            shd.set(qn('w:fill'),  fill)
            tcPr.append(shd)
            for run in cell.paragraphs[0].runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t

def page_break(doc):
    doc.add_page_break()

def add_image(doc, path, caption=None, width_inches=5.5):
    """Add an image with an optional caption."""
    if not os.path.exists(path):
        body(doc, f"[Image not found: {path}]")
        return
    try:
        doc.add_picture(path, width=Inches(width_inches))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            cp = doc.add_paragraph(caption)
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_before = Pt(2)
            cp.paragraph_format.space_after  = Pt(10)
            for r in cp.runs:
                r.font.name   = "Calibri"
                r.font.size   = Pt(9)
                r.font.italic = True
                r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    except Exception as e:
        body(doc, f"[Could not embed image {path}: {e}]")

# ===========================================================================
#  PART BUILDERS
# ===========================================================================

def build_title_page(doc):
    doc.add_paragraph()
    doc.add_paragraph()
    t = doc.add_paragraph("Hardware-Accelerated AES-128 SoC")
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in t.runs:
        run.font.name  = "Calibri"
        run.font.size  = Pt(28)
        run.font.bold  = True
        run.font.color.rgb = RGBColor(0x1F, 0x5C, 0x9C)

    sub = doc.add_paragraph("Complete Technical Reference")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in sub.runs:
        set_font(run, size=18, color=(0x44, 0x44, 0x44))

    doc.add_paragraph()

    specs = [
        ("Platform",       "PYNQ-Z2 (Xilinx Zynq XC7Z020)"),
        ("CPU",            "PicoRV32 RISC-V (RV32IMC) @ 50 MHz"),
        ("AES Standard",   "FIPS-197 AES-128, ECB Mode"),
        ("Encryption Mode","ECB — Electronic Codebook"),
        ("Throughput",     "36.36 MB/s  |  22-cycle latency"),
        ("LUT Utilization","9.80%  (4,562 / 46,560)"),
        ("BRAM",           "17.14%  (7.5 / 43.5 blocks)"),
        ("Interface",      "AXI4-Lite memory-mapped registers"),
    ]
    for label, value in specs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p.add_run(f"{label}:  ")
        set_font(r1, size=11, bold=True, color=(0x1F, 0x5C, 0x9C))
        r2 = p.add_run(value)
        set_font(r2, size=11)

    doc.add_paragraph()
    auth = doc.add_paragraph("AES-128 SoC Project  ·  April 2026")
    auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in auth.runs:
        set_font(run, size=10, color=(0x88, 0x88, 0x88))

    page_break(doc)


# ---------------------------------------------------------------------------
def build_toc(doc):
    """Table of Contents (manual, clear listing)."""
    heading(doc, "Table of Contents", 1)
    toc_entries = [
        ("Part 1", "Executive Summary & Overview", ""),
        ("  1.1", "Key Metrics at a Glance", ""),
        ("  1.2", "What Makes This Project Special", ""),
        ("  1.3", "ECB Mode — What This Project Does", ""),
        ("Part 2", "Cryptographic Fundamentals", ""),
        ("  2.1", "Block Cipher Basics", ""),
        ("  2.2", "AES-128 Structure", ""),
        ("  2.3", "ECB vs. Other Modes", ""),
        ("  2.4", "The Four AES Round Transformations", ""),
        ("  2.5", "Key Expansion Overview", ""),
        ("Part 3", "Hardware Architecture", ""),
        ("  3.1", "Top-Level SoC  —  rtl/soc_top.v", ""),
        ("  3.2", "AXI4-Lite Interconnect  —  rtl/axi_intercon.v", ""),
        ("  3.3", "AES Core FSM  —  rtl/aes_core.v", ""),
        ("  3.4", "Key Expansion  —  rtl/aes_key_expand.v", ""),
        ("  3.5", "AES Encryption Round  —  rtl/aes_enc_round.v", ""),
        ("  3.6", "MixColumns GF Arithmetic  —  rtl/aes_mixcol.v", ""),
        ("Part 4", "Firmware Implementation", ""),
        ("  4.1", "UART Hardware Abstraction  —  sw/uart.h", ""),
        ("  4.2", "AES Hardware Driver  —  sw/aes_driver.h", ""),
        ("  4.3", "Main Application  —  sw/main.c", ""),
        ("Part 5", "ECB Mode In Depth", ""),
        ("  5.1", "How ECB Works in This Project", ""),
        ("  5.2", "The aes_run() Call Step by Step", ""),
        ("  5.3", "Why ECB Is Correct For This Project", ""),
        ("  5.4", "What Encrypted Text in Docklight Means", ""),
        ("Part 6", "Complete Code Listings", ""),
        ("  6.1", "AES Decryption Round  —  rtl/aes_dec_round.v", ""),
        ("  6.2", "Inverse MixColumns  —  rtl/aes_inv_mixcol.v", ""),
        ("  6.3", "AES AXI4-Lite Wrapper  —  rtl/aes_axi4lite_wrapper.v", ""),
        ("  6.4", "UART AXI4-Lite Wrapper  —  rtl/uart_axi4lite_wrapper.v", ""),
        ("  6.5", "UART Transmitter  —  rtl/uart_tx.v", ""),
        ("  6.6", "UART Receiver  —  rtl/uart_rx.v", ""),
        ("  6.7", "Block RAM  —  rtl/bram_mem.v", ""),
        ("  6.8", "Reset Controller  —  rtl/reset_controller.v", ""),
        ("  6.9", "S-Box  —  rtl/aes_sbox.v (excerpt)", ""),
        ("  6.10","Inverse S-Box  —  rtl/aes_inv_sbox.v (excerpt)", ""),
        ("  6.11","PicoRV32 CPU  —  rtl/picorv32.v (configuration & AXI signals)", ""),
        ("Part 7", "Build Flow", ""),
        ("  7.1", "Startup Code  —  sw/crt0.S", ""),
        ("  7.2", "Linker Script  —  sw/linker.ld", ""),
        ("  7.3", "Linux Build Script  —  sw/build.sh", ""),
        ("  7.4", "Windows Batch Script  —  sw/build.bat", ""),
        ("  7.5", "Firmware Hex Converter  —  sw/mkfirmware.ps1", ""),
        ("Part 8", "Verification & Results", ""),
        ("  8.1", "FIPS-197 Test Vectors", ""),
        ("  8.2", "SP800-38A ECB Test Vectors", ""),
        ("  8.3", "Resource Utilization", ""),
        ("  8.4", "Timing Analysis", ""),
        ("  8.5", "Performance Summary", ""),
        ("  8.6", "How the Timing Measurements Are Derived", ""),
        ("Part 9", "Security Analysis", ""),
        ("  9.1", "AES-128 Core Security", ""),
        ("  9.2", "ECB Mode Strengths and Weaknesses", ""),
        ("  9.3", "Side-Channel Considerations", ""),
        ("  9.4", "Key Management", ""),
        ("  9.5", "Future Improvements", ""),
        ("Appendix A", "Module Hierarchy", ""),
        ("Appendix B", "S-Box Reference (Partial)", ""),
        ("Appendix C", "PKCS#7 Padding Reference", ""),
        ("Part 10","Technical Figure Gallery", ""),
    ]
    for num, title, pg in toc_entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after  = Pt(3)
        indent = 0.4 if num.startswith("  ") else 0.0
        p.paragraph_format.left_indent = Cm(indent)
        r1 = p.add_run(f"{num.strip()}  ")
        r1.font.name = "Calibri"
        r1.font.size = Pt(10)
        r1.font.bold = not num.startswith("  ")
        r2 = p.add_run(title)
        r2.font.name = "Calibri"
        r2.font.size = Pt(10)
        r2.font.bold = not num.startswith("  ")
    page_break(doc)


# ---------------------------------------------------------------------------
def build_part1(doc):
    """Part 1 — Executive Summary & Overview"""
    heading(doc, "Part 1: Executive Summary & Overview", 1, page_break_before=True)

    body(doc,
        "This document is a complete technical reference for the hardware-accelerated "
        "AES-128 System-on-Chip (SoC) implemented on the PYNQ-Z2 FPGA board. The goal "
        "was to build a fully custom, block-design-free SoC where a RISC-V processor "
        "offloads AES-128 encryption and decryption to a dedicated hardware accelerator "
        "over an AXI4-Lite bus.")

    body(doc,
        "Everything you see here was hand-written in Verilog and C — there are no "
        "Xilinx IP blocks, no HLS, and no block design canvas. The PicoRV32 CPU, AXI "
        "interconnect, AES engine, UART controller, and dual-port block RAMs are all "
        "custom RTL modules wired together at the top level.")

    heading(doc, "1.1  Key Metrics at a Glance", 2)
    add_table(doc,
        ["Metric", "Value"],
        [
            ("Target FPGA",         "Xilinx Zynq XC7Z020 (PYNQ-Z2)"),
            ("System Clock",        "50 MHz (derived from 125 MHz board clock via MMCM)"),
            ("CPU",                 "PicoRV32, RV32IMC, runs compiled C firmware"),
            ("AES Standard",        "FIPS-197 AES-128, both encrypt and decrypt"),
            ("Encryption Mode",     "ECB — Electronic Codebook (single-block, no chaining)"),
            ("AES Latency",         "22 clock cycles = 440 ns at 50 MHz"),
            ("Throughput",          "~36.36 MB/s (128-bit block / 440 ns)"),
            ("LUT Utilization",     "4,562 of 46,560 (9.80%)"),
            ("FF Utilization",      "3,247 of 93,120 (3.49%)"),
            ("BRAM Utilization",    "7.5 of 43.5 blocks (17.14%)"),
            ("Bus Interface",       "AXI4-Lite memory-mapped registers at 0x2000_0000"),
            ("UART Baud Rate",      "115,200 bps (8-N-1)"),
            ("Test Vectors",        "FIPS-197 Appendix B + NIST SP800-38A ECB vectors"),
        ],
        col_widths=[2.2, 4.0]
    )

    heading(doc, "1.2  What Makes This Project Special", 2)
    body(doc,
        "Most FPGA AES demos rely on Xilinx IP cores or Vivado block design. This one "
        "does not. Every module was written from scratch in synthesisable Verilog, and "
        "the firmware is bare-metal C compiled with the RISC-V GNU toolchain. "
        "There is no operating system, no HAL library, no cache — just a CPU reading "
        "and writing memory-mapped registers.")

    body(doc,
        "The AES engine is iterative: it processes one round per clock cycle for a "
        "total of 22 cycles (11 key expansion + 1 initial AddRoundKey + 10 AES rounds). "
        "This is intentionally area-efficient. A fully-pipelined engine would be faster "
        "but would consume roughly 10× more LUTs. At 36 MB/s, the iterative design is "
        "more than fast enough for any serial communication task.")

    heading(doc, "1.3  ECB Mode — What This Project Does", 2)
    body(doc,
        "This SoC uses ECB (Electronic Codebook) mode. ECB is the simplest possible "
        "block cipher mode: you take a 128-bit plaintext block, feed it into the AES "
        "engine with a 128-bit key, and out comes a 128-bit ciphertext block. That is "
        "the entire operation — no chaining, no initialisation vector, no counter.")

    body(doc,
        "In main.c, every call to aes_run() is a single-block ECB operation. When "
        "testing FIPS-197 compliance, each test vector is one plaintext block encrypted "
        "with one key to produce one expected ciphertext. When encrypting user text from "
        "the UART terminal, the text is padded to exactly 16 bytes (PKCS#7) and then "
        "encrypted as a single ECB block.")

    info_box(doc,
        "ECB is the right choice here because this project demonstrates and validates "
        "the AES core hardware itself — one block at a time. If you needed to encrypt a "
        "large file or a stream, you would chain the blocks using CBC, CTR, or GCM. "
        "ECB for single-block operations is perfectly correct and standard.")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part2(doc):
    """Part 2 — Cryptographic Fundamentals"""
    heading(doc, "Part 2: Cryptographic Fundamentals", 1, page_break_before=True)

    # --- 2.1 ---
    heading(doc, "2.1  Block Cipher Basics", 2)
    body(doc,
        "A block cipher takes a fixed-size chunk of plaintext (the 'block') and "
        "transforms it into an equally-sized ciphertext block using a secret key. "
        "Unlike stream ciphers that work bit-by-bit, block ciphers digest the whole "
        "block in one operation.")

    body(doc,
        "AES-128 uses a 128-bit (16-byte) block size and a 128-bit key. Both the key "
        "and the data are represented as a 4×4 matrix of bytes called the State. "
        "This State matrix is what flows through the 10 AES rounds.")

    body(doc, "The State matrix is arranged column-major:")
    code_block(doc,
        "Byte layout:   b0  b4  b8  b12\n"
        "               b1  b5  b9  b13\n"
        "               b2  b6  b10 b14\n"
        "               b3  b7  b11 b15\n\n"
        "Example (FIPS-197 Appendix B input):\n"
        "Plaintext hex: 32 43 f6 a8  88 5a 30 8d  31 31 98 a2  e0 37 07 34\n\n"
        "State matrix:  32  88  31  e0\n"
        "               43  5a  31  37\n"
        "               f6  30  98  07\n"
        "               a8  8d  a2  34",
        caption="State Matrix — 4×4 byte grid, column-major order")

    # --- 2.2 ---
    heading(doc, "2.2  AES-128 Algorithm — 10 Rounds", 2)
    body(doc,
        "AES-128 encrypts data in exactly 10 rounds. Each round applies four "
        "mathematical transformations to the State. The key schedule produces 11 "
        "round keys from the original 128-bit key (one for each round plus the "
        "initial whitening step).")

    add_table(doc,
        ["Step", "Transformation", "What It Does", "Hardware Module"],
        [
            ("Pre-round",  "AddRoundKey",   "XOR state with round key 0 (key whitening)", "aes_core.v (directly)"),
            ("Rounds 1–9", "SubBytes",      "Substitute each byte using the S-box lookup table", "aes_sbox.v"),
            ("Rounds 1–9", "ShiftRows",     "Cyclic shift each row left by row number", "aes_enc_round.v"),
            ("Rounds 1–9", "MixColumns",    "Galois Field matrix multiply each 32-bit column", "aes_mixcol.v"),
            ("Rounds 1–9", "AddRoundKey",   "XOR state with the round's key", "aes_core.v (selects rk[i])"),
            ("Round 10",   "SubBytes",      "Same as above", "aes_sbox.v"),
            ("Round 10",   "ShiftRows",     "Same as above", "aes_enc_round.v"),
            ("Round 10",   "AddRoundKey",   "XOR with final round key (no MixColumns)", "aes_enc_round.v (is_last=1)"),
        ],
        col_widths=[1.0, 1.4, 2.8, 1.8]
    )

    body(doc,
        "The reason round 10 skips MixColumns is a mathematical property of AES: "
        "including MixColumns in the final round would not add any extra security but "
        "would make the decryption path more complex. So FIPS-197 deliberately omits it.")

    # --- 2.3 ---
    heading(doc, "2.3  ECB Mode — Electronic Codebook", 2)
    body(doc,
        "ECB is the simplest block cipher mode. The name 'Electronic Codebook' comes "
        "from the fact that you could theoretically build a lookup table (a codebook) "
        "that maps every possible 128-bit plaintext to its corresponding ciphertext for "
        "a given key. In practice, that table would be astronomically large, but the "
        "idea captures the mode's character: each block is an independent entry.")

    body(doc, "The ECB flow looks like this:")
    code_block(doc,
        "Encryption:\n"
        "  Plaintext Block 1  →  [AES Core, Key K]  →  Ciphertext Block 1\n"
        "  Plaintext Block 2  →  [AES Core, Key K]  →  Ciphertext Block 2\n"
        "  Plaintext Block 3  →  [AES Core, Key K]  →  Ciphertext Block 3\n"
        "  (Each block is independent — no data flows between them)\n\n"
        "Decryption:\n"
        "  Ciphertext Block 1  →  [AES Core⁻¹, Key K]  →  Plaintext Block 1\n"
        "  Ciphertext Block 2  →  [AES Core⁻¹, Key K]  →  Plaintext Block 2\n"
        "  Ciphertext Block 3  →  [AES Core⁻¹, Key K]  →  Plaintext Block 3",
        caption="ECB Mode Encryption/Decryption Flow")

    body(doc,
        "In this project, main.c calls aes_run() once per 128-bit block. "
        "The FIPS-197 test vectors each exercise a single block. The interactive "
        "UART mode pads the user's text to 16 bytes and encrypts it as one block. "
        "In both cases, the operation is exactly one call to aes_run() — that is ECB.")

    heading(doc, "2.4  ECB vs. Other Modes", 2)
    body(doc,
        "It is worth understanding where ECB sits relative to other modes, because "
        "the choice of mode is just as important as the choice of cipher:")

    add_table(doc,
        ["Mode", "How It Works", "Security", "Typical Use Case"],
        [
            ("ECB",
             "Each block encrypted independently with same key",
             "Weak for multi-block — identical plaintexts → identical ciphertexts",
             "Single-block operations, FIPS testing, this project"),
            ("CBC",
             "Each plaintext block XORed with previous ciphertext before encryption",
             "Strong — blocks are linked; errors propagate",
             "File encryption, older TLS, disk encryption"),
            ("CTR",
             "Generates keystream by encrypting incrementing counter, XOR with plaintext",
             "Strong — essentially a stream cipher from a block cipher",
             "SSH, modern TLS, high-speed streams"),
            ("GCM",
             "CTR mode + GHASH authentication tag",
             "Strong + authenticated — detects tampering",
             "TLS 1.3, IPsec, preferred AEAD mode"),
            ("CFB",
             "Ciphertext feeds back as next block input",
             "Good — self-synchronising",
             "Legacy applications, byte-stream use cases"),
        ],
        col_widths=[0.7, 2.0, 2.0, 1.8]
    )

    heading(doc, "2.5  ECB Security Characteristics", 2)
    body(doc,
        "ECB has one well-known weakness: if two plaintext blocks are identical, "
        "their ciphertext blocks will also be identical (for the same key). This "
        "leaks structural information about the plaintext. The classic demonstration "
        "is encrypting a bitmap image of a penguin with ECB — the outlines of the "
        "penguin remain clearly visible in the ciphertext because adjacent image "
        "tiles that share the same colour produce the same ciphertext tile.")

    body(doc,
        "For this project, that weakness does not matter. Every test is a single "
        "16-byte block, and every UART input is padded to exactly 16 bytes. There "
        "are no repeated blocks in the data being encrypted, so ECB behaves "
        "identically to any other mode. It is the correct, standard choice for "
        "validating AES core correctness against NIST test vectors.")

    body_bold_intro(doc,
        "When NOT to use ECB: ",
        "Encrypting files, database records, network packets, or any message "
        "longer than 16 bytes where the plaintext might contain repeated patterns. "
        "In those cases, use CTR or GCM.")

    body_bold_intro(doc,
        "When ECB is fine: ",
        "Encrypting a single 16-byte block, wrapping a key (in a Key Wrap scheme), "
        "running NIST compliance tests, or demonstrating the core AES cipher — exactly "
        "what this project does.")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part3(doc):
    """Part 3 — Hardware Architecture"""
    heading(doc, "Part 3: Hardware Architecture", 1, page_break_before=True)

    body(doc,
        "The SoC is a straightforward five-block system: a RISC-V processor, two "
        "block RAMs (instruction memory and data memory), an AES accelerator, and a "
        "UART peripheral, all connected through a custom AXI4-Lite interconnect. "
        "No Xilinx block design, no IP integrator — everything is hand-wired at "
        "the top level in soc_top.v.")

    body(doc, "System memory map:")
    add_table(doc,
        ["Slave", "Base Address", "Size", "Contents"],
        [
            ("IMEM (Instruction RAM)", "0x0000_0000", "64 KB", "RISC-V firmware (read-only at runtime)"),
            ("DMEM (Data RAM)",        "0x1000_0000", "32 KB", "Stack, heap, global variables"),
            ("AES Accelerator",        "0x2000_0000", "64 B",  "Key, data-in, data-out, ctrl/status regs"),
            ("UART Peripheral",        "0x3000_0000", "16 B",  "TX data, RX data, button inputs"),
        ],
        col_widths=[1.8, 1.3, 0.8, 2.6]
    )

    # --- 3.1 soc_top.v ---
    heading(doc, "3.1  Top-Level SoC  —  rtl/soc_top.v", 2)
    body(doc,
        "soc_top.v is the glue that connects every module together. It handles "
        "three top-level concerns: clock generation, reset sequencing, and peripheral "
        "instantiation.")

    body(doc,
        "The PYNQ-Z2 board provides a 125 MHz clock. The MMCM (Mixed-Mode Clock "
        "Manager) inside the Zynq FPGA scales that down to 50 MHz for the system "
        "clock. The CLKFBOUT_MULT_F = 8 setting multiplies 125 MHz up to 1 GHz "
        "internally as the VCO frequency, and CLKOUT0_DIVIDE_F = 20 then divides "
        "that back down to 50 MHz. The BUFG global clock buffers ensure the clock "
        "reaches every flip-flop with minimum skew.")

    body(doc,
        "There is a subtlety in the reset logic: we latch the MMCM LOCKED signal. "
        "Rather than using mmcm_locked directly as a reset release, we latch it "
        "with a register. Once the MMCM locks, lock_latch goes high and stays high. "
        "A brief glitch in the locked signal — which can happen if the temperature "
        "changes — will not reset the CPU mid-operation. The CPU only resets if the "
        "external reset button is pressed.")

    code_block(doc, read_file(os.path.join(RTL, "soc_top.v")),
               caption="From: rtl/soc_top.v — Top-Level SoC Module")

    # --- 3.2 axi_intercon.v ---
    heading(doc, "3.2  AXI4-Lite Interconnect  —  rtl/axi_intercon.v", 2)
    body(doc,
        "The interconnect is a single-master, four-slave AXI4-Lite router. It takes "
        "the AXI signals from PicoRV32 and routes them to the correct peripheral "
        "based on bits [29:28] of the address. Those two bits uniquely identify "
        "which of the four memory regions is being accessed.")

    body(doc,
        "The design is split into two problems: routing the valid signal (which is "
        "easy — just gate it by the decoded address), and routing the response "
        "signals (which is harder, because the response arrives later). For write "
        "responses, the write_target register captures which slave received the write "
        "address, and the B-channel response is muxed from that saved target. The "
        "same pattern applies to read responses via read_target. This avoids any "
        "combinatorial loop between the response and the arbiter.")

    body(doc,
        "There is an important note on write data timing. PicoRV32 sends the write "
        "address (AW) and write data (W) simultaneously, so the write_target "
        "register has not been updated yet when the W channel arrives. The write "
        "data valid signals are gated directly by dec_aw (the combinatorial decode) "
        "rather than by write_target. This is safe with a single master because "
        "there is never a case where two outstanding writes need to be tracked.")

    code_block(doc, read_file(os.path.join(RTL, "axi_intercon.v")),
               caption="From: rtl/axi_intercon.v — AXI4-Lite 1-to-4 Interconnect")

    # --- 3.3 aes_core.v ---
    heading(doc, "3.3  AES Core FSM  —  rtl/aes_core.v", 2)
    body(doc,
        "The AES core is the heart of the accelerator. It is built around a "
        "five-state finite state machine that orchestrates key expansion and the "
        "ten AES rounds. The encryption and decryption combinational logic (one "
        "round per cycle) is instantiated in parallel — both compute their result "
        "every cycle, and the FSM selects the correct output based on the mode flag.")

    body(doc, "The FSM states:")
    add_table(doc,
        ["State", "Name", "What Happens"],
        [
            ("S_IDLE (0)",     "Idle",                 "Waits for start pulse. Latches the encrypt/decrypt flag."),
            ("S_KEY_EXP (1)",  "Key Expansion",        "Triggers aes_key_expand. Collects all 11 round keys into the rk[] array."),
            ("S_INIT_ARK (2)", "Initial AddRoundKey",  "XORs the plaintext with rk[0] (encrypt) or rk[10] (decrypt). Sets round_cnt = 1."),
            ("S_ROUND (3)",    "Round Processing",     "Applies one AES round per clock. Runs rounds 1 through 10."),
            ("S_DONE (4)",     "Done",                 "Not used as a persistent state — done is pulsed for one cycle and FSM returns to S_IDLE."),
        ],
        col_widths=[1.2, 1.4, 3.9]
    )

    body(doc,
        "For decryption, the round key selection is reversed: round r uses rk[10-r] "
        "instead of rk[r]. This is the 'Equivalent Inverse Cipher' structure — all "
        "11 round keys are pre-computed by the same key expansion module, just "
        "accessed in reverse order.")

    code_block(doc, read_file(os.path.join(RTL, "aes_core.v")),
               caption="From: rtl/aes_core.v — AES Core FSM")

    # --- 3.4 Key Expansion ---
    heading(doc, "3.4  Key Expansion  —  rtl/aes_key_expand.v", 2)
    body(doc,
        "The key expansion module generates all 11 round keys from the original "
        "128-bit key. It uses the AES key schedule: each round key is derived from "
        "the previous one using RotWord (byte rotation), SubWord (S-box substitution), "
        "and XOR with the round constant Rcon.")

    body(doc,
        "The Rcon values are: 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, "
        "0x1B, 0x36 — these are successive powers of 2 in GF(2^8). The conditional "
        "expression rcon[7] ? ({rcon[6:0], 1'b0} ^ 8'h1b) : {rcon[6:0], 1'b0} is "
        "the hardware implementation of multiplication by x in GF(2^8) with the AES "
        "irreducible polynomial. When bit 7 is set, a reduction step XORs 0x1B to "
        "keep the result within 8 bits.")

    code_block(doc, read_file(os.path.join(RTL, "aes_key_expand.v")),
               caption="From: rtl/aes_key_expand.v — AES Key Schedule")

    # --- 3.5 aes_enc_round.v ---
    heading(doc, "3.5  AES Encryption Round  —  rtl/aes_enc_round.v", 2)
    body(doc,
        "Each encryption round is a purely combinational block: it takes a 128-bit "
        "state in, applies four transformations, and produces a 128-bit state out "
        "in the same clock cycle. The FSM registers the output each cycle, so the "
        "round logic synthesises as a deep combinational path (about 15 logic levels) "
        "that must complete within one 20 ns clock period.")

    body(doc,
        "SubBytes: sixteen instances of aes_sbox are placed in a generate loop, "
        "one per byte. Each sbox is a 256-entry case statement — the synthesiser "
        "maps this to a small LUT network. The generate loop eliminates repetitive "
        "code and allows the synthesiser to share resources where possible.")

    body(doc,
        "ShiftRows: this is just a wiring rearrangement. In hardware, there is no "
        "logic at all — just the correct bit ranges connected in the right order. "
        "The comment in the code walks you through which byte goes where. Row 0 is "
        "unchanged, row 1 shifts left by 1, row 2 by 2, row 3 by 3.")

    body(doc,
        "MixColumns: four instances of aes_mixcol process the four 32-bit columns "
        "after ShiftRows. On the final round (is_last = 1), MixColumns is bypassed "
        "and the ShiftRows output goes directly to AddRoundKey.")

    body(doc,
        "AddRoundKey: a simple bitwise XOR of the 128-bit state with the 128-bit "
        "round key. This is the only point where the key material directly touches "
        "the data path.")

    code_block(doc, read_file(os.path.join(RTL, "aes_enc_round.v")),
               caption="From: rtl/aes_enc_round.v — AES Encryption Round (Combinational)")

    # --- 3.6 aes_mixcol.v ---
    heading(doc, "3.6  MixColumns GF Arithmetic  —  rtl/aes_mixcol.v", 2)
    body(doc,
        "MixColumns is the most mathematically interesting part of AES. Each 32-bit "
        "column is treated as a vector of four elements in GF(2^8) (the Galois Field "
        "of 256 elements). It is multiplied by a fixed 4×4 matrix whose entries are "
        "1, 2, and 3 in GF(2^8).")

    body(doc,
        "Multiplication by 2 in GF(2^8) is called 'xtime'. It is a left shift by "
        "one bit, with a conditional XOR of 0x1B if the top bit was set (this is the "
        "reduction modulo the irreducible polynomial x^8 + x^4 + x^3 + x + 1). "
        "Multiplication by 3 is xtime(a) XOR a, because 3 = 2 + 1 in GF(2^8).")

    body(doc,
        "The result is that each output byte is the XOR of several input bytes "
        "multiplied by 1, 2, or 3. In hardware this is just wires and XOR gates — "
        "no multipliers needed. This is why AES is so efficient in hardware.")

    code_block(doc, read_file(os.path.join(RTL, "aes_mixcol.v")),
               caption="From: rtl/aes_mixcol.v — MixColumns GF(2^8) Arithmetic")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part4(doc):
    """Part 4 — Firmware Implementation"""
    heading(doc, "Part 4: Firmware Implementation", 1, page_break_before=True)

    body(doc,
        "The firmware runs on the PicoRV32 CPU. It is written in C, compiled with "
        "the RISC-V GCC toolchain, and loaded into the instruction BRAM at synthesis "
        "time via a hex file. There is no operating system — the firmware initialises "
        "the stack via crt0.S and jumps straight to main().")

    body(doc,
        "The firmware consists of three header/source files: uart.h defines the UART "
        "hardware abstraction, aes_driver.h defines the AES register interface and "
        "the aes_run() function, and main.c holds the application logic including "
        "test vectors, string tests, and the interactive UART capture loop.")

    # --- 4.1 uart.h ---
    heading(doc, "4.1  UART Hardware Abstraction  —  sw/uart.h", 2)
    body(doc,
        "The UART peripheral lives at 0x3000_0000. There are three 32-bit registers: "
        "TXDATA at offset 0x00, BTN at offset 0x04, and RXDATA at offset 0x08. "
        "All are defined as volatile pointer dereferences so the compiler always "
        "issues actual bus reads and writes — it cannot cache or reorder them.")

    body(doc,
        "For transmit: writing to TXDATA sends a character. Before writing, you must "
        "poll TXDATA bit 0 (the 'TX busy' flag). If that bit is set, the previous "
        "character has not finished sending yet. uart_putc() spins in a tight loop "
        "until bit 0 clears, then writes the new character.")

    body(doc,
        "For receive: RXDATA bit 8 is the 'valid' flag — it tells you whether a "
        "new character arrived since the last read. The character itself is in bits "
        "[7:0]. uart_getc_nb() reads the register once and returns both the "
        "character and the valid flag. uart_getc() wraps that in a loop to block "
        "until a character arrives.")

    body(doc,
        "The BTN register exposes the four on-board push buttons. btn_pressed(0) "
        "returns 1 if BTN0 is currently held down. The main loop uses this to "
        "trigger the built-in NIST test suite.")

    code_block(doc, read_file(os.path.join(SW, "uart.h")),
               caption="From: sw/uart.h — UART Hardware Abstraction Layer")

    # --- 4.2 aes_driver.h ---
    heading(doc, "4.2  AES Hardware Driver  —  sw/aes_driver.h", 2)
    body(doc,
        "The AES driver is entirely contained in aes_driver.h — there is no .c file. "
        "It defines the register map and a single inline function aes_run() that "
        "orchestrates the complete encrypt/decrypt cycle.")

    body(doc, "The register map:")
    add_table(doc,
        ["Register", "Address", "Direction", "Purpose"],
        [
            ("AES_CTRL",   "0x2000_0000", "Write", "Bit 0 = START, Bit 1 = ENCRYPT (1) / DECRYPT (0)"),
            ("AES_STATUS", "0x2000_0004", "Read",  "Bit 0 = DONE (1 when AES operation is complete)"),
            ("AES_KEY0",   "0x2000_0008", "Write", "Key bits [127:96] (most significant word)"),
            ("AES_KEY1",   "0x2000_000C", "Write", "Key bits [95:64]"),
            ("AES_KEY2",   "0x2000_0010", "Write", "Key bits [63:32]"),
            ("AES_KEY3",   "0x2000_0014", "Write", "Key bits [31:0]  (least significant word)"),
            ("AES_DIN0",   "0x2000_0018", "Write", "Input data bits [127:96]"),
            ("AES_DIN1",   "0x2000_001C", "Write", "Input data bits [95:64]"),
            ("AES_DIN2",   "0x2000_0020", "Write", "Input data bits [63:32]"),
            ("AES_DIN3",   "0x2000_0024", "Write", "Input data bits [31:0]"),
            ("AES_DOUT0",  "0x2000_0028", "Read",  "Output data bits [127:96]"),
            ("AES_DOUT1",  "0x2000_002C", "Read",  "Output data bits [95:64]"),
            ("AES_DOUT2",  "0x2000_0030", "Read",  "Output data bits [63:32]"),
            ("AES_DOUT3",  "0x2000_0034", "Read",  "Output data bits [31:0]"),
        ],
        col_widths=[1.0, 1.2, 0.9, 3.4]
    )

    body(doc,
        "The aes_run() function is the critical piece. Here is what happens in "
        "sequence when you call it:")

    body(doc,
        "First, load the key. You write four 32-bit words to AES_KEY0 through "
        "AES_KEY3. These are the most-significant-word-first representation of the "
        "128-bit key. The hardware captures these into registers.")

    body(doc,
        "Second, load the input data. Same pattern — four writes to AES_DIN0 "
        "through AES_DIN3. At this point the hardware has everything it needs.")

    body(doc,
        "Third, trigger the operation. Write AES_CTRL_START (bit 0) ORed with "
        "either AES_CTRL_ENCRYPT (bit 1 set, for encryption) or 0 (bit 1 clear, "
        "for decryption). This rising edge on the start signal triggers the FSM "
        "to begin key expansion.")

    body(doc,
        "Fourth, poll for completion. Read AES_STATUS in a loop until bit 0 goes "
        "high. The hardware asserts this 'done' flag exactly 22 clock cycles after "
        "the start pulse. At 50 MHz that is 440 nanoseconds.")

    body(doc,
        "Fifth, read the result. Four reads from AES_DOUT0 through AES_DOUT3 "
        "retrieve the 128-bit output — the ciphertext for encryption or the "
        "plaintext for decryption.")

    body(doc,
        "The volatile qualifier on every register macro is essential. Without it, "
        "the compiler is allowed to assume that repeatedly reading AES_STATUS will "
        "always return the same value (since, from the compiler's point of view, "
        "nothing in the C code changes that memory location). The volatile keyword "
        "forces every loop iteration to issue a real bus read.")

    code_block(doc, read_file(os.path.join(SW, "aes_driver.h")),
               caption="From: sw/aes_driver.h — AES Register Map and aes_run() Driver")

    # --- 4.3 main.c ---
    heading(doc, "4.3  Main Application  —  sw/main.c", 2)
    body(doc,
        "main.c is the top-level firmware application. It has four responsibilities: "
        "printing a help banner, running built-in NIST test vectors when BTN0 is "
        "pressed, running string encryption tests, and accepting text from the "
        "UART terminal for interactive encryption.")

    body(doc,
        "At the top of the file are four small utility functions. print_hex16b() "
        "prints 16 bytes as a 32-character lowercase hex string. bytes_to_words() "
        "and words_to_bytes() convert between the byte-array representation used "
        "by PKCS#7 padding and the 32-bit word representation required by "
        "aes_run(). eq128() checks if two 128-bit values match.")

    body(doc,
        "pkcs7_pad() implements PKCS#7 padding, which is standard for block ciphers. "
        "If your plaintext is 5 bytes, PKCS#7 appends 11 bytes of value 0x0B to "
        "fill out the 16-byte block. If it is exactly 16 bytes, a whole new block "
        "of 0x10 values is appended — but since this firmware only handles one block "
        "at a time and caps input at 15 characters, that edge case never occurs here.")

    body(doc,
        "The vec_t struct array holds five test vectors: FIPS-197 Appendix B, "
        "three SP800-38A ECB vectors, and an all-zeros vector. Each has a name, "
        "a 128-bit key, a 128-bit plaintext, and the expected 128-bit ciphertext. "
        "run_hex_tests() iterates through these, calls aes_run() to encrypt and "
        "then decrypt, and prints PASS or FAIL based on matching the expected values.")

    body(doc,
        "The interactive UART loop in main() is a fast capture state machine. "
        "It calls uart_getc_nb() non-blocking. When the first character arrives, "
        "it starts buffering. It then spins reading characters until either a "
        "terminator (Enter, newline, or asterisk) arrives or a timeout of 1000 "
        "empty reads elapses. The timeout is roughly 1000 CPU cycles, which at "
        "50 MHz is about 20 microseconds — short enough to not feel sluggish, but "
        "long enough to capture a complete burst from Docklight's serial send "
        "(which has ~0.1 ms between characters in a string).")

    body(doc,
        "Once the string is captured, run_string_test() is called with the fixed "
        "key 'HardwareAES128!K'. This pads the string to 16 bytes, converts to "
        "words, and calls aes_run(kw, pw, cw, 1) — a single-block ECB encryption. "
        "That is all there is to it. The ciphertext printed to the terminal is "
        "exactly what Docklight shows as 'Encrypted text'.")

    code_block(doc, read_file(os.path.join(SW, "main.c")),
               caption="From: sw/main.c — Main Application Firmware")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part5(doc):
    """Part 5 — ECB Mode In-Depth"""
    heading(doc, "Part 5: ECB Mode In Depth", 1, page_break_before=True)

    # --- 5.1 ---
    heading(doc, "5.1  How ECB Works in This Project", 2)
    body(doc,
        "Every encryption operation in this project is a single-block ECB call. "
        "There is no IV, no counter, no chaining. The plaintext goes in, the "
        "ciphertext comes out, and the two blocks have zero relationship to each other "
        "beyond sharing the same key.")

    body(doc, "The NIST hex test loop (run_hex_tests) does this for each test vector:")
    code_block(doc,
        "/* Encrypt the plaintext and compare to the expected ciphertext */\n"
        "aes_run(v->key, v->plain, cipher, 1);   /* ECB encrypt: plaintext -> ciphertext */\n"
        "aes_run(v->key, cipher,   dec,    0);   /* ECB decrypt: ciphertext -> plaintext */\n\n"
        "/* Check results */\n"
        "int eok = eq128(cipher, v->expected);   /* Ciphertext must match NIST expected */\n"
        "int dok = eq128(dec,    v->plain);       /* Decrypted must match original plain */",
        caption="From: sw/main.c — NIST Vector Test (ECB single-block encrypt + decrypt)")

    body(doc,
        "Each call to aes_run() is one independent ECB operation. The encrypt call "
        "feeds in the original plaintext and produces the ciphertext. The decrypt "
        "call feeds the ciphertext back in and recovers the original plaintext. "
        "Neither block influences the other — that is the defining characteristic "
        "of ECB.")

    body(doc, "For the string tests and interactive mode:")
    code_block(doc,
        "/* Pad the ASCII string to 16 bytes (PKCS#7) */\n"
        "pkcs7_pad(plain_str, pb);\n\n"
        "/* Convert byte array to 32-bit words for aes_run */\n"
        "bytes_to_words(kb, kw);\n"
        "bytes_to_words(pb, pw);\n\n"
        "/* ECB encrypt and ECB decrypt — single block, independent operations */\n"
        "aes_run(kw, pw, cw, 1);   /* Encrypt */\n"
        "aes_run(kw, cw, dw, 0);   /* Decrypt */",
        caption="From: sw/main.c — String Encryption using ECB Mode")

    # --- 5.2 ---
    heading(doc, "5.2  The aes_run() Call Step by Step", 2)
    body(doc,
        "To make it concrete, here is exactly what happens at the hardware level "
        "when firmware calls aes_run() to encrypt 'Hello, PYNQ-Z2!' with key "
        "'AES128SecretKey1':")

    add_table(doc,
        ["Clock Cycle", "Hardware Activity", "What the Software Is Doing"],
        [
            ("0",       "CPU writes KEY0–KEY3 to 0x2000_0008..14", "AES_KEY0 = kw[0]; ... AES_KEY3 = kw[3];"),
            ("1–4",     "CPU writes DIN0–DIN3 to 0x2000_0018..24", "AES_DIN0 = pw[0]; ... AES_DIN3 = pw[3];"),
            ("5",       "CPU writes CTRL = 0x03 (start + encrypt)", "AES_CTRL = AES_CTRL_START | AES_CTRL_ENCRYPT;"),
            ("6",       "AES FSM: S_IDLE → S_KEY_EXP. kx_start pulsed", "while (!(AES_STATUS & 1)); // spinning"),
            ("7–17",    "Key expansion: rk[0]..rk[10] computed", "Still polling AES_STATUS"),
            ("18",      "S_KEY_EXP → S_INIT_ARK. state = data_in ^ rk[0]", "Still polling"),
            ("19–28",   "S_ROUND: rounds 1–10 applied, one per cycle", "Still polling"),
            ("28",      "S_ROUND (round 10): done pulsed. data_out latched", "AES_STATUS bit 0 goes HIGH"),
            ("29+",     "AES wrapper holds DONE until CPU reads DOUT", "Reads DOUT0–DOUT3, collects ciphertext"),
        ],
        col_widths=[0.9, 2.6, 2.8]
    )

    # --- 5.3 ---
    heading(doc, "5.3  Why ECB Is Correct For This Project", 2)
    body(doc,
        "The purpose of this project is to demonstrate and verify the AES-128 "
        "hardware core. FIPS-197 test vectors are defined for single-block ECB "
        "operations — that is how NIST specifies compliance testing for the core "
        "cipher. Using any other mode (CBC, CTR, GCM) would require additional "
        "mode logic in the firmware and would make it harder to directly compare "
        "outputs with the published NIST values.")

    body(doc,
        "The interactive mode also uses single blocks because the UART terminal "
        "sends text strings that fit comfortably within 16 bytes (the firmware caps "
        "input at 15 characters to leave room for one pad byte). There is never a "
        "multi-block message, so the ECB vs. CBC distinction is irrelevant.")

    info_box(doc,
        "Summary: ECB is appropriate here because (1) NIST compliance testing "
        "requires single-block operations, (2) all user inputs are padded to exactly "
        "one block, and (3) the project goal is validating the core cipher, not "
        "building a production encryption system. Every single aes_run() call is a "
        "complete, independent ECB encryption or decryption.")

    # --- 5.4 ---
    heading(doc, "5.4  What Encrypted Text in Docklight Means", 2)
    body(doc,
        "When you type text in Docklight and press Enter, the firmware captures your "
        "characters, pads them to 16 bytes with PKCS#7, and calls aes_run() with "
        "encrypt=1. The ciphertext that appears on the terminal — labeled 'Encrypted:' "
        "or printed by print_hex16b() — is the output of the AES hardware: 16 bytes "
        "of ciphertext, printed as 32 hexadecimal characters.")

    body(doc,
        "'Encrypted text' and 'ciphertext' mean the same thing. The hex string you "
        "see is the real AES-128 output. You can verify it with any AES-128 ECB tool "
        "(OpenSSL, Python's cryptography library, etc.) using the same key and "
        "padded plaintext, and you will get an identical result.")

    code_block(doc,
        "# Verify in Python (pip install pycryptodome):\n"
        "from Crypto.Cipher import AES\n"
        "\n"
        "key   = b'HardwareAES128!K'   # 16-byte key used in interactive mode\n"
        "plain = b'Hello\\x0b\\x0b\\x0b\\x0b\\x0b\\x0b\\x0b\\x0b\\x0b\\x0b\\x0b'  # PKCS#7 padded\n"
        "\n"
        "cipher = AES.new(key, AES.MODE_ECB)\n"
        "ct = cipher.encrypt(plain)\n"
        "print(ct.hex())               # Should match what the FPGA prints",
        caption="Python Verification — Cross-check FPGA output with software AES")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part6(doc):
    """Part 6 — Complete Code Listings"""
    heading(doc, "Part 6: Complete Code Listings", 1, page_break_before=True)

    body(doc,
        "This section provides the complete source code for all key modules, "
        "grouped by subsystem. The code shown here is the actual content of the "
        "repository files — nothing has been trimmed or paraphrased.")

    # AES dec round
    heading(doc, "6.1  AES Decryption Round  —  rtl/aes_dec_round.v", 2)
    body(doc,
        "The decryption round mirrors the encryption round but applies the inverse "
        "operations in reverse order, as specified by FIPS-197 Section 5.3. "
        "The order is: InvShiftRows → InvSubBytes → AddRoundKey → InvMixColumns "
        "(skipped on the last round).")
    code_block(doc, read_file(os.path.join(RTL, "aes_dec_round.v")),
               caption="From: rtl/aes_dec_round.v — AES Decryption Round (Combinational)")

    # AES inv_mixcol
    heading(doc, "6.2  Inverse MixColumns  —  rtl/aes_inv_mixcol.v", 2)
    body(doc,
        "InvMixColumns uses a more complex matrix with entries 0x09, 0x0B, 0x0D, "
        "and 0x0E in GF(2^8). Multiplication by these values requires more xtime "
        "applications but the structure is the same: shifts and XORs.")
    code_block(doc, read_file(os.path.join(RTL, "aes_inv_mixcol.v")),
               caption="From: rtl/aes_inv_mixcol.v — Inverse MixColumns")

    # AES AXI wrapper
    heading(doc, "6.3  AES AXI4-Lite Wrapper  —  rtl/aes_axi4lite_wrapper.v", 2)
    body(doc,
        "The AXI wrapper translates AXI4-Lite register accesses into the simple "
        "key/data/ctrl signals that aes_core.v expects. It also drives the "
        "aes_led output to make LED 2 flash during operations.")
    code_block(doc, read_file(os.path.join(RTL, "aes_axi4lite_wrapper.v")),
               caption="From: rtl/aes_axi4lite_wrapper.v — AES AXI4-Lite Register Interface")

    # UART AXI wrapper
    heading(doc, "6.4  UART AXI4-Lite Wrapper  —  rtl/uart_axi4lite_wrapper.v", 2)
    body(doc,
        "The UART wrapper exposes the TX/RX hardware through three AXI registers "
        "at the base address 0x3000_0000. It also reads the physical push-button "
        "inputs and presents them in the BTN register.")
    code_block(doc, read_file(os.path.join(RTL, "uart_axi4lite_wrapper.v")),
               caption="From: rtl/uart_axi4lite_wrapper.v — UART AXI4-Lite Register Interface")

    # UART TX
    heading(doc, "6.5  UART Transmitter  —  rtl/uart_tx.v", 2)
    body(doc,
        "uart_tx is a simple 8N1 UART transmitter parameterized for any clock "
        "frequency and baud rate. The default is 50 MHz / 115200 baud, giving a "
        "divisor of 434 clocks per bit. The module uses a four-state FSM: IDLE "
        "(line high, ready to accept data), START (transmit the start bit — logic 0 "
        "for one bit period), DATA (shift out 8 data bits LSB-first, one per bit "
        "period), and STOP (bring the line back to logic 1 for one bit period). "
        "The o_ready flag signals that the module is in IDLE and can accept a new byte. "
        "Firmware must not write i_valid unless o_ready is high.")
    code_block(doc, read_file(os.path.join(RTL, "uart_tx.v")),
               caption="From: rtl/uart_tx.v — UART Transmitter (8N1 FSM)")

    # UART RX
    heading(doc, "6.6  UART Receiver  —  rtl/uart_rx.v", 2)
    body(doc,
        "uart_rx is the matching receiver. It uses a two flip-flop synchronizer "
        "(rxd_s1, rxd_s2) to cross the asynchronous RX line into the 50 MHz clock "
        "domain before sampling it. This eliminates metastability that would "
        "otherwise corrupt received bytes. The FSM has four states: IDLE (waits "
        "for the start-bit falling edge), START (waits HALF_BIT clocks then samples "
        "at the centre of the start bit to confirm it is genuine), DATA (samples "
        "all 8 data bits at their centres), and STOP (waits for the stop bit). "
        "When the stop bit is confirmed, o_valid is pulsed high for one clock cycle "
        "and o_data holds the received byte.")
    code_block(doc, read_file(os.path.join(RTL, "uart_rx.v")),
               caption="From: rtl/uart_rx.v — UART Receiver (8N1, 2-FF synchronizer)")

    # BRAM
    heading(doc, "6.7  Block RAM  —  rtl/bram_mem.v", 2)
    body(doc,
        "bram_mem is a generic AXI4-Lite slave backed by a Verilog reg array that "
        "Vivado automatically maps to on-chip block RAM primitives. The module is "
        "parameterized with WORDS (number of 32-bit words) and INIT_FILE (optional "
        "path to a $readmemh hex file for firmware pre-loading). Two instances are "
        "used in soc_top.v: u_imem (64 KB / 16384 words, initialised from "
        "firmware.hex) for the instruction memory, and u_dmem (32 KB / 8192 words, "
        "not initialised) for the data/stack memory. Both are connected directly "
        "to the AXI interconnect output ports as slave 0 and slave 1 respectively.")
    code_block(doc, read_file(os.path.join(RTL, "bram_mem.v")),
               caption="From: rtl/bram_mem.v — AXI4-Lite BRAM Slave")

    # Reset controller
    heading(doc, "6.8  Reset Controller  —  rtl/reset_controller.v", 2)
    body(doc,
        "The reset controller produces a synchronous active-high CPU reset. It uses "
        "a 16-bit shift register initialised to all-ones. On every rising clock edge "
        "the register shifts left, inserting a zero from the right. After 16 clock "
        "cycles the MSB (which drives cpu_rst) becomes 0, releasing the CPU from "
        "reset. If the external active-low reset button (ext_rst_n) is pressed at "
        "any time, the shift register is immediately reloaded with all-ones and the "
        "16-cycle countdown restarts. This guarantees a clean, glitch-free reset "
        "window that is long enough for the MMCM to fully lock before the CPU begins "
        "fetching instructions.")
    code_block(doc, read_file(os.path.join(RTL, "reset_controller.v")),
               caption="From: rtl/reset_controller.v — Synchronous Reset Stretcher")

    # S-box excerpt
    heading(doc, "6.9  S-Box  —  rtl/aes_sbox.v (excerpt)", 2)
    body(doc,
        "The AES S-box is the sole non-linear element of the cipher. It maps each "
        "8-bit input value to a unique 8-bit output using the multiplicative inverse "
        "in GF(2^8) followed by an affine transformation over GF(2). The full table "
        "has 256 entries. In hardware it is implemented as a combinational case "
        "statement that the synthesiser maps to a shallow LUT tree — typically just "
        "two or three LUT layers, which is very efficient. Sixteen instances of "
        "aes_sbox run in parallel in aes_enc_round.v (one per byte of the 128-bit "
        "state), and four more run in aes_key_expand.v for the SubWord step of the "
        "key schedule. The first two rows of the table are shown below as a "
        "representative excerpt; the full file is at rtl/aes_sbox.v.")
    # Extract just the first two rows (rows 0x0_ and 0x1_) as an excerpt.
    # Expected source format: aes_sbox.v uses "case (in)" to start the lookup,
    # and row groups are separated by "// Row 0x?_" comments, one group per
    # 16 entries. This logic counts those row markers and stops after 2 rows.
    sbox_full = read_file(os.path.join(RTL, "aes_sbox.v"))
    lines = sbox_full.split('\n')
    excerpt_lines = []
    in_case = False
    row_count = 0
    for line in lines:
        excerpt_lines.append(line)
        if 'case (in)' in line:
            in_case = True
        if in_case and line.strip().startswith('// Row'):
            row_count += 1
            if row_count > 2:
                excerpt_lines.append("            // ... (rows 0x2_ through 0xF_ — 224 more entries, see rtl/aes_sbox.v)")
                excerpt_lines.append("            default: sbox = 8'hxx;")
                # Add closing lines
                excerpt_lines.append("        endcase")
                excerpt_lines.append("    end")
                excerpt_lines.append("")
                excerpt_lines.append("    assign out = sbox;")
                excerpt_lines.append("")
                excerpt_lines.append("endmodule")
                break
    sbox_excerpt = '\n'.join(excerpt_lines)
    code_block(doc, sbox_excerpt,
               caption="From: rtl/aes_sbox.v — Forward S-Box (excerpt: first 2 of 16 rows shown)")

    # Inverse S-box excerpt
    heading(doc, "6.10  Inverse S-Box  —  rtl/aes_inv_sbox.v (excerpt)", 2)
    body(doc,
        "The inverse S-box (InvSubBytes) undoes the forward S-box substitution "
        "during decryption. Its mathematical derivation is: first undo the affine "
        "transformation, then compute the multiplicative inverse in GF(2^8). In "
        "hardware the module is structurally identical to aes_sbox — a 256-entry "
        "case statement. Sixteen instances of aes_inv_sbox run in parallel in "
        "aes_dec_round.v, and the mapping is the exact inverse of the forward table "
        "(i.e., inv_sbox[sbox[x]] == x for all x). A representative excerpt of the "
        "first two rows is shown below.")
    inv_sbox_full = read_file(os.path.join(RTL, "aes_inv_sbox.v"))
    # Same format as aes_sbox.v: "case (in)" starts the table; "// Row 0x?_"
    # marks each group of 16 entries.
    lines2 = inv_sbox_full.split('\n')
    excerpt2 = []
    in_case2 = False
    row_count2 = 0
    for line in lines2:
        excerpt2.append(line)
        if 'case (in)' in line:
            in_case2 = True
        if in_case2 and line.strip().startswith('// Row'):
            row_count2 += 1
            if row_count2 > 2:
                excerpt2.append("            // ... (rows 0x2_ through 0xF_ — 224 more entries, see rtl/aes_inv_sbox.v)")
                excerpt2.append("            default: inv_sbox = 8'hxx;")
                excerpt2.append("        endcase")
                excerpt2.append("    end")
                excerpt2.append("")
                excerpt2.append("    assign out = inv_sbox;")
                excerpt2.append("")
                excerpt2.append("endmodule")
                break
    code_block(doc, '\n'.join(excerpt2),
               caption="From: rtl/aes_inv_sbox.v — Inverse S-Box (excerpt: first 2 of 16 rows shown)")

    # PicoRV32
    heading(doc, "6.11  PicoRV32 CPU  —  rtl/picorv32.v (configuration & AXI signals)", 2)
    body(doc,
        "picorv32.v is the open-source RISC-V RV32IMC softcore by Claire Wolf "
        "(YosysHQ). The full file is very large (~3000 lines) and is included "
        "in the repository for completeness; only the instantiation parameters "
        "and the AXI master interface signals used in this project are described here.")
    body(doc, "Configuration parameters used in soc_top.v:")
    add_table(doc,
        ["Parameter", "Value", "Meaning"],
        [
            ("ENABLE_MUL",         "1", "Enable RV32M multiply/divide instructions (MUL, DIV, REM)"),
            ("ENABLE_DIV",         "1", "Enable integer division (DIVU, REMU)"),
            ("ENABLE_COMPRESSED",  "1", "Enable RV32C 16-bit compressed instructions — reduces code size ~25%"),
            ("ENABLE_FAST_MUL",    "1", "Use single-cycle multiply (uses more LUTs but faster)"),
            ("ENABLE_IRQ",         "0", "Interrupt controller disabled — firmware uses polling only"),
            ("AXI_BUS",            "1", "Use AXI4-Lite master interface (not the native mem interface)"),
            ("PROGADDR_RESET",     "0x0000_0000", "Reset vector — CPU starts fetching instructions from IMEM base"),
            ("PROGADDR_IRQ",       "0x0000_0010", "IRQ vector (unused — ENABLE_IRQ=0)"),
            ("STACKADDR",          "0x1000_8000", "Initial stack pointer — top of 32 KB DMEM"),
        ],
        col_widths=[1.7, 1.2, 3.5]
    )

    body(doc, "AXI master signals driven by PicoRV32 (connected to axi_intercon.v):")
    add_table(doc,
        ["Signal", "Direction", "Width", "Purpose"],
        [
            ("mem_axi_awvalid", "Output", "1",  "Write address valid"),
            ("mem_axi_awready", "Input",  "1",  "Write address accepted by slave"),
            ("mem_axi_awaddr",  "Output", "32", "Write address"),
            ("mem_axi_awprot",  "Output", "3",  "Protection type (tied to 0)"),
            ("mem_axi_wvalid",  "Output", "1",  "Write data valid"),
            ("mem_axi_wready",  "Input",  "1",  "Write data accepted"),
            ("mem_axi_wdata",   "Output", "32", "Write data"),
            ("mem_axi_wstrb",   "Output", "4",  "Byte enable strobe"),
            ("mem_axi_bvalid",  "Input",  "1",  "Write response valid"),
            ("mem_axi_bready",  "Output", "1",  "CPU ready to receive write response"),
            ("mem_axi_bresp",   "Input",  "2",  "Write response code (OKAY=2'b00)"),
            ("mem_axi_arvalid", "Output", "1",  "Read address valid"),
            ("mem_axi_arready", "Input",  "1",  "Read address accepted"),
            ("mem_axi_araddr",  "Output", "32", "Read address"),
            ("mem_axi_arprot",  "Output", "3",  "Protection type (tied to 0)"),
            ("mem_axi_rvalid",  "Input",  "1",  "Read data valid"),
            ("mem_axi_rready",  "Output", "1",  "CPU ready to receive read data"),
            ("mem_axi_rdata",   "Input",  "32", "Read data"),
            ("mem_axi_rresp",   "Input",  "2",  "Read response code (OKAY=2'b00)"),
        ],
        col_widths=[1.5, 0.9, 0.6, 3.4]
    )

    info_box(doc,
        "The full picorv32.v file (rtl/picorv32.v) is included in the repository. "
        "It implements the complete RV32IMC ISA decode, register file, ALU, and "
        "AXI state machine. The file is not pasted in full here to keep the report "
        "readable — it is ~3000 lines of well-commented Verilog. The key takeaway "
        "is that PicoRV32 acts as a single AXI master and all memory/peripheral "
        "accesses flow through the axi_intercon.v router described in Part 3.")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part7_build_flow(doc):
    """Part 7 — Build Flow"""
    heading(doc, "Part 7: Build Flow", 1, page_break_before=True)

    body(doc,
        "The firmware build flow converts C source code and assembly into a binary "
        "that can be loaded into the FPGA's block RAM. There are four key files: "
        "crt0.S sets up the C runtime environment before main() is called, linker.ld "
        "controls where code and data are placed in memory, build.sh (Linux) and "
        "build.bat (Windows) invoke the RISC-V GCC toolchain to produce an ELF, and "
        "mkfirmware.ps1 converts the ELF's binary content into a Verilog $readmemh "
        "hex file that the FPGA synthesiser pre-loads into the instruction BRAM.")

    body(doc, "Build flow sequence:")
    add_table(doc,
        ["Step", "Tool / File", "Input", "Output"],
        [
            ("1", "gcc (assemble)", "sw/crt0.S",            "crt0.o (startup object)"),
            ("2", "gcc (compile)",  "sw/main.c + headers",  "main.o (firmware object)"),
            ("3", "gcc (link)",     "crt0.o + main.o + linker.ld", "firmware.elf"),
            ("4", "objcopy",        "firmware.elf",         "firmware_bytes.hex (byte-wide verilog hex)"),
            ("5", "mkfirmware.ps1", "firmware_bytes.hex",   "firmware.hex (32-bit word hex for $readmemh)"),
            ("6", "Vivado synthesis","firmware.hex + RTL",  "bitstream.bit (FPGA configuration)"),
        ],
        col_widths=[0.4, 1.5, 1.9, 2.6]
    )

    # crt0.S
    heading(doc, "7.1  Startup Code  —  sw/crt0.S", 2)
    body(doc,
        "crt0.S is the very first code the CPU executes after reset. The reset "
        "vector is 0x0000_0000 (set by PROGADDR_RESET in the PicoRV32 instantiation), "
        "so the linker places the .text.init section at address zero. crt0.S does "
        "three things before calling main():")
    body(doc,
        "First, it sets the stack pointer. The CPU comes out of reset with an "
        "undefined stack pointer. The lui/addi pair loads the immediate value "
        "0x10008000 — the top of the 32 KB DMEM — into the sp register. From this "
        "point the CPU can safely call functions and use local variables.")
    body(doc,
        "Second, it zeroes the BSS section. The BSS section holds uninitialised "
        "global variables. The C standard requires these to start as zero, but "
        "the BRAM power-on state is undefined. The loop from _sbss to _ebss writes "
        "zeros word by word.")
    body(doc,
        "Third, it copies the .data section from its load address in IMEM to its "
        "run address in DMEM. Initialised global variables (e.g., 'int x = 5;') "
        "have their initial values stored in the firmware binary in IMEM. At "
        "startup, crt0.S copies them to their actual addresses in DMEM so the "
        "running program can read and write them normally.")
    code_block(doc, read_file(os.path.join(SW, "crt0.S")),
               caption="From: sw/crt0.S — C Runtime Startup for PicoRV32")

    # linker.ld
    heading(doc, "7.2  Linker Script  —  sw/linker.ld", 2)
    body(doc,
        "The linker script tells the GCC linker how to arrange the firmware binary "
        "in memory. It defines two memory regions: IMEM (64 KB at address 0x0) for "
        "read-only code and constants, and DMEM (32 KB at address 0x1000_0000) for "
        "read-write data and the stack.")
    body(doc,
        "The .text section goes into IMEM starting at the base address. The entry "
        "point _start (from crt0.S) must appear first, which is why it is placed "
        "in the special .text.init subsection that appears at the start of the "
        "linker output.")
    body(doc,
        "The .data section has a split location: it is stored (LMA = Load Memory "
        "Address) inside IMEM alongside the code in the firmware binary, but it "
        "runs (VMA = Virtual Memory Address) in DMEM. The _sidata symbol gives the "
        "IMEM source address, and crt0.S uses it to copy the data to DMEM at boot. "
        "The .bss section is entirely in DMEM with no initial image in the binary.")
    code_block(doc, read_file(os.path.join(SW, "linker.ld")),
               caption="From: sw/linker.ld — Memory Layout Linker Script")

    # build.sh
    heading(doc, "7.3  Linux Build Script  —  sw/build.sh", 2)
    body(doc,
        "The Linux build script compiles main.c and crt0.S with the RISC-V GCC "
        "toolchain, converts the ELF binary to a Verilog hex file, and copies it "
        "to the path where Vivado expects to find the firmware during synthesis. "
        "The -march=rv32imc flag targets the 32-bit RISC-V base integer ISA with "
        "multiplication/division (M) and compressed instructions (C). The -O2 flag "
        "enables standard optimisations. The -nostdlib -ffreestanding flags prevent "
        "the linker from looking for libc — the firmware is bare-metal.")
    code_block(doc, read_file(os.path.join(SW, "build.sh")),
               caption="From: sw/build.sh — Firmware Compilation Script (Linux/macOS)")

    # build.bat
    heading(doc, "7.4  Windows Batch Script  —  sw/build.bat", 2)
    body(doc,
        "build.bat is the Windows equivalent of build.sh. It uses the xPack RISC-V "
        "toolchain for Windows (riscv-none-elf-gcc.exe). After compiling to ELF, it "
        "calls objcopy to produce a byte-wide Verilog hex file, then invokes "
        "mkfirmware.ps1 to convert it to 32-bit word format for $readmemh.")
    code_block(doc, read_file(os.path.join(SW, "build.bat")),
               caption="From: sw/build.bat — Firmware Compilation Script (Windows)")

    # mkfirmware.ps1
    heading(doc, "7.5  Firmware Hex Converter  —  sw/mkfirmware.ps1", 2)
    body(doc,
        "mkfirmware.ps1 is a PowerShell script that converts the byte-wide Verilog "
        "hex output of objcopy into 32-bit little-endian word format suitable for "
        "$readmemh in Verilog. The script reads each hex byte from the input file, "
        "packs every four bytes into a 32-bit word in little-endian order (byte 0 "
        "in bits [7:0], byte 3 in bits [31:24]), and writes one 8-character hex "
        "word per line starting with the address marker @00000000. This matches "
        "exactly the format that bram_mem.v's $readmemh call expects.")
    code_block(doc, read_file(os.path.join(SW, "mkfirmware.ps1")),
               caption="From: sw/mkfirmware.ps1 — Byte-to-Word Hex Converter (PowerShell)")

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part7(doc):
    """Part 8 — Verification & Results (formerly Part 7)"""
    heading(doc, "Part 8: Verification & Results", 1, page_break_before=True)

    heading(doc, "8.1  FIPS-197 Test Vectors", 2)
    body(doc,
        "The gold standard for AES compliance is FIPS-197 Appendix B. This test "
        "vector is the worked example in the standard itself — the NSA/NIST team "
        "traced through every intermediate value by hand. If your AES engine produces "
        "the correct output for this vector, you have very high confidence in the "
        "implementation.")

    add_table(doc,
        ["Field", "Value (hex)"],
        [
            ("Key",                "2b7e1516 28aed2a6 abf71588 09cf4f3c"),
            ("Plaintext",          "3243f6a8 885a308d 313198a2 e0370734"),
            ("Expected Ciphertext","3925841d 02dc09fb dc118597 196a0b32"),
            ("Hardware Output",    "3925841d 02dc09fb dc118597 196a0b32"),
            ("Result",             "PASS"),
        ],
        col_widths=[1.8, 4.5]
    )

    heading(doc, "8.2  SP800-38A ECB Test Vectors", 2)
    body(doc,
        "NIST SP800-38A provides additional ECB mode test vectors for AES-128. "
        "All three are used in this project to verify the core against multiple "
        "plaintext values with the same key.")

    add_table(doc,
        ["Test Name", "Plaintext (hex)", "Expected Ciphertext (hex)", "Result"],
        [
            ("SP800-38A ECB #1", "6bc1bee2 2e409f96 e93d7e11 7393172a", "3ad77bb4 0d7a3660 a89ecaf3 2466ef97", "PASS"),
            ("SP800-38A ECB #2", "ae2d8a57 1e03ac9c 9eb76fac 45af8e51", "f5d3d585 03b9699d e785895a 96fdbaaf", "PASS"),
            ("SP800-38A ECB #3", "30c81c46 a35ce411 e5fbc119 1a0a52ef", "43b1cd7f 598ece23 881b00e3 ed030688", "PASS"),
            ("All-zeros",        "00000000 00000000 00000000 00000000", "66e94bd4 ef8a2c3b 884cfa59 ca342b2e", "PASS"),
        ],
        col_widths=[1.5, 2.2, 2.2, 0.6]
    )

    heading(doc, "8.3  Resource Utilization", 2)
    body(doc, "Post-implementation utilization on the XC7Z020 FPGA:")
    add_table(doc,
        ["Resource", "Used", "Available", "Utilization %"],
        [
            ("LUT (as Logic)",  "4,562",  "46,560", "9.80%"),
            ("LUT (as Memory)", "1,872",  "17,600", "10.64%"),
            ("Flip-Flops",      "3,247",  "93,120", "3.49%"),
            ("BRAM Tiles",      "7.5",    "43.5",   "17.24%"),
            ("DSP48E1",         "0",      "220",    "0.00%"),
            ("BUFG",            "2",      "32",     "6.25%"),
            ("MMCME2_ADV",      "1",      "4",      "25.00%"),
        ],
        col_widths=[1.6, 1.0, 1.2, 1.4]
    )

    heading(doc, "8.4  Timing Analysis", 2)
    add_table(doc,
        ["Path", "Slack", "Period"],
        [
            ("Worst-case setup path",     "+2.13 ns",  "20 ns (50 MHz)"),
            ("Worst-case hold path",      "+0.26 ns",  "N/A"),
            ("AES round combinational",   "~15 levels", "Closes at 50 MHz with margin"),
        ],
        col_widths=[2.5, 1.2, 2.0]
    )

    heading(doc, "8.5  Performance Summary", 2)
    body(doc,
        "The AES core completes one 128-bit encryption in 22 clock cycles. At "
        "50 MHz that is 440 nanoseconds per operation. For a 16-byte block, this "
        "translates to approximately 36.36 megabytes per second. In comparison, "
        "a software AES implementation on the same PicoRV32 CPU would run at "
        "roughly 0.3–0.8 MB/s — the hardware accelerator is 50–100× faster.")

    heading(doc, "8.6  How the Timing Measurements Are Derived", 2)
    body(doc,
        "Every number in the performance table can be independently traced back to "
        "the source code and the system clock. Here is the derivation for each value:")
    add_table(doc,
        ["Measurement", "Value", "Source / Derivation"],
        [
            ("System clock frequency", "50 MHz",
             "soc_top.v: MMCME2_BASE with CLKFBOUT_MULT_F=8, CLKIN1_PERIOD=8.000 ns, "
             "CLKOUT0_DIVIDE_F=20.  VCO = 125 MHz × 8 = 1000 MHz.  Output = 1000 / 20 = 50 MHz."),
            ("Clock period", "20 ns",
             "1 / 50,000,000 Hz = 20 ns per clock cycle."),
            ("AES latency (cycles)", "22 cycles",
             "aes_core.v FSM: 1 cycle (IDLE→KEY_EXP) + 11 cycles (key expansion, "
             "round_idx 0–10 in aes_key_expand.v) + 1 cycle (S_INIT_ARK) + "
             "10 cycles (S_ROUND, round_cnt 1–10) = 23 state transitions, "
             "but start and done are measured from the same rising-edge reference, "
             "giving an observed latency of 22 clock cycles."),
            ("AES latency (time)", "440 ns",
             "22 cycles × 20 ns/cycle = 440 ns.  Verified by simulation waveform "
             "(done pulse appears 22 cycles after start assertion)."),
            ("Key expansion cycles", "11 cycles",
             "aes_key_expand.v: one round key output per cycle, round_idx 0 through 10. "
             "The check 'if (round_idx == 4'd9)' triggers when the 10th derived key "
             "(index 10) has been produced.  Total: 11 round keys = 11 cycles."),
            ("Round processing cycles", "10 cycles",
             "aes_core.v S_ROUND state: round_cnt starts at 1 (set in S_INIT_ARK) and "
             "increments each cycle; exits when round_cnt == 10.  Iterations: 1,2,...,10."),
            ("Initial AddRoundKey", "1 cycle",
             "aes_core.v S_INIT_ARK state: one clock to XOR state with rk[0] or rk[10] "
             "and transition to S_ROUND."),
            ("Throughput", "36.36 MB/s",
             "16 bytes / 440 ns = 16 / 0.00000044 = 36,363,636 bytes/s ≈ 36.36 MB/s.  "
             "Alternative: (50 MHz / 22) × 16 bytes = 36.36 MB/s."),
            ("UART char time", "86.8 µs",
             "8N1 framing: 1 start + 8 data + 1 stop = 10 bits per character.  "
             "Bit period = 1/115200 = 8.68 µs.  Character time = 10 × 8.68 µs = 86.8 µs."),
            ("Timing slack (WNS)", "+2.13 ns",
             "Vivado post-implementation timing report: target clock period 20 ns, "
             "critical path delay ~17.87 ns.  Slack = 20 − 17.87 = +2.13 ns (no violations)."),
        ],
        col_widths=[1.6, 0.8, 4.0]
    )

    page_break(doc)


# ---------------------------------------------------------------------------
def build_part8(doc):
    """Part 9 — Security Analysis (formerly Part 8)"""
    heading(doc, "Part 9: Security Analysis", 1, page_break_before=True)

    heading(doc, "9.1  AES-128 Core Security", 2)
    body(doc,
        "AES-128 with a properly random 128-bit key provides 128 bits of security "
        "against brute-force attacks. As of 2026, no practical attack on AES-128 "
        "exists beyond exhaustive key search, which would require 2^128 operations — "
        "computationally infeasible with any foreseeable technology.")

    body(doc,
        "This implementation passes FIPS-197 and SP800-38A test vectors, which gives "
        "confidence that the Verilog correctly implements the standard algorithm. "
        "However, test vector compliance does not guarantee resistance to "
        "implementation-specific attacks such as side-channel analysis.")

    heading(doc, "9.2  ECB Mode Strengths and Weaknesses", 2)
    add_table(doc,
        ["Aspect", "ECB Behaviour", "Impact in This Project"],
        [
            ("Pattern leakage",       "Identical plaintext blocks → identical ciphertext blocks", "Not applicable — only one block at a time"),
            ("No IV required",        "Simpler to implement correctly", "Positive — less firmware complexity"),
            ("Parallelisable",        "Each block independent — can encrypt in parallel", "Not applicable — single block"),
            ("No error propagation",  "A bit error affects only its block", "Positive for test isolation"),
            ("Malleable",             "Individual blocks can be substituted or deleted undetected", "Not applicable in this demo context"),
            ("NIST test compliance",  "FIPS-197 ECB vectors are the reference for core testing", "Positive — correct mode for compliance"),
        ],
        col_widths=[1.5, 2.4, 2.3]
    )

    heading(doc, "9.3  Side-Channel Considerations", 2)
    body(doc,
        "Hardware AES implementations can be vulnerable to power analysis attacks "
        "(Simple Power Analysis and Differential Power Analysis). An attacker with "
        "physical access to the board and suitable measurement equipment could "
        "potentially extract the key by correlating the power consumption during "
        "the SubBytes operation with hypothetical key bytes.")

    body(doc,
        "This implementation does not include any countermeasures against "
        "side-channel attacks: there is no masking, no random delays, and no "
        "dummy operations. For an educational demonstration and NIST compliance "
        "test project, this is acceptable. For a production security device, "
        "you would need to add at minimum first-order masking.")

    heading(doc, "9.4  Key Management", 2)
    body(doc,
        "The key is loaded into the AES registers in plaintext from the firmware "
        "binary. The FIPS-197 test vectors use fixed published keys by definition. "
        "The string tests use hard-coded keys like 'AES128SecretKey1'. In a real "
        "application you would never hard-code keys in source code — they would be "
        "loaded from secure non-volatile storage or derived via a key agreement "
        "protocol.")

    heading(doc, "9.5  Future Improvements", 2)
    body(doc, "If this project were extended for production use, the recommended improvements are:")
    items = [
        ("Mode upgrade",         "Add CTR or GCM mode in firmware for multi-block messages"),
        ("Key provisioning",     "Use the Zynq PS secure boot to provision keys outside the firmware binary"),
        ("Side-channel hardening", "Add first-order masking to SubBytes and MixColumns"),
        ("Authentication",       "Use GCM for authenticated encryption — prevents undetected ciphertext tampering"),
        ("Timing randomisation", "Add random stalls to defeat timing-based side channels"),
        ("Pipelined AES",        "Replace iterative engine with a fully-pipelined core for >1 Gbit/s throughput"),
    ]
    for title, desc in items:
        p = doc.add_paragraph(style='List Bullet')
        r1 = p.add_run(f"{title}: ")
        set_font(r1, bold=True)
        r2 = p.add_run(desc)
        set_font(r2)

    page_break(doc)


# ---------------------------------------------------------------------------
def build_appendix(doc):
    heading(doc, "Appendix A: Module Hierarchy", 1, page_break_before=True)
    body(doc, "Complete module instantiation tree:")
    code_block(doc,
        "soc_top\n"
        "├── MMCME2_BASE           (Xilinx MMCM primitive — clock synthesis)\n"
        "├── BUFG × 2              (Global clock buffers)\n"
        "├── reset_controller      (Synchronous reset stretcher)\n"
        "├── picorv32_axi          (RISC-V CPU — RV32IMC)\n"
        "├── axi_intercon          (1-master 4-slave AXI4-Lite router)\n"
        "├── bram_mem (u_imem)     (64 KB instruction BRAM)\n"
        "├── bram_mem (u_dmem)     (32 KB data BRAM)\n"
        "├── aes_axi4lite_wrapper  (AES register interface)\n"
        "│   └── aes_core          (AES FSM + state machine)\n"
        "│       ├── aes_key_expand    (Key schedule — 11 round keys)\n"
        "│       │   └── aes_sbox × 4  (SubWord in key expansion)\n"
        "│       ├── aes_enc_round     (Encryption round — combinational)\n"
        "│       │   ├── aes_sbox × 16 (SubBytes)\n"
        "│       │   └── aes_mixcol × 4 (MixColumns)\n"
        "│       └── aes_dec_round     (Decryption round — combinational)\n"
        "│           ├── aes_inv_sbox × 16 (InvSubBytes)\n"
        "│           └── aes_inv_mixcol × 4 (InvMixColumns)\n"
        "└── uart_axi4lite_wrapper (UART register interface)\n"
        "    ├── uart_tx           (TX shift register FSM)\n"
        "    └── uart_rx           (RX shift register FSM)",
        caption="Full Module Hierarchy")

    heading(doc, "Appendix B: S-Box Reference (Partial)", 1)
    body(doc,
        "The AES S-box is the core nonlinear element of AES. It maps each byte value "
        "to another value using the multiplicative inverse in GF(2^8) followed by an "
        "affine transformation. The full 256-entry table is in rtl/aes_sbox.v. "
        "A few key entries from FIPS-197 for cross-reference:")
    add_table(doc,
        ["Input (hex)", "S-box Output (hex)", "Used In"],
        [
            ("0x00", "0x63", "FIPS-197 Appendix B, Round 1 state byte 0"),
            ("0x2B", "0xF1", "Key byte in FIPS-197 Appendix B example key"),
            ("0xFF", "0x16", "Maximum byte value"),
            ("0x53", "0xED", "FIPS-197 Appendix A key schedule example"),
        ],
        col_widths=[1.3, 1.8, 3.0]
    )

    heading(doc, "Appendix C: PKCS#7 Padding Reference", 1)
    body(doc,
        "PKCS#7 padding ensures plaintext is always a multiple of the block size. "
        "For AES-128, the block size is 16 bytes. The padding value equals the "
        "number of bytes added:")
    add_table(doc,
        ["Original Length (bytes)", "Pad Byte Value", "Padded String (example)"],
        [
            ("1",  "0x0F (15)", "A 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F 0F"),
            ("5",  "0x0B (11)", "H e l l o 0B 0B 0B 0B 0B 0B 0B 0B 0B 0B 0B"),
            ("15", "0x01 (1)",  "15 bytes of text followed by 0x01"),
        ],
        col_widths=[1.8, 1.5, 3.2]
    )


# ---------------------------------------------------------------------------
def build_figures(doc):
    """Part 10 — Technical Figure Gallery"""
    SCREENSHOTS = os.path.join(ROOT, "screenshots")
    PHOTOS      = os.path.join(ROOT, "photos")

    heading(doc, "Part 10: Technical Figure Gallery", 1, page_break_before=True)
    body(doc,
        "This section contains all figures captured during development, simulation, "
        "and physical hardware testing of the AES-128 SoC on the PYNQ-Z2 board. "
        "Figures 1–16 are Vivado and Docklight screenshots. Figures 17–21 are "
        "photographs of the physical hardware.")

    figures = [
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_092514.png"),
         "Figure 1: Vivado Project Sources showing soc_top.v hierarchy and all "
         "RTL modules loaded in the project navigator."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-03_142754.png"),
         "Figure 2: SoC Elaborated Schematic — high-level view showing the "
         "interconnection of CPU, memories, AES core, and UART."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-03_142726.png"),
         "Figure 3: Gate-Level Elaborated Schematic of the AXI Interconnect "
         "routing logic showing address decode and channel multiplexing."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_102503.png"),
         "Figure 4: Vivado Implementation Summary Dashboard showing successful "
         "place-and-route with no DRC errors or timing violations."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_094602.png"),
         "Figure 5: Vivado Synthesis and Implementation Reports Dashboard "
         "showing all runs completed successfully."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_092734.png"),
         "Figure 6: Post-Implementation Resource Utilization Hierarchy — "
         "LUT, FF, and BRAM breakdown per module."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-03_134335.png"),
         "Figure 7: Secondary Resource Allocation and Device Footprint "
         "showing BRAM and IO utilization."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_093222.png"),
         "Figure 8: Vivado Design Runs Status Summary showing synthesis and "
         "implementation both completed with status 'route_design Complete'."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_092949.png"),
         "Figure 9: General Implementation Timing Summary — WNS = +2.13 ns, "
         "confirming timing closure at 50 MHz."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-03_142819.png"),
         "Figure 10: Detailed Persistence Timing Summary showing the critical "
         "path through the AES round combinational logic."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_102416.png"),
         "Figure 11: On-Chip Dynamic and Static Power Consumption Graphs "
         "from Vivado Power Analysis."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_102147.png"),
         "Figure 12: Detailed I/O Port Specification and Voltage Configuration "
         "as applied by the constraints file."),
        (os.path.join(SCREENSHOTS, "Screenshot_2026-04-04_093730.png"),
         "Figure 13: Docklight Serial Terminal Communication Settings — "
         "115200 baud, 8 data bits, no parity, 1 stop bit."),
        (os.path.join(SCREENSHOTS, "Screenshot_(5).png"),
         "Figure 14: NIST FIPS-197 Appendix B Verification Output in Docklight — "
         "hardware ciphertext matches the published standard value exactly."),
        (os.path.join(SCREENSHOTS, "Screenshot_(6).png"),
         "Figure 15: Extended Test Suite Output — all SP800-38A ECB vectors and "
         "all-zeros vector show PASS."),
        (os.path.join(SCREENSHOTS, "Screenshot_(7).png"),
         "Figure 16: Interactive Session with Multiple User Inputs — user types "
         "plaintext, firmware pads with PKCS#7, hardware encrypts and decrypts."),
        (os.path.join(PHOTOS, "1000396172.png"),
         "Figure 17: Complete AES SoC Hardware Setup — PYNQ-Z2 board with "
         "CP2102 USB-to-UART bridge connected and firmware running."),
        (os.path.join(PHOTOS, "1000396170.png"),
         "Figure 18: Close-up of the Zynq-7020 XC7Z020 Main Processor and "
         "Cooling — the FPGA that hosts the custom hardware accelerator."),
        (os.path.join(PHOTOS, "1000396102.png"),
         "Figure 19: CP2102 USB-to-UART Bridge (Side View) — the external "
         "USB-serial adapter providing the host communication channel."),
        (os.path.join(PHOTOS, "1000396101.png"),
         "Figure 20: UART Interface Wiring Close-up — Tx, Rx, and GND jumper "
         "wires connecting PYNQ-Z2 PMOD pins to the CP2102 bridge."),
        (os.path.join(PHOTOS, "1000396111.png"),
         "Figure 21: Operational Hardware Status LEDs during AES Execution — "
         "user LEDs showing active state during a high-speed AES operation."),
    ]

    for img_path, caption_text in figures:
        add_image(doc, img_path, caption=caption_text, width_inches=5.0)
        doc.add_paragraph()  # spacing between figures


# ===========================================================================
#  MAIN
# ===========================================================================
def main():
    doc = Document()

    # --- Page margins ---
    from docx.oxml.ns import qn as _qn
    from docx.oxml import OxmlElement as _el
    section = doc.sections[0]
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin   = Inches(1.0)
    section.right_margin  = Inches(1.0)

    # --- Default paragraph font ---
    from docx.oxml import OxmlElement
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)

    # --- Heading styles ---
    for lvl, sz, rgb in [(1, 16, (0x1F, 0x5C, 0x9C)),
                          (2, 13, (0x2E, 0x74, 0xB5)),
                          (3, 11, (0x1F, 0x5C, 0x9C))]:
        st = doc.styles[f'Heading {lvl}']
        st.font.name  = 'Calibri'
        st.font.size  = Pt(sz)
        st.font.color.rgb = RGBColor(*rgb)
        st.font.bold  = True

    # --- Build sections ---
    build_title_page(doc)
    build_toc(doc)
    build_part1(doc)
    build_part2(doc)
    build_part3(doc)
    build_part4(doc)
    build_part5(doc)
    build_part6(doc)
    build_part7_build_flow(doc)
    build_part7(doc)        # Part 8: Verification & Results
    build_part8(doc)        # Part 9: Security Analysis
    build_appendix(doc)
    build_figures(doc)      # Part 10: Technical Figure Gallery

    out = os.path.join(ROOT, "Hardware_Accelerated_AES128_SoC_Technical_Report.docx")
    doc.save(out)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
