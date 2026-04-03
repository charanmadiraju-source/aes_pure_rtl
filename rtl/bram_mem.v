// AXI4-Lite dual-port BRAM
// Port A: AXI4-Lite slave (CPU)
// Port B: unused
module bram_mem #(
    parameter WORDS = 16384,
    parameter INIT_FILE = ""
)(
    input             clk,
    input             rst_n,

    // AXI4-Lite Slave Interface
    input  [31:0]     s_axi_awaddr,
    input             s_axi_awvalid,
    output reg        s_axi_awready,

    input  [31:0]     s_axi_wdata,
    input  [3:0]      s_axi_wstrb,
    input             s_axi_wvalid,
    output reg        s_axi_wready,

    output reg [1:0]  s_axi_bresp,
    output reg        s_axi_bvalid,
    input             s_axi_bready,

    input  [31:0]     s_axi_araddr,
    input             s_axi_arvalid,
    output reg        s_axi_arready,

    output reg [31:0] s_axi_rdata,
    output reg [1:0]  s_axi_rresp,
    output reg        s_axi_rvalid,
    input             s_axi_rready
);

    localparam AW = $clog2(WORDS);
    reg [31:0] mem [0:WORDS-1];

    initial begin
        if (INIT_FILE != "")
            $readmemh(INIT_FILE, mem);
    end

    // Simple AXI4-Lite state
    reg [31:0] awaddr_reg;
    reg [31:0] araddr_reg;
    reg aw_en;

    // Write Address
    always @(posedge clk) begin
        if (!rst_n) begin
            s_axi_awready <= 1'b0;
            aw_en <= 1'b1;
        end else begin
            if (~s_axi_awready && s_axi_awvalid && s_axi_wvalid && aw_en) begin
                s_axi_awready <= 1'b1;
                aw_en <= 1'b0;
                awaddr_reg <= s_axi_awaddr;
            end else if (s_axi_bready && s_axi_bvalid) begin
                aw_en <= 1'b1;
                s_axi_awready <= 1'b0;
            end else begin
                s_axi_awready <= 1'b0;
            end
        end
    end

    // Write Data
    always @(posedge clk) begin
        if (!rst_n) begin
            s_axi_wready <= 1'b0;
        end else begin
            if (~s_axi_wready && s_axi_wvalid && s_axi_awvalid && aw_en) begin
                s_axi_wready <= 1'b1;
            end else begin
                s_axi_wready <= 1'b0;
            end
        end
    end

    // Write implementation
    always @(posedge clk) begin
        if (s_axi_wready && s_axi_wvalid && s_axi_awready && s_axi_awvalid) begin
            if (s_axi_wstrb[0]) mem[awaddr_reg[AW+1:2]][ 7: 0] <= s_axi_wdata[ 7: 0];
            if (s_axi_wstrb[1]) mem[awaddr_reg[AW+1:2]][15: 8] <= s_axi_wdata[15: 8];
            if (s_axi_wstrb[2]) mem[awaddr_reg[AW+1:2]][23:16] <= s_axi_wdata[23:16];
            if (s_axi_wstrb[3]) mem[awaddr_reg[AW+1:2]][31:24] <= s_axi_wdata[31:24];
        end
    end

    // Write Response
    always @(posedge clk) begin
        if (!rst_n) begin
            s_axi_bvalid <= 1'b0;
            s_axi_bresp  <= 2'b0;
        end else begin
            if (s_axi_awready && s_axi_awvalid && s_axi_wready && s_axi_wvalid && ~s_axi_bvalid) begin
                s_axi_bvalid <= 1'b1;
                s_axi_bresp  <= 2'b0; // OKAY
            end else if (s_axi_bready && s_axi_bvalid) begin
                s_axi_bvalid <= 1'b0;
            end
        end
    end

    // Read Address
    always @(posedge clk) begin
        if (!rst_n) begin
            s_axi_arready <= 1'b0;
            araddr_reg    <= 32'd0;
        end else begin
            if (~s_axi_arready && s_axi_arvalid) begin
                s_axi_arready <= 1'b1;
                araddr_reg    <= s_axi_araddr;
            end else begin
                s_axi_arready <= 1'b0;
            end
        end
    end

    // Read Data & Response
    always @(posedge clk) begin
        if (!rst_n) begin
            s_axi_rvalid <= 1'b0;
            s_axi_rresp  <= 2'b0;
        end else begin
            if (s_axi_arready && s_axi_arvalid && ~s_axi_rvalid) begin
                s_axi_rvalid <= 1'b1;
                s_axi_rresp  <= 2'b0; // OKAY
                s_axi_rdata  <= mem[s_axi_araddr[AW+1:2]];
            end else if (s_axi_rvalid && s_axi_rready) begin
                s_axi_rvalid <= 1'b0;
            end
        end
    end

endmodule
