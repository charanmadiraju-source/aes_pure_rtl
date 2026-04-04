// Custom RTL AES-128 SoC Top Level
// No Block Design, all wired manually.

module soc_top (
    input  wire        clk_125,
    input  wire        rst_n,
    input  wire [3:0]  btn,
    input  wire        uart_rx,   // UART RX from PC
    output wire        uart_tx,
    output wire [2:0]  led
);

    // =====================================================================
    //  Clock Generation: 125MHz -> 50MHz via MMCM
    // =====================================================================
    wire clk;
    wire sys_rst_n;

`ifndef IVERILOG
    wire clk_unbuf, clk_fb_unbuf, clk_fb, mmcm_locked;

    MMCME2_BASE #(
        .CLKFBOUT_MULT_F(8.000),   // 125 * 8 = 1000MHz VCO
        .CLKIN1_PERIOD  (8.000),   // 125MHz input
        .CLKOUT0_DIVIDE_F(20.000), // 1000 / 20 = 50MHz
        .DIVCLK_DIVIDE  (1),
        .BANDWIDTH      ("OPTIMIZED"),
        .CLKOUT0_DUTY_CYCLE(0.5)
    ) u_mmcm (
        .CLKOUT0(clk_unbuf), .CLKFBOUT(clk_fb_unbuf),
        .LOCKED (mmcm_locked),
        .CLKIN1 (clk_125), .CLKFBIN(clk_fb),
        .PWRDWN(1'b0), .RST(~rst_n),
        .CLKOUT0B(), .CLKOUT1(), .CLKOUT1B(), .CLKOUT2(), .CLKOUT2B(),
        .CLKOUT3(), .CLKOUT3B(), .CLKOUT4(), .CLKOUT5(), .CLKOUT6(),
        .CLKFBOUTB()
    );
    BUFG u_bufg_fb  (.I(clk_fb_unbuf),  .O(clk_fb));
    BUFG u_bufg_out (.I(clk_unbuf),     .O(clk));

    // Latch the lock: once locked, stay asserted (brief glitches won't reset CPU)
    reg lock_latch;
    always @(posedge clk_125 or negedge rst_n) begin
        if (!rst_n)         lock_latch <= 1'b0;
        else if (mmcm_locked) lock_latch <= 1'b1;
    end
    assign sys_rst_n = lock_latch & rst_n;
`else
    assign clk       = clk_125;
    assign sys_rst_n = rst_n;
