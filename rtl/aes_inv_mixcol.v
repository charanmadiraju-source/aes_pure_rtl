//////////////////////////////////////////////////////////////////////////////
// AES Inverse MixColumns — operates on a single 32-bit column
// Combinational: performs the FIPS-197 InvMixColumns matrix multiply
//
// Matrix (hex):
//   [0e 0b 0d 09]   [s0]   [r0]
//   [09 0e 0b 0d] × [s1] = [r1]
//   [0d 09 0e 0b]   [s2]   [r2]
//   [0b 0d 09 0e]   [s3]   [r3]
//////////////////////////////////////////////////////////////////////////////
module aes_inv_mixcol (
    input  [31:0] in,   // {s0, s1, s2, s3}
    output [31:0] out   // {r0, r1, r2, r3}
);

    wire [7:0] s0 = in[31:24];
    wire [7:0] s1 = in[23:16];
    wire [7:0] s2 = in[15:8];
    wire [7:0] s3 = in[7:0];

    // xtime: multiply by 2 in GF(2^8)
    function [7:0] xtime;
        input [7:0] a;
        begin
            xtime = (a << 1) ^ (a[7] ? 8'h1b : 8'h00);
        end
    endfunction

    // Galois Field multiplications for each input byte
    // x = 2*a, x2 = 4*a, x3 = 8*a
    // 9*a  = 8*a ^ a
    // 11*a = 8*a ^ 2*a ^ a
    // 13*a = 8*a ^ 4*a ^ a
    // 14*a = 8*a ^ 4*a ^ 2*a

    // --- Byte s0 ---
    wire [7:0] s0_x1 = xtime(s0);
    wire [7:0] s0_x2 = xtime(s0_x1);
    wire [7:0] s0_x3 = xtime(s0_x2);
    wire [7:0] s0_09 = s0_x3 ^ s0;
    wire [7:0] s0_0b = s0_x3 ^ s0_x1 ^ s0;
    wire [7:0] s0_0d = s0_x3 ^ s0_x2 ^ s0;
    wire [7:0] s0_0e = s0_x3 ^ s0_x2 ^ s0_x1;

    // --- Byte s1 ---
    wire [7:0] s1_x1 = xtime(s1);
    wire [7:0] s1_x2 = xtime(s1_x1);
    wire [7:0] s1_x3 = xtime(s1_x2);
    wire [7:0] s1_09 = s1_x3 ^ s1;
    wire [7:0] s1_0b = s1_x3 ^ s1_x1 ^ s1;
    wire [7:0] s1_0d = s1_x3 ^ s1_x2 ^ s1;
    wire [7:0] s1_0e = s1_x3 ^ s1_x2 ^ s1_x1;

    // --- Byte s2 ---
    wire [7:0] s2_x1 = xtime(s2);
    wire [7:0] s2_x2 = xtime(s2_x1);
    wire [7:0] s2_x3 = xtime(s2_x2);
    wire [7:0] s2_09 = s2_x3 ^ s2;
    wire [7:0] s2_0b = s2_x3 ^ s2_x1 ^ s2;
    wire [7:0] s2_0d = s2_x3 ^ s2_x2 ^ s2;
    wire [7:0] s2_0e = s2_x3 ^ s2_x2 ^ s2_x1;

    // --- Byte s3 ---
    wire [7:0] s3_x1 = xtime(s3);
    wire [7:0] s3_x2 = xtime(s3_x1);
    wire [7:0] s3_x3 = xtime(s3_x2);
    wire [7:0] s3_09 = s3_x3 ^ s3;
    wire [7:0] s3_0b = s3_x3 ^ s3_x1 ^ s3;
    wire [7:0] s3_0d = s3_x3 ^ s3_x2 ^ s3;
    wire [7:0] s3_0e = s3_x3 ^ s3_x2 ^ s3_x1;

    // InvMixColumns output
    wire [7:0] r0 = s0_0e ^ s1_0b ^ s2_0d ^ s3_09;  // 14*s0 ^ 11*s1 ^ 13*s2 ^ 9*s3
    wire [7:0] r1 = s0_09 ^ s1_0e ^ s2_0b ^ s3_0d;  // 9*s0  ^ 14*s1 ^ 11*s2 ^ 13*s3
    wire [7:0] r2 = s0_0d ^ s1_09 ^ s2_0e ^ s3_0b;  // 13*s0 ^ 9*s1  ^ 14*s2 ^ 11*s3
    wire [7:0] r3 = s0_0b ^ s1_0d ^ s2_09 ^ s3_0e;  // 11*s0 ^ 13*s1 ^ 9*s2  ^ 14*s3

    assign out = {r0, r1, r2, r3};

endmodule
