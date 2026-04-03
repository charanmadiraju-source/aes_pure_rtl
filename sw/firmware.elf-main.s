	.file	"main.c"
	.option nopic
	.attribute arch, "rv32i2p1_m2p0_c2p0_zmmul1p0_zca1p0"
	.attribute unaligned_access, 0
	.attribute stack_align, 16
	.text
	.align	1
	.type	print_hex16b, @function
print_hex16b:
	lui	a3,%hi(.LANCHOR0)
	addi	a1,a0,16
	addi	a3,a3,%lo(.LANCHOR0)
	li	a4,805306368
.L4:
	lbu	a5,0(a0)
	srli	a5,a5,4
	add	a5,a3,a5
	lbu	a2,0(a5)
.L2:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L2
	sw	a2,0(a4)
	lbu	a5,0(a0)
	andi	a5,a5,15
	add	a5,a3,a5
	lbu	a2,0(a5)
.L3:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L3
	sw	a2,0(a4)
	addi	a0,a0,1
	bne	a1,a0,.L4
	ret
	.size	print_hex16b, .-print_hex16b
	.align	1
	.type	bytes_to_words, @function
bytes_to_words:
	addi	a6,a0,16
.L10:
	lbu	a5,0(a0)
	lbu	a3,1(a0)
	lbu	a2,3(a0)
	lbu	a4,2(a0)
	slli	a5,a5,24
	slli	a3,a3,16
	or	a5,a5,a3
	or	a5,a5,a2
	slli	a4,a4,8
	or	a5,a5,a4
	sw	a5,0(a1)
	addi	a0,a0,4
	addi	a1,a1,4
	bne	a6,a0,.L10
	ret
	.size	bytes_to_words, .-bytes_to_words
	.align	1
	.type	words_to_bytes, @function
words_to_bytes:
	addi	a4,a1,16
.L13:
	lbu	a5,3(a0)
	addi	a1,a1,4
	addi	a0,a0,4
	sb	a5,-4(a1)
	lhu	a5,-2(a0)
	sb	a5,-3(a1)
	lw	a5,-4(a0)
	srli	a5,a5,8
	sb	a5,-2(a1)
	lw	a5,-4(a0)
	sb	a5,-1(a1)
	bne	a1,a4,.L13
	ret
	.size	words_to_bytes, .-words_to_bytes
	.section	.rodata.str1.4,"aMS",@progbits,1
	.align	2
.LC0:
	.string	"  Key:          \""
	.align	2
.LC1:
	.string	"\"\r\n"
	.align	2
.LC2:
	.string	"  Plain text:   \""
	.align	2
.LC3:
	.string	"  Plain hex:    "
	.align	2
.LC4:
	.string	"  Encrypted:    "
	.align	2
.LC5:
	.string	"  Decrypted hex:"
	.align	2
.LC6:
	.string	"  Decrypted txt:\""
	.align	2
.LC7:
	.string	"(bad pad)"
	.align	2
.LC8:
	.base64	"Ig0KDQoA"
	.text
	.align	1
	.type	run_string_test, @function
run_string_test:
	addi	sp,sp,-160
	sw	s2,144(sp)
	sw	s3,140(sp)
	sw	s4,136(sp)
	sw	s5,132(sp)
	sw	ra,156(sp)
	sw	s0,152(sp)
	sw	s1,148(sp)
	mv	s4,a1
	mv	s5,a0
	mv	s3,a2
	mv	a4,a1
	mv	a5,sp
	addi	s2,sp,16
.L16:
	lbu	a3,0(a4)
	addi	a5,a5,1
	addi	a4,a4,1
	sb	a3,-1(a5)
	bne	s2,a5,.L16
	lbu	a5,0(s3)
	beq	a5,zero,.L70
	li	a5,0
	li	a2,15
.L19:
	mv	a3,a5
	addi	a5,a5,1
	add	a4,s3,a5
	lbu	a4,0(a4)
	beq	a4,zero,.L18
	bne	a5,a2,.L19
	li	a3,14
	li	a0,1
.L20:
	addi	a1,s3,1
	add	a1,a1,a3
	mv	a4,s3
	mv	a3,s2
.L21:
	lbu	a2,0(a4)
	addi	a4,a4,1
	addi	a3,a3,1
	sb	a2,-1(a3)
	bne	a4,a1,.L21
.L17:
	add	a5,s2,a5
	addi	s1,sp,32
.L22:
	sb	a0,0(a5)
	addi	a5,a5,1
	bne	s1,a5,.L22
	addi	s0,sp,64
	mv	a0,sp
	mv	a1,s0
	call	bytes_to_words
	addi	a1,sp,80
	mv	a0,s2
	call	bytes_to_words
	lw	a4,64(sp)
	li	a5,536870912
	li	a3,536870912
	sw	a4,8(a5)
	lw	a4,68(sp)
	li	a5,536870912
	sw	a4,12(a5)
	lw	a4,72(sp)
	li	a5,536870912
	sw	a4,16(a5)
	lw	a4,76(sp)
	li	a5,536870912
	sw	a4,20(a5)
	lw	a4,80(sp)
	li	a5,536870912
	sw	a4,24(a5)
	lw	a4,84(sp)
	li	a5,536870912
	sw	a4,28(a5)
	lw	a4,88(sp)
	li	a5,536870912
	sw	a4,32(a5)
	lw	a4,92(sp)
	li	a5,536870912
	sw	a4,36(a5)
	li	a5,3
	sw	a5,0(a3)
	addi	a4,a3,4
