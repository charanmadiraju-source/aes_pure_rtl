# uart_test.xdc — Constraints for uart_test_top only
# Only 2 ports: clk_125 and uart_tx

set_property -dict { PACKAGE_PIN H16  IOSTANDARD LVCMOS33 } [get_ports { clk_125 }]
create_clock -period 8.000 -name sys_clk [get_ports { clk_125 }]

set_property -dict { PACKAGE_PIN V10  IOSTANDARD LVCMOS33 } [get_ports { uart_tx }]
