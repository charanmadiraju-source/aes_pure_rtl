// uart_test_top.v — Standalone UART TX test
// Sends "Hello UART!\r\n" every ~1 second at 115200 baud
// 125MHz clock, NO MMCM, NO CPU, NO AXI — pure hardware test

module uart_test_top (
    input  wire clk_125,
    output reg  uart_tx
);
    localparam CLK_HZ  = 125_000_000;
    localparam BAUD    = 115200;
    localparam DIVISOR = CLK_HZ / BAUD;   // 1085

    // --- UART state machine ---
    localparam S_IDLE  = 2'd0;
    localparam S_START = 2'd1;
    localparam S_DATA  = 2'd2;
    localparam S_STOP  = 2'd3;

    reg [1:0]  uart_state;
    reg [13:0] baud_cnt;
    reg [2:0]  bit_idx;
    reg [7:0]  shift_reg;
    reg        uart_busy;

    // --- Message ROM ---
    reg [7:0] msg [0:12];
    initial begin
        msg[0]  = "H"; msg[1]  = "e"; msg[2]  = "l";
        msg[3]  = "l"; msg[4]  = "o"; msg[5]  = " ";
        msg[6]  = "U"; msg[7]  = "A"; msg[8]  = "R";
        msg[9]  = "T"; msg[10] = "!";
        msg[11] = 8'h0D;   // CR
        msg[12] = 8'h0A;   // LF
    end
    localparam MSG_LEN = 13;

    // --- Sequencer ---
    localparam SEQ_IDLE  = 2'd0;
    localparam SEQ_SEND  = 2'd1;
    localparam SEQ_NEXT  = 2'd2;
    localparam SEQ_PAUSE = 2'd3;

    reg [1:0]  seq_state;
    reg [3:0]  char_idx;
    reg [26:0] wait_cnt;

    // Combined always block — ONE driver for everything
    always @(posedge clk_125) begin
        // ---------- UART state machine ----------
        case (uart_state)
            S_IDLE: begin
                uart_tx  <= 1'b1;
                uart_busy <= 1'b0;
            end
            S_START: begin
                if (baud_cnt == 0) begin
                    baud_cnt  <= DIVISOR - 1;
                    uart_tx   <= shift_reg[0];
                    bit_idx   <= 3'd0;
                    uart_state <= S_DATA;
                end else
                    baud_cnt <= baud_cnt - 1;
            end
            S_DATA: begin
                if (baud_cnt == 0) begin
                    baud_cnt <= DIVISOR - 1;
                    if (bit_idx == 3'd7) begin
                        uart_tx    <= 1'b1;
                        uart_state <= S_STOP;
                    end else begin
                        bit_idx  <= bit_idx + 1;
                        uart_tx  <= shift_reg[bit_idx + 1];
                    end
                end else
                    baud_cnt <= baud_cnt - 1;
            end
            S_STOP: begin
                if (baud_cnt == 0) begin
                    uart_tx    <= 1'b1;
                    uart_busy  <= 1'b0;
                    uart_state <= S_IDLE;
                end else
                    baud_cnt <= baud_cnt - 1;
            end
        endcase

        // ---------- Sequencer ----------
        case (seq_state)
            SEQ_IDLE: begin
                // Nothing — wait for UART to go idle (handled in SEND)
            end
            SEQ_SEND: begin
                if (!uart_busy) begin
                    // Kick off UART for current character
                    shift_reg  <= msg[char_idx];
                    baud_cnt   <= DIVISOR - 1;
                    uart_tx    <= 1'b0;         // start bit
                    uart_busy  <= 1'b1;
                    uart_state <= S_START;
                    seq_state  <= SEQ_NEXT;
                end
            end
            SEQ_NEXT: begin
                if (!uart_busy) begin
                    if (char_idx == MSG_LEN - 1) begin
                        char_idx  <= 4'd0;
                        wait_cnt  <= CLK_HZ - 1;   // 1 second pause
                        seq_state <= SEQ_PAUSE;
                    end else begin
                        char_idx  <= char_idx + 1;
                        seq_state <= SEQ_SEND;
                    end
                end
            end
            SEQ_PAUSE: begin
                if (wait_cnt == 0)
                    seq_state <= SEQ_SEND;
                else
                    wait_cnt <= wait_cnt - 1;
            end
        endcase
    end

    // Power-on init
    initial begin
        uart_tx    = 1'b1;
        uart_state = S_IDLE;
        uart_busy  = 1'b0;
        baud_cnt   = 0;
        bit_idx    = 0;
        shift_reg  = 0;
        seq_state  = SEQ_SEND;
        char_idx   = 0;
        wait_cnt   = 0;
    end

endmodule
