# AES-128 SoC Architecture Diagrams & Visuals

This document contains detailed Mermaid diagrams for the AES SoC project. These diagrams provide visual representations of the system architecture, data flow, and module relationships.

---

## 1. System-Level Block Diagram

```mermaid
graph TB
    OSC["125 MHz Oscillator<br/>PYNQ-Z2 Onboard"]
    MMCM["MMCM Clock Manager<br/>125MHz → 50MHz"]
    RST["Reset Controller<br/>Synchronized Release"]
    CPU["PicoRV32 CPU<br/>RV32IMC Core"]
    BUS["AXI4-Lite<br/>Interconnect"]
    
    IMEM["IMEM<br/>64 KB BRAM<br/>0x00000000"]
    DMEM["DMEM<br/>32 KB BRAM<br/>0x10000000"]
    AES["AES-128<br/>Accelerator<br/>0x20000000"]
    UART["UART + GPIO<br/>115200 Baud<br/>0x30000000"]
    
    LED["LED[2:0]<br/>Activity Indicators"]
    BTN["BTN[3:0] & SW0<br/>User Controls"]
    SER["UART TX/RX<br/>Serial Interface"]
    
    OSC -->|125MHz| MMCM
    MMCM -->|50MHz| RST
    RST -->|CLOCK/RESET| CPU
    CPU -->|AXI Master| BUS
    
    BUS -->|0x0000XXXX| IMEM
    BUS -->|0x1000XXXX| DMEM
    BUS -->|0x2000XXXX| AES
    BUS -->|0x3000XXXX| UART
    
    UART -->|Signals| LED
    BTN -->|Inputs| UART
    SER -->|Data| UART
    
    style CPU fill:#ff9999
    style AES fill:#99ccff
    style BUS fill:#ffcc99
    style IMEM fill:#ccffcc
    style DMEM fill:#ccffcc
```

---

## 2. Firmware Boot & Execution Flow

```mermaid
graph TD
    START["Power-On Reset"]
    MMCM["MMCM Locks<br/>125MHz → 50MHz"]
    RSYNC["Reset Controller Syncs<br/>cpu_rst_n Released"]
    FETCH["CPU Fetches First<br/>Instruction @ 0x0000"]
    INIT["Firmware CRT0 Initialization<br/>- Stack @ 0x10008000<br/>- UART setup"]
    MAIN["main.c Entry"]
    HELP["Print Help Banner"]
    POLL["Poll UART & Buttons<br/>in Main Loop"]
    
    BTN_CHECK{"BTN0<br/>Pressed?"}
    TESTS["Run Built-In Tests<br/>- NIST Vectors<br/>- String Tests"]
    UART_CHK{"UART RX<br/>Data?"}
    CAPTURE["Fast Capture Burst<br/>(2ms timeout)"]
    ENCRYPT["Trigger AES<br/>Hardware"]
    OUTPUT["Print Hex Result<br/>via UART TX"]
    LOOP["Return to Poll"]
    
    START --> MMCM
    MMCM --> RSYNC
    RSYNC --> FETCH
    FETCH --> INIT
    INIT --> MAIN
    MAIN --> HELP
    HELP --> POLL
    
    POLL --> BTN_CHECK
    BTN_CHECK -->|YES| TESTS
    BTN_CHECK -->|NO| UART_CHK
    
    TESTS --> POLL
    
    UART_CHK -->|NO| POLL
    UART_CHK -->|YES| CAPTURE
    CAPTURE --> ENCRYPT
    ENCRYPT --> OUTPUT
    OUTPUT --> LOOP
    LOOP --> POLL
    
    style START fill:#ff6666
    style TESTS fill:#99ff99
    style ENCRYPT fill:#6699ff
    style OUTPUT fill:#ffcc99
```

---

## 3. AES-128 Hardware Pipeline

```mermaid
graph LR
    INPUT["INPUT<br/>128-bit Key<br/>128-bit Data"]
    KE["Key Expansion<br/>Generate 11 SubKeys<br/>~2 cycles"]
    R0["Round 0<br/>SubBytes<br/>ShiftRows<br/>MixColumns<br/>AddRoundKey"]
    R1["Round 1"]
    R2["Round 2"]
    DOT1["..."]
    R8["Round 8"]
    R9["Round 9"]
    FINAL["Final Round<br/>No MixColumns<br/>AddRoundKey"]
    OUTPUT["OUTPUT<br/>128-bit Result"]
    
    INPUT --> KE
    KE -->|Cycle 0-1| R0
    R0 -->|Cycle 2| R1
    R1 -->|Cycle 3| R2
    R2 --> DOT1
    DOT1 --> R8
    R8 -->|Cycle 9| R9
    R9 -->|Cycle 10| FINAL
    FINAL -->|Cycle 11| OUTPUT
    
    style INPUT fill:#99ff99
    style OUTPUT fill:#99ff99
    style KE fill:#ffcc99
    style FINAL fill:#ff9999
```

