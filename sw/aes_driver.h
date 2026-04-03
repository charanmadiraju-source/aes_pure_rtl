#ifndef AES_DRIVER_H
#define AES_DRIVER_H

#include <stdint.h>

#define AES_BASE   0x20000000

/* Register offsets */
#define AES_CTRL   (*(volatile uint32_t *)(AES_BASE + 0x00))
#define AES_STATUS (*(volatile uint32_t *)(AES_BASE + 0x04))
#define AES_KEY0   (*(volatile uint32_t *)(AES_BASE + 0x08))
#define AES_KEY1   (*(volatile uint32_t *)(AES_BASE + 0x0C))
#define AES_KEY2   (*(volatile uint32_t *)(AES_BASE + 0x10))
#define AES_KEY3   (*(volatile uint32_t *)(AES_BASE + 0x14))
#define AES_DIN0   (*(volatile uint32_t *)(AES_BASE + 0x18))
#define AES_DIN1   (*(volatile uint32_t *)(AES_BASE + 0x1C))
#define AES_DIN2   (*(volatile uint32_t *)(AES_BASE + 0x20))
#define AES_DIN3   (*(volatile uint32_t *)(AES_BASE + 0x24))
#define AES_DOUT0  (*(volatile uint32_t *)(AES_BASE + 0x28))
#define AES_DOUT1  (*(volatile uint32_t *)(AES_BASE + 0x2C))
#define AES_DOUT2  (*(volatile uint32_t *)(AES_BASE + 0x30))
#define AES_DOUT3  (*(volatile uint32_t *)(AES_BASE + 0x34))

/* CTRL register bits */
#define AES_CTRL_START    (1 << 0)
#define AES_CTRL_ENCRYPT  (1 << 1)

/*
 * Run AES-128 encrypt or decrypt.
 *   key[4]:  128-bit key  (key[0]=MSW)
 *   din[4]:  128-bit input (din[0]=MSW)
 *   dout[4]: 128-bit output
 *   encrypt: 1 for encrypt, 0 for decrypt
 */
static inline void aes_run(const uint32_t *key,
                            const uint32_t *din,
                            uint32_t       *dout,
                            int             encrypt)
{
    /* Load key */
    AES_KEY0 = key[0];
    AES_KEY1 = key[1];
    AES_KEY2 = key[2];
    AES_KEY3 = key[3];

    /* Load input data */
    AES_DIN0 = din[0];
    AES_DIN1 = din[1];
    AES_DIN2 = din[2];
    AES_DIN3 = din[3];

    /* Start: bit 0 = start, bit 1 = encrypt flag */
    AES_CTRL = AES_CTRL_START | (encrypt ? AES_CTRL_ENCRYPT : 0);

    /* Poll STATUS until done (bit 0) */
    while (!(AES_STATUS & 1))
        ;

    /* Read output data */
    dout[0] = AES_DOUT0;
    dout[1] = AES_DOUT1;
    dout[2] = AES_DOUT2;
    dout[3] = AES_DOUT3;
}

#endif /* AES_DRIVER_H */