`endif


    // =====================================================================
    //  Reset Controller
    // =====================================================================
    wire cpu_rst;
    reset_controller u_rstctrl (
        .clk       (clk),
        .ext_rst_n (sys_rst_n),
        .cpu_rst   (cpu_rst)
    );
    wire cpu_rstn = ~cpu_rst;

    // =====================================================================
    //  AXI4-Lite Master (from PicoRV32)
    // =====================================================================
    wire        mem_axi_awvalid, mem_axi_awready, mem_axi_wvalid, mem_axi_wready;
    wire [31:0] mem_axi_awaddr, mem_axi_wdata;
    wire [2:0]  mem_axi_awprot;
    wire [3:0]  mem_axi_wstrb;
    wire        mem_axi_bvalid, mem_axi_bready;
    // Note: picorv32_axi does not expose bresp as a port
    wire [1:0]  mem_axi_bresp;  // driven by interconnect, not connected to CPU
    
    wire        mem_axi_arvalid, mem_axi_arready, mem_axi_rvalid, mem_axi_rready;
    wire [31:0] mem_axi_araddr, mem_axi_rdata;
    wire [2:0]  mem_axi_arprot;
    wire [1:0]  mem_axi_rresp;

    wire        trap;
    wire        aes_led_wire;
    wire        uart_led_wire;
    assign led[0] = ~trap;       // LED0: glows solid when CPU is running
    assign led[1] = uart_led_wire; // LED1: flashes on UART transmit
    assign led[2] = aes_led_wire;  // LED2: flashes on AES operation

    picorv32_axi #(
        .ENABLE_COUNTERS(0),
        .ENABLE_COUNTERS64(0),
        .ENABLE_MUL(1),
        .ENABLE_DIV(1),
        .COMPRESSED_ISA(1),
        .ENABLE_IRQ(0),
        .PROGADDR_RESET(32'h0000_0000),
        .STACKADDR(32'h1000_8000)
    ) u_cpu (
        .clk            (clk),
        .resetn         (cpu_rstn),
        .trap           (trap),
        .mem_axi_awvalid(mem_axi_awvalid),
        .mem_axi_awready(mem_axi_awready),
        .mem_axi_awaddr (mem_axi_awaddr),
        .mem_axi_awprot (mem_axi_awprot),
        .mem_axi_wvalid (mem_axi_wvalid),
        .mem_axi_wready (mem_axi_wready),
        .mem_axi_wdata  (mem_axi_wdata),
        .mem_axi_wstrb  (mem_axi_wstrb),
        .mem_axi_bvalid (mem_axi_bvalid),
        .mem_axi_bready (mem_axi_bready),
        // mem_axi_bresp not a port on picorv32_axi
        .mem_axi_arvalid(mem_axi_arvalid),
        .mem_axi_arready(mem_axi_arready),
        .mem_axi_araddr (mem_axi_araddr),
        .mem_axi_arprot (mem_axi_arprot),
        .mem_axi_rvalid (mem_axi_rvalid),
        .mem_axi_rready (mem_axi_rready),
        .mem_axi_rdata  (mem_axi_rdata)
        // mem_axi_rresp not a port on picorv32_axi
    );

    // =====================================================================
    //  AXI4-Lite Interconnect
    // =====================================================================
    wire [31:0] m0_awaddr, m1_awaddr, m2_awaddr, m3_awaddr;
    wire [2:0]  m0_awprot, m1_awprot, m2_awprot, m3_awprot;
    wire        m0_awvalid, m1_awvalid, m2_awvalid, m3_awvalid;
    wire        m0_awready, m1_awready, m2_awready, m3_awready;
    wire [31:0] m0_wdata, m1_wdata, m2_wdata, m3_wdata;
    wire [3:0]  m0_wstrb, m1_wstrb, m2_wstrb, m3_wstrb;
    wire        m0_wvalid, m1_wvalid, m2_wvalid, m3_wvalid;
    wire        m0_wready, m1_wready, m2_wready, m3_wready;
    wire [1:0]  m0_bresp, m1_bresp, m2_bresp, m3_bresp;
    wire        m0_bvalid, m1_bvalid, m2_bvalid, m3_bvalid;
    wire        m0_bready, m1_bready, m2_bready, m3_bready;
    wire [31:0] m0_araddr, m1_araddr, m2_araddr, m3_araddr;
    wire [2:0]  m0_arprot, m1_arprot, m2_arprot, m3_arprot;
    wire        m0_arvalid, m1_arvalid, m2_arvalid, m3_arvalid;
    wire        m0_arready, m1_arready, m2_arready, m3_arready;
    wire [31:0] m0_rdata, m1_rdata, m2_rdata, m3_rdata;
    wire [1:0]  m0_rresp, m1_rresp, m2_rresp, m3_rresp;
    wire        m0_rvalid, m1_rvalid, m2_rvalid, m3_rvalid;
    wire        m0_rready, m1_rready, m2_rready, m3_rready;

    axi_intercon u_intercon (
        .clk(clk), .rst_n(cpu_rstn),
        .s_axi_awaddr (mem_axi_awaddr), .s_axi_awprot(mem_axi_awprot), .s_axi_awvalid(mem_axi_awvalid), .s_axi_awready(mem_axi_awready),
        .s_axi_wdata  (mem_axi_wdata),  .s_axi_wstrb (mem_axi_wstrb),  .s_axi_wvalid (mem_axi_wvalid),  .s_axi_wready (mem_axi_wready),
        .s_axi_bresp  (mem_axi_bresp),  .s_axi_bvalid(mem_axi_bvalid), .s_axi_bready (mem_axi_bready),
        .s_axi_araddr (mem_axi_araddr), .s_axi_arprot(mem_axi_arprot), .s_axi_arvalid(mem_axi_arvalid), .s_axi_arready(mem_axi_arready),
        .s_axi_rdata  (mem_axi_rdata),  .s_axi_rresp (mem_axi_rresp),  .s_axi_rvalid (mem_axi_rvalid),  .s_axi_rready (mem_axi_rready),
        
        // M0: IMEM
        .m0_axi_awaddr (m0_awaddr),  .m0_axi_awprot(m0_awprot),  .m0_axi_awvalid(m0_awvalid), .m0_axi_awready(m0_awready),
        .m0_axi_wdata  (m0_wdata),   .m0_axi_wstrb (m0_wstrb),   .m0_axi_wvalid (m0_wvalid),  .m0_axi_wready (m0_wready),
        .m0_axi_bresp  (m0_bresp),   .m0_axi_bvalid(m0_bvalid),  .m0_axi_bready (m0_bready),
        .m0_axi_araddr (m0_araddr),  .m0_axi_arprot(m0_arprot),  .m0_axi_arvalid(m0_arvalid), .m0_axi_arready(m0_arready),
        .m0_axi_rdata  (m0_rdata),   .m0_axi_rresp (m0_rresp),   .m0_axi_rvalid (m0_rvalid),  .m0_axi_rready (m0_rready),

        // M1: DMEM
        .m1_axi_awaddr (m1_awaddr),  .m1_axi_awprot(m1_awprot),  .m1_axi_awvalid(m1_awvalid), .m1_axi_awready(m1_awready),
        .m1_axi_wdata  (m1_wdata),   .m1_axi_wstrb (m1_wstrb),   .m1_axi_wvalid (m1_wvalid),  .m1_axi_wready (m1_wready),
        .m1_axi_bresp  (m1_bresp),   .m1_axi_bvalid(m1_bvalid),  .m1_axi_bready (m1_bready),
        .m1_axi_araddr (m1_araddr),  .m1_axi_arprot(m1_arprot),  .m1_axi_arvalid(m1_arvalid), .m1_axi_arready(m1_arready),
        .m1_axi_rdata  (m1_rdata),   .m1_axi_rresp (m1_rresp),   .m1_axi_rvalid (m1_rvalid),  .m1_axi_rready (m1_rready),

        // M2: AES
        .m2_axi_awaddr (m2_awaddr),  .m2_axi_awprot(m2_awprot),  .m2_axi_awvalid(m2_awvalid), .m2_axi_awready(m2_awready),
        .m2_axi_wdata  (m2_wdata),   .m2_axi_wstrb (m2_wstrb),   .m2_axi_wvalid (m2_wvalid),  .m2_axi_wready (m2_wready),
        .m2_axi_bresp  (m2_bresp),   .m2_axi_bvalid(m2_bvalid),  .m2_axi_bready (m2_bready),
        .m2_axi_araddr (m2_araddr),  .m2_axi_arprot(m2_arprot),  .m2_axi_arvalid(m2_arvalid), .m2_axi_arready(m2_arready),
        .m2_axi_rdata  (m2_rdata),   .m2_axi_rresp (m2_rresp),   .m2_axi_rvalid (m2_rvalid),  .m2_axi_rready (m2_rready),

        // M3: UART
        .m3_axi_awaddr (m3_awaddr),  .m3_axi_awprot(m3_awprot),  .m3_axi_awvalid(m3_awvalid), .m3_axi_awready(m3_awready),
        .m3_axi_wdata  (m3_wdata),   .m3_axi_wstrb (m3_wstrb),   .m3_axi_wvalid (m3_wvalid),  .m3_axi_wready (m3_wready),
        .m3_axi_bresp  (m3_bresp),   .m3_axi_bvalid(m3_bvalid),  .m3_axi_bready (m3_bready),
        .m3_axi_araddr (m3_araddr),  .m3_axi_arprot(m3_arprot),  .m3_axi_arvalid(m3_arvalid), .m3_axi_arready(m3_arready),
        .m3_axi_rdata  (m3_rdata),   .m3_axi_rresp (m3_rresp),   .m3_axi_rvalid (m3_rvalid),  .m3_axi_rready (m3_rready)
    );

    // =====================================================================
    //  M0: IMEM (64 KB -> 16384 words)
    // =====================================================================
    bram_mem #(
        .WORDS(16384),
        .INIT_FILE("D:/fw/firmware.hex")
    ) u_imem (
        .clk(clk), .rst_n(cpu_rstn),
        .s_axi_awaddr(m0_awaddr), .s_axi_awvalid(m0_awvalid), .s_axi_awready(m0_awready),
        .s_axi_wdata (m0_wdata),  .s_axi_wstrb  (m0_wstrb),   .s_axi_wvalid (m0_wvalid),  .s_axi_wready (m0_wready),
        .s_axi_bresp (m0_bresp),  .s_axi_bvalid (m0_bvalid),  .s_axi_bready (m0_bready),
        .s_axi_araddr(m0_araddr), .s_axi_arvalid(m0_arvalid), .s_axi_arready(m0_arready),
        .s_axi_rdata (m0_rdata),  .s_axi_rresp  (m0_rresp),   .s_axi_rvalid (m0_rvalid),  .s_axi_rready (m0_rready)
    );

    // =====================================================================
    //  M1: DMEM (32 KB -> 8192 words)
    // =====================================================================
    bram_mem #(
        .WORDS(8192),
        .INIT_FILE("")
    ) u_dmem (
        .clk(clk), .rst_n(cpu_rstn),
        .s_axi_awaddr(m1_awaddr), .s_axi_awvalid(m1_awvalid), .s_axi_awready(m1_awready),
        .s_axi_wdata (m1_wdata),  .s_axi_wstrb  (m1_wstrb),   .s_axi_wvalid (m1_wvalid),  .s_axi_wready (m1_wready),
        .s_axi_bresp (m1_bresp),  .s_axi_bvalid (m1_bvalid),  .s_axi_bready (m1_bready),
        .s_axi_araddr(m1_araddr), .s_axi_arvalid(m1_arvalid), .s_axi_arready(m1_arready),
        .s_axi_rdata (m1_rdata),  .s_axi_rresp  (m1_rresp),   .s_axi_rvalid (m1_rvalid),  .s_axi_rready (m1_rready)
    );

    // =====================================================================
    //  M2: AES Accelerator
    // =====================================================================
    aes_axi4lite_wrapper u_aes (
        .clk(clk), .rst_n(cpu_rstn),
        .aes_led(aes_led_wire),
        .s_axi_awaddr(m2_awaddr), .s_axi_awvalid(m2_awvalid), .s_axi_awready(m2_awready),
        .s_axi_wdata (m2_wdata),  .s_axi_wstrb  (m2_wstrb),   .s_axi_wvalid (m2_wvalid),  .s_axi_wready (m2_wready),
        .s_axi_bresp (m2_bresp),  .s_axi_bvalid (m2_bvalid),  .s_axi_bready (m2_bready),
        .s_axi_araddr(m2_araddr), .s_axi_arvalid(m2_arvalid), .s_axi_arready(m2_arready),
        .s_axi_rdata (m2_rdata),  .s_axi_rresp  (m2_rresp),   .s_axi_rvalid (m2_rvalid),  .s_axi_rready (m2_rready)
    );

    // =====================================================================
    //  M3: UART TX Only
    // =====================================================================
    uart_axi4lite_wrapper u_uart (
        .clk(clk), .rst_n(cpu_rstn),
        .uart_txd(uart_tx),
        .uart_rxd(uart_rx),
        .uart_led(uart_led_wire),
        .btn(btn),
        .s_axi_awaddr(m3_awaddr), .s_axi_awvalid(m3_awvalid), .s_axi_awready(m3_awready),
        .s_axi_wdata (m3_wdata),  .s_axi_wstrb  (m3_wstrb),   .s_axi_wvalid (m3_wvalid),  .s_axi_wready (m3_wready),
        .s_axi_bresp (m3_bresp),  .s_axi_bvalid (m3_bvalid),  .s_axi_bready (m3_bready),
        .s_axi_araddr(m3_araddr), .s_axi_arvalid(m3_arvalid), .s_axi_arready(m3_arready),
        .s_axi_rdata (m3_rdata),  .s_axi_rresp  (m3_rresp),   .s_axi_rvalid (m3_rvalid),  .s_axi_rready (m3_rready)
    );

endmodule