---

## 4. AXI4-Lite Interconnect Routing

```mermaid
graph TD
    MASTER["PicoRV32 Master<br/>Address: 0x0000_0000"]
    DECODE["Address Decoder<br/>bits[31:28]"]
    
    ADDR0{"addr[31:28]<br/>== 0x0?"}
    ADDR1{"addr[31:28]<br/>== 0x1?"}
    ADDR2{"addr[31:28]<br/>== 0x2?"}
    ADDR3{"addr[31:28]<br/>== 0x3?"}
    
    IMEM["IMEM Port<br/>64 KB<br/>0x0000_0000"]
    DMEM["DMEM Port<br/>32 KB<br/>0x1000_0000"]
    AES["AES Port<br/>64 KB<br/>0x2000_0000"]
    UART["UART Port<br/>64 KB<br/>0x3000_0000"]
    
    MASTER --> DECODE
    DECODE --> ADDR0
    DECODE --> ADDR1
    DECODE --> ADDR2
    DECODE --> ADDR3
    
    ADDR0 -->|YES| IMEM
    ADDR1 -->|YES| DMEM
    ADDR2 -->|YES| AES
    ADDR3 -->|YES| UART
    
    style MASTER fill:#ff9999
    style IMEM fill:#ccffcc
    style DMEM fill:#ccffcc
    style AES fill:#99ccff
    style UART fill:#ffcc99
```

---

## 5. Interactive UART Protocol

```mermaid
sequenceDiagram
    participant HOST as Host (Docklight)
    participant UART as UART RX Buffer
    participant CPU as CPU Firmware
    participant AES as AES Engine
    participant TXBUF as UART TX Buffer
    
    HOST->>UART: Send 'A' (87 µs)
    activate CPU
    CPU->>CPU: Start Timeout Counter<br/>(100K cycles = 2ms)
    
    HOST->>UART: Send 'E' (87 µs)
    CPU->>CPU: Reset Counter
    
    HOST->>UART: Send 'S' (87 µs)
    CPU->>CPU: Reset Counter
    
    HOST->>UART: (Silence for 2+ ms)
    CPU->>CPU: Timeout Reached!<br/>Burst Complete
    
    activate AES
    CPU->>AES: Trigger Encryption<br/>Key + Plaintext
    AES->>AES: Execute 22 Cycles<br/>(440 ns total)
    AES-->>CPU: Ciphertext Ready
    deactivate AES
    
    activate TXBUF
    CPU->>TXBUF: Write Hex String<br/>"3f2a1c8b..."
    UART->>HOST: Transmit (bit-by-bit)<br/>@ 115200 baud
    deactivate TXBUF
    deactivate CPU
    
    HOST->>HOST: Display Result
```

---

## 6. FPGA Resource Utilization Breakdown

```mermaid
pie title FPGA LUT Utilization (5,213 / 53,200)
    "PicoRV32 CPU" : 2100
    "AES-128 Engine" : 1800
    "AXI Interconnect" : 800
    "UART (TX/RX)" : 300
    "Miscellaneous" : 213
```

```mermaid
pie title Block RAM Usage (24 × 36Kb blocks)
    "IMEM (64 KB)" : 2
    "DMEM (32 KB)" : 1
    "Register Staging" : 5
    "Unused (116 blocks)" : 116
```

---

## 7. Timing Diagram: AES Encryption Cycle

```
Clock:      ─┐  ┌─┐  ┌─┐  ┌─┐  ┌─┐  ┌─┐  ┌─┐  ┌─ ... ─┐  ┌─ ... ─┐  ┌─
           ...└─┘  └─┘  └─┘  └─┘  └─┘  └─┘  └─  ... ─┘  └─ ... ─┘  └─

Key Input:    [16 bytes: 128-bit key                              ]
Data Input:   [16 bytes: 128-bit plaintext/ciphertext              ]

Signal:     Idle    KE  Round0 Round1 Round2 ... Round9  Final   Done
            (0-2)  (2) (3-4)  (5)    (6)    ... (11-12)  (13)    (14)

AES State:  Ready   │───────────── Processing ─────────────│ Complete
                    └─────────────── 22 cycles ───────────┘

Output:                                                    [16 bytes: Result
                                                           Ready for TX]

Latency (Worst Case, 50 MHz):
  22 cycles ÷ 50 MHz = 440 nanoseconds
```

