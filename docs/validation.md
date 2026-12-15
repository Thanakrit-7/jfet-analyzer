# Engineering Verification & Validation (`docs/validation.md`)

## 1. ตารางผลการทดสอบ (Test Cases: J1, J3, J4, J5, J6)

| Case | Input Parameters | Expected Result (คำนวณ/ทฤษฎี) | Observed Result (ผลรันโปรแกรมจริง) | Status |
| :--- | :--- | :--- | :--- | :---: |
| **J1** | $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=0\text{ V}$ (และ $V_{GS} \le -4\text{ V}$) | ที่ $V_{GS}=0\text{ V} \rightarrow I_D = 8.0\text{ mA}$<br>ที่ $V_{GS}=-4\text{ V} \rightarrow I_D = 0.0\text{ mA}$ | อ่านค่าบนกราฟ `transfer_curve.png` ได้ $I_D = 8.0\text{ mA}$ ที่ $0\text{ V}$ และ $0.0\text{ mA}$ ที่ $-4\text{ V}$ | **PASS** |
| **J3** | $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=-2\text{ V}$ | $I_D = 8(1 - (-2)/(-4))^2 = 2.0\text{ mA}$ | จุดบนกราฟและจุด Q-point ที่ $V_{GS}=-2.0\text{ V}$ มีค่า $I_D = 2.000000\text{ mA}$ | **PASS** |
| **J4** | $V_{DD}=15\text{ V}, R_D=2\text{ k}\Omega, R_S=1\text{ k}\Omega,$<br>$I_{DSS}=8\text{ mA}, V_P=-4\text{ V}$ | $I_{DQ} = 2.0\text{ mA}, V_{GSQ} = -2.0\text{ V},$<br>$V_{DSQ} = 9.0\text{ V}$, `VALID (Saturation)` | `IDQ=2.000000 mA, VGSQ=-2.000000 V, VDSQ=9.000000 V, STATUS: VALID (Saturation)` | **PASS** |
| **J5** | $V_{DD}=6\text{ V}, R_D=2\text{ k}\Omega, R_S=1\text{ k}\Omega,$<br>$I_{DSS}=8\text{ mA}, V_P=-4\text{ V}$ | $I_{DQ} = 2.0\text{ mA}, V_{GSQ} = -2.0\text{ V},$<br>$V_{DSQ} = 0.0\text{ V} < V_{GSQ}-V_P$ (`WARNING`) | `IDQ=2.000000 mA, VGSQ=-2.000000 V, VDSQ=0.000000 V, WARNING: Outside saturation region` | **PASS** |
| **J6** | $I_{DSS}=8\text{ mA}, V_P=+4\text{ V}$ (ป้อนค่าบวกผิดเงื่อนไข) | ปฏิเสธการทำงานและแจ้ง Error (`VP < 0`) | แสดง `ValueError` แจ้งว่า N-channel JFET ต้องมีค่า $V_P < 0$ และหยุดทำงาน | **PASS** |

---

## 2. การคำนวณอ้างอิงด้วยมือ (Manual Reference Calculation)

### 2.1 กรณี Transfer Characteristic (Case J3: $V_{GS} = -2\text{ V}$)
จากสมการ Shockley:
$$I_D = I_{DSS}\left(1 - \frac{V_{GS}}{V_P}\right)^2$$
แทนค่า $I_{DSS} = 8\text{ mA}, V_P = -4\text{ V}, V_{GS} = -2\text{ V}$:
$$I_D = 8\left(1 - \frac{-2}{-4}\right)^2 = 8(1 - 0.5)^2 = 8(0.25) = 2.0\text{ mA}$$
ผลลัพธ์ตรงกับค่าที่โปรแกรมคำนวณได้ทุกประการ

### 2.2 กรณี Self-Bias Q-Point และเงื่อนไข Saturation (Case J4)
1. **ตั้งสมการ Self-Bias และสมการ Shockley:**
   - $V_{GS} = -I_D R_S = -I_D(1\text{ k}\Omega) = -I_D$ (หน่วย V เมื่อ $I_D$ เป็น mA)
   - แทนลงสมการ Shockley:
     $$I_D = 8\left(1 - \frac{-I_D}{-4}\right)^2 = 8\left(1 - \frac{I_D}{4}\right)^2 = 8\left(1 - 0.5I_D + 0.0625I_D^2\right)$$
     $$0.5I_D^2 - 5I_D + 8 = 0 \implies I_D^2 - 10I_D + 16 = 0$$
2. **เลือกรากที่ถูกต้องทางฟิสิกส์ (Physical Root Selection):**
   - แยกตัวประกอบได้ $(I_D - 2)(I_D - 8) = 0 \implies I_D = 2\text{ mA}$ หรือ $8\text{ mA}$
   - หาก $I_D = 8\text{ mA} \rightarrow V_{GS} = -8\text{ V}$ ซึ่งน้อยกว่า $V_P = -4\text{ V}$ (อยู่ในช่วง Cutoff ใช้ไม่ได้)
   - หาก $I_D = 2\text{ mA} \rightarrow V_{GS} = -2\text{ V}$ ซึ่งอยู่ในช่วง $V_P \le V_{GS} \le 0$ ($-4\text{ V} \le -2\text{ V} \le 0\text{ V}$) **จึงเลือก $I_{DQ} = 2.0\text{ mA}, V_{GSQ} = -2.0\text{ V}$**
3. **คำนวณ $V_{DSQ}$ และตรวจสอบ Saturation:**
   - $V_{DSQ} = V_{DD} - I_{DQ}(R_D + R_S) = 15 - 2.0(2 + 1) = 9.0\text{ V}$
   - เงื่อนไข Saturation: $V_{DSQ} \ge V_{GSQ} - V_P \implies 9.0\text{ V} \ge (-2.0) - (-4.0) = 2.0\text{ V}$ (**เป็นจริง** วงจรทำงานในช่วง Saturation)