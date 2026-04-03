// UART TX+RX AXI4-Lite Slave Wrapper
// Register map:
//   0x00 W: transmit byte [7:0]
//   0x00 R: bit[0] = tx_busy
//   0x04 R: bit[3:0] = btn[3:0] debounced
//   0x08 R: bit[7:0] = rx_data, bit[8] = rx_valid (clears on read)
module uart_axi4lite_wrapper (
    input             clk,
    input             rst_n,
    output            uart_txd,
    input             uart_rxd,
    output            uart_led,
    input  [3:0]      btn,
    // AXI4-Lite Slave
    input  [31:0]     s_axi_awaddr,
    input             s_axi_awvalid,
    output reg        s_axi_awready,
    input  [31:0]     s_axi_wdata,
    input  [3:0]      s_axi_wstrb,
    input             s_axi_wvalid,
    output reg        s_axi_wready,
    output [1:0]      s_axi_bresp,
    output reg        s_axi_bvalid,
    input             s_axi_bready,
    input  [31:0]     s_axi_araddr,
    input             s_axi_arvalid,
    output reg        s_axi_arready,
    output reg [31:0] s_axi_rdata,
    output [1:0]      s_axi_rresp,
    output reg        s_axi_rvalid,
    input             s_axi_rready
);
    assign s_axi_bresp = 2'b00;
    assign s_axi_rresp = 2'b00;

    // --- UART TX ---
    reg        tx_start;
    reg  [7:0] tx_byte;
    wire tx_ready;
    wire tx_busy = ~tx_ready;

    uart_tx #(.clk_freq_hz(50_000_000), .baud_rate(115200)) u_tx (
        .i_clk(clk), .i_rst(~rst_n),
        .i_data(tx_byte), .i_valid(tx_start),
        .o_ready(tx_ready), .o_uart_tx(uart_txd)
    );

    // --- UART RX ---
    wire [7:0] rx_data;
    wire       rx_valid;

    uart_rx #(.clk_freq_hz(50_000_000), .baud_rate(115200)) u_rx (
        .i_clk(clk), .i_rst_n(rst_n),
        .i_rxd(uart_rxd),
        .o_data(rx_data), .o_valid(rx_valid)
    );

    // RX holding register (byte + valid flag)
    reg [7:0] rx_hold;
    reg       rx_hold_valid;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rx_hold       <= 8'd0;
            rx_hold_valid <= 1'b0;
        end else if (rx_valid) begin
            rx_hold       <= rx_data;
            rx_hold_valid <= 1'b1;
        end else if (s_axi_arvalid && s_axi_araddr[3:0] == 4'h8 && !s_axi_rvalid) begin
            rx_hold_valid <= 1'b0;  // clear on read
        end
    end

    // --- UART LED ---
    localparam UART_PULSE_LEN = 24'd10_000_000;
    reg [23:0] uart_pulse_cnt;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)         uart_pulse_cnt <= 24'd0;
        else if (tx_start)  uart_pulse_cnt <= UART_PULSE_LEN;
        else if (|uart_pulse_cnt) uart_pulse_cnt <= uart_pulse_cnt - 1;
    end
    assign uart_led = (|uart_pulse_cnt);

    // --- Button synchronizer + debounce (all 4 buttons) ---
    reg [3:0] btn_s1, btn_s2, btn_stable;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin btn_s1<=4'h0; btn_s2<=4'h0; end
        else        begin btn_s1<=btn;  btn_s2<=btn_s1; end
    end
    reg [19:0] deb_cnt;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            deb_cnt    <= 20'd0;
            btn_stable <= 4'h0;
        end else if (btn_s2 != btn_stable) begin
            if (deb_cnt == 20'd1_000_000) begin
                btn_stable <= btn_s2;
                deb_cnt    <= 20'd0;
            end else
                deb_cnt <= deb_cnt + 1;
        end else
            deb_cnt <= 20'd0;
    end

    // --- AXI Write ---
    reg aw_received, w_received;
    reg [31:0] w_data_latched;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s_axi_awready<=0; s_axi_wready<=0; s_axi_bvalid<=0;
            aw_received<=0; w_received<=0;
            tx_start<=0; tx_byte<=0; w_data_latched<=0;
        end else begin
            tx_start <= 1'b0;
            if (s_axi_awvalid && !aw_received && !s_axi_bvalid) begin
                s_axi_awready <= 1'b1; aw_received <= 1'b1;
            end else s_axi_awready <= 1'b0;

            if (s_axi_wvalid && !w_received && !s_axi_bvalid) begin
                s_axi_wready <= 1'b1; w_received <= 1'b1;
                w_data_latched <= s_axi_wdata;
            end else s_axi_wready <= 1'b0;

            if (aw_received && w_received) begin
                aw_received <= 0; w_received <= 0;
                s_axi_bvalid <= 1'b1;
                tx_byte  <= w_data_latched[7:0];
                tx_start <= 1'b1;
            end
            if (s_axi_bvalid && s_axi_bready) s_axi_bvalid <= 1'b0;
        end
    end

    // --- AXI Read ---
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s_axi_arready<=0; s_axi_rvalid<=0; s_axi_rdata<=0;
        end else begin
            if (s_axi_arvalid && !s_axi_rvalid) begin
                s_axi_arready <= 1'b1;
                s_axi_rvalid  <= 1'b1;
                case (s_axi_araddr[3:0])
                    4'h0: s_axi_rdata <= {31'd0, tx_busy};
                    4'h4: s_axi_rdata <= {28'd0, btn_stable};
                    4'h8: s_axi_rdata <= {23'd0, rx_hold_valid, rx_hold};
                    default: s_axi_rdata <= 32'd0;
                endcase
            end else s_axi_arready <= 1'b0;
            if (s_axi_rvalid && s_axi_rready) s_axi_rvalid <= 1'b0;
        end
    end
endmodule
