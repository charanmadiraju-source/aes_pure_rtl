# AES-128 Implementation Logic: A Technical Deep Dive

This document explains the internal mathematical logic and hardware architecture of the AES-128 (Advanced Encryption Standard) engine used in this SoC.

---

## 1. The Block Cipher Concept
AES-128 is a **symmetric block cipher**. It operates on fixed-size data blocks of **128 bits** using a single **128-bit key** for both encryption and decryption.

### The State Matrix
Internally, AES treats the 128-bit block as a **4x4 matrix of bytes**, called the **State**. 
```text
[ b0  b4  b8  b12 ]
[ b1  b5  b9  b13 ]
[ b2  b6  b10 b14 ]
[ b3  b7  b11 b15 ]
```
Every mathematical transformation (SubBytes, ShiftRows, etc.) is performed on this matrix.

---

## 2. The Four Core Transformations (Encryption)

Our hardware engine implements the four fundamental stages defined by FIPS-197. Each stage is isolated into modular Verilog logic.

### 2.1 SubBytes (`aes_sbox.v`)
This is the only non-linear transformation in AES. Every byte in the state is replaced by another byte according to a fixed substitution table (the **S-Box**).
*   **Math**: The S-Box is derived from the multiplicative inverse over **GF(2^8)** followed by an affine transformation.
*   **Hardware**: Implemented as a large combinational `case` statement, allowing for parallel, single-cycle substitution of all 16 bytes.

### 2.2 ShiftRows
A simple transposition step that provides diffusion.
*   Row 0: No shift.
*   Row 1: Shift left by 1 byte.
*   Row 2: Shift left by 2 bytes.
*   Row 3: Shift left by 3 bytes.
*   **Hardware**: In our Verilog implementation (`aes_enc_round.v`), this is **"Zero-Cost"**. It is done purely by wire routing (no flip-flops or gates required).

### 2.3 MixColumns (`aes_mixcol.v`)
This transformation provides the most significant diffusion across the columns. Each column is treated as a polynomial over GF(2^8) and multiplied by a fixed matrix.
*   **Math**: Multiplication by 2 (XSL) and 3.
*   **Hardware**: Optimized using XOR shifts (no actual multipliers are used), making it fast and resource-efficient.

### 2.4 AddRoundKey
The current State is combined with a **Round Key** using a bitwise XOR operation.
*   **Math**: `State = State ^ RoundKey`.
*   **Hardware**: A single layer of 128 XOR gates.

---

## 3. Iterative Hardware Architecture

Unlike a "fully unrolled" pipeline which would take massive FPGA space, our engine uses an **Iterative Architecture**.

### The Round-per-Clock Logic
*   **Total Rounds**: 10 rounds + 1 initial AddRoundKey.
*   **FSM Control**: A state machine (`aes_core.v`) manages the flow:
    1.  **S_KEY_EXP**: Pre-computes all 11 round keys.
    2.  **S_INIT_ARK**: Performs the initial AddRoundKey.
    3.  **S_ROUND**: Loops 10 times, updating the `st` (state) register with the result of one full encryption round.
*   **Performance**: One full 128-bit encryption takes exactly **22 clock cycles** (11 for key expansion + 11 for rounds).

---

## 4. Key Expansion Logic (`aes_key_expand.v`)

The 128-bit master key is not used directly in every round. Instead, it is expanded into **11 sub-keys** (one for each round).
*   **RotWord**: Rotates a 4-byte word.
*   **SubWord**: Passes bytes through the S-Box.
*   **Rcon**: XORs a round-dependent constant to break symmetry.
Our hardware expansion logic computes these on-the-fly and stores them in a local register bank (`rk[0:10]`) for rapid access.

---

## 5. Decryption (Inverse AES)

Decryption is **not** simply the reverse flow; it requires the mathematical **inverse** of every transformation:
*   `InvSubBytes`: Uses an Inverse S-Box (`aes_inv_sbox.v`).
*   `InvShiftRows`: Shifts rows to the right instead of left.
*   `InvMixColumns`: Uses a much more complex matrix multiplication (`aes_inv_mixcol.v`).
*   **Key Schedule**: Decryption uses the same 11 round keys but in **reverse order** (from key 10 down to key 0).

---

## 6. AXI4-Lite Integration

To make this logic useful, it is wrapped in an AXI4-Lite shell (`aes_axi4lite_wrapper.v`). The CPU interacts with the AES core via standard memory-mapped registers:

| Offset | Register Name | Access | Description |
| :--- | :--- | :--- | :--- |
| `0x00` | `CTRL` | W/R | Bit 0: Start, Bit 1: Mode (Enc/Dec) |
| `0x04` | `STATUS` | R | Bit 0: Done flag |
| `0x10-1C` | `KEY[0-3]`| W | 128-bit encryption key |
| `0x20-2C` | `DATA_IN[0-3]`| W | 128-bit input plaintext/ciphertext |
| `0x30-3C` | `DATA_OUT[0-3]`| R | 128-bit result |

---

## 7. Logic Flow Summary (Mermaid)

```mermaid
graph TD
    A[CPU Writes Data to AXI-Lite] --> B[Start Signal Asserted]
    B --> C{Key Expanded?}
    C -- No --> D[aes_key_expand.v computes keys]
    D --> E[Initial AddRoundKey]
    C -- Yes --> E
    E --> F[Round 1-9: SubBytes -> ShiftRows -> MixColumns -> ARK]
    F --> G[Round 10: SubBytes -> ShiftRows -> ARK]
    G --> H[Done Flag Set]
    H --> I[CPU Reads Ciphertext]
```
