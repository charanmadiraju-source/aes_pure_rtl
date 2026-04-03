// AES Encryption Round (combinational)
// SubBytes -> ShiftRows -> MixColumns (skip if is_last) -> AddRoundKey
module aes_enc_round (
    input  [127:0] state_in,
    input  [127:0] round_key,
    input          is_last,
    output [127:0] state_out
);
    // --- SubBytes: apply S-box to all 16 bytes ---
    wire [7:0] si [0:15]; // input bytes
    wire [7:0] sb [0:15]; // after SubBytes

    genvar i;
    generate
        for (i = 0; i < 16; i = i + 1) begin : sub
            assign si[i] = state_in[127 - 8*i -: 8];
            aes_sbox u_sb (.in(si[i]), .out(sb[i]));
        end
    endgenerate

    // --- ShiftRows ---
    // State matrix (row,col):  byte index = row + 4*col
    //   Col0: sb[0], sb[1], sb[2], sb[3]
    //   Col1: sb[4], sb[5], sb[6], sb[7]
    //   Col2: sb[8], sb[9], sb[10],sb[11]
    //   Col3: sb[12],sb[13],sb[14],sb[15]
    //
    // Row r shifted left by r:
    //   New Col0: sb[0],  sb[5],  sb[10], sb[15]
    //   New Col1: sb[4],  sb[9],  sb[14], sb[3]
    //   New Col2: sb[8],  sb[13], sb[2],  sb[7]
    //   New Col3: sb[12], sb[1],  sb[6],  sb[11]

    wire [127:0] after_sr = {
        sb[0],  sb[5],  sb[10], sb[15],
        sb[4],  sb[9],  sb[14], sb[3],
        sb[8],  sb[13], sb[2],  sb[7],
        sb[12], sb[1],  sb[6],  sb[11]
    };

    // --- MixColumns (4 column instances) ---
    wire [31:0] mc0, mc1, mc2, mc3;
    aes_mixcol u_mc0 (.in(after_sr[127:96]), .out(mc0));
    aes_mixcol u_mc1 (.in(after_sr[95:64]),  .out(mc1));
    aes_mixcol u_mc2 (.in(after_sr[63:32]),  .out(mc2));
    aes_mixcol u_mc3 (.in(after_sr[31:0]),   .out(mc3));

    wire [127:0] after_mc = is_last ? after_sr
                                    : {mc0, mc1, mc2, mc3};

    // --- AddRoundKey ---
    assign state_out = after_mc ^ round_key;

endmodule
