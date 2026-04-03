/* crt0.S — Startup code for PicoRV32 bare-metal firmware */

.section .text.init, "ax"
.global _start
_start:
    /* Set stack pointer to top of DMEM (0x1000_0000 + 32KB) */
    lui   sp, %hi(0x10008000)
    addi  sp, sp, %lo(0x10008000)

    /* Clear BSS section */
    la    a0, _sbss
    la    a1, _ebss
1:  bge   a0, a1, 2f
    sw    zero, 0(a0)
    addi  a0, a0, 4
    j     1b
2:

    /* Copy .data from ROM (IMEM) to RAM (DMEM) */
    la    a0, _sdata          /* destination (in DMEM) */
    la    a1, _sidata         /* source (LMA, in IMEM) */
    la    a2, _edata          /* end of .data */
3:  bge   a0, a2, 4f
    lw    a3, 0(a1)
    sw    a3, 0(a0)
    addi  a0, a0, 4
    addi  a1, a1, 4
    j     3b
4:

    /* Call main */
    jal   ra, main

    /* Halt loop — infinite loop if main returns */
.global _halt
_halt:
    j     _halt
