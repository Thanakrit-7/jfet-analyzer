# Design Specification: JFET Analyzer (`jfet-analyzer`)

## 1. Problem Statement
นักศึกษาวิศวกรรมไฟฟ้าต้องการเครื่องมือแบบ CLI เพื่อวิเคราะห์วงจร N-channel JFET Self-Bias แบบ DC โดยสามารถคำนวณจุดทำงาน (Q-point) พล็อตกราฟ Transfer Characteristic ($I_D$–$V_{GS}$) และตรวจสอบความถูกต้องของหน่วยรวมถึงเงื่อนไข Saturation ตามแบบจำลอง Shockley ได้อย่างแม่นยำ เพื่อลดความผิดพลาดจากการแก้สมการกำลังสองด้วยมือ

## 2. Functional Requirements (FR)
- **FR-01 (Input & Validation):** รับค่าพารามิเตอร์ผ่าน CLI (`--idss`, `--vp`, `--vdd`, `--rd`, `--rs`) และตรวจสอบความถูกต้องของค่า ($I_{DSS} > 0, V_P < 0, V_{DD} > 0, R_D \ge 0, R_S \ge 0$) หากไม่ถูกต้องให้แจ้ง Error และหยุดการทำงานทันที
- **FR-02 (Transfer Characteristic Model):** คำนวณกระแส $I_D$ ตามสมการ Shockley $I_D = I_{DSS}(1 - V_{GS}/V_P)^2$ ในช่วง $V_P \le V_{GS} \le 0$ (โดยให้ $I_D = 0$ เมื่อ $V_{GS} \le V_P$) และสร้างชุดข้อมูลสำหรับพล็อตกราฟ
- **FR-03 (Self-Bias Q-Point Solver):** แก้สมการร่วมระหว่างสมการ Shockley และสมการ Self-Bias ($V_{GS} = -I_D R_S$) เพื่อหาจุดทำงาน $I_{DQ}, V_{GSQ}, V_{DSQ}$ โดยเลือกเฉพาะรากที่อยู่ในช่วงทางฟิสิกส์ $V_P \le V_{GS} \le 0$
- **FR-04 (Operating Region Check & Output):** ตรวจสอบเงื่อนไข Saturation ($V_{DS} \ge V_{GS} - V_P$) แสดงค่า Q-point พร้อมหน่วยบน Terminal และบันทึกกราฟ $I_D$–$V_{GS}$ พร้อมจุด Q-point ลงไฟล์ `outputs/transfer_curve.png` (หากไม่เข้าเงื่อนไข Saturation ให้แสดงข้อความ `WARNING` ชัดเจน)

## 3. Non-Functional Requirements (NFR)
- **NFR-01 (Unit Consistency):** ใช้ระบบหน่วย mA, kΩ และ V สอดคล้องกันทั้งระบบ (mA × kΩ = V) และแสดงหน่วยกำกับทั้งบนหน้าจอ Terminal และแกนของกราฟ
- **NFR-02 (Reliability & Error Handling):** โปรแกรมต้องไม่เกิด Runtime Crash เมื่อผู้ใช้ป้อนค่าผิดขอบเขตหรือวงจรอยู่นอกช่วง Saturation และต้องสร้างโฟลเดอร์ `outputs/` อัตโนมัติหากยังไม่มี

## 4. Input / Output Contract
- **Inputs (CLI Arguments):**
  - `--idss` (float, mA): กระแสอิ่มตัวเมื่อ $V_{GS}=0$, เงื่อนไข `IDSS > 0`
  - `--vp` (float, V): แรงดัน Pinch-off, เงื่อนไข `VP < 0`
  - `--vdd` (float, V): แรงดันแหล่งจ่ายไฟ DC, เงื่อนไข `VDD > 0`
  - `--rd` (float, kΩ): ความต้านทานขา Drain, เงื่อนไข `RD >= 0`
  - `--rs` (float, kΩ): ความต้านทานขา Source, เงื่อนไข `RS >= 0`
- **Outputs:**
  - **Terminal:** ค่า $I_{DQ}$ (mA), $V_{GSQ}$ (V), $V_{DSQ}$ (V) และสถานะ (`STATUS: VALID (Saturation)` หรือ `WARNING: Outside Saturation Region`)
  - **File:** กราฟ `outputs/transfer_curve.png` แสดงเส้น $I_D$ (mA) vs $V_{GS}$ (V) และจุดทำงาน Q-point

## 5. Acceptance Criteria (เกณฑ์การตรวจรับ)
- **AC-01:** เมื่อป้อน $I_{DSS} = 8\text{ mA}, V_P = -4\text{ V}$ ที่ $V_{GS} = 0\text{ V}$ สมการ Transfer ต้องได้ $I_D = 8.0\text{ mA}$ และที่ $V_{GS} \le -4\text{ V}$ ต้องได้ $I_D = 0.0\text{ mA}$
- **AC-02:** เมื่อป้อน $V_{DD} = 15\text{ V}, R_D = 2\text{ k}\Omega, R_S = 1\text{ k}\Omega, I_{DSS} = 8\text{ mA}, V_P = -4\text{ V}$ โปรแกรมต้องได้ $I_{DQ} \approx 2.0\text{ mA}, V_{GSQ} \approx -2.0\text{ V}, V_{DSQ} \approx 9.0\text{ V}$ และสถานะ `VALID (Saturation)`
- **AC-03:** เมื่อลด $V_{DD}$ เหลือ $6\text{ V}$ (ค่าอื่นเหมือน AC-02) โปรแกรมต้องคำนวณค่า Q-point ได้พร้อมแสดงข้อความ `WARNING` เนื่องจาก $V_{DSQ} = 0\text{ V} < V_{GSQ} - V_P$
- **AC-04:** เมื่อป้อน $V_P \ge 0$ (เช่น `4` หรือ `0`) หรือค่า $R$ ติดลบ โปรแกรมต้องปฏิเสธการทำงาน แสดงข้อความ Error และไม่สร้างผลลัพธ์ที่ผิดพลาด

## 6. Out-of-Scope
- ไม่รองรับ P-channel JFET และ MOSFET
- ไม่วิเคราะห์สัญญาณไฟสลับ (AC Small-Signal Analysis)
- ไม่ทำ Web Application, GUI หรือเชื่อมต่อกับ ngspice

## 7. Architecture & Data Flow Diagram

```mermaid
flowchart LR
    A["Input<br/>CLI args: --idss, --vp, --vdd, --rd, --rs"] --> B["Validation<br/>FR-01: IDSS>0, VP<0, VDD>0, RD>=0, RS>=0"]
    B -- invalid --> E["Error message + stop"]
    B -- valid params --> C["Transfer Model<br/>FR-02: Shockley ID-VGS (VP <= VGS <= 0)"]
    B -- valid params --> D["Self-Bias Solver<br/>FR-03: VGS = -ID*RS, select physical root"]
    C -- curve data --> F["Plot<br/>Transfer curve + Q-point marker<br/>axes/units/legend"]
    D -- Q-point --> F
    D -- IDQ, VGSQ, VDSQ --> G{"Region Check<br/>VDS >= VGS - VP ?"}
    G -- no --> H["Warning<br/>WARNING: Outside Saturation Region"]
    G -- yes --> I["Terminal Output<br/>Q-point + STATUS: VALID (Saturation)"]
    H --> I
    F --> J["File Output<br/>outputs/transfer_curve.png"]