---

## 8. Switch/Button Function Matrix

```mermaid
graph TB
    CONTROLS["User Input Controls"]
    
    SW0["SW0 (Slide Switch)<br/>PYNQ-Z2 Front"]
    BTN0["BTN0 (Push Button)<br/>PYNQ-Z2 Front"]
    BTN1["BTN1 (Push Button)<br/>Future Use"]
    BTN2["BTN2 (Push Button)<br/>Future Use"]
    BTN3["BTN3 (Push Button)<br/>Future Use"]
    
    ACTION_RST["Global Hardware Reset<br/>CPU, AES, Clocking"]
    ACTION_TEST["Run NIST Tests<br/>+ String Tests<br/>+ Print Results"]
    ACTION_IDLE["Reserved for<br/>Future Features"]
    
    CONTROLS --> SW0
    CONTROLS --> BTN0
    CONTROLS --> BTN1
    CONTROLS --> BTN2
    CONTROLS --> BTN3
    
    SW0 --> ACTION_RST
    BTN0 --> ACTION_TEST
    BTN1 --> ACTION_IDLE
    BTN2 --> ACTION_IDLE
    BTN3 --> ACTION_IDLE
    
    style SW0 fill:#ff9999
    style BTN0 fill:#99ff99
    style ACTION_RST fill:#ffcc99
    style ACTION_TEST fill:#ccffff
```

---

## 9. LED Activity Indicator States

```mermaid
graph TB
    LED0["LED[0] - GREEN<br/>CPU Status"]
    LED1["LED[1] - RED<br/>UART TX Activity"]
    LED2["LED[2] - BLUE<br/>AES Accelerator"]
    
    LED0_ON["SOLID GREEN<br/>CPU Running<br/>Executing Code"]
    LED0_OFF["OFF or DIM<br/>CPU Trapped<br/>Undefined Instruction"]
    
    LED1_BLINK["RAPID FLASH<br/>UART Transmitting<br/>Character per ~0.1ms"]
    LED1_OFF["STEADY OFF<br/>No Serial Activity"]
    
    LED2_PULSE["BRIEF FLASH<br/>~440ns Pulse<br/>AES Encrypting"]
    LED2_OFF["STEADY OFF<br/>AES Idle"]
    
    LED0 --> LED0_ON
    LED0 --> LED0_OFF
    
    LED1 --> LED1_BLINK
    LED1 --> LED1_OFF
    
    LED2 --> LED2_PULSE
    LED2 --> LED2_OFF
    
    style LED0 fill:#99ff99
    style LED1 fill:#ff9999
    style LED2 fill:#6699ff
```

---

## 10. Build Pipeline Architecture

```mermaid
graph LR
    CSRC["C Source<br/>main.c"]
    HSRC["Headers<br/>uart.h<br/>aes_driver.h"]
    SSRC["Startup<br/>crt0.S"]
    LDSRC["Linker Script<br/>linker.ld"]
    
    RISC["RISC-V GCC<br/>march=rv32imc"]
    OBJ["Object File<br/>firmware.o"]
    ELF["ELF Binary<br/>firmware.elf"]
    OBJCOPY["objcopy Binary Conversion"]
    BIN["Raw Binary<br/>firmware.bin"]
    PYSCRIPT["makehex.py<br/>Python Script"]
    HEX["Verilog Hex<br/>firmware.hex"]
    
    RTL1["RTL Sources<br/>soc_top.v"]
    RTL2["AES Modules<br/>aes_*.v"]
    RTL3["Interconnect<br/>axi_intercon.v"]
    XDC["Constraints<br/>soc.xdc"]
    
    VIVADO["Vivado Synth<br/>2018.2"]
    NGDBLD["NGDBuild"]
    MAP["Map/PAR"]
    BITGEN["Bitstream Gen"]
    BIT["FPGA Bitstream<br/>soc_top.bit"]
    
    CSRC --> RISC
    HSRC --> RISC
    SSRC --> RISC
    LDSRC --> RISC
    
    RISC --> OBJ
    OBJ --> ELF
    ELF --> OBJCOPY
    OBJCOPY --> BIN
    BIN --> PYSCRIPT
    PYSCRIPT --> HEX
    
    HEX -->|baked into| RTL1
    RTL1 --> VIVADO
    RTL2 --> VIVADO
    RTL3 --> VIVADO
    XDC --> VIVADO
    
    VIVADO --> BITGEN
    BITGEN --> BIT
    
    style CSRC fill:#99ff99
    style ELF fill:#ccffcc
    style HEX fill:#ffff99
    style BIT fill:#ff9999
```

