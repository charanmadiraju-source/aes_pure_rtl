# Interactive AES-128 FPGA System-on-Chip (SoC)
**Target Platform:** PYNQ-Z2 (Zynq-7000)
**Architecture:** Pure RTL (No Block Designs)

This project implements a complete, self-contained interactive SoC utilizing a RISC-V softcore processor tightly coupled with a hardware AES-128 cryptographic accelerator. It is designed to act as an instantaneous interactive firmware environment where data transmitted via a serial terminal (Docklight/PuTTY) is captured, padded, encrypted in hardware, and returned to the user.

---

## 🏗️ Hardware Architecture

The SoC leverages a custom AXI4-Lite interconnect to map peripherals directly into the memory address space of the processor.

### Core Components
1. **PicoRV32 (FemtoRV Profile):** The central RISC-V CPU acting as the system orchestrator.
2. **Instruction Memory (IMEM):** 64 KB of native block RAM holding the compiled firmware.
3. **Data Memory (DMEM):** 32 KB of native block RAM for runtime stack and heap.
4. **AES-128 Coprocessor:** A dedicated mathematical hardware wrapper converting standard AXI signals into 128-bit block encryptions over 10 clock cycles.
5. **UART Transceiver:** A bidirectional serial interface (115200 baud) for communicating with a host PC.

### Memory Map
| Component | Start Address | Details |
| :--- | :--- | :--- |
| **IMEM** | `0x0000_0000` | 64 KB (16,384 Words) Executable Memory |
| **DMEM** | `0x1000_0000` | 32 KB (8,192 Words) Data Memory (`0x10008000` stack init) |
| **AES-128** | `0x2000_0000` | Write 16-byte Keys and Plaintexts -> Read Ciphertexts |
| **UART / BTN** | `0x3000_0000` | `0x00`=TX, `0x04`=BTN Status, `0x08`=RX |

---

## 🔌 Hardware Pinouts & Interfaces

The system natively utilizes the PYNQ-Z2's 125MHz oscillator, divided down to a stable **50MHz** via an MMCM for reliable CPU operation.

| FPGA Pin | Peripheral | Purpose |
| :---: | :--- | :--- |
| **H16** | 125MHz Clock | Main oscillator input |
| **M20** | Switch `SW0` | Global Hardware Reset (Up = Run, Down = Reset) |
| **V10** | `Pmod A` Pin 1 | UART TX (Data out to Host PC) |
| **W10** | `Pmod A` Pin 2 | UART RX (Data in from Host PC) |
| **D19** | Button `BTN0` | Triggers the built-in FIPS-197 validation test suites |
| **R14** | `LED0` (Right) | **CPU Alive:** Glows solid while CPU is active (inverts on trap) |
| **P14** | `LED1` (Middle) | **UART Activity:** Flashes rapidly upon character transmission |
| **N16** | `LED2` (Left) | **AES Active:** Flashes precisely when AES hardware executes |

---

## 💻 Software & Toolchain Overview

The firmware is written in C and compiled into raw machine code that is baked directly into the FPGA Bitstream upon programming.

### Installation
The project includes a fully automated toolchain installer.
Double-click `setup_toolchain.bat` on any Windows PC. It will automatically download the official xPack RISC-V GCC Windows compiler, extract it, and place it into a `\tools\` parent directory.

### Building
To recompile the firmware, double-click `sw\build.bat`. 
* This invokes `riscv-none-elf-gcc` to generate the `.elf` binary.
* It extracts the machine-code using `objcopy`.
* It reformats the output into `firmware.hex` ready to be loaded by Vivado block RAM initializations.
*(Note: It is configured with `-save-temps` to allow you to inspect the raw `.s` assembly code).*

---

## 🚀 Interactive Firmware Logic

Rather than static execution, the `main.c` firmware employs a highly optimized continuous polling loop designed specifically to prevent UART bottlenecks.

1. **Unblocked Capture:** Upon receiving an initial character from a PC terminal via `UART_RX`, the processor instantly shifts into a high-speed buffer loop, suspending all slow printing operations. 
2. **Burst Silence Timeout:** At 115200 baud, characters arrive roughly every 87 microseconds. If 2 milliseconds elapse without a character (derived as 100,000 cycles on the 50MHz clock), the CPU designates the transmission block as "complete".
3. **Graceful Overflow:** Native AES processes 16-byte boundaries. If the host PC blasts a 50-character string, the firmware intelligently captures the first 15 characters, warns the user (`...[Truncated! Max 15 chars]`), and flawlessly processes the encryption, completely bypassing the potential to freeze or crash.
4. **Resiliency:** The system cleanly flushes dangling carriage returns (`<CR>`) or line feeds (`<LF>`), guaranteeing the system is instantly ready for the next incoming sequence without requiring physical button resets.
