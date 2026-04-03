// tb_soc_top.v — Simulation testbench for Pure RTL soc_top
// Generates clock/reset, monitors UART TX output, deserializes characters
`timescale 1ns / 1ps

module tb_soc_top;

    // In simulation bypass mode, clk_125 bypasses MMCM directly to `clk`.
    // We drive it at 100 MHz (10ns period) here so the UART parameter matches correctly.
    reg clk_125;
    reg rst_n;
    wire uart_tx;
    wire [2:0] led;

    // Clock: 50 MHz → 20 ns period
    initial clk_125 = 0;
    always #10 clk_125 = ~clk_125;

    // DUT
    soc_top u_dut (
        .clk_125 (clk_125),
        .rst_n   (rst_n),
        .uart_tx (uart_tx),
        .led     (led)
    );

    // Reset
    initial begin
        rst_n = 0;
        #100;
        rst_n = 1;
    end

    // -----------------------------------------------------------
    //  UART RX monitor — deserialize the TX line at 115200 baud
    // -----------------------------------------------------------
    localparam BAUD_PERIOD = 8681;  // 1/115200 * 1e9 = 8680.6 ns

    reg [7:0] rx_byte;
    integer   rx_bit;

    initial begin
        forever begin
            // Wait for start bit (falling edge)
            @(negedge uart_tx);
            #(BAUD_PERIOD / 2);  // sample mid-bit

            // Verify start bit
            if (uart_tx !== 1'b0) begin
                $display("[UART] False start detected");
            end else begin
                // Read 8 data bits (LSB first)
                for (rx_bit = 0; rx_bit < 8; rx_bit = rx_bit + 1) begin
                    #BAUD_PERIOD;
                    rx_byte[rx_bit] = uart_tx;
                end
                // Wait for stop bit
                #BAUD_PERIOD;
                if (uart_tx !== 1'b1)
                    $display("[UART] Stop bit error");

                // Print received character
                if (rx_byte >= 8'h20 && rx_byte <= 8'h7E)
                    $write("%c", rx_byte);
                else if (rx_byte == 8'h0A)
                    $write("\n");
                else if (rx_byte == 8'h0D)
                    ;  // suppress CR
                else
                    $write("[0x%02h]", rx_byte);
            end
        end
    end

    // -----------------------------------------------------------
    //  Simulation timeout
    // -----------------------------------------------------------
    initial begin
        $dumpfile("sim/soc_sim.vcd");
        $dumpvars(0, tb_soc_top);

        // Allow enough time for firmware to complete
        #50_000_000;  // 50 ms
        $display("\n[TB] Simulation timeout reached.");
        $finish;
    end

    // Monitor LED
    always @(posedge led) begin
        $display("\n[TB] LED turned ON — CPU running.");
    end

endmodule
