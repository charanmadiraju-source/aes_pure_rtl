// Synchronous reset controller
// Holds cpu_rst active high for 16 clock cycles on power-up or external falling edge
module reset_controller (
    input  clk,
    input  ext_rst_n,   // active-low external reset
    output cpu_rst      // active-high CPU reset
);

    reg [15:0] rst_shift = 16'hFFFF;

    always @(posedge clk) begin
        if (!ext_rst_n) begin
            rst_shift <= 16'hFFFF;
        end else begin
            rst_shift <= {rst_shift[14:0], 1'b0};
        end
    end

    assign cpu_rst = rst_shift[15];

endmodule
