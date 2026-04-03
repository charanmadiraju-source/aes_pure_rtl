// Lightweight AXI4-Lite Interconnect — 1 Master -> 4 Slaves
// No combinatorial loops: AR/AW use dec_* directly, R/B use registered target.
// Memory map:
//   S0 IMEM : 0x0000_0000
//   S1 DMEM : 0x1000_0000
//   S2 AES  : 0x2000_0000
//   S3 UART : 0x3000_0000
module axi_intercon (
    input clk,
    input rst_n,

    // ---- Master (CPU) ----
    input  [31:0] s_axi_awaddr,  input  [2:0] s_axi_awprot,
    input         s_axi_awvalid, output        s_axi_awready,
    input  [31:0] s_axi_wdata,   input  [3:0]  s_axi_wstrb,
    input         s_axi_wvalid,  output        s_axi_wready,
    output [1:0]  s_axi_bresp,   output        s_axi_bvalid,
    input         s_axi_bready,
    input  [31:0] s_axi_araddr,  input  [2:0]  s_axi_arprot,
    input         s_axi_arvalid, output        s_axi_arready,
    output [31:0] s_axi_rdata,   output [1:0]  s_axi_rresp,
    output        s_axi_rvalid,  input         s_axi_rready,

    // ---- Slave 0: IMEM ----
    output [31:0] m0_axi_awaddr,  output [2:0] m0_axi_awprot,
    output        m0_axi_awvalid, input        m0_axi_awready,
    output [31:0] m0_axi_wdata,   output [3:0] m0_axi_wstrb,
    output        m0_axi_wvalid,  input        m0_axi_wready,
    input  [1:0]  m0_axi_bresp,   input        m0_axi_bvalid,
    output        m0_axi_bready,
    output [31:0] m0_axi_araddr,  output [2:0] m0_axi_arprot,
    output        m0_axi_arvalid, input        m0_axi_arready,
    input  [31:0] m0_axi_rdata,   input  [1:0] m0_axi_rresp,
    input         m0_axi_rvalid,  output       m0_axi_rready,

    // ---- Slave 1: DMEM ----
    output [31:0] m1_axi_awaddr,  output [2:0] m1_axi_awprot,
    output        m1_axi_awvalid, input        m1_axi_awready,
    output [31:0] m1_axi_wdata,   output [3:0] m1_axi_wstrb,
    output        m1_axi_wvalid,  input        m1_axi_wready,
    input  [1:0]  m1_axi_bresp,   input        m1_axi_bvalid,
    output        m1_axi_bready,
    output [31:0] m1_axi_araddr,  output [2:0] m1_axi_arprot,
    output        m1_axi_arvalid, input        m1_axi_arready,
    input  [31:0] m1_axi_rdata,   input  [1:0] m1_axi_rresp,
    input         m1_axi_rvalid,  output       m1_axi_rready,

    // ---- Slave 2: AES ----
    output [31:0] m2_axi_awaddr,  output [2:0] m2_axi_awprot,
    output        m2_axi_awvalid, input        m2_axi_awready,
    output [31:0] m2_axi_wdata,   output [3:0] m2_axi_wstrb,
    output        m2_axi_wvalid,  input        m2_axi_wready,
    input  [1:0]  m2_axi_bresp,   input        m2_axi_bvalid,
    output        m2_axi_bready,
    output [31:0] m2_axi_araddr,  output [2:0] m2_axi_arprot,
    output        m2_axi_arvalid, input        m2_axi_arready,
    input  [31:0] m2_axi_rdata,   input  [1:0] m2_axi_rresp,
    input         m2_axi_rvalid,  output       m2_axi_rready,

    // ---- Slave 3: UART ----
    output [31:0] m3_axi_awaddr,  output [2:0] m3_axi_awprot,
    output        m3_axi_awvalid, input        m3_axi_awready,
    output [31:0] m3_axi_wdata,   output [3:0] m3_axi_wstrb,
    output        m3_axi_wvalid,  input        m3_axi_wready,
    input  [1:0]  m3_axi_bresp,   input        m3_axi_bvalid,
    output        m3_axi_bready,
    output [31:0] m3_axi_araddr,  output [2:0] m3_axi_arprot,
    output        m3_axi_arvalid, input        m3_axi_arready,
    input  [31:0] m3_axi_rdata,   input  [1:0] m3_axi_rresp,
    input         m3_axi_rvalid,  output       m3_axi_rready
);

    // ---------------------------------------------------------------
    //  Address decode — combinatorial, based on bits [29:28]
    // ---------------------------------------------------------------
    wire [1:0] dec_aw = s_axi_awaddr[29:28];
    wire [1:0] dec_ar = s_axi_araddr[29:28];

    // ---------------------------------------------------------------
    //  Broadcast data/address to all slaves (gated by valid)
    // ---------------------------------------------------------------
    assign m0_axi_awaddr = s_axi_awaddr; assign m0_axi_awprot = s_axi_awprot;
    assign m1_axi_awaddr = s_axi_awaddr; assign m1_axi_awprot = s_axi_awprot;
    assign m2_axi_awaddr = s_axi_awaddr; assign m2_axi_awprot = s_axi_awprot;
    assign m3_axi_awaddr = s_axi_awaddr; assign m3_axi_awprot = s_axi_awprot;

    assign m0_axi_wdata = s_axi_wdata;  assign m0_axi_wstrb = s_axi_wstrb;
    assign m1_axi_wdata = s_axi_wdata;  assign m1_axi_wstrb = s_axi_wstrb;
    assign m2_axi_wdata = s_axi_wdata;  assign m2_axi_wstrb = s_axi_wstrb;
    assign m3_axi_wdata = s_axi_wdata;  assign m3_axi_wstrb = s_axi_wstrb;

    assign m0_axi_araddr = s_axi_araddr; assign m0_axi_arprot = s_axi_arprot;
    assign m1_axi_araddr = s_axi_araddr; assign m1_axi_arprot = s_axi_arprot;
    assign m2_axi_araddr = s_axi_araddr; assign m2_axi_arprot = s_axi_arprot;
    assign m3_axi_araddr = s_axi_araddr; assign m3_axi_arprot = s_axi_arprot;

    // ---------------------------------------------------------------
    //  WRITE ADDRESS channel — gate awvalid by decode
    // ---------------------------------------------------------------
    assign m0_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd0);
    assign m1_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd1);
    assign m2_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd2);
    assign m3_axi_awvalid = s_axi_awvalid && (dec_aw == 2'd3);

    assign s_axi_awready = (dec_aw == 2'd0) ? m0_axi_awready :
                           (dec_aw == 2'd1) ? m1_axi_awready :
                           (dec_aw == 2'd2) ? m2_axi_awready : m3_axi_awready;

    // ---------------------------------------------------------------
    //  WRITE DATA channel — use dec_aw directly (NOT write_target)
    //  PicoRV32 sends awvalid+wvalid simultaneously, so write_target
    //  is still 0 (stale) when W arrives. Safe with 1 master.
    // ---------------------------------------------------------------
    assign m0_axi_wvalid = s_axi_wvalid && (dec_aw == 2'd0);
    assign m1_axi_wvalid = s_axi_wvalid && (dec_aw == 2'd1);
    assign m2_axi_wvalid = s_axi_wvalid && (dec_aw == 2'd2);
    assign m3_axi_wvalid = s_axi_wvalid && (dec_aw == 2'd3);

    assign s_axi_wready = (dec_aw == 2'd0) ? m0_axi_wready :
                          (dec_aw == 2'd1) ? m1_axi_wready :
                          (dec_aw == 2'd2) ? m2_axi_wready : m3_axi_wready;

    // WRITE RESPONSE channel — use registered write_target (B comes after AW)
    reg [1:0] write_target;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) write_target <= 2'd0;
        else if (s_axi_awvalid && s_axi_awready)
            write_target <= dec_aw;
    end

    assign m0_axi_bready = s_axi_bready && (write_target == 2'd0);
    assign m1_axi_bready = s_axi_bready && (write_target == 2'd1);
    assign m2_axi_bready = s_axi_bready && (write_target == 2'd2);
    assign m3_axi_bready = s_axi_bready && (write_target == 2'd3);

    assign s_axi_bvalid = (write_target == 2'd0) ? m0_axi_bvalid :
                          (write_target == 2'd1) ? m1_axi_bvalid :
                          (write_target == 2'd2) ? m2_axi_bvalid : m3_axi_bvalid;

    assign s_axi_bresp  = (write_target == 2'd0) ? m0_axi_bresp :
                          (write_target == 2'd1) ? m1_axi_bresp :
                          (write_target == 2'd2) ? m2_axi_bresp : m3_axi_bresp;

    // ---------------------------------------------------------------
    //  READ ADDRESS channel — gate arvalid by decode
    // ---------------------------------------------------------------
    assign m0_axi_arvalid = s_axi_arvalid && (dec_ar == 2'd0);
    assign m1_axi_arvalid = s_axi_arvalid && (dec_ar == 2'd1);
    assign m2_axi_arvalid = s_axi_arvalid && (dec_ar == 2'd2);
    assign m3_axi_arvalid = s_axi_arvalid && (dec_ar == 2'd3);

    assign s_axi_arready = (dec_ar == 2'd0) ? m0_axi_arready :
                           (dec_ar == 2'd1) ? m1_axi_arready :
                           (dec_ar == 2'd2) ? m2_axi_arready : m3_axi_arready;

    // ---------------------------------------------------------------
    //  READ DATA channel — registered read_target, NO combinatorial loop
    // ---------------------------------------------------------------
    reg [1:0] read_target;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) read_target <= 2'd0;
        else if (s_axi_arvalid && s_axi_arready)
            read_target <= dec_ar;    // latch target when AR accepted
    end

    assign m0_axi_rready = s_axi_rready && (read_target == 2'd0);
    assign m1_axi_rready = s_axi_rready && (read_target == 2'd1);
    assign m2_axi_rready = s_axi_rready && (read_target == 2'd2);
    assign m3_axi_rready = s_axi_rready && (read_target == 2'd3);

    assign s_axi_rvalid = (read_target == 2'd0) ? m0_axi_rvalid :
                          (read_target == 2'd1) ? m1_axi_rvalid :
                          (read_target == 2'd2) ? m2_axi_rvalid : m3_axi_rvalid;

    assign s_axi_rdata  = (read_target == 2'd0) ? m0_axi_rdata :
                          (read_target == 2'd1) ? m1_axi_rdata :
                          (read_target == 2'd2) ? m2_axi_rdata : m3_axi_rdata;

    assign s_axi_rresp  = (read_target == 2'd0) ? m0_axi_rresp :
                          (read_target == 2'd1) ? m1_axi_rresp :
                          (read_target == 2'd2) ? m2_axi_rresp : m3_axi_rresp;

endmodule
