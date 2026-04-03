/* linker.ld — Linker script for PicoRV32 SoC */

MEMORY
{
    IMEM (rx)  : ORIGIN = 0x00000000, LENGTH = 64K
    DMEM (rwx) : ORIGIN = 0x10000000, LENGTH = 32K
}

ENTRY(_start)

SECTIONS
{
    /* Code and read-only data → IMEM */
    .text :
    {
        *(.text.init)      /* startup code first */
        *(.text .text.*)
        *(.rodata .rodata.*)
        . = ALIGN(4);
        _etext = .;
    } > IMEM

    /* Initialised-data LMA in IMEM, VMA in DMEM */
    _sidata = LOADADDR(.data);

    .data :
    {
        . = ALIGN(4);
        _sdata = .;
        *(.data .data.*)
        *(.sdata .sdata.*)
        . = ALIGN(4);
        _edata = .;
    } > DMEM AT > IMEM

    /* Uninitialised data → DMEM */
    .bss (NOLOAD) :
    {
        . = ALIGN(4);
        _sbss = .;
        *(.bss .bss.*)
        *(.sbss .sbss.*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;
    } > DMEM

    /* Stack grows downward from top of DMEM */
    _stack_top = ORIGIN(DMEM) + LENGTH(DMEM);
}
