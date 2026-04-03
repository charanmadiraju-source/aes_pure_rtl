#ifndef UART_H
#define UART_H

#include <stdint.h>

#define UART_BASE  0x30000000

#define UART_TXDATA (*(volatile uint32_t *)(UART_BASE + 0x00))
#define UART_BTN    (*(volatile uint32_t *)(UART_BASE + 0x04))
#define UART_RXDATA (*(volatile uint32_t *)(UART_BASE + 0x08))

/* Returns 1 if specific BTN is currently pressed */
static inline int btn_pressed(int idx)
{
    return (int)((UART_BTN >> idx) & 1);
}

/* Wait until UART TX is not busy, then send one character */
static inline void uart_putc(char c)
{
    while (UART_TXDATA & 1)
        ;
    UART_TXDATA = (uint32_t)c;
}

/* Print a null-terminated string */
static inline void uart_puts(const char *s)
{
    while (*s)
        uart_putc(*s++);
}

/* Non-blocking RX read; Returns byte, sets *valid to 1 if byte was ready */
static inline char uart_getc_nb(int *valid)
{
    uint32_t val = UART_RXDATA;
    *valid = (val >> 8) & 1;
    return (char)(val & 0xFF);
}

/* Blocking RX read - waits for a character to arrive */
static inline char uart_getc(void)
{
    int valid = 0;
    char c = 0;
    while (!valid) {
        c = uart_getc_nb(&valid);
    }
    return c;
}

/* Check if a character is available without reading it (since read clears flag, this actually reads and buffers if we don't have a buffer, but UART RX only holds 1 byte. We will just use blocking/nonblocking directly) */

/* Print a 32-bit value as 8-digit lowercase hex */
static inline void uart_print_hex32(uint32_t val)
{
    static const char hex[] = "0123456789abcdef";
    for (int i = 28; i >= 0; i -= 4)
        uart_putc(hex[(val >> i) & 0xF]);
}

/* Print 128 bits (4 x 32-bit words, MSW first) as 32-char hex */
static inline void uart_print_hex128(const uint32_t *w)
{
    for (int i = 0; i < 4; i++)
        uart_print_hex32(w[i]);
}

#endif /* UART_H */
