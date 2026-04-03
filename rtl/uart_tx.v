// Simple UART TX — 8N1
// Interface compatible with corescore_emitter_uart (i_valid/o_ready handshake)
// Parameterized for any clock frequency and baud rate.
module uart_tx #(
    parameter clk_freq_hz = 50_000_000,
    parameter baud_rate   = 115200
)(
    input            i_clk,
    input            i_rst,      // active HIGH reset
    input  [7:0]     i_data,
    input            i_valid,    // pulse high to send i_data (only when o_ready=1)
    output reg       o_ready,    // 1 = idle, ready to accept data
    output reg       o_uart_tx   // TX line
);
    localparam DIVISOR = clk_freq_hz / baud_rate;   // clocks per bit

    // State encoding
    localparam S_IDLE  = 2'd0;
    localparam S_START = 2'd1;
    localparam S_DATA  = 2'd2;
    localparam S_STOP  = 2'd3;

    reg [1:0]                       state;
    reg [$clog2(DIVISOR+1)-1:0]     baud_cnt;
    reg [7:0]                       shift_reg;
    reg [2:0]                       bit_idx;

    always @(posedge i_clk) begin
        if (i_rst) begin
            state     <= S_IDLE;
            o_uart_tx <= 1'b1;      // idle HIGH
            o_ready   <= 1'b1;
            baud_cnt  <= 0;
            shift_reg <= 8'd0;
            bit_idx   <= 3'd0;
        end else begin
            case (state)
                S_IDLE: begin
                    o_uart_tx <= 1'b1;
                    o_ready   <= 1'b1;
                    if (i_valid) begin
                        shift_reg <= i_data;
                        baud_cnt  <= DIVISOR - 1;
                        o_uart_tx <= 1'b0;   // start bit
                        o_ready   <= 1'b0;
                        state     <= S_START;
                    end
                end

                S_START: begin
                    if (baud_cnt == 0) begin
                        baud_cnt  <= DIVISOR - 1;
                        o_uart_tx <= shift_reg[0];
                        bit_idx   <= 3'd0;
                        state     <= S_DATA;
                    end else
                        baud_cnt <= baud_cnt - 1;
                end

                S_DATA: begin
                    if (baud_cnt == 0) begin
                        baud_cnt <= DIVISOR - 1;
                        if (bit_idx == 3'd7) begin
                            o_uart_tx <= 1'b1;   // stop bit
                            state     <= S_STOP;
                        end else begin
                            bit_idx   <= bit_idx + 1;
                            o_uart_tx <= shift_reg[bit_idx + 1];
                        end
                    end else
                        baud_cnt <= baud_cnt - 1;
                end

                S_STOP: begin
                    if (baud_cnt == 0) begin
                        state     <= S_IDLE;
                        o_ready   <= 1'b1;
                        o_uart_tx <= 1'b1;
                    end else
                        baud_cnt <= baud_cnt - 1;
                end
            endcase
        end
    end
endmodule