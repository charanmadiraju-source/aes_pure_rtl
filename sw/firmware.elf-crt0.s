# 0 "D:\\AES final 2\\aes_pure_rtl\\sw\\crt0.S"
# 0 "<built-in>"
# 0 "<command-line>"
# 1 "D:\\AES final 2\\aes_pure_rtl\\sw\\crt0.S"


.section .text.init, "ax"
.global _start
_start:

    lui sp, %hi(0x10008000)
    addi sp, sp, %lo(0x10008000)


    la a0, _sbss
    la a1, _ebss
1: bge a0, a1, 2f
    sw zero, 0(a0)
    addi a0, a0, 4
    j 1b
2:


    la a0, _sdata
    la a1, _sidata
    la a2, _edata
3: bge a0, a2, 4f
    lw a3, 0(a1)
    sw a3, 0(a0)
    addi a0, a0, 4
    addi a1, a1, 4
    j 3b
4:


    jal ra, main


.global _halt
_halt:
    j _halt
