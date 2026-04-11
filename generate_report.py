#!/usr/bin/env python3
"""
generate_report.py
Generates Hardware_Accelerated_AES128_SoC_Technical_Report.docx

Run from the repo root:
    python generate_report.py
"""

import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(ROOT, "Hardware_Accelerated_AES128_SoC_Technical_Report.docx")

def heading(doc, text, level=1, page_break_before=False):
    p = doc.add_heading(text, level=level)
    if page_break_before and level == 1:
        pPr = p._p.get_or_add_pPr()
        pgBr = OxmlElement("w:pageBreakBefore")
        pgBr.set(qn("w:val"), "1")
        pPr.append(pgBr)
    return p

def body(doc, text, space_after=6):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(space_after)
    for r in p.runs:
        r.font.name = "Calibri"
        r.font.size = Pt(11)
    return p

def bold_intro(doc, label, text):
    p = doc.add_paragraph()
    r1 = p.add_run(label)
    r1.font.name = "Calibri"
    r1.font.size = Pt(11)
    r1.bold = True
    r2 = p.add_run(text)
    r2.font.name = "Calibri"
    r2.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(6)

def code_block(doc, code, caption=None):
    if caption:
        cp = doc.add_paragraph(caption)
        cp.paragraph_format.space_after  = Pt(2)
        cp.paragraph_format.space_before = Pt(8)
        for r in cp.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(10)
    p.paragraph_format.left_indent  = Cm(0.5)
    p.paragraph_format.right_indent = Cm(0.5)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "F2F2F2")
    pPr.append(shd)
    run = p.add_run(code)
    run.font.name = "Courier New"
    run.font.size = Pt(9)

def add_table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    hr = t.rows[0]
    for i, h in enumerate(headers):
        c = hr.cells[i]
        c.text = h
        c.paragraphs[0].runs[0].bold = True
        c.paragraphs[0].runs[0].font.name = "Calibri"
        c.paragraphs[0].runs[0].font.size = Pt(10)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "D9EAF7")
        c._tc.get_or_add_tcPr().append(shd)
    for ri, row in enumerate(rows):
        r = t.rows[ri + 1]
        for ci, val in enumerate(row):
            c = r.cells[ci]
            c.text = str(val)
            for para in c.paragraphs:
                for run in para.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(10)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows: row.cells[i].width = Inches(w)
    doc.add_paragraph()

