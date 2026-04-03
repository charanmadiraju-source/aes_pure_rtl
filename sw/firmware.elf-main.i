# 0 "D:\\AES final 2\\aes_pure_rtl\\sw\\main.c"
# 0 "<built-in>"
# 0 "<command-line>"
# 1 "D:\\AES final 2\\aes_pure_rtl\\sw\\main.c"





# 1 "D:\\AES final 2\\aes_pure_rtl\\sw\\uart.h" 1



# 1 "D:/AES final 2/tools/xpack-riscv-none-elf-gcc-15.2.0-1/lib/gcc/riscv-none-elf/15.2.0/include/stdint.h" 1 3 4
# 14 "D:/AES final 2/tools/xpack-riscv-none-elf-gcc-15.2.0-1/lib/gcc/riscv-none-elf/15.2.0/include/stdint.h" 3 4
# 1 "D:/AES final 2/tools/xpack-riscv-none-elf-gcc-15.2.0-1/lib/gcc/riscv-none-elf/15.2.0/include/stdint-gcc.h" 1 3 4
# 34 "D:/AES final 2/tools/xpack-riscv-none-elf-gcc-15.2.0-1/lib/gcc/riscv-none-elf/15.2.0/include/stdint-gcc.h" 3 4

# 34 "D:/AES final 2/tools/xpack-riscv-none-elf-gcc-15.2.0-1/lib/gcc/riscv-none-elf/15.2.0/include/stdint-gcc.h" 3 4
typedef signed char int8_t;


typedef short int int16_t;


typedef long int int32_t;


typedef long long int int64_t;


typedef unsigned char uint8_t;


typedef short unsigned int uint16_t;


typedef long unsigned int uint32_t;


typedef long long unsigned int uint64_t;




typedef signed char int_least8_t;
typedef short int int_least16_t;
typedef long int int_least32_t;
typedef long long int int_least64_t;
typedef unsigned char uint_least8_t;
typedef short unsigned int uint_least16_t;
typedef long unsigned int uint_least32_t;
typedef long long unsigned int uint_least64_t;



typedef int int_fast8_t;
typedef int int_fast16_t;
typedef int int_fast32_t;
typedef long long int int_fast64_t;
typedef unsigned int uint_fast8_t;
typedef unsigned int uint_fast16_t;
typedef unsigned int uint_fast32_t;
typedef long long unsigned int uint_fast64_t;




typedef int intptr_t;


typedef unsigned int uintptr_t;




typedef long long int intmax_t;
typedef long long unsigned int uintmax_t;
# 15 "D:/AES final 2/tools/xpack-riscv-none-elf-gcc-15.2.0-1/lib/gcc/riscv-none-elf/15.2.0/include/stdint.h" 2 3 4
# 5 "D:\\AES final 2\\aes_pure_rtl\\sw\\uart.h" 2
# 13 "D:\\AES final 2\\aes_pure_rtl\\sw\\uart.h"

# 13 "D:\\AES final 2\\aes_pure_rtl\\sw\\uart.h"
static inline int btn_pressed(int idx)
{
    return (int)(((*(volatile uint32_t *)(0x30000000 + 0x04)) >> idx) & 1);
}


static inline void uart_putc(char c)
{
    while ((*(volatile uint32_t *)(0x30000000 + 0x00)) & 1)
        ;
    (*(volatile uint32_t *)(0x30000000 + 0x00)) = (uint32_t)c;
}


static inline void uart_puts(const char *s)
{
    while (*s)
        uart_putc(*s++);
}


static inline char uart_getc_nb(int *valid)
{
    uint32_t val = (*(volatile uint32_t *)(0x30000000 + 0x08));
    *valid = (val >> 8) & 1;
    return (char)(val & 0xFF);
}


static inline char uart_getc(void)
{
    int valid = 0;
    char c = 0;
    while (!valid) {
        c = uart_getc_nb(&valid);
    }
    return c;
}




static inline void uart_print_hex32(uint32_t val)
{
    static const char hex[] = "0123456789abcdef";
    for (int i = 28; i >= 0; i -= 4)
        uart_putc(hex[(val >> i) & 0xF]);
}