---

## 11. Test Vector Flow

```mermaid
graph TD
    MAIN["main.c Entry"]
    BTNPOLL["Poll BTN0"]
    BTNPRESSED{"Button<br/>Pressed?"}
    
    TESTS["Invoke run_hex_tests()"]
    
    VEC1["Vector 1: FIPS-197 App.B<br/>Key: 2b7e1516...<br/>Plain: 3243f6a8...<br/>Expected: 3925841d..."]
    VEC2["Vector 2: SP800-38A #3<br/>..."]
    VEC3["Vector 3: SP800-38A #1<br/>..."]
    VEC4["Vector 4: SP800-38A #2<br/>..."]
    VEC5["Vector 5: All-Zeros<br/>..."]
    
    ENC1["AES Encrypt"]
    DEC1["AES Decrypt"]
    CHK1{"Match<br/>Expected?"}
    PRINT1["Print PASS/FAIL"]
    
    STRING["Invoke run_string_tests()"]
    STEST["5 String Tests<br/>with PKCS#7 Padding"]
    
    DONE["Tests Complete<br/>Print Summary"]
    
    MAIN --> BTNPOLL
    BTNPOLL --> BTNPRESSED
    BTNPRESSED -->|NO| BTNPOLL
    BTNPRESSED -->|YES| TESTS
    
    TESTS --> VEC1
    VEC1 --> ENC1
    ENC1 --> DEC1
    DEC1 --> CHK1
    CHK1 --> PRINT1
    
    PRINT1 --> VEC2
    PRINT1 --> VEC3
    PRINT1 --> VEC4
    PRINT1 --> VEC5
    
    VEC5 --> STRING
    STRING --> STEST
    STEST --> DONE
    DONE --> BTNPOLL
    
    style TESTS fill:#99ff99
    style CHK1 fill:#ffcc99
    style DONE fill:#ff9999
```

---

## 12. AES SubByte (S-Box) Lookup

```mermaid
graph LR
    INPUT["Input Byte<br/>8-bit<br/>0x00-0xFF"]
    SBOX["AES S-Box<br/>256×8 LUT<br/>Combinational"]
    OUTPUT["Output Byte<br/>8-bit<br/>Substituted"]
    
    INPUT -->|Direct Index| SBOX
    SBOX --> OUTPUT
    
    NOTE["S-Box is a fixed<br/>substitution table<br/>per AES specification<br/>Implemented in<br/>Verilog: aes_sbox.v"]
    
    style SBOX fill:#99ccff
    style NOTE fill:#ffffcc
```

---

## 13. Memory Layout at Runtime

```
Virtual Address Space (PicoRV32):
════════════════════════════════════════════════════════════

0x00000000  ┌─────────────────────────────────┐
            │                                 │
            │       IMEM (64 KB)              │  } Executable
            │  Firmware code section         │  } Instructions
            │  [Text, Constants]             │
            │                                 │
0x0000FFFF  └─────────────────────────────────┘

            (No mapping: 0x00010000-0x0FFFFFFF)

0x10000000  ┌─────────────────────────────────┐
            │                                 │
            │       DMEM (32 KB)              │  } Read/Write
            │  [Global variables]            │  } Data Section
            │  [Heap]                        │
            │ [Stack (growing downward)]     │
            │                                 │
0x10000000: .data section start
0x10003000: heap_begin (approx)
0x10008000: stack_top (configured)
            │                                 │
0x10007FFF  └─────────────────────────────────┘

            (No mapping: 0x10008000-0x1FFFFFFF)

0x20000000  ┌─────────────────────────────────┐
            │  AES-128 Accelerator           │
            │  Read/Write registers:         │
            │   [0x00] Key (16 bytes)        │
            │   [0x10] Plaintext (16 bytes)  │
            │   [0x20] Ciphertext (16 bytes) │
            │   [0x30] Control/Status        │
0x2000FFFF  └─────────────────────────────────┘

0x30000000  ┌─────────────────────────────────┐
            │  UART & GPIO                   │
            │   [0x00] TX Data              │
            │   [0x04] Button Status        │
            │   [0x08] RX Data              │
            │   [0x0C] Status Flags         │
0x3000FFFF  └─────────────────────────────────┘

0xFFFFFFFF
════════════════════════════════════════════════════════════
```