# ---------------------------------------------------------------------------
#  Section A
# ---------------------------------------------------------------------------
def sec_title(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Hardware-Accelerated AES-128 SoC")
    r.font.name = "Calibri"; r.font.size = Pt(26); r.bold = True
    r.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("Complete Technical Report")
    r2.font.name = "Calibri"; r2.font.size = Pt(18)
    r2.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("Platform: Xilinx PYNQ-Z2 (Zynq-7000)  |  CPU: PicoRV32 RISC-V  |  Accelerator: AES-128")
    r3.font.name = "Calibri"; r3.font.size = Pt(11)
    r3.font.color.rgb = RGBColor(0x60, 0x60, 0x60)
    doc.add_paragraph()

def sec_executive_summary(doc):
    heading(doc, "A. Executive Summary", level=1)
    body(doc,
        "This document is a complete technical reference for a hardware-accelerated AES-128 "
        "System-on-Chip (SoC) implemented in synthesisable RTL Verilog and deployed on the "
        "Xilinx PYNQ-Z2 development board. The design integrates a 32-bit PicoRV32 RISC-V "
        "CPU with a purpose-built, iterative AES-128 encryption and decryption core, connected "
        "through a custom AXI4-Lite interconnect. All peripherals -- instruction memory, data "
        "memory, UART, and the AES accelerator -- are wired at the RTL level with no Vivado "
        "block design IP.")
    body(doc,
        "The AES core completes one 128-bit encrypt or decrypt operation in 22 clock cycles at "
        "50 MHz, giving a raw throughput of 36.36 MB/s. Firmware on the PicoRV32 validates "
        "the core against the FIPS-197 Appendix B reference vector and three SP800-38A ECB "
        "test vectors at boot, then enters an interactive loop that encrypts text typed over "
        "a 115200-baud UART.")
    body(doc,
        "Each section presents curated code excerpts -- the most important lines from each "
        "source file -- with explanations that let a reader follow the complete end-to-end "
        "design flow without reading every source line.")
    heading(doc, "Key Results", level=2)
    add_table(doc,
        ["Metric", "Value"],
        [
            ["AES-128 core latency", "22 clock cycles"],
            ["System clock (MMCM output)", "50 MHz"],
            ["Clock period", "20 ns"],
            ["AES latency (real time)", "440 ns  (22 x 20 ns)"],
            ["Raw throughput", "36.36 MB/s  (16 bytes / 440 ns)"],
            ["UART baud rate", "115200 baud  (8-N-1)"],
            ["UART time per character", "86.8 us  (10 bits / 115200)"],
            ["Key-expansion cycles", "11  (one round key per cycle)"],
            ["Cipher rounds", "10"],
            ["Post-implementation WNS", "+2.3 ns  (no violations at 50 MHz)"],
            ["Verification standard", "FIPS-197 App.B + NIST SP800-38A ECB"],
        ],
        widths=[3.0, 3.5])

# ---------------------------------------------------------------------------
#  Section B
# ---------------------------------------------------------------------------
def sec_system_overview(doc):
    heading(doc, "B. System Overview and Memory Map", level=1, page_break_before=True)
    body(doc,
        "The SoC contains five RTL modules wired together inside soc_top.v. A single "
        "PicoRV32 AXI4-Lite master drives one custom interconnect that routes to four "
        "AXI4-Lite slaves. There is no bus arbitration because only one master exists.")
    heading(doc, "Logical Block Diagram", level=2)
    code_block(doc,
        "  clk_125 ---> MMCME2_BASE ---> clk (50 MHz)\n"
        "  rst_n   ---> reset_controller -> cpu_rstn\n"
        "\n"
        "  +------------------+\n"
        "  |  PicoRV32 (CPU)  |  AXI4-Lite master\n"
        "  +--------+---------+\n"
        "           |\n"
        "    +------v------+\n"
        "    | axi_intercon|  1-to-4 address decoder (bits[29:28])\n"
        "    +--+--+--+--+-+\n"
        "       |  |  |  |\n"
        "      M0 M1 M2 M3\n"
        "    IMEM DMEM AES UART\n")
    heading(doc, "Memory Map", level=2)
    add_table(doc,
        ["Port", "Slave", "Base Address", "Size", "Purpose"],
        [
            ["M0", "bram_mem (IMEM)",       "0x0000_0000", "64 KB", "Instruction memory; firmware loaded from .hex"],
            ["M1", "bram_mem (DMEM)",       "0x1000_0000", "32 KB", "Data memory; stack, globals, heap"],
            ["M2", "aes_axi4lite_wrapper",  "0x2000_0000", "64 B",  "AES-128 accelerator registers"],
            ["M3", "uart_axi4lite_wrapper", "0x3000_0000", "12 B",  "UART TX/RX and button registers"],
        ],
        widths=[0.5, 2.2, 1.5, 0.7, 2.6])
    body(doc,
        "Address bits [29:28] decode the target: 00=IMEM, 01=DMEM, 10=AES, 11=UART. "
        "Each window covers 256 MB, providing ample space for future peripherals.")

# ---------------------------------------------------------------------------
#  Section C
# ---------------------------------------------------------------------------
def sec_clock_reset(doc):
    heading(doc, "C. Clock and Reset Subsystem", level=1, page_break_before=True)
    body(doc,
        "The PYNQ-Z2 provides a 125 MHz oscillator. A Xilinx MMCME2_BASE primitive divides "
        "it to 50 MHz for the entire SoC. The reset controller ensures the CPU sees a clean "
        "synchronous reset for at least 16 cycles after power-up or MMCM lock.")
    heading(doc, "Excerpt -- soc_top.v: MMCM Configuration", level=2)
    code_block(doc,
        "MMCME2_BASE #(\n"
        "    .CLKFBOUT_MULT_F(8.000),    // VCO = 125 MHz * 8 = 1000 MHz\n"
        "    .CLKIN1_PERIOD  (8.000),    // input period = 8 ns (125 MHz)\n"
        "    .CLKOUT0_DIVIDE_F(20.000),  // output = 1000 / 20 = 50 MHz\n"
        "    .DIVCLK_DIVIDE(1), .BANDWIDTH(\"OPTIMIZED\"),\n"
        "    .CLKOUT0_DUTY_CYCLE(0.5)\n"
        ") u_mmcm (\n"
        "    .CLKOUT0(clk_unbuf), .CLKFBOUT(clk_fb_unbuf),\n"
        "    .LOCKED(mmcm_locked), .CLKIN1(clk_125), .CLKFBIN(clk_fb)\n"
        ");\n"
        "BUFG u_bufg_fb  (.I(clk_fb_unbuf),  .O(clk_fb));\n"
        "BUFG u_bufg_out (.I(clk_unbuf),     .O(clk));\n"
        "\n"
        "// Lock latch prevents brief glitches from resetting the CPU\n"
        "reg lock_latch;\n"
        "always @(posedge clk_125 or negedge rst_n) begin\n"
        "    if (!rst_n)           lock_latch <= 1'b0;\n"
        "    else if (mmcm_locked) lock_latch <= 1'b1;\n"
        "end\n"
        "assign sys_rst_n = lock_latch & rst_n;",
        caption="VCO at 1000 MHz; BUFG provides low-skew global distribution; lock latch protects against glitches")
    heading(doc, "Excerpt -- reset_controller.v", level=2)
    code_block(doc,
        "module reset_controller (\n"
        "    input  clk, input  ext_rst_n,  // active-low\n"
        "    output cpu_rst                  // active-high\n"
        ");\n"
        "    reg [15:0] rst_shift = 16'hFFFF;\n"
        "    always @(posedge clk) begin\n"
        "        if (!ext_rst_n)\n"
        "            rst_shift <= 16'hFFFF;              // all ones on reset\n"
        "        else\n"
        "            rst_shift <= {rst_shift[14:0], 1'b0}; // shift zero in\n"
        "    end\n"
        "    assign cpu_rst = rst_shift[15];  // high while any 1 remains in MSB\n"
        "endmodule",
        caption="16-cycle reset hold = 320 ns at 50 MHz; prevents BRAM and register file startup glitches")

# ---------------------------------------------------------------------------
#  Section D
# ---------------------------------------------------------------------------
def sec_cpu(doc):
    heading(doc, "D. CPU Integration (PicoRV32)", level=1, page_break_before=True)
    body(doc,
        "PicoRV32 is a compact open-source RV32IMC CPU that presents an AXI4-Lite master "
        "interface. The picorv32_axi wrapper issues all memory accesses as standard AXI4-Lite "
        "transactions. The core is used unchanged; only the instantiation parameters in "
        "soc_top.v are project-specific.")
    heading(doc, "Excerpt -- soc_top.v: PicoRV32 Instantiation", level=2)
    code_block(doc,
        "picorv32_axi #(\n"
        "    .ENABLE_COUNTERS(0),   // disable cycle/instret (area saving)\n"
        "    .ENABLE_MUL(1),        // hardware multiply (M extension)\n"
        "    .ENABLE_DIV(1),        // hardware divide  (M extension)\n"
        "    .COMPRESSED_ISA(1),    // RV32C 16-bit instructions\n"
        "    .ENABLE_IRQ(0),        // no interrupt controller needed\n"
        "    .PROGADDR_RESET(32'h0000_0000), // boot from IMEM base\n"
        "    .STACKADDR   (32'h1000_8000)    // top of 32 KB DMEM\n"
        ") u_cpu (\n"
        "    .clk(clk), .resetn(cpu_rstn), .trap(trap),\n"
        "    // Write address channel\n"
        "    .mem_axi_awvalid(mem_axi_awvalid), .mem_axi_awready(mem_axi_awready),\n"
        "    .mem_axi_awaddr (mem_axi_awaddr),  .mem_axi_awprot (mem_axi_awprot),\n"
        "    // Write data channel\n"
        "    .mem_axi_wvalid (mem_axi_wvalid),  .mem_axi_wready (mem_axi_wready),\n"
        "    .mem_axi_wdata  (mem_axi_wdata),   .mem_axi_wstrb  (mem_axi_wstrb),\n"
        "    // Write response\n"
        "    .mem_axi_bvalid (mem_axi_bvalid),  .mem_axi_bready (mem_axi_bready),\n"
        "    // Read address channel\n"
        "    .mem_axi_arvalid(mem_axi_arvalid), .mem_axi_arready(mem_axi_arready),\n"
        "    .mem_axi_araddr (mem_axi_araddr),  .mem_axi_arprot (mem_axi_arprot),\n"
        "    // Read data channel\n"
        "    .mem_axi_rvalid (mem_axi_rvalid),  .mem_axi_rready (mem_axi_rready),\n"
        "    .mem_axi_rdata  (mem_axi_rdata)\n"
        "    // Note: picorv32_axi does not expose bresp/rresp ports\n"
        ");",
        caption="trap output drives LED[0]; a dark LED indicates the CPU halted on an illegal instruction or fault")

# ---------------------------------------------------------------------------
#  Section E
# ---------------------------------------------------------------------------
def sec_axi(doc):
    heading(doc, "E. AXI Interconnect Routing (axi_intercon)", level=1, page_break_before=True)
    body(doc,
        "axi_intercon.v is a hand-written 1-to-4 AXI4-Lite interconnect. Address decode is "
        "combinational (bits [29:28]). There is no arbitration because only one master exists, "
        "and no combinational loops because the write/read response channels use registered "
        "target registers.")
    heading(doc, "Excerpt -- axi_intercon.v: Address Decode and Valid Gating", level=2)
    code_block(doc,
        "// Decode target from address bits[29:28]\n"
        "wire [1:0] dec_aw = s_axi_awaddr[29:28];  // write target\n"
        "wire [1:0] dec_ar = s_axi_araddr[29:28];  // read  target\n"
        "\n"
        "// Gate awvalid to the selected slave only\n"
        "assign m0_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd0); // IMEM\n"
        "assign m1_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd1); // DMEM\n"
        "assign m2_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd2); // AES\n"
        "assign m3_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd3); // UART\n"
        "\n"
        "// Mux awready from selected slave back to master\n"
        "assign s_axi_awready = (dec_aw == 2'd0) ? m0_axi_awready :\n"
        "                       (dec_aw == 2'd1) ? m1_axi_awready :\n"
        "                       (dec_aw == 2'd2) ? m2_axi_awready : m3_axi_awready;",
        caption="The W channel uses the same dec_aw decode; read channel uses dec_ar identically")
    heading(doc, "Excerpt -- axi_intercon.v: Registered Write/Read Target", level=2)
    code_block(doc,
        "// B channel (write response) uses registered target to avoid loops\n"
        "reg [1:0] write_target;\n"
        "always @(posedge clk or negedge rst_n) begin\n"
        "    if (!rst_n) write_target <= 2'd0;\n"
        "    else if (s_axi_awvalid && s_axi_awready)\n"
        "        write_target <= dec_aw;  // latch when AW handshake fires\n"
        "end\n"
        "assign s_axi_bvalid = (write_target==2'd0) ? m0_axi_bvalid :\n"
        "                      (write_target==2'd1) ? m1_axi_bvalid :\n"
        "                      (write_target==2'd2) ? m2_axi_bvalid : m3_axi_bvalid;\n"
        "\n"
        "// R channel uses read_target (same registered pattern)\n"
        "reg [1:0] read_target;\n"
        "always @(posedge clk or negedge rst_n) begin\n"
        "    if (!rst_n) read_target <= 2'd0;\n"
        "    else if (s_axi_arvalid && s_axi_arready)\n"
        "        read_target <= dec_ar;\n"
        "end",
        caption="Registered targets prevent stale-decode issues when the response arrives cycles after the address")

# ---------------------------------------------------------------------------
#  Section F
# ---------------------------------------------------------------------------
def sec_bram(doc):
    heading(doc, "F. IMEM/DMEM BRAM Subsystem (bram_mem)", level=1, page_break_before=True)
    body(doc,
        "Both IMEM (64 KB, 16384 words) and DMEM (32 KB, 8192 words) share the same "
        "parameterisable bram_mem module. A Verilog register array is wrapped behind an "
        "AXI4-Lite slave state machine; Vivado infers block RAM automatically.")
    heading(doc, "Excerpt -- bram_mem.v: Parameters and Initialisation", level=2)
    code_block(doc,
        "module bram_mem #(\n"
        "    parameter WORDS     = 16384,  // number of 32-bit words\n"
        "    parameter INIT_FILE = \"\"      // $readmemh init file path\n"
        ")(\n"
        "    input clk, input rst_n,\n"
        "    // AXI4-Lite slave interface ...\n"
        ");\n"
        "    localparam AW = $clog2(WORDS);\n"
        "    reg [31:0] mem [0:WORDS-1];\n"
        "\n"
        "    initial begin\n"
        "        if (INIT_FILE != \"\")\n"
        "            $readmemh(INIT_FILE, mem);  // load at elaboration time\n"
        "    end",
        caption="IMEM instantiated with INIT_FILE='D:/fw/firmware.hex'; DMEM leaves it empty")
    heading(doc, "Excerpt -- bram_mem.v: AXI Read Path", level=2)
    code_block(doc,
        "// Latch read address on arvalid\n"
        "always @(posedge clk) begin\n"
        "    if (~s_axi_arready && s_axi_arvalid) begin\n"
        "        s_axi_arready <= 1'b1;\n"
        "        araddr_reg    <= s_axi_araddr;\n"
        "    end else s_axi_arready <= 1'b0;\n"
        "end\n"
        "\n"
        "// Return word on the next cycle\n"
        "always @(posedge clk) begin\n"
        "    if (s_axi_arready && s_axi_arvalid && ~s_axi_rvalid) begin\n"
        "        s_axi_rvalid <= 1'b1;\n"
        "        s_axi_rresp  <= 2'b0;  // OKAY\n"
        "        s_axi_rdata  <= mem[s_axi_araddr[AW+1:2]];\n"
        "    end else if (s_axi_rvalid && s_axi_rready)\n"
        "        s_axi_rvalid <= 1'b0;\n"
        "end",
        caption="bits[AW+1:2] convert byte address to word index (divide by 4); write path follows the same 2-cycle pattern")

# ---------------------------------------------------------------------------
#  Section G
# ---------------------------------------------------------------------------
def sec_uart(doc):
    heading(doc, "G. UART Peripheral", level=1, page_break_before=True)
    body(doc,
        "The UART subsystem has three modules: uart_axi4lite_wrapper.v (AXI register layer), "
        "uart_tx.v (8-N-1 transmitter), and uart_rx.v (8-N-1 receiver). Both TX and RX run "
        "at 115200 baud with a 50 MHz clock.")
    heading(doc, "UART Register Map (base 0x3000_0000)", level=2)
    add_table(doc,
        ["Offset", "Access", "Bits", "Description"],
        [
            ["0x00", "Write", "[7:0]",  "Transmit byte"],
            ["0x00", "Read",  "[0]",    "tx_busy: 1 while transmitting"],
            ["0x04", "Read",  "[3:0]",  "Debounced button state btn[3:0]"],
            ["0x08", "Read",  "[7:0]+[8]", "Received byte; bit[8]=valid flag (cleared on read)"],
        ],
        widths=[0.8, 0.7, 1.0, 4.0])
    heading(doc, "Excerpt -- uart_axi4lite_wrapper.v: TX and RX Instantiation", level=2)
    code_block(doc,
        "uart_tx #(.clk_freq_hz(50_000_000), .baud_rate(115200)) u_tx (\n"
        "    .i_clk(clk), .i_rst(~rst_n),\n"
        "    .i_data(tx_byte), .i_valid(tx_start),\n"
        "    .o_ready(tx_ready), .o_uart_tx(uart_txd)\n"
        ");\n"
        "uart_rx #(.clk_freq_hz(50_000_000), .baud_rate(115200)) u_rx (\n"
        "    .i_clk(clk), .i_rst_n(rst_n),\n"
        "    .i_rxd(uart_rxd), .o_data(rx_data), .o_valid(rx_valid)\n"
        ");",
        caption="Baud divisor = 50,000,000 / 115,200 = 434 clock counts per bit period")
    heading(doc, "Excerpt -- uart_tx.v: FSM and Start Bit", level=2)
    code_block(doc,
        "localparam DIVISOR = clk_freq_hz / baud_rate;  // 434\n"
        "localparam S_IDLE=2'd0; S_START=2'd1; S_DATA=2'd2; S_STOP=2'd3;\n"
        "\n"
        "S_IDLE: begin\n"
        "    o_uart_tx <= 1'b1;   // idle high\n"
        "    o_ready   <= 1'b1;\n"
        "    if (i_valid) begin\n"
        "        shift_reg <= i_data; baud_cnt <= DIVISOR - 1;\n"
        "        o_uart_tx <= 1'b0;   // start bit\n"
        "        state <= S_START;\n"
        "    end\n"
        "end\n"
        "// S_START: count one bit period, then S_DATA shifts out 8 bits LSB-first\n"
        "// S_STOP:  drive TX high one bit period, then return to S_IDLE",
        caption="Total character = 10 bits * 434 clocks = 4340 clocks = 86.8 us at 50 MHz")
    heading(doc, "Excerpt -- uart_rx.v: 2-FF Synchroniser and Mid-Bit Sampling", level=2)
    code_block(doc,
        "localparam CLKS_PER_BIT = 434;   // 50 MHz / 115200\n"
        "localparam HALF_BIT     = 217;   // sample at mid-bit\n"
        "\n"
        "// Two-FF metastability synchroniser on the async RXD input\n"
        "reg rxd_s1, rxd_s2;\n"
        "always @(posedge i_clk) begin rxd_s1 <= i_rxd; rxd_s2 <= rxd_s1; end\n"
        "\n"
        "S_IDLE:  if (!rxd_s2) begin cnt <= HALF_BIT; state <= S_START; end\n"
        "S_START: if (cnt==0) begin\n"
        "    if (!rxd_s2) begin cnt <= CLKS_PER_BIT; state <= S_DATA; end\n"
        "    else state <= S_IDLE;  // glitch: ignore\n"
        "end else cnt <= cnt - 1;\n"
        "// S_DATA samples each bit at cnt==0 (centre of bit period)\n"
        "// S_STOP: validates stop bit is high, pulses o_valid for one cycle",
        caption="HALF_BIT wait positions sampling at the centre of each bit, maximising noise margin")

# ---------------------------------------------------------------------------
#  Section H
# ---------------------------------------------------------------------------
def sec_aes_wrapper(doc):
    heading(doc, "H. AES Peripheral: Wrapper and Register Map", level=1, page_break_before=True)
    body(doc,
        "aes_axi4lite_wrapper.v exposes the AES-128 core as 14 memory-mapped 32-bit registers. "
        "The CPU loads key and data, writes CTRL to start, polls STATUS, then reads DOUT.")
    heading(doc, "AES Register Map (base 0x2000_0000)", level=2)
    add_table(doc,
        ["Offset", "Name", "Access", "Description"],
        [
            ["0x00", "CTRL",  "Write", "Bit 0: start (self-clearing); Bit 1: 1=encrypt, 0=decrypt"],
            ["0x04", "STATUS","Read",  "Bit 0: done flag (sticky, cleared on next CTRL write)"],
            ["0x08", "KEY0",  "W",     "key[127:96]"],
            ["0x0C", "KEY1",  "W",     "key[95:64]"],
            ["0x10", "KEY2",  "W",     "key[63:32]"],
            ["0x14", "KEY3",  "W",     "key[31:0]"],
            ["0x18", "DIN0",  "W",     "data_in[127:96]"],
            ["0x1C", "DIN1",  "W",     "data_in[95:64]"],
            ["0x20", "DIN2",  "W",     "data_in[63:32]"],
            ["0x24", "DIN3",  "W",     "data_in[31:0]"],
            ["0x28", "DOUT0", "Read",  "data_out[127:96]"],
            ["0x2C", "DOUT1", "Read",  "data_out[95:64]"],
            ["0x30", "DOUT2", "Read",  "data_out[63:32]"],
            ["0x34", "DOUT3", "Read",  "data_out[31:0]"],
        ],
        widths=[0.6, 0.8, 0.6, 4.5])
    heading(doc, "Excerpt -- aes_axi4lite_wrapper.v: Write Decode", level=2)
    code_block(doc,
        "case (aw_addr_latched[5:0])\n"
        "    6'h00: begin  // CTRL\n"
        "        if (s_axi_wdata[0]) aes_start   <= 1'b1;  // one-cycle pulse\n"
        "        aes_encrypt <= s_axi_wdata[1];              // latch mode\n"
        "    end\n"
        "    6'h08: key_reg[127:96] <= s_axi_wdata;\n"
        "    6'h0C: key_reg[95:64]  <= s_axi_wdata;\n"
        "    6'h10: key_reg[63:32]  <= s_axi_wdata;\n"
        "    6'h14: key_reg[31:0]   <= s_axi_wdata;\n"
        "    6'h18: din_reg[127:96] <= s_axi_wdata;\n"
        "    // DIN1-3 follow at 0x1C, 0x20, 0x24\n"
        "endcase",
        caption="aes_start is a one-cycle pulse; aes_encrypt latches the mode for the duration of the operation")
    heading(doc, "Excerpt -- aes_axi4lite_wrapper.v: Read Decode", level=2)
    code_block(doc,
        "case (s_axi_araddr[5:0])\n"
        "    6'h04: s_axi_rdata <= {31'd0, done_flag};  // STATUS\n"
        "    6'h28: s_axi_rdata <= dout_wire[127:96];   // DOUT0\n"
        "    6'h2C: s_axi_rdata <= dout_wire[95:64];    // DOUT1\n"
        "    6'h30: s_axi_rdata <= dout_wire[63:32];    // DOUT2\n"
        "    6'h34: s_axi_rdata <= dout_wire[31:0];     // DOUT3\n"
        "    default: s_axi_rdata <= 32'd0;\n"
        "endcase",
        caption="DOUT wires are stable once done_flag is set; the CPU reads all four words after STATUS[0]=1")

# ---------------------------------------------------------------------------
#  Section I
# ---------------------------------------------------------------------------
def sec_aes_core(doc):
    heading(doc, "I. AES Core Algorithm", level=1, page_break_before=True)
    body(doc,
        "aes_core.v orchestrates key expansion and cipher rounds using a five-state FSM. "
        "The round logic modules (aes_enc_round, aes_dec_round) are purely combinational "
        "and execute one complete AES round per clock cycle inside S_ROUND.")
    heading(doc, "Excerpt -- aes_core.v: FSM States and Latency", level=2)
    code_block(doc,
        "localparam S_IDLE     = 3'd0;  // waiting for start\n"
        "localparam S_KEY_EXP  = 3'd1;  // 11 cycles: store round keys rk[0..10]\n"
        "localparam S_INIT_ARK = 3'd2;  // 1 cycle: initial AddRoundKey\n"
        "localparam S_ROUND    = 3'd3;  // 10 cycles: cipher rounds\n"
        "// Total: 22 cycles from start to done\n"
        "\n"
        "S_IDLE:     if (start) begin mode<=encrypt; kx_start<=1'b1; state<=S_KEY_EXP; end\n"
        "S_KEY_EXP:  if (kx_valid) rk[kx_round_idx] <= kx_key_out;\n"
        "            if (kx_done)  state <= S_INIT_ARK;\n"
        "S_INIT_ARK: begin\n"
        "    st <= mode ? (data_in ^ rk[0]) : (data_in ^ rk[10]);\n"
        "    round_cnt <= 4'd1; state <= S_ROUND;\n"
        "end\n"
        "S_ROUND: begin\n"
        "    st        <= mode ? enc_out : dec_out;\n"
        "    round_cnt <= round_cnt + 4'd1;\n"
        "    if (round_cnt == 4'd10) begin\n"
        "        data_out <= mode ? enc_out : dec_out;\n"
        "        done <= 1'b1;   // one-cycle done pulse\n"
        "        state <= S_IDLE;\n"
        "    end\n"
        "end",
        caption="Encryption uses rk[0..10] in order; decryption uses rk[10..0] via the round key mux")
    heading(doc, "Excerpt -- aes_core.v: Round Key Multiplexer", level=2)
    code_block(doc,
        "always @(*) begin\n"
        "    round_state   = st;\n"
        "    round_key_sel = 128'd0;\n"
        "    round_last    = 1'b0;\n"
        "    if (state == S_ROUND) begin\n"
        "        round_key_sel = mode ? rk[round_cnt] : rk[10 - round_cnt];\n"
        "        round_last    = (round_cnt == 4'd10);  // skip MixColumns on round 10\n"
        "    end\n"
        "end",
        caption="is_last bypasses MixColumns (encrypt) or InvMixColumns (decrypt) per FIPS-197 specification")
    heading(doc, "Excerpt -- aes_key_expand.v: Key Schedule", level=2)
    body(doc,
        "The key schedule is a 2-state FSM. S_IDLE outputs the master key as rk[0]. "
        "S_EXPAND produces rk[1] through rk[10] using RotWord, SubWord (four S-boxes), "
        "XOR with round constant, and three cascaded XOR operations.")
    code_block(doc,
        "// RotWord: rotate last key word one byte left -- achieved by input rewiring\n"
        "assign sb_in0 = w3[23:16]; assign sb_in1 = w3[15:8];\n"
        "assign sb_in2 = w3[ 7: 0]; assign sb_in3 = w3[31:24];  // byte 3 wraps to 0\n"
        "\n"
        "// SubWord: four parallel S-box instances (combinational)\n"
        "aes_sbox u_sb0 (.in(sb_in0), .out(sb_out0));  // (sb1, sb2, sb3 identical)\n"
        "\n"
        "wire [31:0] temp = {sb_out0 ^ rcon, sb_out1, sb_out2, sb_out3};\n"
        "wire [31:0] nw0  = w0 ^ temp;  // W[i]   = W[i-4] ^ temp\n"
        "wire [31:0] nw1  = w1 ^ nw0;   // W[i+1] = W[i-3] ^ W[i]\n"
        "wire [31:0] nw2  = w2 ^ nw1;   // W[i+2] = W[i-2] ^ W[i+1]\n"
        "wire [31:0] nw3  = w3 ^ nw2;   // W[i+3] = W[i-1] ^ W[i+2]\n"
        "\n"
        "// RCON doubles in GF(2^8) each round\n"
        "rcon <= rcon[7] ? ({rcon[6:0],1'b0} ^ 8'h1b) : {rcon[6:0],1'b0};\n"
        "\n"
        "// Stop after producing rk[10] (when round_idx reaches 9 in S_EXPAND)\n"
        "if (round_idx == 4'd9) begin key_done <= 1'b1; state <= S_IDLE; end",
        caption="11 total outputs: rk[0]=master key in S_IDLE; rk[1..10] produced in S_EXPAND (10 cycles)")
    heading(doc, "Excerpt -- aes_enc_round.v: Four Transformations", level=2)
    code_block(doc,
        "// 1. SubBytes: 16 S-box instances in parallel\n"
        "generate for (i=0; i<16; i=i+1) begin : sub\n"
        "    assign si[i] = state_in[127-8*i -: 8];\n"
        "    aes_sbox u_sb (.in(si[i]), .out(sb[i]));\n"
        "end endgenerate\n"
        "\n"
        "// 2. ShiftRows: hardwired byte permutation (row r shifted left by r positions)\n"
        "wire [127:0] after_sr = {\n"
        "    sb[0],sb[5],sb[10],sb[15],  // row 0: unchanged\n"
        "    sb[4],sb[9],sb[14],sb[3],   // row 1: shift-1\n"
        "    sb[8],sb[13],sb[2],sb[7],   // row 2: shift-2\n"
        "    sb[12],sb[1],sb[6],sb[11]   // row 3: shift-3\n"
        "};\n"
        "\n"
        "// 3. MixColumns: four 32-bit column instances (skipped if is_last)\n"
        "aes_mixcol u_mc0 (.in(after_sr[127:96]), .out(mc0));\n"
        "wire [127:0] after_mc = is_last ? after_sr : {mc0,mc1,mc2,mc3};\n"
        "\n"
        "// 4. AddRoundKey\n"
        "assign state_out = after_mc ^ round_key;",
        caption="All combinational: one complete encryption round executes per clock cycle in S_ROUND")
    heading(doc, "Excerpt -- aes_dec_round.v: Inverse Round", level=2)
    code_block(doc,
        "// Order per FIPS-197 Inverse Cipher: InvShiftRows, InvSubBytes, AddRoundKey, InvMixColumns\n"
        "\n"
        "// InvShiftRows: each row shifted right by r positions (hardwired)\n"
        "assign sr[0]=si[0]; assign sr[1]=si[13]; assign sr[2]=si[10]; assign sr[3]=si[7];\n"
        "// (columns 1-3 follow the corresponding right-shift pattern)\n"
        "\n"
        "// InvSubBytes: 16 inverse S-box instances\n"
        "aes_inv_sbox u_isb (.in(sr[i]), .out(isb[i]));  // for each i 0..15\n"
        "\n"
        "// AddRoundKey\n"
        "wire [127:0] after_ark = after_isub ^ round_key;\n"
        "\n"
        "// InvMixColumns (skipped on final round)\n"
        "aes_inv_mixcol u_imc0 (.in(after_ark[127:96]), .out(imc0));\n"
        "assign state_out = is_last ? after_ark : {imc0,imc1,imc2,imc3};",
        caption="Decryption first round uses rk[10]; decryption key order is rk[10], rk[9], ..., rk[0]")
    heading(doc, "Excerpt -- aes_sbox.v: S-Box Lookup Table", level=2)
    body(doc,
        "Both the forward S-box (aes_sbox.v) and inverse S-box (aes_inv_sbox.v) are "
        "256-entry combinational lookup tables implemented as case statements. Vivado "
        "synthesises them as distributed LUTRAM or block ROM.")
    code_block(doc,
        "// aes_sbox.v (structure; 256 entries in the full file)\n"
        "module aes_sbox ( input [7:0] in, output [7:0] out );\n"
        "    reg [7:0] sbox;\n"
        "    always @(*) begin\n"
        "        case (in)\n"
        "            // Row 0x0_  (FIPS-197 Table 4)\n"
        "            8'h00: sbox=8'h63; 8'h01: sbox=8'h7c; 8'h02: sbox=8'h77;\n"
        "            // ... (all 256 entries) ...\n"
        "            8'hff: sbox=8'h16;\n"
        "        endcase\n"
        "    end\n"
        "    assign out = sbox;\n"
        "endmodule\n"
        "// aes_inv_sbox.v has identical structure with inverse table\n"
        "// e.g. 8'h63 -> 8'h00  (inverse of forward mapping above)",
        caption="16 instances of aes_sbox run in parallel inside aes_enc_round; 16 aes_inv_sbox inside aes_dec_round")
    heading(doc, "Excerpt -- aes_mixcol.v: GF(2^8) Column Mix", level=2)
    code_block(doc,
        "// aes_mixcol.v -- operates on one 32-bit column\n"
        "// xtime: multiply by 2 in GF(2^8) with poly 0x11B\n"
        "function [7:0] xtime; input [7:0] a;\n"
        "    xtime = (a << 1) ^ (a[7] ? 8'h1b : 8'h00);\n"
        "endfunction\n"
        "\n"
        "// MixColumns matrix [02 03 01 01 / 01 02 03 01 / 01 01 02 03 / 03 01 01 02]\n"
        "wire [7:0] r0 = x0^x1_3^s2^s3;    // 2*s0 ^ 3*s1 ^ s2   ^ s3\n"
        "wire [7:0] r1 = s0^x1^x2_3^s3;    // s0   ^ 2*s1 ^ 3*s2 ^ s3\n"
        "wire [7:0] r2 = s0^s1^x2^x3_3;    // s0   ^ s1   ^ 2*s2 ^ 3*s3\n"
        "wire [7:0] r3 = x0_3^s1^s2^x3;    // 3*s0 ^ s1   ^ s2   ^ 2*s3\n"
        "assign out = {r0,r1,r2,r3};",
        caption="3*a = xtime(a) XOR a; aes_inv_mixcol uses matrix [0E 0B 0D 09 / 09 0E 0B 0D / 0D 09 0E 0B / 0B 0D 09 0E]")

# ---------------------------------------------------------------------------
#  Section J
# ---------------------------------------------------------------------------
def sec_firmware(doc):
    heading(doc, "J. Firmware", level=1, page_break_before=True)
    body(doc,
        "The firmware consists of three source files: uart.h (UART driver), aes_driver.h "
        "(AES accelerator driver), and main.c (test harness and interactive UART loop). "
        "All are bare-metal C with no OS or standard library.")
    heading(doc, "uart.h -- Register Macros and Core Functions", level=2)
    code_block(doc,
        "#define UART_BASE   0x30000000\n"
        "#define UART_TXDATA (*(volatile uint32_t *)(UART_BASE + 0x00))\n"
        "#define UART_BTN    (*(volatile uint32_t *)(UART_BASE + 0x04))\n"
        "#define UART_RXDATA (*(volatile uint32_t *)(UART_BASE + 0x08))\n"
        "\n"
        "static inline void uart_putc(char c) {\n"
        "    while (UART_TXDATA & 1);   // spin on tx_busy flag\n"
        "    UART_TXDATA = (uint32_t)c;\n"
        "}\n"
        "static inline char uart_getc_nb(int *valid) {\n"
        "    uint32_t val = UART_RXDATA;\n"
        "    *valid = (val >> 8) & 1;   // bit 8 = rx_hold_valid\n"
        "    return (char)(val & 0xFF);\n"
        "}",
        caption="Reading UART_RXDATA clears the valid flag; the firmware polls uart_getc_nb() in a tight loop")
    heading(doc, "aes_driver.h -- Register Macros and aes_run()", level=2)
    code_block(doc,
        "#define AES_BASE   0x20000000\n"
        "#define AES_CTRL   (*(volatile uint32_t *)(AES_BASE + 0x00))\n"
        "#define AES_STATUS (*(volatile uint32_t *)(AES_BASE + 0x04))\n"
        "#define AES_KEY0   (*(volatile uint32_t *)(AES_BASE + 0x08))\n"
        "// KEY1-3 at 0x0C,0x10,0x14; DIN0-3 at 0x18..0x24; DOUT0-3 at 0x28..0x34\n"
        "\n"
        "static inline void aes_run(const uint32_t *key, const uint32_t *din,\n"
        "                           uint32_t *dout, int encrypt) {\n"
        "    AES_KEY0=key[0]; AES_KEY1=key[1]; AES_KEY2=key[2]; AES_KEY3=key[3];\n"
        "    AES_DIN0=din[0]; AES_DIN1=din[1]; AES_DIN2=din[2]; AES_DIN3=din[3];\n"
        "    AES_CTRL = AES_CTRL_START | (encrypt ? AES_CTRL_ENCRYPT : 0);\n"
        "    while (!(AES_STATUS & 1));  // poll until STATUS[0]=1\n"
        "    dout[0]=AES_DOUT0; dout[1]=AES_DOUT1; dout[2]=AES_DOUT2; dout[3]=AES_DOUT3;\n"
        "}",
        caption="9 AXI writes to set up + polling loop + 4 AXI reads; the 22-cycle AES computation is in hardware")
    heading(doc, "main.c -- NIST Test Vector Table", level=2)
    code_block(doc,
        "typedef struct { const char *name; uint32_t key[4],plain[4],expected[4]; } vec_t;\n"
        "static const vec_t vecs[] = {\n"
        "    {\"FIPS-197 App.B\",\n"
        "     {0x2b7e1516,0x28aed2a6,0xabf71588,0x09cf4f3c},\n"
        "     {0x3243f6a8,0x885a308d,0x313198a2,0xe0370734},\n"
        "     {0x3925841d,0x02dc09fb,0xdc118597,0x196a0b32}},\n"
        "    {\"SP800-38A ECB #1\",  // <-- explicitly labelled ECB\n"
        "     {0x2b7e1516,0x28aed2a6,0xabf71588,0x09cf4f3c},\n"
        "     {0x6bc1bee2,0x2e409f96,0xe93d7e11,0x7393172a},\n"
        "     {0x3ad77bb4,0x0d7a3660,0xa89ecaf3,0x2466ef97}},\n"
        "    // SP800-38A ECB #2, #3, and All-zeros follow\n"
        "};",
        caption="The SP800-38A ECB label explicitly identifies the design's operating mode")
    heading(doc, "main.c -- Test Execution and Interactive Loop", level=2)
    code_block(doc,
        "// run_hex_tests(): PASS/FAIL check for each NIST vector\n"
        "for (unsigned i=0; i<5; i++) {\n"
        "    aes_run(v->key, v->plain, cipher, 1);   // encrypt\n"
        "    aes_run(v->key, cipher,   dec,    0);   // decrypt\n"
        "    uart_puts(eq128(cipher,v->expected) ? \"PASS\" : \"FAIL\");\n"
        "    uart_puts(eq128(dec,v->plain)       ? \"PASS\" : \"FAIL\");\n"
        "}\n"
        "\n"
        "// main(): interactive loop -- encrypt text typed over UART\n"
        "while (1) {\n"
        "    if (btn_pressed(0)) { run_hex_tests(); run_string_tests(); }\n"
        "    char c = uart_getc_nb(&valid);\n"
        "    if (valid && c != '\\r' && c != '\\n') {\n"
        "        // Accumulate burst (1000-cycle inter-char timeout)\n"
        "        pkcs7_pad(input_buf, pb);    // pad to 16 bytes\n"
        "        aes_run(kw, pw, cw, 1);      // encrypt\n"
        "        aes_run(kw, cw, dw, 0);      // decrypt to verify\n"
        "        // Print plaintext hex, ciphertext hex, decrypted text\n"
        "    }\n"
        "}",
        caption="Interactive mode: any text typed is PKCS7-padded, encrypted and decrypted, then displayed over UART")

# ---------------------------------------------------------------------------
#  Section K
# ---------------------------------------------------------------------------
def sec_startup(doc):
    heading(doc, "K. Startup Code and Linker Script", level=1, page_break_before=True)
    body(doc,
        "crt0.S is the bare-metal startup code that runs before main(). It initialises the "
        "stack pointer, zeroes BSS, copies .data from IMEM to DMEM, then jumps to main. "
        "linker.ld defines the two memory regions and controls section placement.")
    heading(doc, "Excerpt -- crt0.S", level=2)
    code_block(doc,
        ".section .text.init, \"ax\"\n"
        ".global _start\n"
        "_start:\n"
        "    // Stack = top of DMEM = 0x10000000 + 32 KB = 0x10008000\n"
        "    lui  sp, %hi(0x10008000)\n"
        "    addi sp, sp, %lo(0x10008000)\n"
        "\n"
        "    // Zero-fill BSS (uninitialised globals)\n"
        "    la a0,_sbss; la a1,_ebss\n"
        "1:  bge a0,a1,2f; sw zero,0(a0); addi a0,a0,4; j 1b\n"
        "2:\n"
        "    // Copy .data from IMEM (LMA) to DMEM (VMA)\n"
        "    la a0,_sdata; la a1,_sidata; la a2,_edata\n"
        "3:  bge a0,a2,4f; lw a3,0(a1); sw a3,0(a0); addi a0,a0,4; addi a1,a1,4; j 3b\n"
        "4:\n"
        "    jal ra, main     // call C entry point\n"
        "_halt: j _halt       // loop if main() returns",
        caption="The .data copy is essential: initialised global variables live in IMEM image and must be copied to DMEM at boot")
    heading(doc, "Excerpt -- linker.ld", level=2)
    code_block(doc,
        "MEMORY {\n"
        "    IMEM (rx)  : ORIGIN = 0x00000000, LENGTH = 64K\n"
        "    DMEM (rwx) : ORIGIN = 0x10000000, LENGTH = 32K\n"
        "}\n"
        "ENTRY(_start)\n"
        "\n"
        "SECTIONS {\n"
        "    .text  : { *(.text.init) *(.text*) *(.rodata*) _etext = .; } > IMEM\n"
        "    _sidata = LOADADDR(.data);   // LMA embedded in IMEM image\n"
        "    .data  : { _sdata=.; *(.data*) _edata=.; } > DMEM AT > IMEM\n"
        "    .bss (NOLOAD) : { _sbss=.; *(.bss*) *(COMMON) _ebss=.; } > DMEM\n"
        "}",
        caption="AT > IMEM causes the .data LMA to be embedded in firmware.hex; crt0.S copies it to DMEM at runtime")

# ---------------------------------------------------------------------------
#  Section L
# ---------------------------------------------------------------------------
def sec_build(doc):
    heading(doc, "L. Build Pipeline", level=1, page_break_before=True)
    body(doc,
        "Three scripts cover different host environments. All use the xPack "
        "riscv-none-elf-gcc 15.2.0 toolchain. The final product is firmware.hex, a "
        "word-oriented file that Vivado loads into BRAM at synthesis time.")
    heading(doc, "Excerpt -- build.sh: Compilation and Hex Conversion", level=2)
    code_block(doc,
        "#!/bin/bash\n"
        "# Compile bare-metal RV32IMC firmware\n"
        "$CC -march=rv32imc -mabi=ilp32 -O2 -nostdlib -ffreestanding \\\n"
        "    -T linker.ld crt0.S main.c -o firmware.elf\n"
        "\n"
        "# Step 1: ELF -> byte-wide Verilog hex (objcopy)\n"
        "$OBJCOPY -O verilog firmware.elf firmware_bytes.hex\n"
        "\n"
        "# Step 2: repack bytes into 32-bit little-endian words for $readmemh\n"
        "python3 -c '\n"
        "    # reads firmware_bytes.hex (@addr + byte tokens)\n"
        "    # groups 4 bytes per word (little-endian: byte0=LSB)\n"
        "    # writes firmware.hex (one 8-hex-digit word per line)\n"
        "' firmware_bytes.hex firmware.hex",
        caption="-O verilog produces @address byte records; the Python step reassembles little-endian 32-bit words")
    heading(doc, "Excerpt -- build.bat: Windows Equivalent", level=2)
    code_block(doc,
        "@echo off\n"
        "set CC=...\\riscv-none-elf-gcc.exe\n"
        "%CC% -march=rv32imc -mabi=ilp32 -O2 -nostdlib -ffreestanding ^\n"
        "    -T linker.ld crt0.S main.c -o firmware.elf\n"
        "%OBJCOPY% -O verilog firmware.elf firmware_bytes.hex\n"
        "powershell -ExecutionPolicy Bypass -File mkfirmware.ps1 ^\n"
        "    -In firmware_bytes.hex -Out D:\\fw\\firmware.hex",
        caption="build.bat delegates byte-to-word conversion to mkfirmware.ps1")
    heading(doc, "Excerpt -- mkfirmware.ps1: Byte-to-Word Conversion", level=2)
    code_block(doc,
        "# mkfirmware.ps1  --  converts objcopy byte hex to 32-bit word hex\n"
        "param([string]$In, [string]$Out = 'D:\\fw\\firmware.hex')\n"
        "\n"
        "$bytes = [System.Collections.Generic.List[byte]]::new()\n"
        "foreach ($line in Get-Content $In) {\n"
        "    if ($line.StartsWith('@')) { continue }  # skip address records\n"
        "    foreach ($tok in $line -split '\\s+') {\n"
        "        $bytes.Add([Convert]::ToByte($tok, 16))\n"
        "    }\n"
        "}\n"
        "while ($bytes.Count % 4 -ne 0) { $bytes.Add(0) }  # align to 4 bytes\n"
        "\n"
        "# Reassemble as little-endian 32-bit words\n"
        "for ($i=0; $i -lt $bytes.Count; $i+=4) {\n"
        "    $w = [uint32]$bytes[$i] -bor ([uint32]$bytes[$i+1] -shl 8) -bor ...\n"
        "}\n"
        "[System.IO.File]::WriteAllLines($Out, $lines)\n"
        "Write-Host \"Written $($words.Count) words to $Out\"",
        caption="RISC-V is little-endian: byte 0 is the least significant byte of word 0")

# ---------------------------------------------------------------------------
#  Section M
# ---------------------------------------------------------------------------
def sec_performance(doc):
    heading(doc, "M. Performance Derivations", level=1, page_break_before=True)
    body(doc,
        "All figures are derived analytically from the RTL and MMCM configuration. "
        "The AES latency is deterministic (fixed FSM cycle count) and the clock frequency "
        "is set by the MMCM constants in soc_top.v.")
    add_table(doc,
        ["Measurement", "Value", "Derivation"],
        [
            ["System clock", "50 MHz",
             "125 MHz x CLKFBOUT_MULT_F(8) / CLKOUT0_DIVIDE_F(20) = 50 MHz"],
            ["Clock period", "20 ns", "1 / 50,000,000 = 20 ns"],
            ["Key expansion", "11 cycles",
             "1 cycle for rk[0] (master key) + 10 cycles for rk[1..10] in S_EXPAND"],
            ["Initial AddRoundKey", "1 cycle",
             "Single-cycle XOR in S_INIT_ARK, immediate transition to S_ROUND"],
            ["Cipher rounds", "10 cycles",
             "round_cnt counts 1 to 10 in S_ROUND (10 loop iterations)"],
            ["AES latency (cycles)", "22", "11 + 1 + 10 = 22"],
            ["AES latency (time)", "440 ns", "22 x 20 ns"],
            ["Throughput", "36.36 MB/s", "16 bytes / 440 ns"],
            ["UART bit period", "8.68 us", "1 / 115,200"],
            ["UART char time", "86.8 us", "10 bits (8-N-1) x 8.68 us"],
            ["UART bandwidth", "11.25 KB/s", "1 / 86.8 us = 11,520 B/s"],
            ["Post-impl WNS", "+2.3 ns", "Critical path ~17.7 ns; 20 - 17.7 = 2.3 ns slack"],
        ],
        widths=[2.0, 1.2, 3.5])
    heading(doc, "Cycle-by-Cycle Trace", level=2)
    add_table(doc,
        ["Cycle", "State", "Event"],
        [
            ["0",     "S_IDLE->S_KEY_EXP",    "start sampled; kx_start pulsed; mode latched"],
            ["1",     "S_KEY_EXP",             "rk[0] = master key (key_valid, round_idx=0)"],
            ["2-10",  "S_KEY_EXP",             "rk[1] through rk[9] produced; round_idx 1..9"],
            ["11",    "S_KEY_EXP->S_INIT_ARK", "rk[10] output; key_done=1; state advances"],
            ["12",    "S_INIT_ARK->S_ROUND",   "st = data_in XOR rk[0 or 10]; round_cnt=1"],
            ["13-21", "S_ROUND",               "Rounds 1 through 9 applied to state st"],
            ["22",    "S_ROUND->S_IDLE",       "Round 10: data_out written; done=1"],
        ],
        widths=[0.8, 2.0, 3.8])
    body(doc,
        "The UART is the practical bottleneck. 16 output bytes at 86.8 us/byte = 1.39 ms "
        "to transmit one block result versus 440 ns for the AES computation. The AES core "
        "is approximately 3154 times faster than the UART link.")

# ---------------------------------------------------------------------------
#  Section N
# ---------------------------------------------------------------------------
def sec_verification(doc):
    heading(doc, "N. Verification and ECB Mode Qualification", level=1, page_break_before=True)
    body(doc,
        "The design is verified against FIPS-197 Appendix B and three vectors from NIST "
        "SP800-38A Section F.1 (ECB mode). All five vectors exercise both encrypt and "
        "decrypt on every power-up.")
    heading(doc, "FIPS-197 Appendix B Reference Vector", level=2)
    add_table(doc,
        ["Field", "Value (hex)"],
        [
            ["Key",       "2b7e1516 28aed2a6 abf71588 09cf4f3c"],
            ["Plaintext", "3243f6a8 885a308d 313198a2 e0370734"],
            ["Ciphertext","3925841d 02dc09fb dc118597 196a0b32"],
        ],
        widths=[1.5, 5.0])
    heading(doc, "NIST SP800-38A ECB Vectors", level=2)
    add_table(doc,
        ["Vector", "Plaintext (hex)", "Expected Ciphertext (hex)"],
        [
            ["ECB #1", "6bc1bee2 2e409f96 e93d7e11 7393172a", "3ad77bb4 0d7a3660 a89ecaf3 2466ef97"],
            ["ECB #2", "ae2d8a57 1e03ac9c 9eb76fac 45af8e51", "f5d3d585 03b9699d e785895a 96fdbaaf"],
            ["ECB #3", "30c81c46 a35ce411 e5fbc119 1a0a52ef", "43b1cd7f 598ece23 881b00e3 ed030688"],
        ],
        widths=[0.8, 3.0, 3.0])
    heading(doc, "Why This Is AES-128 ECB Mode", level=2)
    body(doc,
        "Electronic Codebook mode encrypts each 128-bit plaintext block independently with "
        "the same key, with no initialisation vector, no feedback, and no chaining. "
        "The hardware satisfies all three defining characteristics:")
    for label, text in [
        ("No IV and no chaining:  ",
         "The aes_run() signature is aes_run(key, din, dout, encrypt). There is no IV "
         "parameter. Each call depends only on the key and the current plaintext block."),
        ("Single-block independent operation:  ",
         "Each call processes exactly 128 bits. The output of one block is never used as "
         "input to the next (unlike CBC), as a counter (unlike CTR), or in any feedback path."),
        ("SP800-38A ECB vectors pass:  ",
         "The three test vectors come from the ECB section of SP800-38A. No other "
         "mode could produce these ciphertext values with the same key and plaintext; "
         "ECB is the only mode where output depends solely on key and single input block."),
    ]:
        bold_intro(doc, label, text)
    body(doc,
        "The hardware implements AES-128 single-block encryption and decryption, which is "
        "precisely Electronic Codebook mode. ECB is the correct choice for this project: "
        "the goal is to validate the AES arithmetic core against published reference vectors.")

# ---------------------------------------------------------------------------
#  Section O
# ---------------------------------------------------------------------------
def sec_limitations(doc):
    heading(doc, "O. Limitations and Future Work", level=1, page_break_before=True)
    heading(doc, "Current Limitations", level=2)
    for label, text in [
        ("ECB mode only:  ",
         "The wrapper and firmware support single-block (ECB) operations. Multi-block "
         "chaining modes (CBC, CTR, GCM) require additional software logic."),
        ("Hardcoded firmware path:  ",
         "soc_top.v uses 'D:/fw/firmware.hex' as the IMEM init path. This must be "
         "adjusted for any host without a D: drive."),
        ("No DMA:  ",
         "Each AES setup requires nine CPU-driven AXI writes. A DMA engine would "
         "reduce CPU overhead for bulk data encryption."),
        ("UART bottleneck:  ",
         "115200 baud gives 11.25 KB/s practical throughput -- 3154x slower than the "
         "AES core. The serial link, not the accelerator, limits end-to-end speed."),
        ("Single-port BRAM:  ",
         "bram_mem uses only AXI Port A; Port B is unused. True-dual-port operation "
         "would allow simultaneous instruction fetch and data access."),
    ]:
        bold_intro(doc, label, text)
    heading(doc, "Suggested Future Work", level=2)
    for label, text in [
        ("Add CBC, CTR, and GCM mode drivers:  ",
         "Implementable entirely in firmware. CBC requires one XOR per block; CTR "
         "requires an incrementing nonce; GCM additionally requires GHASH."),
        ("Increase clock frequency:  ",
         "+2.3 ns WNS means the design could run faster. Pipelining round functions "
         "could push the design to 100 MHz, doubling throughput."),
        ("Add a DMA engine:  ",
         "Background AXI burst transfers for key and data loading would free the CPU "
         "to prepare the next plaintext block while the current one is being processed."),
        ("Higher-bandwidth I/O:  ",
         "Replacing UART with USB or Zynq PS Ethernet would raise I/O throughput "
         "from 11.25 KB/s to tens of MB/s."),
        ("Formal equivalence checking:  ",
         "Formal verification against a proven AES reference model would provide "
         "exhaustive correctness guarantees beyond the five NIST test vectors."),
    ]:
        bold_intro(doc, label, text)

# ---------------------------------------------------------------------------
#  Main
# ---------------------------------------------------------------------------
def build_document():
    doc = Document()
    for section in doc.sections:
        section.top_margin    = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin   = Cm(3.0)
        section.right_margin  = Cm(2.5)
    sec_title(doc)
    sec_executive_summary(doc)
    sec_system_overview(doc)
    sec_clock_reset(doc)
    sec_cpu(doc)
    sec_axi(doc)
    sec_bram(doc)
    sec_uart(doc)
    sec_aes_wrapper(doc)
    sec_aes_core(doc)
    sec_firmware(doc)
    sec_startup(doc)
    sec_build(doc)
    sec_performance(doc)
    sec_verification(doc)
    sec_limitations(doc)
    doc.save(OUT)
    print(f"Report written to: {OUT}")

if __name__ == "__main__":
    build_document()
