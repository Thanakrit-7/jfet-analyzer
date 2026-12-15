# N-Channel JFET Transfer & Self-Bias Analyzer (`jfet-analyzer`)

โปรเจกต์รายวิชา **ENG29 2121 Computer Programming for Electrical Engineers (Lab 05)**
โปรแกรมภาษา Python แบบ CLI สำหรับจำลองกราฟ Transfer Characteristic ($I_D$–$V_{GS}$) และคำนวณจุดทำงาน DC Q-point ของวงจร N-channel JFET แบบ Self-Bias ตามแบบจำลอง Shockley พร้อมตรวจสอบเงื่อนไข Saturation อัตโนมัติ

## โครงสร้างโปรเจกต์ (Project Structure)
```text
jfet-analyzer/
├── README.md                 # คู่มือการติดตั้งและรันโปรแกรม
├── main.py                   # จุดเริ่มต้นโปรแกรม CLI และสร้างกราฟ
├── src/
│   ├── jfet_model.py         # แบบจำลอง Shockley Transfer Characteristic
│   └── self_bias.py          # ตัวคำนวณ Self-Bias Q-point และตรวจ Saturation
├── tests/                    # ชุดทดสอบอัตโนมัติ (Unit Tests)
├── docs/
│   ├── ideas.md              # แนวคิดเริ่มต้นก่อนใช้ AI และผล AI Review
│   ├── design.md             # Requirements, I/O Contract และ Data Flow Diagram
│   └── validation.md         # ตารางเทียบผลรันจริงกับสมการคำนวณมือ
└── outputs/
    └── transfer_curve.png    # กราฟ Transfer Curve พร้อมมาร์กจุด Q-point