static inline void uart_print_hex128(const uint32_t *w)
{
    for (int i = 0; i < 4; i++)
        uart_print_hex32(w[i]);
}
# 7 "D:\\AES final 2\\aes_pure_rtl\\sw\\main.c" 2
# 1 "D:\\AES final 2\\aes_pure_rtl\\sw\\aes_driver.h" 1
# 35 "D:\\AES final 2\\aes_pure_rtl\\sw\\aes_driver.h"
static inline void aes_run(const uint32_t *key,
                            const uint32_t *din,
                            uint32_t *dout,
                            int encrypt)
{

    (*(volatile uint32_t *)(0x20000000 + 0x08)) = key[0];
    (*(volatile uint32_t *)(0x20000000 + 0x0C)) = key[1];
    (*(volatile uint32_t *)(0x20000000 + 0x10)) = key[2];
    (*(volatile uint32_t *)(0x20000000 + 0x14)) = key[3];


    (*(volatile uint32_t *)(0x20000000 + 0x18)) = din[0];
    (*(volatile uint32_t *)(0x20000000 + 0x1C)) = din[1];
    (*(volatile uint32_t *)(0x20000000 + 0x20)) = din[2];
    (*(volatile uint32_t *)(0x20000000 + 0x24)) = din[3];


    (*(volatile uint32_t *)(0x20000000 + 0x00)) = (1 << 0) | (encrypt ? (1 << 1) : 0);


    while (!((*(volatile uint32_t *)(0x20000000 + 0x04)) & 1))
        ;


    dout[0] = (*(volatile uint32_t *)(0x20000000 + 0x28));
    dout[1] = (*(volatile uint32_t *)(0x20000000 + 0x2C));
    dout[2] = (*(volatile uint32_t *)(0x20000000 + 0x30));
    dout[3] = (*(volatile uint32_t *)(0x20000000 + 0x34));
}
# 8 "D:\\AES final 2\\aes_pure_rtl\\sw\\main.c" 2

static void print_hex16b(const uint8_t *b) {
    static const char h[] = "0123456789abcdef";
    for (int i=0; i<16; i++) { uart_putc(h[b[i]>>4]); uart_putc(h[b[i]&0xF]); }
}
static void bytes_to_words(const uint8_t *b, uint32_t *w) {
    for (int i=0; i<4; i++)
        w[i] = ((uint32_t)b[i*4]<<24)|((uint32_t)b[i*4+1]<<16)|((uint32_t)b[i*4+2]<<8)|((uint32_t)b[i*4+3]);
}
static void words_to_bytes(const uint32_t *w, uint8_t *b) {
    for (int i=0; i<4; i++) {
        b[i*4]=(w[i]>>24)&0xFF; b[i*4+1]=(w[i]>>16)&0xFF; b[i*4+2]=(w[i]>>8)&0xFF; b[i*4+3]=w[i]&0xFF;
    }
}
static int eq128(const uint32_t *a, const uint32_t *b) {
    return a[0]==b[0]&&a[1]==b[1]&&a[2]==b[2]&&a[3]==b[3];
}
static void pkcs7_pad(const char *s, uint8_t blk[16]) {
    int len=0; while(s[len]&&len<15) len++;
    uint8_t pad=(uint8_t)(16-len);
    for(int i=0;i<len;i++) blk[i]=(uint8_t)s[i];
    for(int i=len;i<16;i++) blk[i]=pad;
}
static void print_unpadded(const uint8_t *b) {
    uint8_t pad=b[15];
    if(pad<1||pad>16){uart_puts("(bad pad)");return;}
    for(int i=16-pad;i<16;i++) if(b[i]!=pad){uart_puts("(bad pad)");return;}
    for(int i=0;i<16-pad;i++) uart_putc((char)b[i]);
}

typedef struct { const char *name; uint32_t key[4],plain[4],expected[4]; } vec_t;
static const vec_t vecs[] = {
    {"FIPS-197 App.B", {0x2b7e1516,0x28aed2a6,0xabf71588,0x09cf4f3c}, {0x3243f6a8,0x885a308d,0x313198a2,0xe0370734}, {0x3925841d,0x02dc09fb,0xdc118597,0x196a0b32}},
    {"SP800-38A ECB #3",{0x2b7e1516,0x28aed2a6,0xabf71588,0x09cf4f3c}, {0x30c81c46,0xa35ce411,0xe5fbc119,0x1a0a52ef}, {0x43b1cd7f,0x598ece23,0x881b00e3,0xed030688}},
    {"SP800-38A ECB #1",{0x2b7e1516,0x28aed2a6,0xabf71588,0x09cf4f3c}, {0x6bc1bee2,0x2e409f96,0xe93d7e11,0x7393172a}, {0x3ad77bb4,0x0d7a3660,0xa89ecaf3,0x2466ef97}},
    {"SP800-38A ECB #2",{0x2b7e1516,0x28aed2a6,0xabf71588,0x09cf4f3c}, {0xae2d8a57,0x1e03ac9c,0x9eb76fac,0x45af8e51}, {0xf5d3d585,0x03b9699d,0xe785895a,0x96fdbaaf}},
    {"All-zeros", {0x00000000,0x00000000,0x00000000,0x00000000}, {0x00000000,0x00000000,0x00000000,0x00000000}, {0x66e94bd4,0xef8a2c3b,0x884cfa59,0xca342b2e}}
};

