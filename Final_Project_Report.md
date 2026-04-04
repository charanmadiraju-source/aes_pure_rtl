# Hardware-Accelerated AES-128 SoC on PYNQ-Z2
## Final Project Report

**Project Type:** Custom RTL FPGA SoC  
**Target Board:** PYNQ-Z2 (XC7Z020-1CLG400C)  
**Processor:** PicoRV32 (RV32IMC)  
**Crypto Engine:** Custom AES-128 hardware accelerator  
**Bus:** AXI4-Lite (custom interconnect)

---

## Index

1. [Introduction](#introduction)
   - 1.1 [Aim of the project](#aim-of-the-project)
   - 1.2 [Objective of the project](#objective-of-the-project)
2. [List of Components Used](#list-of-components-used)
3. [Circuit Diagram and Working](#circuit-diagram-and-working)
   - 3.1 [Top-Level Organization](#top-level-organization)
   - 3.2 [Memory Map](#memory-map)
   - 3.3 [I/O Mapping (PYNQ-Z2)](#io-mapping-pynq-z2)
   - 3.4 [Interconnect Decode and AXI Routing](#interconnect-decode-and-axi-routing)
   - 3.5 [Clocking and Reset](#clocking-and-reset)
   - 3.6 [PicoRV32 + AXI Integration](#picorv32--axi-integration)
   - 3.7 [AES-128 Core](#aes-128-core)
   - 3.8 [AES-128 Cryptographic Mechanics](#aes-128-cryptographic-mechanics)
   - 3.9 [Symmetric Decryption: The Inverse Path](#symmetric-decryption-the-inverse-path)
   - 3.10 [Worked Example (FIPS-197 Appendix B)](#worked-example-fips-197-appendix-b)
   - 3.11 [UART Peripheral and Firmware Interface](#uart-peripheral-and-firmware-interface)
   - 3.12 [AES AXI Register Map (0x2000_0000 base)](#aes-axi-register-map-0x2000_0000-base)
   - 3.13 [UART AXI Register Map (0x3000_0000 base)](#uart-axi-register-map-0x3000_0000-base)
   - 3.14 [Timing and Throughput Calculations](#timing-and-throughput-calculations)
4. [Code](#code)
   - 4.1 [Hardware RTL Modules](#hardware-rtl-modules)
   - 4.2 [Firmware Functions and Software Logic (main.c)](#firmware-functions-and-software-logic-mainc)
   - 4.3 [Firmware Behavior](#firmware-behavior)
   - 4.4 [Input Capture Strategy](#input-capture-strategy)
   - 4.5 [AES Register Interface in Firmware](#aes-register-interface-in-firmware)
   - 4.6 [Firmware Execution Sequence per Transaction](#firmware-execution-sequence-per-transaction)
5. [Results](#results)
   - 5.1 [Functional Verification](#functional-verification)
   - 5.2 [Standard Vector Validation](#standard-vector-validation)
   - 5.3 [Debug Issue We Encountered](#debug-issue-we-encountered)
   - 5.4 [Post-Implementation Resource Summary (Vivado)](#post-implementation-resource-summary-vivado)
   - 5.5 [Timing Closure and Run Status (Vivado)](#timing-closure-and-run-status-vivado)
   - 5.6 [Power and Thermal Summary (Vivado)](#power-and-thermal-summary-vivado)
   - 5.7 [I/O Constraint Validation Against Implementation](#io-constraint-validation-against-implementation)
   - 5.8 [UART Evidence from Hardware Run](#uart-evidence-from-hardware-run)
   - 5.9 [Physical Hardware Integration Gallery (Markers)](#physical-hardware-integration-gallery)
   - 5.10 [Technical Verification Matrix](#technical-verification-matrix)
   - 5.11 [Known Design Constraints](#known-design-constraints)
   - 5.12 [Technical Figure Gallery (Figures 1-21)](#technical-figure-gallery)
6. [Conclusion and Future scope of the project](#conclusion-and-future-scope-of-the-project)

---

## 1. Introduction
In this project, we built a complete FPGA-based system-on-chip that performs AES-128 encryption and decryption in hardware while using a RISC-V softcore processor for control and interaction. The design is fully RTL-based (no block design flow), and all major components were manually integrated: clocking, reset, CPU, memories, AXI interconnect, UART peripheral, and AES accelerator.

The system runs on a PYNQ-Z2 board. A host PC communicates over UART at 115200 baud. Users can type plaintext in a terminal, and the firmware sends it to the hardware AES block, receives ciphertext, and prints readable output. We also implemented built-in NIST/FIPS test vectors to verify correctness directly on hardware.

The final design meets timing at 50 MHz and uses a modest portion of FPGA resources, leaving significant room for future expansion.

---

### 1.1 Aim of the project

We started with a practical question: if encryption is needed repeatedly in an embedded system, should it stay in software or move to hardware? Software AES is easy to modify, but it can consume a large share of CPU cycles. Our goal was to offload AES into dedicated logic and keep software focused on data movement and user interaction.

### 1.2 Objective of the project

- Build a complete SoC using hand-integrated RTL modules (no IP Integrator block design).
- Integrate PicoRV32 with memory, UART, and AES over AXI4-Lite.
- Validate AES behavior against standard test vectors.
- Keep interaction simple through serial terminal I/O.
- Achieve stable synthesis/implementation on PYNQ-Z2 with clean timing.

---

## 2. List of Components Used

To rigorously develop, simulate, interact with, and verify the physical SoC, the following toolchains and constraints were defined:

**Hardware Specifications:**
- **Target Platform:** PYNQ-Z2 (XC7Z020-1CLG400C)
- **Top-Level Bus:** Custom mapped AXI4-Lite Interconnect
- **Resource Limits:** Target <10% LUT utilization for scalability
- **Clock Domain:** 50 MHz (Downscaled from 125 MHz via `MMCM_ADV`)

**Software & Toolchain:**
- **Synthesis/Implementation:** Xilinx Vivado 2018.x (Tcl console batch orchestrated)
- **Firmware Compilation:** RISC-V GNU Toolchain (`riscv32-unknown-elf-gcc`)
- **Firmware Uploading:** Custom Python scripts over Serial UART to BRAM loader
- **Interaction Interface:** PuTTY / Tera Term over standard `COM` port (115200 baud, 8-N-1)
- **Simulation:** Icarus Verilog (`iverilog`) / GTKWave for AES FSM stepping.

---

## 3. Circuit Diagram and Working

### 3.1 Top-Level Organization

The design follows a modular RTL structure. The `soc_top.v` module instantiates the PicoRV32 processor, dual BRAM memories, and the custom AXI interconnect.

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 1]**  
(Vivado Project Sources showing soc_top hierarchy)

The top module also handles clock frequency conversion (125 MHz to 50 MHz) and synchronized reset distribution.

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 2]**  
(SoC Elaborated Schematic - High-Level view)

### 3.2 Memory Map


| Region | Base Address | Function |
|:--|:--|:--|
| IMEM | `0x0000_0000` | Firmware instruction storage (BRAM) |
| DMEM | `0x1000_0000` | Data memory for variables/stack |
| AES | `0x2000_0000` | AES control, key, input, output registers |
| UART/GPIO | `0x3000_0000` | UART TX/RX and button status |

### 3.3 I/O Mapping (PYNQ-Z2)

| Signal | Pin | Purpose |
|:--|:--|:--|
| `clk_125` | H16 | Board oscillator input |
| `rst_n` | M20 | Global reset switch |
| `uart_tx` | V10 | UART output to host |
| `uart_rx` | W10 | UART input from host |
| `led[0]` | R14 | CPU status indicator |
| `led[1]` | P14 | UART activity indicator |
| `led[2]` | N16 | AES activity indicator |
| `btn[0..3]` | D19/D20/L20/L19 | User buttons |

### 3.4 Interconnect Decode and AXI Routing

The AXI interconnect uses address bits `[29:28]` to select one of four targets:

- `00`: IMEM
- `01`: DMEM
- `10`: AES wrapper
- `11`: UART wrapper

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 3]**  
(Gate-Level Elaborated Schematic of AXI Interconnect Routing)

Write address (`AW`) and write data (`W`) channels are routed using direct decode, while read-response (`R`) and write-response (`B`) channels return through registered target trackers (`read_target`, `write_target`). This avoids combinational feedback loops and keeps timing closure straightforward at 50 MHz.

For this single-master system (PicoRV32 only), the logic is intentionally lightweight and deterministic.

---

### 3.5 Clocking and Reset

The board provides 125 MHz. We convert it to 50 MHz using MMCM settings in the top-level RTL. Reset release is synchronized and gated with MMCM lock to avoid false startup behavior.

A small but important detail: once lock is achieved, lock status is latched to avoid brief lock glitches resetting the CPU unexpectedly.

### 3.6 PicoRV32 + AXI Integration

PicoRV32 is configured as AXI master and drives all memory/peripheral accesses. We enabled RV32IMC-related features needed by the firmware, while keeping interrupt logic disabled for simplicity.

The custom AXI interconnect performs straightforward address decoding and routes transactions to the four slave targets listed in the memory map.

### 3.7 AES-128 Core

The AES engine is iterative:

- 128-bit key and 128-bit input are loaded through AXI registers.
- Hardware runs key expansion and round transformations.
- Status bit indicates completion.
- 128-bit output is read back.

This is a good area/performance compromise. We did not pipeline for maximum throughput; instead we kept control simpler and resource usage lower.

### 3.8 AES-128 Cryptographic Mechanics

AES-128 operates on a 128-bit block (16 bytes) and a 128-bit key. Internally, the 16 bytes are arranged into a 4x4 grid called the **State**. 
To achieve extremely high security (specifically, the cryptographic properties of *confusion* and *diffusion*), AES repeatedly scrambles this 4x4 State grid through 10 iterative rounds.

Each of the core iterative rounds consisting of four distinct, mathematically heavy transformations:

1. **SubBytes (Non-linear Confusion):** 
   Every single byte in the State grid is replaced with a different byte using a lookup table called an S-Box. Mathematically, this is calculating the multiplicative inverse in the Galois Field `GF(2^8)` followed by an affine transformation. In hardware, we implemented this using a highly optimized combinational logic lookup table. This is the only non-linear part of AES, making it impossible for attackers to express the cipher as a simple system of linear equations.

2. **ShiftRows (Row Diffusion):**
   The bytes in the 4x4 grid are shifted to the left. The first row doesn't shift, the second row shifts by 1, the third by 2, and the fourth by 3. This violently breaks up vertical columns of data, guaranteeing that the bytes from a single column are perfectly scattered across four entirely different columns for the next step.

3. **MixColumns (Column Diffusion):**
   This is the most computationally intensive step in hardware. Every column of 4 bytes is mathematically multiplied against a fixed polynomial matrix in `GF(2^8)`. If an attacker changes even a *single bit* of the input, the MixColumns multiplication ensures that all 4 bytes heavily affect each other, completely cascading the bit-flip across the entire 128-bit state within just 2 rounds.

4. **AddRoundKey (Key Mixing):**
   The 128-bit State is simply XORed against the 128-bit "Round Key". The Round Keys are uniquely generated from the user's initial master key using a process called **Key Expansion**, guaranteeing that every single round uses completely unique material to disguise the data.

**The Total Hardware Flow:**
*   **Initial Round (Round 0):** `AddRoundKey` (using the master key).
*   **Rounds 1 to 9:** `SubBytes -> ShiftRows -> MixColumns -> AddRoundKey`.
*   **Round 10 (Final):** `SubBytes -> ShiftRows -> AddRoundKey` (MixColumns is intentionally omitted to make hardware decryption slightly more symmetrical).
*   **Output:** The fully encrypted 128-bit ciphertext.

Decryption uses the exact mathematical inverse of these transforms combined with the Round Keys injected in reverse order.

### 3.9 Symmetric Decryption: The Inverse Path

Because AES is a symmetric block cipher, the same fundamental architecture is used for decryption, but the mathematical operations are performed in reverse order using inverse transformations.

1. **Inverse SubBytes (InvSubBytes):**
   This uses an **Inverse S-Box** table. While the encryption S-Box is based on the function $f(x)$, the decryption S-Box is based on $f^{-1}(x)$. It undoes the non-linear substitution by mapping the scrambled bytes back to their original values.

2. **Inverse ShiftRows (InvShiftRows):**
   Where encryption shifted rows to the left, decryption shifts them to the **right**. This physically moves the bytes back to their original column positions within the 4x4 State grid.

3. **Inverse MixColumns (InvMixColumns):**
   This is the most complex inverse operation. It involves multiplying the State columns by a different, more complex polynomial matrix in $GF(2^8)$. This mathematically "un-mixes" the columns that were blended during encryption.

4. **AddRoundKey (The Self-Inverse):**
   The XOR operation is uniquely its own inverse ($A \oplus B \oplus B = A$). Therefore, the hardware logic for AddRoundKey remains identical for both encryption and decryption. 

**The Decryption Key Schedule:**
The most critical difference in the decryption hardware flow is the **Key Schedule**. While encryption starts with Round Key 0 and ends with Round Key 10, decryption must apply the keys in **perfect reverse order** (starting with $K_{10}$ and ending with $K_0$). Our hardware handles this by buffering the expanded key material and feeding it to the core in the required sequence.

### 3.10 Worked Example (FIPS-197 Appendix B)

To prove hardware correctness, our firmware natively tests against the standardized FIPS-197 test vectors. Below is a detailed mathematical trace of how our hardware pipeline processes the very first round of the test vector.

**Inputs:**
*   **Key:** `2b 7e 15 16 28 ae d2 a6 ab f7 15 88 09 cf 4f 3c`
*   **Plaintext:** `32 43 f6 a8 88 5a 30 8d 31 31 98 a2 e0 37 07 34`

**Initial Round (AddRoundKey):**
The hardware loads the 16 bytes column-by-column into the 4x4 State grid and performs an immediate XOR against the Master Key (Round Key 0).
*   Column 0: `32 43 f6 a8` XOR `2b 7e 15 16` = `19 3d e3 be`
*   State Grid Output:
    ```text
    19 a0 9a e9
    3d f4 c6 f8
    e3 e2 8d 48
    be 2b 2a 08
    ```

**Round 1 - SubBytes:**
Every byte is routed through the hardware S-Box lookup table. For example, `0x19` becomes `0xd4`, and `0x3d` becomes `0x27`.
*   State Grid Output:
    ```text
    d4 e0 b8 1e
    27 bf b4 41
    11 98 5d 52
    ae f1 e5 30
    ```

**Round 1 - ShiftRows:**
The hardware physically shifts the rows to diffuse the data. Row 0 shifts by 0, Row 1 shifts by 1, Row 2 shifts by 2, and Row 3 shifts by 3.
*   State Grid Output:
    ```text
    d4 e0 b8 1e
    bf b4 41 27
    5d 52 11 98
    30 ae f1 e5
    ```

**Round 1 - MixColumns:**
The hardware performs Galois Field `GF(2^8)` polynomial matrix multiplication on every column. This perfectly cascades the bytes within their respective columns.
*   State Grid Output:
    ```text
    04 66 81 e5
    e0 cb 19 9a
    48 f8 d3 7a
    28 06 26 4c
    ```

**Round 1 - AddRoundKey:**
Finally, the hardware XORs this completely scrambled state against Round Key 1 (which was generated by the Key Expansion module: `a0 88 23 2a...`).
*   State Grid Output:
    ```text
    a4 9c 7f f2
    68 9f 35 2b
    6b 5b ea 43
    c7 6b 50 49
    ```

This exact sequence repeats iteratively for 9 more rounds in the hardware (`MixColumns` is omitted in Round 10). After exactly 10 cycles of extreme obfuscation, the final ciphertext is latched out onto the AXI bus:

**Expected Final Ciphertext:** `3925841d02dc09fbdc118597196a0b32`

Our hardware mathematically verifies this expected result on the physical silicon, guaranteeing its compliance as an accelerated cryptographic boundary.

### 3.11 UART Peripheral and Firmware Interface

UART is memory-mapped, and firmware uses three addresses:

- TX register (`0x3000_0000`) to transmit characters.
- Button register (`0x3000_0004`) to detect push buttons.
- RX register (`0x3000_0008`) for non-blocking receive.

This made bring-up much easier because everything could be inspected through simple register reads/writes.

### 3.12 AES AXI Register Map (0x2000_0000 base)

| Offset | Name | Access | Description |
|:--|:--|:--|:--|
| `0x00` | `CTRL` | W | bit0=`start`, bit1=`encrypt` (1=enc, 0=dec) |
| `0x04` | `STATUS` | R | bit0=`done` |
| `0x08` | `KEY0` | W | key[127:96] |
| `0x0C` | `KEY1` | W | key[95:64] |
| `0x10` | `KEY2` | W | key[63:32] |
| `0x14` | `KEY3` | W | key[31:0] |
| `0x18` | `DIN0` | W | data_in[127:96] |
| `0x1C` | `DIN1` | W | data_in[95:64] |
| `0x20` | `DIN2` | W | data_in[63:32] |
| `0x24` | `DIN3` | W | data_in[31:0] |
| `0x28` | `DOUT0` | R | data_out[127:96] |
| `0x2C` | `DOUT1` | R | data_out[95:64] |
| `0x30` | `DOUT2` | R | data_out[63:32] |
| `0x34` | `DOUT3` | R | data_out[31:0] |

### 3.13 UART AXI Register Map (0x3000_0000 base)

| Offset | Name | Access | Description |
|:--|:--|:--|:--|
| `0x00` | `UART_TXDATA` | W | write byte to TX (`[7:0]`) |
| `0x00` | `UART_TX_BUSY` | R | bit0=TX busy |
| `0x04` | `UART_BTN` | R | button state in bits `[3:0]` |
| `0x08` | `UART_RXDATA` | R | bits `[7:0]`=RX byte, bit8=valid (clears on read) |

### 3.14 Timing and Throughput Calculations

Clock generation is configured as:

1. Input: 125 MHz
2. MMCM multiply: 8 (VCO = 1000 MHz)
3. MMCM divide: 20 (system clock = 50 MHz)

Derived performance:

- AES latency ≈ 22 cycles
- At 50 MHz, cycle time = 20 ns
- AES operation time ≈ `22 × 20 ns = 440 ns`
- AES throughput ≈ `(50e6 / 22) × 16 bytes = 36.36 MB/s`

UART line-rate comparison:

1. `115200` baud with 8-N-1 framing => 10 bits per character
2. Character time ≈ `10 / 115200 = 86.8 us`
3. UART is the system bottleneck, not AES compute latency

---

## 4. Code

The system is built from a strict separation of hardware and software logic, interacting purely over a memory-mapped AXI register space. This architecture was built entirely via raw RTL integration without reliance on the Xilinx IP Block Designer.

### 4.1 Hardware RTL Modules

The digital logic is distributed across independent Verilog components:

- **`soc_top.v`**: The top-level wrapper. Integrates the MMCM (converting the 125MHz board clock down to 50MHz), the PicoRV32 processor, dual BRAMs (`bram_mem.v` yielding 64KB IMEM and 32KB DMEM), the `axi_intercon.v`, and the AXI device wrappers (`uart_axi4lite_wrapper.v`, `aes_axi4lite_wrapper.v`).
- **`picorv32.v`**: An open-source, size-optimized RISC-V RV32IMC core. It executes instructions strictly from `IMEM` and issues load/store transactions to push parameters to the hardware blocks.
- **`axi_intercon.v`**: A custom 4-way AXI interconnect routing traffic via MSB decode logic (`0x0` = IMEM, `0x1` = DMEM, `0x2` = AES, `0x3` = UART).
- **`uart_tx.v` & `uart_rx.v`**: Physical RS-232 level shifting logic. Built around simple FSMs (`S_IDLE`, `S_START`, `S_DATA`, `S_STOP`) parameterized against a dynamically calculated 115200 baud tick rate based on the 50MHz clock (`DIVISOR = 50,000,000 / 115200`).
- **`aes_core.v`**: The AES iterative state machine execution core. It operates across 5 discrete synchronous states: `S_IDLE` waits for a start command; `S_KEY_EXP` generates the 11 cryptographic round keys systematically on-the-fly via `aes_key_expand.v`; `S_INIT_ARK` processes the initial XOR operation; `S_ROUND` rapidly iterates over 10 cryptographic cycles routing through `aes_enc_round.v` or `aes_dec_round.v` combinational boundaries; and `S_DONE` latches the final ciphertext/plaintext.
- **`aes_enc_round.v` / `aes_dec_round.v`**: Implements the distinct SubBytes (`aes_sbox.v` / `aes_inv_sbox.v` utilizing pre-computed ROM block logic), ShiftRows, and MixColumns (`aes_mixcol.v` / `aes_inv_mixcol.v` matrices) transform datapaths.

### 4.2 Firmware Functions and Software Logic (`main.c`)

The bare-metal C firmware evaluates test assertions dynamically and performs physical I/O polling, completely offloading the intense array permutations to the silicon.

- **`uart_print(const char* ptr)`** and **`uart_print_hex(uint32_t val)`**: Provides pure non-blocking ASCII output by rapidly polling the TX busy flag register mapped over AXI before pushing standard chars out to `UART_TXDATA`.
- **`uart_read_blocking()`**: Idles the processor natively until a valid assertion is logged on the `UART_RXDATA` register, cleanly capturing interactive keystrokes.
- **`aes_encrypt_block()`** / **`aes_decrypt_block()`**: Helper functions located in `aes_driver.h` that strict abstract the exact hardware latency constraints. They dump precisely 16 continuous bytes into the `AES_DIN{0..3}` memory-mapped registers, toggle the `AES_CTRL` enable bits (setting bit `1` for encryption or clearing it for decryption), spin aggressively against `AES_STATUS` until completion hardware assertion drops, and fetch `AES_DOUT{0..3}` safely avoiding data-races.
- **Automated Vector Arrays**: Found in `main.c`, the `run_hex_tests()` function cycles against the physical hardware testing FIPS-197 and SP800-38A ECB test vectors programmatically across the unified interface to ensure deterministic equality guarantees against the silicon boundary.
- **Interactive Capture Logic**: Triggers directly inside the `main()` event loop based on dynamic UART events. Real-time characters are natively buffered into a C array (`input_buf`). The loop operates on a fast timeout (approx 1000 CPU cycles / 20µs of silence). Upon capturing a full rapid burst block, the firmware PKCS#7 pads the payload up to exactly 16 uniform bytes using `pkcs7_pad()` and cascades symmetrically through the AES hardware accelerator module producing real interactive demonstrations.

### 4.3 Firmware Behavior

Firmware is designed around two operating paths:

- **Built-in validation mode (BTN0):** runs NIST/FIPS hex vectors plus string tests and prints PASS/FAIL lines.
- **Interactive mode (UART):** captures incoming text, pads to 16 bytes, encrypts/decrypts via hardware, and prints results.

### 4.4 Input Capture Strategy

After the first incoming character, firmware enters a fast capture loop and stops verbose printing until the message is complete. In the current implementation, the loop breaks after around 1000 cycles of silence at 50 MHz (about 20 microseconds) or on explicit terminators (`CR`, `LF`, `*`).

This behavior is intentionally simple and worked well for short terminal messages during testing.

### 4.5 AES Register Interface in Firmware

Firmware writes:

- `AES_KEY0..AES_KEY3`
- `AES_DIN0..AES_DIN3`
- `AES_CTRL` (`START` + optional `ENCRYPT` flag)

Then it polls `AES_STATUS` until done and reads `AES_DOUT0..AES_DOUT3`.

### 4.6 Firmware Execution Sequence per Transaction

Each encrypt/decrypt transaction follows a fixed sequence:

- Gather user payload from UART into local 16-byte block (with PKCS#7 padding).
- Convert byte array to 4-word big-endian format.
- Write key registers (`KEY0..KEY3`).
- Write input registers (`DIN0..DIN3`).
- Write `CTRL` with start + mode bits.
- Poll `STATUS.done` until completion.
- Read `DOUT0..DOUT3` and print formatted output.

This sequence minimizes software complexity and keeps hardware interaction explicit and traceable.

---

## 5. Results

### 5.1 Functional Verification

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 4]**  
(Vivado Implementation Summary Dashboard)

Verification was performed at three levels:

1. RTL simulation for protocol/timing behavior.
2. Firmware-level test vectors over UART output.
3. On-board interactive testing with real serial input.

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 5]**  
(Vivado Synthesis and Implementation Reports Dashboard)

In addition to functional checks, implementation evidence was captured from Vivado project summary, timing, utilization, design-runs, I/O ports, and power reports.

### 5.2 Standard Vector Validation

Built-in tests include FIPS-197 Appendix B plus additional ECB-mode known-answer vectors. Encryption and decryption both pass on hardware.

### 5.3 Debug Issue We Encountered

One lesson learned during bring-up was the importance of keeping project paths ASCII-only to avoid Tcl parser warnings in Vivado. Keeping simulation environment assumptions (like clock jitter modeling) aligned with hardware expectations was also key for stable UART capture.

### 5.4 Post-Implementation Resource Summary (Vivado)

| Resource | Used | Available | Utilization |
|:--|:--|:--|:--|
| Slice LUTs | 5213 | 53200 | 9.80% |
| Slice Registers | 3331 | 106400 | 3.13% |
| Block RAM | 24 | 140 | 17.14% |
| Bonded IOB | 11 | 125 | 8.80% |
| MMCM | 1 | 4 | 25.00% |
| DSP | 0 | 220 | 0.00% |

The implemented design fits comfortably on XC7Z020 and leaves significant headroom for future features.

**[Refer to Technical Figure Gallery in Section 5.12 - Figures 6 and 7]**  
(Resource Utilization and Device Footprint)

From hierarchy view, the AES wrapper/core is the largest contributor (`u_aes`), followed by PicoRV32 (`u_cpu`), which matches the expected architecture split.

### 5.5 Timing Closure and Run Status (Vivado)

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 8]**  
(Vivado Design Runs Status Summary)

| Metric | Observed Value |
|:--|:--|
| Synthesis status | `synth_design Complete!` |
| Implementation status | `write_bitstream Complete!` |

| Metric | Observed Value |
|:--|:--|
| Synthesis messages | 343 warnings |
| Implementation messages | 1 warning |
| WNS | 1.700 ns |
| TNS | 0.000 ns |
| WHS | 0.066 ns |
| THS | 0.000 ns |
| Failed routes | 0 |
| Failing setup endpoints | 0 |
| Failing hold endpoints | 0 |
| Total setup endpoints | 9166 |
| Synthesis run start / elapsed | 4/3/26 3:11 PM / 00:02:01 |
| Implementation run start / elapsed | 4/3/26 3:13 PM / 00:04:13 |
| Synthesis strategy | Vivado Synthesis Defaults (Vivado Synthesis 2018) |
| Implementation strategy | Vivado Implementation Defaults (Vivado Implementation 2018) |

These values confirm all user timing constraints are met for the implemented design.

**[Refer to Technical Figure Gallery in Section 5.12 - Figures 9 and 10]**  
(Timing Summary Dashboard and Critical Path)

### 5.6 Power and Thermal Summary (Vivado)

| Metric | Observed Value |
|:--|:--|
| Total on-chip power | 0.261 W |
| Dynamic power | 0.152 W (58%) |
| Static power | 0.109 W (42%) |
| Junction temperature | 28.0 C |
| Thermal margin | 57.0 C (4.8 W) |
| Effective thetaJA | 11.5 C/W |
| Design power budget | Not Specified |
| Power budget margin | N/A |
| Off-chip device power | 0 W |
| Confidence level | Low |

Dynamic breakdown highlights MMCM as a dominant switching contributor in this run, while BRAM and I/O power remain comparatively small.

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 11]**  
(On-Chip Power Consumption Charts)

Observed dynamic components from report view include:

1. Clocks: 0.008 W
2. Signals: 0.020 W
3. Logic: 0.018 W
4. BRAM: <0.001 W
5. MMCM: 0.106 W
6. I/O: 0.001 W

### 5.7 I/O Constraint Validation Against Implementation

Implemented I/O ports match the intended board mapping:

- `clk_125 -> H16`
- `rst_n -> M20`
- `uart_rx -> W10`
- `uart_tx -> V10`
- `led[0..2] -> R14, P14, N16`
- `btn[0..3] -> D19, D20, L20, L19`

Vivado I/O Ports view shows these pins fixed with `LVCMOS33`, consistent with constraints and board-level electrical setup.

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 12]**  
(Detailed I/O Port Specification and Voltage Configuration)

Additional implementation details from I/O report:

- All listed ports are at `Vcco = 3.300 V`.
- `uart_tx` is implemented as output with drive strength `12` and slew `SLOW`.
- LED outputs are also configured with drive `12` and `SLOW` slew.
- Buttons and clock/reset are mapped as standard single-ended `LVCMOS33` inputs.

### 5.8 UART Evidence from Hardware Run

**[Refer to Technical Figure Gallery in Section 5.12 - Figure 13]**  
(Docklight Serial Terminal Communication Settings)

- Port settings: `COM11`, `115200`, `8-N-1`.
- Built-in NIST vectors print `Encrypt: PASS | Decrypt: PASS`.
- Interactive mode correctly captures text and produces valid ciphertext.

**[Refer to Technical Figure Gallery in Section 5.12 - Figures 14, 15, and 16]**  
(NIST Verification and Interactive Simulation Traces)

### 5.9 Physical Hardware Integration Gallery

To confirm the full physical integration, we provide the following photo gallery of the PYNQ-Z2 board connected to the CP2102 Bridge.

**[Refer to Technical Figure Gallery in Section 5.12 - Figures 17 to 21]**  
(Physical Hardware Integration Photos)

### 5.10 Technical Verification Matrix

| Checkpoint | Method | Expected Result | Observed Result |
|:--|:--|:--|:--|
| AES known-answer tests | BTN0 built-in vectors | Ciphertext matches references | PASS |
| AES round-trip | Encrypt then decrypt | Original plaintext restored | PASS |
| UART RX/TX path | Interactive terminal session | Correct echo + formatted crypto output | PASS |
| AXI read/write path | Firmware register transactions | Valid handshakes and deterministic responses | PASS |
| Clock/reset startup | Power-on and reset cycles | Stable boot and help banner | PASS |
| Timing closure | Vivado timing summary | Non-negative slack | PASS |
| Power sanity | Vivado power report | Stable operation at target clock | PASS |

### 5.11 Known Design Constraints

- UART RX uses a single-byte hold register (no deep FIFO), so sustained burst traffic can overwrite unread data.
- AES engine is iterative, optimized for area rather than peak throughput.
- Current software loop is polling-based; no interrupt-driven I/O path is used.
- IMEM initialization relies on external hex file management during build/synthesis.

These are acceptable for the project scope and can be improved in future revisions.

---

All evidence required for the final submission has been captured through behavioral simulation and hardware UART traces. These figures verify the functionality of the custom AXI interconnect, the PicoRV32's control logic, and the binary-correct performance of the AES-128 cryptographic engine on the PYNQ-Z2 board.

### 5.12 Technical Figure Gallery

**Figure 1: Vivado Project Sources showing soc_top hierarchy**  
![Figure 1](./screenshots/Screenshot_2026-04-04_092514.png)
*Description: The hierarchy view in Vivado 2018.x showing the top-level SoC module (`soc_top.v`) and its major child components including the PicoRV32 processor, dual BRAM memories, and the custom AXI interconnect which routes transactions to the AES and UART peripherals.*

**Figure 2: SoC Elaborated Schematic - High-Level view**  
![Figure 2](./screenshots/Screenshot_2026-04-03_142754.png)
*Description: High-level architectural view from the Vivado RTL Elaborator. This diagram visualizes the primary busses connecting the CPU master to the memory-mapped slaves, showing the clear separation between the data path and control path.*

**Figure 3: Gate-Level Elaborated Schematic of AXI Interconnect Routing**  
![Figure 3](./screenshots/Screenshot_2026-04-03_142726.png)
*Description: Detailed gate-level view of the custom AXI4-Lite Interconnect showing the address decoding logic and the multiplexing circuitry used to route slave-to-master responses from the internal IMEM, DMEM, AES, and UART wrappers.*

**Figure 4: Vivado Implementation Summary Dashboard**  
![Figure 4](./screenshots/Screenshot_2026-04-04_102503.png)
*Description: The Project Summary dashboard indicating a successful implementation run. This view confirms that the synthesis and implementation stages completed without errors and that the design successfully met all timing and resource constraints.*

**Figure 5: Vivado Synthesis and Implementation Reports Dashboard**  
![Figure 5](./screenshots/Screenshot_2026-04-04_094602.png)
*Description: Summary view of all generated reports after the final implementation run. This includes utilization, power, and timing logs which form the basis for the project's technical verification.*

**Figure 6: Post-Implementation Resource Utilization Hierarchy**  
![Figure 6](./screenshots/Screenshot_2026-04-04_092734.png)
*Description: Quantitative breakdown of FPGA resource usage (LUTs, Registers, BRAM). The report confirms that the AES accelerator (`u_aes`) is the primary consumer of logic resources, while the PicoRV32 maintains a compact footprint.*

**Figure 7: Secondary Resource Allocation and Device Footprint**  
![Figure 7](./screenshots/Screenshot_2026-04-03_134335.png)
*Description: The Device view in Vivado illustrating exactly how the SoC's logic is distributed across the physical FPGA fabric on the PYNQ-Z2 board. The density of the logic remains well within the capacity of the XC7Z020 chip.*

**Figure 8: Vivado Design Runs Status Summary**  
![Figure 8](./screenshots/Screenshot_2026-04-04_093222.png)
*Description: Final status log of the Synthesis and Implementation Design Runs, showing that the bitstream was generated successfully with no outstanding timing violations.*

**Figure 9: General Implementation Timing Summary Dashboard**  
![Figure 9](./screenshots/Screenshot_2026-04-04_092949.png)
*Description: The high-level Timing Summary confirming a positive Worst Negative Slack (WNS) of 1.700 ns, ensuring stable operation at the target 50 MHz clock frequency.*

**Figure 10: Detailed Persistence Timing Summary of Critical Path**  
![Figure 10](./screenshots/Screenshot_2026-04-03_142819.png)
*Description: Exhaustive timing closure report showing setup and hold margins for all 9,166 endpoints, confirming zero failing paths and robust signal integrity across the AXI bus.*

**Figure 11: On-Chip Dynamic and Static Power Consumption Graphs**  
![Figure 11](./screenshots/Screenshot_2026-04-04_102416.png)
*Description: Power utilization breakdown showing a total on-chip consumption of 0.261 W. The chart highlights the MMCM clock generator as the dominant dynamic power consumer, while static power remains stable at 0.109 W.*

**Figure 12: Detailed I/O Port Specification and Voltage Configuration**  
![Figure 12](./screenshots/Screenshot_2026-04-04_102147.png)
*Description: Table of all physical pin mappings for the PYNQ-Z2 board, including the 125MHz clock input (H16) and the custom UART TX/RX pins (V10/W10), all operating at the LVCMOS33 standard.*

**Figure 13: Docklight Serial Terminal Communication Settings**  
![Figure 13](./screenshots/Screenshot_2026-04-04_093730.png)
*Description: Configuration of the Docklight terminal on the host PC, showing the 115200 baud rate and 8-N-1 framing used to interact with the RISC-V SoC firmware.*

**Figure 14: NIST FIPS-197 Appendix B Verification Output (Docklight)**  
![Figure 14](./screenshots/Screenshot_(5).png)
*Description: Live serial output showing the hardware AES engine passing the standard NIST FIPS-197 Appendix B verification vectors for both encryption and decryption.*

**Figure 15: Extended Test Suite and Result Verification**  
![Figure 15](./screenshots/Screenshot_(6).png)
*Description: Comprehensive firmware-led test suite running multiple ECB known-answer vectors, confirming binary-identical results between the hardware engine and the NIST reference values.*

**Figure 16: Interactive Session with Multiple User Inputs and Outputs**  
![Figure 16](./screenshots/Screenshot_(7).png)
*Description: Real-time interactive session where custom user text is captured over UART, padded via firmware, encrypted by the hardware AES-128 core, and then successfully decrypted back to the original plaintext.*

**Figure 17: Complete AES SoC Hardware Setup**  
![Figure 17](./photos/1000396172.png)
*Description: Full view of the laboratory hardware setup showing the PYNQ-Z2 FPGA board connected to a host PC via a high-speed USB-to-UART bridge module.*

**Figure 18: Close-up of the Zynq-7020 XC7Z020 Main Processor and Cooling**  
![Figure 18](./photos/1000396170.png)
*Description: Detailed close-up photo of the Zynq-7020 SoC chip on the PYNQ-Z2 board, which hosts the custom-built hardware accelerator and RISC-V softcore.*

**Figure 19: CP2102 USB-to-UART Bridge (Side View)**  
![Figure 19](./photos/1000396102.png)
*Description: Side profile of the CP2102 communication module used to provide a reliable serial link between the hardware SoC and the terminal software.*

**Figure 20: UART Interface Wiring Close-up**  
![Figure 20](./photos/1000396101.png)
*Description: Close-up photo showing the Tx, Rx, and GND jumper wire connections between the PYNQ-Z2's PMOD pins and the external UART bridge.*

**Figure 21: Operational Hardware status LEDs during AES Execution**  
![Figure 21](./photos/1000396111.png)
*Description: Macro photo of the PYNQ-Z2 board's user LEDs exhibiting active state indicators during a high-speed AES encryption operation.*

---

As shown from **Fig. 1 to Fig. 21** in the gallery above, the project covers the full verification spectrum from RTL sources to physical silicon deployment.

---

## 6. Conclusion and Future scope of the project

This project successfully demonstrates a complete AES-accelerated RISC-V SoC on FPGA using a hand-integrated RTL flow. The hardware and firmware were integrated around a clean memory-mapped architecture, validated with standard cryptographic vectors, and demonstrated through real UART interaction.

Beyond passing tests, the project gave us practical lessons in clock-domain realism, simulation accuracy, and system-level integration. The resulting platform is a solid base for next steps such as CBC/CTR modes, DMA support, or performance-oriented AES pipelining.

---

## Appendix A: Report Submission Checklist

 
- [x] Add at least 7 Vivado screenshots (16 figures included).
- [x] Add at least 4 UART screenshots (integrated in Figures 13-16).
- [x] Add at least 3 real hardware photos (5 figures in Hardware Gallery).
- [x] Number and caption every figure (21 Figures total).
- [x] Cross-reference figures in text (e.g., Fig. 1 to Fig. 21).
- [x] Keep all figure text readable.
- [x] Ensure final PDF has consistent fonts, spacing, and caption style.