.L23:
	lw	a5,0(a4)
	andi	a5,a5,1
	beq	a5,zero,.L23
	li	a5,536870912
	lw	a4,40(a5)
	li	a5,536870912
	sw	a4,96(sp)
	lw	a4,44(a5)
	li	a5,536870912
	sw	a4,100(sp)
	lw	a4,48(a5)
	li	a5,536870912
	sw	a4,104(sp)
	lw	a2,52(a5)
	lw	a4,64(sp)
	li	a5,536870912
	sw	a2,108(sp)
	sw	a4,8(a5)
	lw	a4,68(sp)
	li	a5,536870912
	sw	a4,12(a5)
	lw	a4,72(sp)
	li	a5,536870912
	sw	a4,16(a5)
	lw	a4,76(sp)
	li	a5,536870912
	sw	a4,20(a5)
	lw	a4,96(sp)
	li	a5,536870912
	sw	a4,24(a5)
	lw	a4,100(sp)
	li	a5,536870912
	sw	a4,28(a5)
	lw	a4,104(sp)
	li	a5,536870912
	sw	a4,32(a5)
	lw	a4,108(sp)
	li	a5,536870912
	sw	a4,36(a5)
	li	a5,1
	li	a4,536870912
	sw	a5,0(a3)
	addi	a4,a4,4
.L24:
	lw	a5,0(a4)
	andi	a5,a5,1
	beq	a5,zero,.L24
	li	a5,536870912
	lw	a4,40(a5)
	li	a5,536870912
	mv	a1,s1
	sw	a4,112(sp)
	lw	a4,44(a5)
	li	a5,536870912
	addi	a0,sp,96
	sw	a4,116(sp)
	lw	a4,48(a5)
	li	a5,536870912
	addi	a5,a5,52
	sw	a4,120(sp)
	lw	a5,0(a5)
	sw	a5,124(sp)
	call	words_to_bytes
	addi	a1,sp,48
	addi	a0,sp,112
	call	words_to_bytes
	lbu	a3,0(s5)
	li	a4,805306368
	beq	a3,zero,.L29
.L25:
	addi	s5,s5,1
.L28:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L28
	sw	a3,0(a4)
	lbu	a3,0(s5)
	bne	a3,zero,.L25
.L29:
	li	a4,805306368
.L26:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L26
	li	a5,13
	sw	a5,0(a4)
	li	a4,805306368
.L27:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L27
	li	a5,10
	lui	a3,%hi(.LC0)
	lui	a1,%hi(.LC0+17)
	sw	a5,0(a4)
	addi	a3,a3,%lo(.LC0)
	addi	a1,a1,%lo(.LC0+17)
	li	a2,32
	li	a4,805306368
.L31:
	addi	a3,a3,1
.L30:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L30
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L31
	lbu	a3,0(s4)
	li	a4,805306368
	beq	a3,zero,.L35
.L32:
	addi	s4,s4,1
.L34:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L34
	sw	a3,0(a4)
	lbu	a3,0(s4)
	bne	a3,zero,.L32
.L35:
	lui	a3,%hi(.LC1)
	lui	a1,%hi(.LC1+3)
	addi	a2,a3,%lo(.LC1)
	addi	a1,a1,%lo(.LC1+3)
	li	a0,34
	li	a4,805306368
.L33:
	addi	a2,a2,1
.L36:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L36
	sw	a0,0(a4)
	lbu	a0,0(a2)
	bne	a2,a1,.L33
	lui	a2,%hi(.LC2)
	lui	a6,%hi(.LC2+17)
	addi	a2,a2,%lo(.LC2)
	addi	a6,a6,%lo(.LC2+17)
	li	a0,32
	li	a4,805306368
.L38:
	addi	a2,a2,1
.L37:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L37
	sw	a0,0(a4)
	lbu	a0,0(a2)
	bne	a2,a6,.L38
	lbu	a2,0(s3)
	li	a4,805306368
	beq	a2,zero,.L42
.L39:
	addi	s3,s3,1
.L41:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L41
	sw	a2,0(a4)
	lbu	a2,0(s3)
	bne	a2,zero,.L39
.L42:
	addi	a3,a3,%lo(.LC1)
	li	a2,34
	li	a4,805306368
.L40:
	addi	a3,a3,1
.L43:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L43
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L40
	lui	a3,%hi(.LC3)
	lui	a1,%hi(.LC3+16)
	addi	a3,a3,%lo(.LC3)
	addi	a1,a1,%lo(.LC3+16)
	li	a2,32
	li	a4,805306368
