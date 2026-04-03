// uart_rx.v — Simple UART Receiver
// 8N1, parameterized baud/clock
// Outputs: rx_data[7:0], rx_valid (1-cycle pulse when byte received)

module uart_rx #(
    parameter clk_freq_hz = 50_000_000,
    parameter baud_rate   = 115200
)(
    input  wire       i_clk,
    input  wire       i_rst_n,
    input  wire       i_rxd,         // UART RX pin (idle high)
    output reg  [7:0] o_data,
    output reg        o_valid        // 1-cycle high when byte ready
);
    localparam CLKS_PER_BIT  = clk_freq_hz / baud_rate;        // 434 @ 50MHz
    localparam HALF_BIT      = CLKS_PER_BIT / 2;               // 217

    localparam S_IDLE  = 2'd0;
    localparam S_START = 2'd1;
    localparam S_DATA  = 2'd2;
    localparam S_STOP  = 2'd3;

    // 2-FF synchronizer
    reg rxd_s1, rxd_s2;
    always @(posedge i_clk) begin
        rxd_s1 <= i_rxd;
        rxd_s2 <= rxd_s1;
    end

    reg [1:0]  state;
    reg [15:0] cnt;
    reg [2:0]  bit_idx;
    reg [7:0]  shift;

    always @(posedge i_clk or negedge i_rst_n) begin
        if (!i_rst_n) begin
            state   <= S_IDLE;
            cnt     <= 0;
            bit_idx <= 0;
            shift   <= 0;
            o_data  <= 0;
            o_valid <= 0;
        end else begin
            o_valid <= 1'b0;  // default: not valid
            case (state)
                S_IDLE: begin
                    if (!rxd_s2) begin  // start bit detected (falling edge)
                        cnt   <= HALF_BIT;
                        state <= S_START;
                    end
                end
                S_START: begin
                    if (cnt == 0) begin
                        if (!rxd_s2) begin  // still low at mid-start → valid
                            cnt     <= CLKS_PER_BIT;
                            bit_idx <= 0;
                            state   <= S_DATA;
                        end else begin
                            state <= S_IDLE;  // glitch, ignore
                        end
                    end else cnt <= cnt - 1;
                end
                S_DATA: begin
                    if (cnt == 0) begin
                        shift   <= {rxd_s2, shift[7:1]};  // LSB first
                        cnt     <= CLKS_PER_BIT;
                        if (bit_idx == 7) begin
                            state <= S_STOP;
                        end else begin
                            bit_idx <= bit_idx + 1;
                        end
                    end else cnt <= cnt - 1;
                end
                S_STOP: begin
                    if (cnt == 0) begin
                        if (rxd_s2) begin   // valid stop bit
                            o_data  <= shift;
                            o_valid <= 1'b1;
                        end
                        state <= S_IDLE;
                    end else cnt <= cnt - 1;
                end
            endcase
        end
    end
endmodule
