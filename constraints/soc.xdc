# soc.xdc - Pure RTL PYNQ-Z2 Constraints

# 125MHz onboard oscillator at PL clock pin H16
set_property -dict { PACKAGE_PIN H16 IOSTANDARD LVCMOS33 } [get_ports { clk_125 }]
create_clock -add -name sys_clk -period 8.000 [get_ports { clk_125 }]

# Reset — SW0 (flip UP=run, DOWN=reset)
set_property -dict { PACKAGE_PIN M20 IOSTANDARD LVCMOS33 } [get_ports { rst_n }]

# UART TX -> FT232RL via PmodA Pin 1
set_property -dict { PACKAGE_PIN V10 IOSTANDARD LVCMOS33 } [get_ports { uart_tx }]
# UART RX <- PC TX via PmodA Pin 2
set_property -dict { PACKAGE_PIN W10 IOSTANDARD LVCMOS33 } [get_ports { uart_rx }]

# LED[0] R14 — CPU running
set_property -dict { PACKAGE_PIN R14 IOSTANDARD LVCMOS33 } [get_ports { led[0] }]
# LED[1] P14 — UART TX activity
set_property -dict { PACKAGE_PIN P14 IOSTANDARD LVCMOS33 } [get_ports { led[1] }]
# LED[2] N16 — AES accelerator active
set_property -dict { PACKAGE_PIN N16 IOSTANDARD LVCMOS33 } [get_ports { led[2] }]

# Buttons (active high)
set_property -dict { PACKAGE_PIN D19 IOSTANDARD LVCMOS33 } [get_ports { btn[0] }]
set_property -dict { PACKAGE_PIN D20 IOSTANDARD LVCMOS33 } [get_ports { btn[1] }]
set_property -dict { PACKAGE_PIN L20 IOSTANDARD LVCMOS33 } [get_ports { btn[2] }]
set_property -dict { PACKAGE_PIN L19 IOSTANDARD LVCMOS33 } [get_ports { btn[3] }]