.L45:
	addi	a3,a3,1
.L44:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L44
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L45
	mv	a0,s2
	call	print_hex16b
	li	a4,805306368
.L46:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L46
	li	a5,13
	sw	a5,0(a4)
	li	a4,805306368
.L47:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L47
	li	a5,10
	lui	a3,%hi(.LC4)
	lui	a1,%hi(.LC4+16)
	sw	a5,0(a4)
	addi	a3,a3,%lo(.LC4)
	addi	a1,a1,%lo(.LC4+16)
	li	a2,32
	li	a4,805306368
.L49:
	addi	a3,a3,1
.L48:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L48
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L49
	mv	a0,s1
	call	print_hex16b
	li	a4,805306368
.L50:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L50
	li	a5,13
	sw	a5,0(a4)
	li	a4,805306368
.L51:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L51
	li	a5,10
	lui	a3,%hi(.LC5)
	lui	a1,%hi(.LC5+16)
	sw	a5,0(a4)
	addi	a3,a3,%lo(.LC5)
	addi	a1,a1,%lo(.LC5+16)
	li	a2,32
	li	a4,805306368
.L53:
	addi	a3,a3,1
.L52:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L52
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L53
	addi	a0,sp,48
	call	print_hex16b
	li	a4,805306368
.L54:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L54
	li	a5,13
	sw	a5,0(a4)
	li	a4,805306368
.L55:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L55
	li	a5,10
	lui	a3,%hi(.LC6)
	lui	a1,%hi(.LC6+17)
	sw	a5,0(a4)
	addi	a3,a3,%lo(.LC6)
	addi	a1,a1,%lo(.LC6+17)
	li	a2,32
	li	a4,805306368
.L57:
	addi	a3,a3,1
.L56:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L56
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L57
	lbu	a2,63(sp)
	li	a4,15
	addi	a5,a2,-1
	andi	a5,a5,0xff
	bgtu	a5,a4,.L122
	li	a0,16
	addi	a3,sp,48
	sub	a0,a0,a2
	add	a5,a3,a0
.L66:
	lbu	a4,0(a5)
	addi	a5,a5,1
	bne	a4,a2,.L123
	bne	a5,s0,.L66
	li	a5,16
	beq	a2,a5,.L65
	li	a2,0
	li	a4,805306368
.L68:
	lbu	a1,0(a3)
.L67:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L67
	sw	a1,0(a4)
	addi	a2,a2,1
	addi	a3,a3,1
	bgt	a0,a2,.L68
.L65:
	lui	a3,%hi(.LC8)
	lui	a1,%hi(.LC8+5)
	addi	a3,a3,%lo(.LC8)
	addi	a1,a1,%lo(.LC8+5)
	li	a2,34
	li	a4,805306368
.L61:
	addi	a3,a3,1
.L69:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L69
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L61
	lw	ra,156(sp)
	lw	s0,152(sp)
	lw	s1,148(sp)
	lw	s2,144(sp)
	lw	s3,140(sp)
	lw	s4,136(sp)
	lw	s5,132(sp)
	addi	sp,sp,160
	jr	ra
.L18:
	li	a0,16
	sub	a0,a0,a5
	j	.L20
.L123:
	lui	a3,%hi(.LC7)
	lui	a1,%hi(.LC7+9)
	addi	a3,a3,%lo(.LC7)
	addi	a1,a1,%lo(.LC7+9)
	li	a2,40
	li	a4,805306368
.L64:
	addi	a3,a3,1
.L63:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L63
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L64
	lui	a3,%hi(.LC8)
	lui	a1,%hi(.LC8+5)
	addi	a3,a3,%lo(.LC8)
	addi	a1,a1,%lo(.LC8+5)
	li	a2,34
	li	a4,805306368
	j	.L61
.L122:
	lui	a3,%hi(.LC7)
	lui	a1,%hi(.LC7+9)
	addi	a3,a3,%lo(.LC7)
	addi	a1,a1,%lo(.LC7+9)
	li	a2,40
	li	a4,805306368
.L60:
	addi	a3,a3,1
.L59:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L59
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L60
	lui	a3,%hi(.LC8)
	lui	a1,%hi(.LC8+5)
	addi	a3,a3,%lo(.LC8)
	addi	a1,a1,%lo(.LC8+5)
	li	a2,34
	li	a4,805306368
	j	.L61
.L70:
	li	a0,16
	j	.L17
	.size	run_string_test, .-run_string_test
	.section	.rodata.str1.4
	.align	2
.LC9:
	.string	"\r\nAES-128 SoC | PYNQ-Z2 Ready!\r\n"
	.align	2
.LC10:
	.string	"  -> Press BTN0 for Built-In Tests\r\n"
	.align	2
.LC11:
	.string	"  -> Send ANY text via Docklight to Encrypt\r\n"
	.text
	.align	1
	.globl	print_help
	.type	print_help, @function