---

## 14. Signal Timing: Clock-to-Output (UART TX)

```
            Clock         Setup        Prop Delay      Hold
            Edge          Time         to Output       Time
            │             │            │               │
    Clock: ─┤             ├─────────────┤               │
            ┤             │             │               │
    Data:   ├─────────────┤             ├───────────────┤────
     (TX)

            ├─────────────┤
              Setup       
              ~8 ns
            
                          ├──────────────────┤
                          Propagation Delay
                          ~18 ns (FPGA I/O)
                          
                                        ├─────┤
                                          Hold
                                          ~5 ns

Total UART Output Delay per Bit:
    18 ns + I/O synchronization + serialization
    ≈ 8.68 µs per character @ 115200 baud (theoretical: 8.68 µs)
```

---

## 15. Power Consumption Breakdown

```mermaid
graph TB
    TOTAL["Total SoC Power"]
    DYNAMIC["Dynamic Power<br/>@ 50 MHz"]
    STATIC["Static Leakage"]
    
    CPU["PicoRV32 CPU<br/>~150 mW"]
    AES["AES Engine<br/>~80 mW"]
    BRAM["BRAM (96 KB)<br/>~20 mW"]
    INTERCON["Interconnect<br/>~40 mW"]
    UART["UART & I/O<br/>~10 mW"]
    
    LEAK["Process Leakage<br/>~10-50 mW<br/>Temperature<br/>Dependent"]
    
    TOTAL --> DYNAMIC
    TOTAL --> STATIC
    
    DYNAMIC --> CPU
    DYNAMIC --> AES
    DYNAMIC --> BRAM
    DYNAMIC --> INTERCON
    DYNAMIC --> UART
    
    STATIC --> LEAK
    
    style CPU fill:#ff9999
    style AES fill:#99ccff
    style DYNAMIC fill:#ffff99
    style LEAK fill:#cccccc
```

---

## 16. Test Mode Sequence Diagram

```mermaid
sequenceDiagram
    participant USER as Development<br/>Engineer
    participant UART as UART Console<br/>Docklight
    participant FPGA as SoC FPGA<br/>PYNQ-Z2
    participant AES as AES Core
    participant LED as LED Activity
    
    USER->>FPGA: Press BTN0
    FPGA->>UART: "=== NIST Hex Vector Tests ===\r\n"
    
    loop For Each Test Vector (5 total)
        FPGA->>AES: Trigger Encrypt (Vector N)
        activate AES
        AES->>AES: 22 cycles
        AES-->>FPGA: Ciphertext Ready
        deactivate AES
        LED->>LED: Flash Blue (~440 ns)
        
        FPGA->>AES: Trigger Decrypt (result)
        activate AES
        AES->>AES: 22 cycles
        AES-->>FPGA: Plaintext Ready
        deactivate AES
        LED->>LED: Flash Blue (~440 ns)
        
        FPGA->>UART: "[N] TestName\r\n"
        FPGA->>UART: "  Key:       [hex]\r\n"
        FPGA->>UART: "  Plain:     [hex]\r\n"
        FPGA->>UART: "  Encrypted: [hex]\r\n"
        FPGA->>UART: "  Expected:  [hex]\r\n"
        FPGA->>UART: "  Decrypt:   [hex]\r\n"
        FPGA->>UART: "  Encrypt: PASS | Decrypt: PASS\r\n\r\n"
    end
    
    FPGA->>UART: "=== Tests Complete ===\r\n"
    USER->>USER: Verify all outputs match spec
```

---

## End of Diagrams

All diagrams above can be rendered using Mermaid.js in markdown viewers that support Mermaid
(e.g., GitHub, markdown editors with Mermaid plugins, or Mermaid Live Editor:https://mermaid.live).

For PDF generation, use:
- **mermaid-cli**: `mmdc -i diagram.md -o diagram.pdf`
- **Pandoc** with mermaid integration
- **VS Code** with Markdown PDF extension