static void run_hex_tests(void) {
    uint8_t tmp[16]; uint32_t cipher[4],dec[4];
    uart_puts("=== NIST Hex Vector Tests ===\r\n\r\n");
    for(unsigned i=0;i<5;i++){
        const vec_t *v=&vecs[i];
        aes_run(v->key,v->plain,cipher,1);
        aes_run(v->key,cipher,dec,0);
        int eok=eq128(cipher,v->expected), dok=eq128(dec,v->plain);
        uart_putc('['); uart_putc('0'+(i+1)); uart_puts("] "); uart_puts(v->name); uart_puts("\r\n");
        words_to_bytes(v->key, tmp); uart_puts("  Key:          "); print_hex16b(tmp); uart_puts("\r\n");
        words_to_bytes(v->plain,tmp); uart_puts("  Plain:        "); print_hex16b(tmp); uart_puts("\r\n");
        words_to_bytes(cipher, tmp); uart_puts("  Encrypted:    "); print_hex16b(tmp); uart_puts("\r\n");
        words_to_bytes(v->expected,tmp); uart_puts("  Expected:     "); print_hex16b(tmp); uart_puts("\r\n");
        words_to_bytes(dec, tmp); uart_puts("  Decrypted:    "); print_hex16b(tmp); uart_puts("\r\n");
        uart_puts("  Encrypt: "); uart_puts(eok?"PASS":"FAIL"); uart_puts("  |  Decrypt: "); uart_puts(dok?"PASS":"FAIL");
        uart_puts("\r\n\r\n");
    }
}

static void run_string_test(const char *label, const char *key16, const char *plain_str) {
    uint8_t kb[16],pb[16],cb[16],db[16]; uint32_t kw[4], pw[4], cw[4], dw[4];
    for(int i=0;i<16;i++) kb[i]=(uint8_t)key16[i];
    pkcs7_pad(plain_str,pb);
    bytes_to_words(kb,kw); bytes_to_words(pb,pw);
    aes_run(kw,pw,cw,1); aes_run(kw,cw,dw,0);
    words_to_bytes(cw,cb); words_to_bytes(dw,db);
    uart_puts(label); uart_puts("\r\n");
    uart_puts("  Key:          \""); uart_puts(key16); uart_puts("\"\r\n");
    uart_puts("  Plain text:   \""); uart_puts(plain_str); uart_puts("\"\r\n");
    uart_puts("  Plain hex:    "); print_hex16b(pb); uart_puts("\r\n");
    uart_puts("  Encrypted:    "); print_hex16b(cb); uart_puts("\r\n");
    uart_puts("  Decrypted hex:"); print_hex16b(db); uart_puts("\r\n");
    uart_puts("  Decrypted txt:\""); print_unpadded(db); uart_puts("\"\r\n\r\n");
}

static void run_string_tests(void) {
    run_string_test("[1]","AES128SecretKey1","Hello, PYNQ-Z2!");
    run_string_test("[2]","SecureKeyFPGA128","Embedded System");
    run_string_test("[3]","PicoRV32AESCore!","FPGA Encryption");
    run_string_test("[4]","HardwareAES128!K","Secure Hardware");
    run_string_test("[5]","CryptoKeySecure1","DataProtected!!");
}

void print_help(void) {
    uart_puts("\r\nAES-128 SoC | PYNQ-Z2 Ready!\r\n");
    uart_puts("  -> Press BTN0 for Built-In Tests\r\n");
    uart_puts("  -> Send ANY text via Docklight to Encrypt\r\n");
}

int main(void)
{
    print_help();

    while(1) {

        if (btn_pressed(0)) {
            while (btn_pressed(0));
            uart_puts("\r\n\r\n");
            run_hex_tests();
            run_string_tests();
            uart_puts("=== Built-In Tests Complete ===\r\n");
            print_help();
        }


        int valid = 0;
        char c = uart_getc_nb(&valid);

        if (valid) {

            if (c == '\r' || c == '\n') continue;

            char input_buf[16];
            int idx = 0;
            int overflow = 0;


            if (c != '*' && c != '\r' && c != '\n') input_buf[idx++] = c;

            int timeout_cnt = 0;

            while(1) {
                char c2 = uart_getc_nb(&valid);
                if (valid) {
                    timeout_cnt = 0;
                    if (c2 == '\r' || c2 == '\n' || c2 == '*') {
                        break;
                    } else if (idx < 15) {
                        input_buf[idx++] = c2;
                    } else {
                        overflow = 1;
                    }
                } else {
                    timeout_cnt++;


                    if (timeout_cnt > 100000) {
                        break;
                    }
                }
            }


            input_buf[idx] = '\0';

            uart_puts("\r\n> ");
            uart_puts(input_buf);
            if (overflow) uart_puts(" ...[Truncated! Max 15 chars]");
            uart_puts("\r\n");

            if (idx > 0) {
                run_string_test("[Custom]", "HardwareAES128!K", input_buf);
            }

            print_help();
        }
    }

    return 0;
}