print_help:
	lui	a3,%hi(.LC9)
	lui	a1,%hi(.LC9+32)
	addi	a3,a3,%lo(.LC9)
	addi	a1,a1,%lo(.LC9+32)
	li	a2,13
	li	a4,805306368
.L126:
	addi	a3,a3,1
.L125:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L125
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L126
	lui	a3,%hi(.LC10)
	lui	a1,%hi(.LC10+36)
	addi	a3,a3,%lo(.LC10)
	addi	a1,a1,%lo(.LC10+36)
	li	a2,32
	li	a4,805306368
.L128:
	addi	a3,a3,1
.L127:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L127
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L128
	lui	a3,%hi(.LC11)
	lui	a1,%hi(.LC11+45)
	addi	a3,a3,%lo(.LC11)
	addi	a1,a1,%lo(.LC11+45)
	li	a2,32
	li	a4,805306368
.L130:
	addi	a3,a3,1
.L129:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L129
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a1,.L130
	ret
	.size	print_help, .-print_help
	.section	.rodata.str1.4
	.align	2
.LC12:
	.string	"\r\n\r\n"
	.align	2
.LC13:
	.string	"=== NIST Hex Vector Tests ===\r\n\r\n"
	.align	2
.LC14:
	.string	"  Key:          "
	.align	2
.LC15:
	.string	"  Plain:        "
	.align	2
.LC16:
	.string	"  Expected:     "
	.align	2
.LC17:
	.string	"  Decrypted:    "
	.align	2
.LC18:
	.string	"  Encrypt: "
	.align	2
.LC19:
	.string	"FAIL"
	.align	2
.LC20:
	.string	"PASS"
	.align	2
.LC21:
	.string	"  |  Decrypt: "
	.align	2
.LC22:
	.string	"=== Built-In Tests Complete ===\r\n"
	.align	2
.LC23:
	.string	"\r\n> "
	.align	2
.LC24:
	.string	" ...[Truncated! Max 15 chars]"
	.align	2
.LC25:
	.string	"Hello, PYNQ-Z2!"
	.align	2
.LC26:
	.string	"AES128SecretKey1"
	.align	2
.LC27:
	.string	"[1]"
	.align	2
.LC28:
	.string	"Embedded System"
	.align	2
.LC29:
	.string	"SecureKeyFPGA128"
	.align	2
.LC30:
	.string	"[2]"
	.align	2
.LC31:
	.string	"FPGA Encryption"
	.align	2
.LC32:
	.string	"PicoRV32AESCore!"
	.align	2
.LC33:
	.string	"[3]"
	.align	2
.LC34:
	.string	"Secure Hardware"
	.align	2
.LC35:
	.string	"HardwareAES128!K"
	.align	2
.LC36:
	.string	"[4]"
	.align	2
.LC37:
	.string	"DataProtected!!"
	.align	2
.LC38:
	.string	"CryptoKeySecure1"
	.align	2
.LC39:
	.string	"[5]"
	.align	2
.LC40:
	.string	"[Custom]"
	.section	.text.startup,"ax",@progbits
	.align	1
	.globl	main
	.type	main, @function
main:
	addi	sp,sp,-192
	sw	s0,184(sp)
	sw	s2,176(sp)
	sw	s3,172(sp)
	sw	s6,160(sp)
	sw	s7,156(sp)
	sw	s8,152(sp)
	sw	s9,148(sp)
	sw	s10,144(sp)
	sw	s11,140(sp)
	sw	ra,188(sp)
	sw	s1,180(sp)
	sw	s4,168(sp)
	sw	s5,164(sp)
	call	print_help
	lui	s0,%hi(.LC12+4)
	lui	t2,%hi(.LC13+33)
	lui	t0,%hi(.LANCHOR0)
	lui	a0,%hi(.LC22+33)
	lui	a1,%hi(.LC9+32)
	lui	a2,%hi(.LC10+36)
	lui	a3,%hi(.LC11+45)
	lui	a4,%hi(.LC23+4)
	lui	a5,%hi(.LC24+29)
	addi	s3,s0,%lo(.LC12+4)
	addi	s0,t2,%lo(.LC13+33)
	lui	t6,%hi(.LC14+16)
	lui	t5,%hi(.LC15+16)
	lui	t4,%hi(.LC4+16)
	lui	t3,%hi(.LC16+16)
	lui	t1,%hi(.LC17+16)
	lui	a7,%hi(.LC18+11)
	lui	a6,%hi(.LC21+14)
	sw	s0,60(sp)
	addi	a0,a0,%lo(.LC22+33)
	addi	s0,t0,%lo(.LANCHOR0)
	addi	a1,a1,%lo(.LC9+32)
	addi	a2,a2,%lo(.LC10+36)
	addi	a3,a3,%lo(.LC11+45)
	addi	a4,a4,%lo(.LC23+4)
	addi	a5,a5,%lo(.LC24+29)
	sw	s0,68(sp)
	addi	s2,t6,%lo(.LC14+16)
	addi	s7,t5,%lo(.LC15+16)
	addi	s6,t4,%lo(.LC4+16)
	addi	s8,t3,%lo(.LC16+16)
	addi	s9,t1,%lo(.LC17+16)
	addi	s11,a7,%lo(.LC18+11)
	addi	s10,a6,%lo(.LC21+14)
	sw	a0,64(sp)
	sw	a1,48(sp)
	sw	a2,52(sp)
	sw	a3,56(sp)
	sw	a4,72(sp)
	sw	a5,76(sp)
