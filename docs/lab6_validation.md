# Lab 06 Engineering Verification & Validation (`docs/lab6_validation.md`)

## 1. ตารางครอบคลุมวงจรไบอัสทั้ง 9 กรณี (EE01–EE09)

| รหัส | ชนิด FET | รูปแบบวงจร | พารามิเตอร์ที่ใช้ทดสอบ (หน่วย V, kΩ, mA, mA/V²) | ผลลัพธ์ / สถานะที่ตรวจสอบ |
| :--- | :--- | :--- | :--- | :--- |
| **EE01** | JFET | Fixed Bias | $V_{DD}=15, R_D=2, R_S=0, I_{DSS}=8, V_P=-4, V_G=-2$ | $I_{DQ}=2.00\text{ mA}, V_{GSQ}=-2.00\text{ V}, V_{DSQ}=11.00\text{ V}$ (VALID - Saturation) |
| **EE02** | JFET | Self-Bias | $V_{DD}=15, R_D=2, R_S=1, I_{DSS}=8, V_P=-4$ | $I_{DQ}=2.00\text{ mA}, V_{GSQ}=-2.00\text{ V}, V_{DSQ}=9.00\text{ V}$ (VALID - Saturation) |
| **EE03** | JFET | Voltage-Divider | $V_{DD}=15, R_D=1, R_S=1, I_{DSS}=8, V_P=-4, R_1=400, R_2=100$ | $V_G=3.00\text{ V}$, คำนวณจุดตัดกับ Shockley ได้รากทางฟิสิกส์ที่ $V_P \le V_{GSQ} \le 0$ |
| **EE04** | d-MOSFET | Fixed Bias | $V_{DD}=15, R_D=0.5, R_S=0, I_{DSS}=8, V_P=-4, V_G=+1$ | $I_{DQ}=12.50\text{ mA}, V_{GSQ}=+1.00\text{ V}, V_{DSQ}=8.75\text{ V}$ (Enhancement mode, VALID) |
| **EE05** | d-MOSFET | Self-Bias | $V_{DD}=15, R_D=2, R_S=1, I_{DSS}=8, V_P=-4$ | $I_{DQ}=2.00\text{ mA}, V_{GSQ}=-2.00\text{ V}, V_{DSQ}=9.00\text{ V}$ (Depletion mode, VALID) |
| **EE06** | d-MOSFET | Voltage-Divider | $V_{DD}=15, R_D=0.5, R_S=0.2, I_{DSS}=8, V_P=-4, R_1=400, R_2=100$ | $V_G=3.00\text{ V}$, คำนวณ $V_{GSQ}=V_G-I_D R_S$ และตรวจเงื่อนไข Saturation |
| **EE07** | e-MOSFET | Fixed Bias | $V_{DD}=15, R_D=2, R_S=0, V_T=2, K=1, V_G=+4$ | $I_{DQ}=4.00\text{ mA}, V_{GSQ}=4.00\text{ V}, V_{DSQ}=7.00\text{ V}$ (VALID - Saturation) |
| **EE08** | e-MOSFET | Voltage-Divider | $V_{DD}=15, R_D=2, R_S=0.5, V_T=2, K=0.5, R_1=200, R_2=100$ | $V_G=5.00\text{ V}$, แก้สมการร่วมกับ $V_{GS}=5-0.5I_D$ เลือกรากที่ $V_{GSQ} > V_T$ |
| **EE09** | e-MOSFET | Drain Feedback | $V_{DD}=12, R_D=2, R_S=0, V_T=2, K=1$ | $V_{GS}=V_D=12-2I_D$, จุดตัดได้ค่า $I_{DQ}, V_{GSQ}=V_{DSQ}$ สอดคล้องกัน |

---

## 2. การตรวจสมการอ้างอิงด้วยมือ (อย่างน้อย 3 ชนิด: JFET, d-MOSFET, e-MOSFET)

### 2.1 JFET Self-Bias (EE02)
- **สมการ:** $V_{GS} = -I_D R_S = -I_D(1) = -I_D$ และ $I_D = 8(1 - V_{GS}/(-4))^2$
- **แก้สมการ:** $I_D = 8(1 - I_D/4)^2 \implies I_D^2 - 10I_D + 16 = 0 \implies I_D = 2\text{ mA}$ หรือ $8\text{ mA}$
- **เลือกราก:** ที่ $I_D=8\text{ mA}, V_{GS}=-8\text{ V} < V_P$ (Cutoff ใช้ไม่ได้) จึงเลือก **$I_{DQ} = 2.0\text{ mA}, V_{GSQ} = -2.0\text{ V}$**
- **Node Voltages & Region:** $V_G = 0\text{ V}, V_S = 2.0\text{ V}, V_D = 15 - 2(2) = 11.0\text{ V}, V_{DSQ} = 9.0\text{ V}$
- เช็ก Saturation: $V_{DSQ} = 9.0\text{ V} \ge V_{GSQ} - V_P = (-2) - (-4) = 2.0\text{ V}$ (**VALID**)

### 2.2 d-MOSFET Fixed Bias (EE04 — $V_G = +1\text{ V}$)
- **สมการ:** $V_{GSQ} = V_G = +1.0\text{ V}$
- **กระแส Drain:** $I_{DQ} = I_{DSS}(1 - V_{GSQ}/V_P)^2 = 8(1 - 1/(-4))^2 = 8(1.25)^2 = \mathbf{12.5\text{ mA}}$
- **Node Voltages & Region:** $V_S = 0\text{ V}, V_D = V_{DSQ} = 15 - 12.5(0.5) = \mathbf{8.75\text{ V}}$
- เช็ก Saturation: $V_{DSQ} = 8.75\text{ V} \ge V_{GSQ} - V_P = 1 - (-4) = 5.0\text{ V}$ (**VALID**)

