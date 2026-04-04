import re

with open("Final_Project_Report.md", "r", encoding="utf-8") as f:
    text = f.read()

# Split into parts
parts = re.split(r'^(## .*)', text, flags=re.MULTILINE)

sections = {}
current_header = "TOP_MATTER"
sections[current_header] = parts[0]

for i in range(1, len(parts), 2):
    header = parts[i].strip()
    content = parts[i+1]
    sections[header] = content

# Build new text
new_text = ""

# 1. Top matter and Index
new_text += "# Hardware-Accelerated AES-128 SoC on PYNQ-Z2\n"
new_text += "## Final Project Report\n\n"
new_text += "**Project Type:** Custom RTL FPGA SoC  \n"
new_text += "**Target Board:** PYNQ-Z2 (XC7Z020-1CLG400C)  \n"
new_text += "**Processor:** PicoRV32 (RV32IMC)  \n"
new_text += "**Crypto Engine:** Custom AES-128 hardware accelerator  \n"
new_text += "**Bus:** AXI4-Lite (custom interconnect)\n\n---\n\n"

new_text += "## Index\n\n"
new_text += "1. [Introduction](#introduction)\n"
new_text += "   - 1.1 [Aim of the project](#aim-of-the-project)\n"
new_text += "   - 1.2 [Objective of the project](#objective-of-the-project)\n"
new_text += "2. [List of Components Used](#list-of-components-used)\n"
new_text += "3. [Circuit Diagram and Working](#circuit-diagram-and-working)\n"
new_text += "4. [Code](#code)\n"
new_text += "5. [Results](#results)\n"
new_text += "8. [Conclusion and Future scope of the project](#conclusion-and-future-scope-of-the-project)\n\n---\n\n"

# 1. Introduction
new_text += "## 1. Introduction\n"
new_text += sections["## 1. Abstract"].split("---")[0].strip() + "\n\n---\n\n"

# 1.1 Aim
new_text += "### 1.1 Aim of the project\n\n"
motivation_content = sections["## 2. Motivation and Goals"]
aim_text = motivation_content.split("### Design Goals")[0].strip()
objective_text = motivation_content.split("### Design Goals")[1].strip()

new_text += aim_text + "\n\n"
new_text += "### 1.2 Objective of the project\n\n"
new_text += objective_text.split("---")[0].strip() + "\n\n---\n\n"

# 2. Components Used
new_text += "## 2. List of Components Used\n\n"
new_text += sections["## 2.5 Project Specifications and Tools Used"].split("---")[0].strip() + "\n\n---\n\n"

# 3. Circuit Diagram
new_text += "## 3. Circuit Diagram and Working\n\n"
new_text += sections["## 3. System Architecture"].split("---")[0].strip() + "\n\n---\n\n"
# Also merge Hardware Implementation
new_text += "### 3.5 Hardware Implementation\n\n"
new_text += sections["## 4. Hardware Implementation"].split("---")[0].strip() + "\n\n---\n\n"

# 4. Code (was Code Logic)
new_text += "## 4. Code\n\n"
old_code_content = sections["## 7. Code Logic and Modules Used"].split("---")[0].strip()
# Change headers down a level or just string replace if necessary
new_text += old_code_content + "\n\n"
# Add firmware behavior here
new_text += "### 4.8 Firmware Behavior\n\n"
new_text += sections["## 5. Firmware Behavior"].split("---")[0].strip() + "\n\n---\n\n"

# 5. Results (was Verification and Results)
new_text += "## 5. Results\n\n"
res_content = sections["## 6. Verification and Results"]
res_content = res_content.replace("### 6.", "### 5.")
new_text += res_content.split("---")[0].strip() + "\n\n---\n\n"
new_text += sections["## 6. Verification and Results"].split("---")[1].strip() + "\n\n---\n\n"

# 8. Conclusion
new_text += "## 8. Conclusion and Future scope of the project\n\n"
new_text += sections["## 8. Conclusion"].split("---")[0].strip() + "\n\n---\n\n"

# Appendix A
if "## Appendix A: Report Submission Checklist" in sections:
    new_text += "## Appendix A: Report Submission Checklist\n"
    new_text += sections["## Appendix A: Report Submission Checklist"]

with open("Final_Project_Report.md", "w", encoding="utf-8") as f:
    f.write(new_text)

print("Restructured correctly!")
