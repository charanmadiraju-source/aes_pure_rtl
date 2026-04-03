module aes_key_expand (
    input             clk,
    input             rst_n,
    input      [127:0] key_in,
    input             start,
    output reg [127:0] key_out,
    output reg [3:0]   round_idx,
    output reg         key_valid,
    output reg         key_done
);

    wire [7:0] sb_in0, sb_in1, sb_in2, sb_in3;
    wire [7:0] sb_out0, sb_out1, sb_out2, sb_out3;

    aes_sbox u_sb0 (.in(sb_in0), .out(sb_out0));
    aes_sbox u_sb1 (.in(sb_in1), .out(sb_out1));
    aes_sbox u_sb2 (.in(sb_in2), .out(sb_out2));
    aes_sbox u_sb3 (.in(sb_in3), .out(sb_out3));

    wire [31:0] w0 = key_out[127:96];
    wire [31:0] w1 = key_out[95:64];
    wire [31:0] w2 = key_out[63:32];
    wire [31:0] w3 = key_out[31:0];

    // RotWord: {a0,a1,a2,a3} -> {a1,a2,a3,a0}
    assign sb_in0 = w3[23:16];
    assign sb_in1 = w3[15:8];
    assign sb_in2 = w3[7:0];
    assign sb_in3 = w3[31:24];

    reg [7:0] rcon;

    wire [31:0] temp = {sb_out0 ^ rcon, sb_out1, sb_out2, sb_out3};
    wire [31:0] nw0 = w0 ^ temp;
    wire [31:0] nw1 = w1 ^ nw0;
    wire [31:0] nw2 = w2 ^ nw1;
    wire [31:0] nw3 = w3 ^ nw2;

    localparam S_IDLE   = 1'b0;
    localparam S_EXPAND = 1'b1;
    reg state;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state     <= S_IDLE;
            key_out   <= 128'd0;
            round_idx <= 4'd0;
            key_valid <= 1'b0;
            key_done  <= 1'b0;
            rcon      <= 8'h01;
        end else begin
            key_valid <= 1'b0;
            key_done  <= 1'b0;
            case (state)
                S_IDLE: begin
                    if (start) begin
                        key_out   <= key_in;
                        round_idx <= 4'd0;
                        key_valid <= 1'b1;
                        rcon      <= 8'h01;
                        state     <= S_EXPAND;
                    end
                end
                S_EXPAND: begin
                    key_out   <= {nw0, nw1, nw2, nw3};
                    round_idx <= round_idx + 4'd1;
                    key_valid <= 1'b1;
                    rcon <= rcon[7] ? ({rcon[6:0], 1'b0} ^ 8'h1b)
                                    :  {rcon[6:0], 1'b0};
                    if (round_idx == 4'd9) begin
                        key_done <= 1'b1;
                        state    <= S_IDLE;
                    end
                end
            endcase
        end
    end
endmodule