### 2.3 e-MOSFET Fixed Bias (EE07 — $V_G = +4\text{ V}$)
- **สมการ:** $V_{GSQ} = V_G = +4.0\text{ V}$ (สูงกว่า $V_T = 2\text{ V}$ จึงนำกระแส)
- **กระแส Drain:** $I_{DQ} = K(V_{GSQ} - V_T)^2 = 1(4 - 2)^2 = \mathbf{4.0\text{ mA}}$
- **Node Voltages & Region:** $V_S = 0\text{ V}, V_D = V_{DSQ} = 15 - 4(2) = \mathbf{7.0\text{ V}}$
- เช็ก Saturation: $V_{DSQ} = 7.0\text{ V} \ge V_{GSQ} - V_T = 4 - 2 = 2.0\text{ V}$ (**VALID**)

---

## 3. การทดสอบความไว (Sensitivity) และข้อจำกัดโมเดล (Cutoff / Warning)
1. **กรณี Cutoff (EE07):** เมื่อลด $V_G$ จาก $+4\text{ V}$ ลงต่ำกว่า $V_T$ (เช่น $V_G = +1\text{ V} < 2\text{ V}$) ระบบรายงานสถานะ **`CUTOFF`** และกำหนดให้ $I_{DQ} = 0\text{ mA}, V_{DSQ} = V_{DD} = 15\text{ V}$
2. **กรณี Operating Region ไม่ผ่าน (EE02):** เมื่อลด $V_{DD}$ จาก $15\text{ V}$ เหลือ $6\text{ V}$ จะได้ $V_{DSQ} = 6 - 2(2+1) = 0\text{ V}$ ซึ่งน้อยกว่า $V_{GSQ} - V_P = 2\text{ V}$ ระบบจะขึ้น **`WARNING: Outside saturation region`** และไม่ยืนยันผลว่าเป็น Q-point ที่ใช้งานได้ในโหมด Saturation

---

## 4. คำตอบสรุปการเรียนรู้ (5 ข้อตามใบงาน)

1. **จุดตัด Transfer Characteristic กับ Bias Line ให้ผลทางวิศวกรรมอะไร?**
   - ให้ **จุดทำงาน DC (Q-point: $V_{GSQ}, I_{DQ}$)** ซึ่งเป็นจุดเดียวที่สอดคล้องกับทั้งคุณสมบัติทางฟิสิกส์ของตัวอุปกรณ์ (สมการ Shockley หรือ Square-law) และเงื่อนไขทางวงจรไบอัสภายนอกพร้อมกัน
2. **เหตุใด e-MOSFET ต้องพิจารณา $V_T$ และวงจร Gate Bias ต่างจาก JFET?**
   - เพราะ e-MOSFET เป็นอุปกรณ์แบบ Normally-Off ที่ไม่มีแชนเนลในตัว จึงต้องป้อนแรงดัน $V_{GS} > V_T$ (ค่าบวกสำหรับ N-channel) เพื่อสร้างแชนเนลให้เริ่มนำกระแส ต่างจาก JFET ที่เป็น Normally-On และทำงานด้วย $V_{GS} \le 0$
3. **การเปลี่ยน $R_S$ ส่งผลต่อเส้น Bias และ Q อย่างไร?**
   - ความชันของเส้น Bias Line บนกราฟ $I_D$–$V_{GS}$ คือ $-1/R_S$ ดังนั้นเมื่อ **เพิ่ม $R_S$** เส้น Bias จะเอนราบลง ทำให้ $V_{GSQ}$ ติดลบมากขึ้น (หรือลดลง) และกระแส $I_{DQ}$ ลดลง ในทางกลับกันหากลด $R_S$ เส้นจะชันขึ้นและ $I_{DQ}$ จะสูงขึ้น
4. **Feedback Bias และ Self-Bias ต่างกันอย่างไรในการกำหนด $V_{GS}$?**
   - **Self-Bias** ใช้ตัวต้านทานที่ขา Source ($R_S$) โดยต่อ Gate ลงกราวด์ ทำให้ $V_{GS} = -I_D R_S$ (แรงดัน $V_{GS}$ ติดลบ เหมาะกับ JFET/d-MOSFET) ส่วน **Drain-to-Gate Feedback Bias** ต่อ Gate เชื่อมกับ Drain ผ่าน $R_G$ ทำให้ $V_{GS} = V_D = V_{DD} - I_D R_D$ (ให้ $V_{GS}$ เป็นบวก เหมาะกับ e-MOSFET)
5. **เพราะเหตุใดผล Q จากสมการเดียวอาจไม่ใช่ Q ที่ใช้งานได้จริง?**
   - เพราะสมการกำลังสองให้รากทางคณิตศาสตร์ 2 ค่า ซึ่งอาจมีรากที่อยู่นอกช่วงทางฟิสิกส์ (เช่น $V_{GS} < V_P$ หรือ $V_{GS} < V_T$ ซึ่งเป็น Cutoff) และแม้จะอยู่ในช่วงนำกระแส หาก $V_{DS}$ ต่ำกว่าเงื่อนไข Saturation ($V_{DS} < V_{GS}-V_P$ หรือ $V_{GS}-V_T$) อุปกรณ์จะเข้าสู่ช่วง Triode/Ohmic ทำให้สมการที่ใช้คำนวณไม่ถูกต้องอีกต่อไป