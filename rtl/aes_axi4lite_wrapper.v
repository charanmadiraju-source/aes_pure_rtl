// AES AXI4-Lite Slave Wrapper
// Register map (byte offsets from base):
//   0x00  CTRL    [0]=start  [1]=encrypt(1)/decrypt(0)  (write-only, self-clearing start)
//   0x04  STATUS  [0]=done   (read-only)
//   0x08  KEY0    key[127:96]
//   0x0C  KEY1    key[95:64]
//   0x10  KEY2    key[63:32]
//   0x14  KEY3    key[31:0]
//   0x18  DIN0    data_in[127:96]
//   0x1C  DIN1    data_in[95:64]
//   0x20  DIN2    data_in[63:32]
//   0x24  DIN3    data_in[31:0]
//   0x28  DOUT0   data_out[127:96]  (read-only)
//   0x2C  DOUT1   data_out[95:64]   (read-only)
//   0x30  DOUT2   data_out[63:32]   (read-only)
//   0x34  DOUT3   data_out[31:0]    (read-only)
module aes_axi4lite_wrapper (
    input             clk,
    input             rst_n,
    // LED activity pulse output
    output            aes_led,
    // AXI4-Lite Slave — Write address
    input  [31:0]     s_axi_awaddr,
    input             s_axi_awvalid,
    output reg        s_axi_awready,
    // Write data
    input  [31:0]     s_axi_wdata,
    input  [3:0]      s_axi_wstrb,
    input             s_axi_wvalid,
    output reg        s_axi_wready,
    // Write response
    output [1:0]      s_axi_bresp,
    output reg        s_axi_bvalid,
    input             s_axi_bready,
    // Read address
    input  [31:0]     s_axi_araddr,
    input             s_axi_arvalid,
    output reg        s_axi_arready,
    // Read data
    output reg [31:0] s_axi_rdata,
    output [1:0]      s_axi_rresp,
    output reg        s_axi_rvalid,
    input             s_axi_rready
);
    assign s_axi_bresp = 2'b00; // OKAY
    assign s_axi_rresp = 2'b00;

    // --- AES core signals ---
    reg  [127:0] key_reg;
    reg  [127:0] din_reg;
    wire [127:0] dout_wire;
    reg          aes_start;
    reg          aes_encrypt;
    wire         aes_done;

    aes_core u_aes (
        .clk      (clk),
        .rst_n    (rst_n),
        .key      (key_reg),
        .data_in  (din_reg),
        .encrypt  (aes_encrypt),
        .start    (aes_start),
        .data_out (dout_wire),
        .done     (aes_done)
    );

    // Sticky done flag — set by core, cleared on CTRL write
    reg done_flag;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            done_flag <= 1'b0;
        else if (aes_done)
            done_flag <= 1'b1;
        else if (aes_start)
            done_flag <= 1'b0;
    end

    // --- AES LED pulse stretcher (~200ms at 50MHz = 10_000_000 cycles) ---
    localparam AES_PULSE_LEN = 24'd10_000_000; // 200ms @ 50MHz (kept same; stretcher saturates)
    reg [23:0] aes_pulse_cnt;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            aes_pulse_cnt <= 24'd0;
        else if (aes_start)
            aes_pulse_cnt <= AES_PULSE_LEN;
        else if (aes_pulse_cnt != 24'd0)
            aes_pulse_cnt <= aes_pulse_cnt - 1;
    end
    assign aes_led = (aes_pulse_cnt != 24'd0);

    // --- Write handling ---
    reg [31:0] aw_addr_latched;
    reg aw_received, w_received;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s_axi_awready <= 1'b0;
            s_axi_wready  <= 1'b0;
            s_axi_bvalid  <= 1'b0;
            aw_received   <= 1'b0;
            w_received    <= 1'b0;
            aes_start     <= 1'b0;
            aes_encrypt   <= 1'b1;
            key_reg       <= 128'd0;
            din_reg       <= 128'd0;
            aw_addr_latched <= 32'd0;
        end else begin
            aes_start <= 1'b0;

            // AW handshake
            if (s_axi_awvalid && !aw_received && !s_axi_bvalid) begin
                s_axi_awready   <= 1'b1;
                aw_addr_latched <= s_axi_awaddr;
                aw_received     <= 1'b1;
            end else
                s_axi_awready <= 1'b0;

            // W handshake
            if (s_axi_wvalid && !w_received && !s_axi_bvalid) begin
                s_axi_wready <= 1'b1;
                w_received   <= 1'b1;
            end else
                s_axi_wready <= 1'b0;

            // Perform write when both AW and W received
            if (aw_received && w_received) begin
                aw_received <= 1'b0;
                w_received  <= 1'b0;
                s_axi_bvalid <= 1'b1;
                case (aw_addr_latched[5:0])
                    6'h00: begin   // CTRL
                        if (s_axi_wdata[0]) aes_start <= 1'b1;
                        aes_encrypt <= s_axi_wdata[1];
                    end
                    6'h08: key_reg[127:96] <= s_axi_wdata;
                    6'h0C: key_reg[95:64]  <= s_axi_wdata;
                    6'h10: key_reg[63:32]  <= s_axi_wdata;
                    6'h14: key_reg[31:0]   <= s_axi_wdata;
                    6'h18: din_reg[127:96] <= s_axi_wdata;
                    6'h1C: din_reg[95:64]  <= s_axi_wdata;
                    6'h20: din_reg[63:32]  <= s_axi_wdata;
                    6'h24: din_reg[31:0]   <= s_axi_wdata;
                    default: ;
                endcase
            end

            // B response handshake
            if (s_axi_bvalid && s_axi_bready)
                s_axi_bvalid <= 1'b0;
        end
    end

    // --- Read handling ---
    reg [31:0] ar_addr_latched;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s_axi_arready <= 1'b0;
            s_axi_rvalid  <= 1'b0;
            s_axi_rdata   <= 32'd0;
        end else begin
            if (s_axi_arvalid && !s_axi_rvalid) begin
                s_axi_arready <= 1'b1;
                s_axi_rvalid  <= 1'b1;
                case (s_axi_araddr[5:0])
                    6'h04: s_axi_rdata <= {31'd0, done_flag};
                    6'h28: s_axi_rdata <= dout_wire[127:96];
                    6'h2C: s_axi_rdata <= dout_wire[95:64];
                    6'h30: s_axi_rdata <= dout_wire[63:32];
                    6'h34: s_axi_rdata <= dout_wire[31:0];
                    default: s_axi_rdata <= 32'd0;
                endcase
            end else
                s_axi_arready <= 1'b0;

            if (s_axi_rvalid && s_axi_rready)
                s_axi_rvalid <= 1'b0;
        end
    end
endmodule
