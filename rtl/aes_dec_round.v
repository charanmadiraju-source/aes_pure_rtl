// AES Decryption Round (combinational)
// InvShiftRows -> InvSubBytes -> AddRoundKey -> InvMixColumns (skip if is_last)
// Follows FIPS-197 Section 5.3 Inverse Cipher
module aes_dec_round (
    input  [127:0] state_in,
    input  [127:0] round_key,
    input          is_last,
    output [127:0] state_out
);
    // --- Extract input bytes ---
    wire [7:0] si [0:15];
    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : ext
            assign si[i] = state_in[127 - 8*i -: 8];
        end
    endgenerate

    // --- InvShiftRows ---
    // Row r shifted RIGHT by r:
    //   New Col0: si[0],  si[13], si[10], si[7]
    //   New Col1: si[4],  si[1],  si[14], si[11]
    //   New Col2: si[8],  si[5],  si[2],  si[15]
    //   New Col3: si[12], si[9],  si[6],  si[3]

    wire [7:0] sr [0:15];
    // Col 0
    assign sr[0]  = si[0];
    assign sr[1]  = si[13];
    assign sr[2]  = si[10];
    assign sr[3]  = si[7];
    // Col 1
    assign sr[4]  = si[4];
    assign sr[5]  = si[1];
    assign sr[6]  = si[14];
    assign sr[7]  = si[11];
    // Col 2
    assign sr[8]  = si[8];
    assign sr[9]  = si[5];
    assign sr[10] = si[2];
    assign sr[11] = si[15];
    // Col 3
    assign sr[12] = si[12];
    assign sr[13] = si[9];
    assign sr[14] = si[6];
    assign sr[15] = si[3];

    // --- InvSubBytes: apply inverse S-box to all 16 bytes ---
    wire [7:0] isb [0:15];
    generate
        for (i = 0; i < 16; i = i + 1) begin : isub
            aes_inv_sbox u_isb (.in(sr[i]), .out(isb[i]));
        end
    endgenerate

    wire [127:0] after_isub = {
        isb[0],  isb[1],  isb[2],  isb[3],
        isb[4],  isb[5],  isb[6],  isb[7],
        isb[8],  isb[9],  isb[10], isb[11],
        isb[12], isb[13], isb[14], isb[15]
    };

    // --- AddRoundKey ---
    wire [127:0] after_ark = after_isub ^ round_key;

    // --- InvMixColumns (skip if last round) ---
    wire [31:0] imc0, imc1, imc2, imc3;
    aes_inv_mixcol u_imc0 (.in(after_ark[127:96]), .out(imc0));
    aes_inv_mixcol u_imc1 (.in(after_ark[95:64]),  .out(imc1));
    aes_inv_mixcol u_imc2 (.in(after_ark[63:32]),  .out(imc2));
    aes_inv_mixcol u_imc3 (.in(after_ark[31:0]),   .out(imc3));

    assign state_out = is_last ? after_ark
                               : {imc0, imc1, imc2, imc3};

endmodule
