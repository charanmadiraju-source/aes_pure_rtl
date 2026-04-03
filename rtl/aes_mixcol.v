//////////////////////////////////////////////////////////////////////////////
// AES MixColumns — operates on a single 32-bit column
// Combinational: performs the FIPS-197 MixColumns matrix multiply in GF(2^8)
//
// Matrix (hex):
//   [02 03 01 01]   [s0]   [r0]
//   [01 02 03 01] × [s1] = [r1]
//   [01 01 02 03]   [s2]   [r2]
//   [03 01 01 02]   [s3]   [r3]
//////////////////////////////////////////////////////////////////////////////
module aes_mixcol (
    input  [31:0] in,   // {s0, s1, s2, s3} — each 8 bits
    output [31:0] out   // {r0, r1, r2, r3}
);

    wire [7:0] s0 = in[31:24];
    wire [7:0] s1 = in[23:16];
    wire [7:0] s2 = in[15:8];
    wire [7:0] s3 = in[7:0];

    // xtime: multiply by 2 in GF(2^8) with irreducible poly x^8+x^4+x^3+x+1
    function [7:0] xtime;
        input [7:0] a;
        begin
            xtime = (a << 1) ^ (a[7] ? 8'h1b : 8'h00);
        end
    endfunction

    // 2*a
    wire [7:0] x0 = xtime(s0);
    wire [7:0] x1 = xtime(s1);
    wire [7:0] x2 = xtime(s2);
    wire [7:0] x3 = xtime(s3);

    // 3*a = 2*a ^ a
    wire [7:0] x0_3 = x0 ^ s0;
    wire [7:0] x1_3 = x1 ^ s1;
    wire [7:0] x2_3 = x2 ^ s2;
    wire [7:0] x3_3 = x3 ^ s3;

    // MixColumns output
    wire [7:0] r0 = x0   ^ x1_3 ^ s2   ^ s3;    // 2*s0 ^ 3*s1 ^ s2 ^ s3
    wire [7:0] r1 = s0   ^ x1   ^ x2_3 ^ s3;    // s0 ^ 2*s1 ^ 3*s2 ^ s3
    wire [7:0] r2 = s0   ^ s1   ^ x2   ^ x3_3;  // s0 ^ s1 ^ 2*s2 ^ 3*s3
    wire [7:0] r3 = x0_3 ^ s1   ^ s2   ^ x3;    // 3*s0 ^ s1 ^ s2 ^ 2*s3

    assign out = {r0, r1, r2, r3};

endmodule
