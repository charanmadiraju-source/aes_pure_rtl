# build_vivado.tcl - Automates custom RTL Vivado project creation
set project_name "soc_aes_custom_rtl"
set project_dir "./vivado_proj"
set part_name "xc7z020clg400-1"

# Create project
create_project -force $project_name $project_dir -part $part_name
# Alternatively, set the board part:
# set_property board_part tul.com.tw:pynq-z2:part0:1.0 [current_project]

# Add source files
add_files -norecurse {
    ./rtl/aes_sbox.v
    ./rtl/aes_inv_sbox.v
    ./rtl/aes_mixcol.v
    ./rtl/aes_inv_mixcol.v
    ./rtl/aes_key_expand.v
    ./rtl/aes_enc_round.v
    ./rtl/aes_dec_round.v
    ./rtl/aes_core.v
    ./rtl/aes_axi4lite_wrapper.v
    ./rtl/uart_tx.v
    ./rtl/uart_rx.v
    ./rtl/uart_axi4lite_wrapper.v
    ./rtl/picorv32.v
    ./rtl/bram_mem.v
    ./rtl/axi_intercon.v
    ./rtl/reset_controller.v
    ./rtl/soc_top.v
}

# Set top module
set_property top soc_top [current_fileset]

# Add constraint file
add_files -fileset constrs_1 -norecurse ./constraints/soc.xdc

# Add firmware memory initialization file
add_files -norecurse ./mem/firmware.hex
set_property file_type "Data Files" [get_files ./mem/firmware.hex]

# Add simulation testbench
add_files -fileset sim_1 -norecurse ./sim/tb_soc_top.v
set_property top tb_soc_top [get_filesets sim_1]

# Optional: Synthesis & Implementation (uncomment to run automatically)
# launch_runs synth_1 -jobs 4
# wait_on_run synth_1
# launch_runs impl_1 -jobs 4
# wait_on_run impl_1
# launch_runs impl_1 -to_step write_bitstream -jobs 4
# wait_on_run impl_1

puts "Vivado project configured successfully in $project_dir"