.L202:
	li	a5,536870912
	li	s4,805306368
	addi	a5,a5,8
	addi	s4,s4,4
	sw	a5,36(sp)
	j	.L140
.L335:
	li	a5,805306368
	addi	a5,a5,8
	lw	a5,0(a5)
	andi	a4,a5,256
	bne	a4,zero,.L334
.L140:
	lw	a5,0(s4)
	andi	a5,a5,1
	beq	a5,zero,.L335
.L138:
	lw	a5,0(s4)
	andi	a5,a5,1
	bne	a5,zero,.L138
	lui	a5,%hi(.LC12)
	li	a2,13
	addi	a3,a5,%lo(.LC12)
	li	a4,805306368
.L142:
	addi	a3,a3,1
.L141:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L141
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,s3,.L142
	lui	a5,%hi(.LC13)
	li	a2,61
	addi	a3,a5,%lo(.LC13)
	li	a4,805306368
.L144:
	addi	a3,a3,1
.L143:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L143
	lw	a5,60(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L144
	li	a5,536870912
	addi	a5,a5,24
	sw	a5,24(sp)
	lw	a5,68(sp)
	li	a2,536870912
	li	a3,536870912
	li	a4,536870912
	addi	a2,a2,12
	addi	a3,a3,16
	addi	a4,a4,20
	sw	a2,12(sp)
	sw	a3,16(sp)
	sw	a4,20(sp)
	addi	s0,a5,24
	li	s5,49
	li	s1,805306368
.L190:
	lw	a3,0(s0)
	lw	a4,36(sp)
	li	a5,536870912
	sw	a3,0(a4)
	lw	a2,4(s0)
	lw	a4,12(sp)
	addi	a3,a5,4
	sw	a2,0(a4)
	lw	a2,8(s0)
	lw	a4,16(sp)
	sw	a2,0(a4)
	lw	a2,12(s0)
	lw	a4,20(sp)
	sw	a2,0(a4)
	lw	a2,16(s0)
	lw	a4,24(sp)
	sw	a2,0(a4)
	lw	a2,20(s0)
	li	a4,3
	sw	a2,28(a5)
	lw	a2,24(s0)
	sw	a2,32(a5)
	lw	a2,28(s0)
	sw	a2,36(a5)
	li	a5,536870912
	sw	a4,0(a5)
	addi	a5,s0,16
	sw	a5,40(sp)
.L145:
	lw	a5,0(a3)
	andi	a5,a5,1
	beq	a5,zero,.L145
	li	a5,536870912
	lw	a3,40(a5)
	li	a5,536870912
	lw	a4,36(sp)
	sw	a3,96(sp)
	lw	a3,44(a5)
	li	a5,536870912
	sw	a3,100(sp)
	lw	a3,48(a5)
	li	a5,536870912
	sw	a3,104(sp)
	lw	a2,52(a5)
	lw	a3,0(s0)
	li	a5,536870912
	sw	a2,108(sp)
	sw	a3,0(a4)
	lw	a2,4(s0)
	lw	a4,12(sp)
	sw	a2,0(a4)
	lw	a2,8(s0)
	lw	a4,16(sp)
	sw	a2,0(a4)
	lw	a2,12(s0)
	lw	a4,20(sp)
	sw	a2,0(a4)
	lw	a2,96(sp)
	lw	a4,24(sp)
	sw	a2,0(a4)
	lw	a2,100(sp)
	sw	a2,28(a5)
	lw	a2,104(sp)
	sw	a2,32(a5)
	lw	a3,108(sp)
	li	a2,1
	sw	a3,36(a5)
	li	a5,536870912
	li	a3,536870912
	sw	a2,0(a5)
	addi	a3,a3,4
.L146:
	lw	a5,0(a3)
	andi	a5,a5,1
	beq	a5,zero,.L146
	li	a5,536870912
	lw	a3,40(a5)
	li	a5,536870912
	lw	a6,96(sp)
	sw	a3,112(sp)
	lw	a2,44(a5)
	li	a5,536870912
	addi	a4,s0,32
	sw	a2,116(sp)
	lw	a1,48(a5)
	li	a5,536870912
	addi	a5,a5,52
	sw	a1,120(sp)
	lw	a5,0(a5)
	lw	a0,32(s0)
	sw	a4,44(sp)
	sw	a5,124(sp)
	sw	zero,32(sp)
	beq	a6,a0,.L336
.L147:
	lw	a0,16(s0)
	sw	zero,28(sp)
	beq	a0,a3,.L337
.L149:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L149
	li	a5,91
	sw	a5,0(s1)
.L150:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L150
	sw	s5,0(s1)
.L151:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L151
	li	a5,93
	sw	a5,0(s1)
.L152:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L152
	lw	a2,-4(s0)
	li	a5,32
	sw	a5,0(s1)
	lbu	a3,0(a2)
	beq	a3,zero,.L154
.L153:
	addi	a2,a2,1
.L156:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L156
	sw	a3,0(s1)
	lbu	a3,0(a2)
	bne	a3,zero,.L153
.L154:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L154
	li	a5,13
	sw	a5,0(s1)
.L155:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L155
	li	a5,10
	sw	a5,0(s1)
	addi	a1,sp,80
	mv	a0,s0
	call	words_to_bytes
	lui	a5,%hi(.LC14)
	addi	a3,a5,%lo(.LC14)
	li	a2,32
.L159:
	addi	a3,a3,1
.L158:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L158
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s2,.L159
	addi	a0,sp,80
	call	print_hex16b
.L160:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L160
	li	a5,13
	sw	a5,0(s1)
.L161:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L161
	lw	a0,40(sp)
	li	a5,10
	sw	a5,0(s1)
	addi	a1,sp,80
	call	words_to_bytes
	lui	a5,%hi(.LC15)
	addi	a3,a5,%lo(.LC15)
	li	a2,32
.L163:
	addi	a3,a3,1
.L162:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L162
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s7,.L163
	addi	a0,sp,80
	call	print_hex16b
.L164:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L164
	li	a5,13
	sw	a5,0(s1)
.L165:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L165
	li	a5,10
	sw	a5,0(s1)
	addi	a1,sp,80
	addi	a0,sp,96
	call	words_to_bytes
	lui	a5,%hi(.LC4)
	addi	a3,a5,%lo(.LC4)
	li	a2,32
.L167:
	addi	a3,a3,1
.L166:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L166
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s6,.L167
	addi	a0,sp,80
	call	print_hex16b
.L168:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L168
	li	a5,13
	sw	a5,0(s1)
.L169:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L169
	lw	a0,44(sp)
	li	a5,10
	sw	a5,0(s1)
	addi	a1,sp,80
	call	words_to_bytes
	lui	a5,%hi(.LC16)
	addi	a3,a5,%lo(.LC16)
	li	a2,32
.L171:
	addi	a3,a3,1
.L170:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L170
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s8,.L171
	addi	a0,sp,80
	call	print_hex16b
.L172:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L172
	li	a5,13
	sw	a5,0(s1)
.L173:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L173
	li	a5,10
	sw	a5,0(s1)
	addi	a1,sp,80
	addi	a0,sp,112
	call	words_to_bytes
	lui	a5,%hi(.LC17)
	addi	a3,a5,%lo(.LC17)
	li	a2,32
.L175:
	addi	a3,a3,1
.L174:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L174
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s9,.L175
	addi	a0,sp,80
	call	print_hex16b
.L176:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L176
	li	a5,13
	sw	a5,0(s1)
.L177:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L177
	li	a5,10
	sw	a5,0(s1)
	lui	a5,%hi(.LC18)
	li	a2,32
	addi	a3,a5,%lo(.LC18)
.L179:
	addi	a3,a3,1
.L178:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L178
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s11,.L179
	lw	a5,32(sp)
	bne	a5,zero,.L238
	lui	a5,%hi(.LC19)
	addi	a2,a5,%lo(.LC19)
	li	a3,70
.L182:
	addi	a2,a2,1
.L181:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L181
	sw	a3,0(s1)
	lbu	a3,0(a2)
	bne	a3,zero,.L182
	lui	a5,%hi(.LC21)
	li	a2,32
	addi	a3,a5,%lo(.LC21)
.L184:
	addi	a3,a3,1
.L183:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L183
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s10,.L184
	lw	a5,28(sp)
	beq	a5,zero,.L239
	lui	a5,%hi(.LC20)
	addi	a2,a5,%lo(.LC20)
	li	a3,80
.L187:
	addi	a2,a2,1
.L186:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L186
	sw	a3,0(s1)
	lbu	a3,0(a2)
	bne	a3,zero,.L187
	lui	a5,%hi(.LC12)
	li	a2,13
	addi	a3,a5,%lo(.LC12)
.L189:
	addi	a3,a3,1
.L188:
	lw	a5,0(s1)
	andi	a5,a5,1
	bne	a5,zero,.L188
	sw	a2,0(s1)
	lbu	a2,0(a3)
	bne	a3,s3,.L189
	addi	s5,s5,1
	li	a5,54
	addi	s0,s0,52
	bne	s5,a5,.L190
	lui	a5,%hi(.LC25)
	addi	a2,a5,%lo(.LC25)
	lui	a5,%hi(.LC26)
	addi	a1,a5,%lo(.LC26)
	lui	a5,%hi(.LC27)
	addi	a0,a5,%lo(.LC27)
	call	run_string_test
	lui	a5,%hi(.LC28)
	addi	a2,a5,%lo(.LC28)
	lui	a5,%hi(.LC29)
	addi	a1,a5,%lo(.LC29)
	lui	a5,%hi(.LC30)
	addi	a0,a5,%lo(.LC30)
	call	run_string_test
	lui	a5,%hi(.LC31)
	addi	a2,a5,%lo(.LC31)
	lui	a5,%hi(.LC32)
	addi	a1,a5,%lo(.LC32)
	lui	a5,%hi(.LC33)
	addi	a0,a5,%lo(.LC33)
	call	run_string_test
	lui	a5,%hi(.LC34)
	addi	a2,a5,%lo(.LC34)
	lui	a5,%hi(.LC35)
	addi	a1,a5,%lo(.LC35)
	lui	a5,%hi(.LC36)
	addi	a0,a5,%lo(.LC36)
	call	run_string_test
	lui	a5,%hi(.LC37)
	addi	a2,a5,%lo(.LC37)
	lui	a5,%hi(.LC38)
	addi	a1,a5,%lo(.LC38)
	lui	a5,%hi(.LC39)
	addi	a0,a5,%lo(.LC39)
	call	run_string_test
	lui	a5,%hi(.LC22)
	addi	a3,a5,%lo(.LC22)
	li	a2,61
	li	a4,805306368
.L192:
	addi	a3,a3,1
.L191:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L191
	lw	a5,64(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L192
	lui	a5,%hi(.LC9)
	li	a2,13
	addi	a3,a5,%lo(.LC9)
	li	a4,805306368
.L194:
	addi	a3,a3,1
.L193:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L193
	lw	a5,48(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L194
	lui	a5,%hi(.LC10)
	li	a2,32
	addi	a3,a5,%lo(.LC10)
	li	a4,805306368
.L196:
	addi	a3,a3,1
.L195:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L195
	lw	a5,52(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L196
	lui	a5,%hi(.LC11)
	li	a2,32
	addi	a3,a5,%lo(.LC11)
	li	a4,805306368
.L198:
	addi	a3,a3,1
.L197:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L197
	lw	a5,56(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L198
	li	a5,805306368
	addi	a5,a5,8
	lw	a5,0(a5)
	andi	a4,a5,256
	beq	a4,zero,.L140
.L334:
	andi	a5,a5,0xff
	addi	a4,a5,-13
	beq	a4,zero,.L202
	addi	a4,a5,-10
	beq	a4,zero,.L202
	li	a4,42
	li	a3,0
	beq	a5,a4,.L203
	sb	a5,112(sp)
	li	a3,1
.L203:
	li	a4,805306368
	li	a1,98304
	addi	a4,a4,8
	addi	a1,a1,1697
	li	a2,0
	li	a0,0
.L204:
	lw	a5,0(a4)
	andi	a6,a5,256
	bne	a6,zero,.L209
	addi	a2,a2,1
	bne	a2,a1,.L204
.L210:
	add	a5,a3,sp
	sb	zero,112(a5)
	lui	a5,%hi(.LC23)
	li	a1,13
	addi	a2,a5,%lo(.LC23)
	li	a4,805306368
.L214:
	addi	a2,a2,1
.L213:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L213
	lw	a5,72(sp)
	sw	a1,0(a4)
	lbu	a1,0(a2)
	bne	a2,a5,.L214
	lbu	a2,112(sp)
	addi	a1,sp,112
	li	a4,805306368
	beq	a2,zero,.L219
.L215:
	addi	a1,a1,1
.L218:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L218
	sw	a2,0(a4)
	lbu	a2,0(a1)
	bne	a2,zero,.L215
.L219:
	bne	a0,zero,.L338
.L217:
	li	a4,805306368
.L224:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L224
	li	a5,13
	sw	a5,0(a4)
	li	a4,805306368
.L221:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L221
	li	a5,10
	sw	a5,0(a4)
	bne	a3,zero,.L339
.L223:
	lui	a5,%hi(.LC9)
	li	a2,13
	addi	a3,a5,%lo(.LC9)
	li	a4,805306368
.L226:
	addi	a3,a3,1
.L225:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L225
	lw	a5,48(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L226
	lui	a5,%hi(.LC10)
	li	a2,32
	addi	a3,a5,%lo(.LC10)
	li	a4,805306368
.L227:
	addi	a3,a3,1
.L228:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L228
	lw	a5,52(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L227
	lui	a5,%hi(.LC11)
	li	a2,32
	addi	a3,a5,%lo(.LC11)
	li	a4,805306368
.L230:
	addi	a3,a3,1
.L229:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L229
	lw	a5,56(sp)
	sw	a2,0(a4)
	lbu	a2,0(a3)
	bne	a3,a5,.L230
	j	.L202
.L239:
	lui	a5,%hi(.LC19)
	addi	a2,a5,%lo(.LC19)
	li	a3,70
	j	.L187
.L238:
	lui	a5,%hi(.LC20)
	addi	a2,a5,%lo(.LC20)
	li	a3,80
	j	.L182
.L337:
	lw	a3,20(s0)
	bne	a3,a2,.L149
	lw	a3,24(s0)
	bne	a3,a1,.L149
	lw	a3,28(s0)
	sub	a5,a3,a5
	seqz	a5,a5
	sw	a5,28(sp)
	j	.L149
.L336:
	lw	a6,100(sp)
	lw	a0,36(s0)
	bne	a6,a0,.L147
	lw	a6,104(sp)
	lw	a0,40(s0)
	bne	a6,a0,.L147
	lw	a0,108(sp)
	lw	a6,44(s0)
	sub	a0,a0,a6
	seqz	a4,a0
	sw	a4,32(sp)
	j	.L147
.L241:
	li	a0,1
.L209:
	andi	a2,a5,223
	addi	a2,a2,-10
	andi	a5,a5,0xff
	beq	a2,zero,.L210
	addi	a2,a5,-13
	beq	a2,zero,.L210
	li	a2,14
	bgt	a3,a2,.L211
	add	a2,a3,sp
	sb	a5,112(a2)
	lw	a5,0(a4)
	addi	a3,a3,1
	andi	a2,a5,256
	bne	a2,zero,.L209
	lw	a5,0(a4)
	andi	a2,a5,256
	bne	a2,zero,.L209
	li	a2,2
	j	.L204
.L205:
	andi	a5,a5,0xff
	addi	a2,a2,-10
	addi	a5,a5,-13
	beq	a2,zero,.L242
	beq	a5,zero,.L242
.L211:
	lw	a5,0(a4)
	andi	a0,a5,256
	andi	a2,a5,223
	bne	a0,zero,.L205
	lw	a5,0(a4)
	andi	a2,a5,256
	bne	a2,zero,.L241
	li	a2,2
	li	a0,1
	j	.L204
.L338:
	lui	a5,%hi(.LC24)
	li	a1,32
	addi	a2,a5,%lo(.LC24)
	li	a4,805306368
.L216:
	addi	a2,a2,1
.L220:
	lw	a5,0(a4)
	andi	a5,a5,1
	bne	a5,zero,.L220
	lw	a5,76(sp)
	sw	a1,0(a4)
	lbu	a1,0(a2)
	bne	a2,a5,.L216
	j	.L217
.L339:
	lui	a5,%hi(.LC35)
	addi	a1,a5,%lo(.LC35)
	lui	a5,%hi(.LC40)
	addi	a2,sp,112
	addi	a0,a5,%lo(.LC40)
	call	run_string_test
	j	.L223
.L242:
	add	a5,a3,sp
	sb	zero,112(a5)
	lui	a5,%hi(.LC23)
	li	a0,1
	li	a1,13
	addi	a2,a5,%lo(.LC23)
	li	a4,805306368
	j	.L214
	.size	main, .-main
	.section	.rodata.str1.4
	.align	2
.LC41:
	.string	"FIPS-197 App.B"
	.align	2
.LC42:
	.string	"SP800-38A ECB #3"
	.align	2
.LC43:
	.string	"SP800-38A ECB #1"
	.align	2
.LC44:
	.string	"SP800-38A ECB #2"
	.align	2
.LC45:
	.string	"All-zeros"
	.section	.rodata
	.align	2
	.set	.LANCHOR0,. + 0
	.type	h.0, @object
	.size	h.0, 17
h.0:
	.string	"0123456789abcdef"
	.zero	3
	.type	vecs, @object
	.size	vecs, 260
vecs:
	.word	.LC41
	.word	729683222
	.word	682545830
	.word	-1409870456
	.word	164581180
	.word	843314856
	.word	-2007355251
	.word	825333922
	.word	-533264588
	.word	958759965
	.word	47974907
	.word	-602831465
	.word	426380082
	.word	.LC42
	.word	729683222
	.word	682545830
	.word	-1409870456
	.word	164581180
	.word	818420806
	.word	-1554193391
	.word	-436485863
	.word	436884207
	.word	1135725951
	.word	1502531107
	.word	-2011496221
	.word	-318568824
	.word	.LC43
	.word	729683222
	.word	682545830
	.word	-1409870456
	.word	164581180
	.word	1807859426
	.word	775987094
	.word	-381845999
	.word	1939019562
	.word	987200436
	.word	226113120
	.word	-1465988365
	.word	610725783
	.word	.LC44
	.word	729683222
	.word	682545830
	.word	-1409870456
	.word	164581180
	.word	-1372747177
	.word	503557276
	.word	-1632145492
	.word	1169133137
	.word	-170666619
	.word	62482845
	.word	-410678950
	.word	-1761756497
	.word	.LC45
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	0
	.word	1726565332
	.word	-276157381
	.word	-2008221095
	.word	-902550738
	.ident	"GCC: (xPack GNU RISC-V Embedded GCC x86_64) 15.2.0"
	.section	.note.GNU-stack,"",@progbits
