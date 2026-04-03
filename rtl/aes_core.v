// AES-128 Core — iterative encrypt/decrypt engine
// Pre-computes all 11 round keys, then performs 10 rounds + initial AddRoundKey
// Total latency: ~22 clock cycles per operation
module aes_core (
    input             clk,
    input             rst_n,
    input      [127:0] key,
    input      [127:0] data_in,
    input             encrypt,    // 1 = encrypt, 0 = decrypt
    input             start,
    output reg [127:0] data_out,
    output reg         done
);

    // ------- Key Expansion -------
    wire [127:0] kx_key_out;
    wire [3:0]   kx_round_idx;
    wire         kx_valid;
    wire         kx_done;
    reg          kx_start;

    aes_key_expand u_kx (
        .clk       (clk),
        .rst_n     (rst_n),
        .key_in    (key),
        .start     (kx_start),
        .key_out   (kx_key_out),
        .round_idx (kx_round_idx),
        .key_valid (kx_valid),
        .key_done  (kx_done)
    );

    // Round key storage (11 keys, indices 0–10)
    reg [127:0] rk [0:10];

    // ------- Enc / Dec round logic (combinational) -------
    reg  [127:0] round_state;
    reg  [127:0] round_key_sel;
    reg          round_last;
    wire [127:0] enc_out, dec_out;

    aes_enc_round u_enc (
        .state_in  (round_state),
        .round_key (round_key_sel),
        .is_last   (round_last),
        .state_out (enc_out)
    );

    aes_dec_round u_dec (
        .state_in  (round_state),
        .round_key (round_key_sel),
        .is_last   (round_last),
        .state_out (dec_out)
    );

    // ------- FSM -------
    localparam S_IDLE     = 3'd0;
    localparam S_KEY_EXP  = 3'd1;
    localparam S_INIT_ARK = 3'd2;
    localparam S_ROUND    = 3'd3;
    localparam S_DONE     = 3'd4;

    reg [2:0]  state;
    reg [3:0]  round_cnt;   // 1–10
    reg        mode;        // latched encrypt flag
    reg [127:0] st;         // working state

    always @(*) begin
        // default mux values
        round_state   = st;
        round_key_sel = 128'd0;
        round_last    = 1'b0;

        if (state == S_ROUND) begin
            round_state   = st;
            round_key_sel = mode ? rk[round_cnt] : rk[10 - round_cnt];
            round_last    = (round_cnt == 4'd10);
        end
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state     <= S_IDLE;
            done      <= 1'b0;
            data_out  <= 128'd0;
            kx_start  <= 1'b0;
            round_cnt <= 4'd0;
            mode      <= 1'b0;
            st        <= 128'd0;
        end else begin
            done     <= 1'b0;
            kx_start <= 1'b0;

            case (state)
                S_IDLE: begin
                    if (start) begin
                        mode     <= encrypt;
                        kx_start <= 1'b1;
                        state    <= S_KEY_EXP;
                    end
                end

                S_KEY_EXP: begin
                    // Store each round key as it becomes valid
                    if (kx_valid)
                        rk[kx_round_idx] <= kx_key_out;
                    if (kx_done)
                        state <= S_INIT_ARK;
                end

                S_INIT_ARK: begin
                    // Initial AddRoundKey
                    if (mode)
                        st <= data_in ^ rk[0];
                    else
                        st <= data_in ^ rk[10];
                    round_cnt <= 4'd1;
                    state     <= S_ROUND;
                end

                S_ROUND: begin
                    st        <= mode ? enc_out : dec_out;
                    round_cnt <= round_cnt + 4'd1;
                    if (round_cnt == 4'd10) begin
                        data_out <= mode ? enc_out : dec_out;
                        done     <= 1'b1;
                        state    <= S_IDLE;
                    end
                end

                default: state <= S_IDLE;
            endcase
        end
    end
endmodule
