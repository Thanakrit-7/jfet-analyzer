"""DC self-bias analysis for N-channel JFET (Shockley model)."""

from __future__ import annotations

import math

from src.jfet_model import shockley_id, validate_transfer_parameters


def validate_circuit_parameters(vdd_v: float, rd_kohm: float, rs_kohm: float) -> None:
    """Validate DC self-bias circuit parameters.

    Inputs:
        vdd_v: Supply voltage VDD in V. Must be > 0.
        rd_kohm: Drain resistor RD in kOhm. Must be >= 0.
        rs_kohm: Source resistor RS in kOhm. Must be >= 0.

    Output:
        None. Raises ValueError with a clear message when invalid.
    """
    if vdd_v <= 0:
        raise ValueError(f"Invalid VDD={vdd_v} V. VDD must be > 0 V.")
    if rd_kohm < 0:
        raise ValueError(f"Invalid RD={rd_kohm} kOhm. RD must be >= 0 kOhm.")
    if rs_kohm < 0:
        raise ValueError(f"Invalid RS={rs_kohm} kOhm. RS must be >= 0 kOhm.")


def solve_self_bias_qpoint(
    idss_ma: float, vp_v: float, vdd_v: float, rd_kohm: float, rs_kohm: float
) -> dict[str, float]:
    """Solve N-channel JFET self-bias Q-point.

    Circuit assumptions:
        - Gate is grounded and IG ≈ 0, so VGS = -ID * RS.
        - Units: mA * kOhm = V.

    Equations:
        Shockley: ID = IDSS * (1 - VGS/VP)^2 (valid for VP <= VGS <= 0)
        Self-bias: VGS = -ID * RS
        KVL: VDS = VDD - ID * (RD + RS)

    Inputs:
        idss_ma: IDSS in mA (> 0).
        vp_v: VP in V (< 0 for N-channel).
        vdd_v: VDD in V (> 0).
        rd_kohm: RD in kOhm (>= 0).
        rs_kohm: RS in kOhm (>= 0).

    Output:
        dict with keys:
            - "idq_ma": drain current IDQ in mA
            - "vgsq_v": gate-source voltage VGSQ in V
            - "vdsq_v": drain-source voltage VDSQ in V

    Raises:
        ValueError if parameters are invalid or no physically valid root exists.
    """
    validate_transfer_parameters(idss_ma, vp_v)
    validate_circuit_parameters(vdd_v, rd_kohm, rs_kohm)

    # Quadratic in VGS from:
    # VGS = -RS*IDSS*(1 - VGS/VP)^2
    # => (RS*IDSS/VP^2)*VGS^2 + (1 - 2*RS*IDSS/VP)*VGS + RS*IDSS = 0
    a = (rs_kohm * idss_ma) / (vp_v**2)
    b = 1 - (2 * rs_kohm * idss_ma / vp_v)
    c = rs_kohm * idss_ma

    roots: list[float] = []
    if abs(a) < 1e-12:
        # Linear case (e.g., RS = 0): b*VGS + c = 0
        if abs(b) < 1e-12:
            raise ValueError("No valid self-bias solution (degenerate equation).")
        roots = [-c / b]
    else:
        discriminant = b**2 - 4 * a * c
        if discriminant < 0:
            raise ValueError(
                "No real self-bias root exists. Check IDSS, VP, and RS values."
            )
        sqrt_disc = math.sqrt(discriminant)
        roots = [(-b + sqrt_disc) / (2 * a), (-b - sqrt_disc) / (2 * a)]

    # Select physically valid root: VP <= VGS <= 0
    eps = 1e-9
    valid_roots = [r for r in roots if (vp_v - eps) <= r <= (0 + eps)]
    if not valid_roots:
        raise ValueError(
            f"No physically valid self-bias root found in range VP <= VGS <= 0. "
            f"Candidate roots: {[round(r, 6) for r in roots]}"
        )

    # If multiple valid roots (rare), choose the one closest to 0V (least negative),
    # which is the normal operating root for self-bias.
    vgsq_v = max(valid_roots)
    vgsq_v = min(0.0, max(vp_v, vgsq_v))  # clamp tiny floating-point drift

    # Use Shockley equation for IDQ (consistent with transfer model / cutoff rule)
    idq_ma = shockley_id(vgsq_v, idss_ma, vp_v)

    # Also consistent with VGS = -ID*RS (mA*kOhm = V); small numeric drift is possible.
    # Keep IDQ from Shockley and report VDS from circuit KVL.
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)

    return {
        "idq_ma": float(idq_ma),
        "vgsq_v": float(vgsq_v),
        "vdsq_v": float(vdsq_v),
    }


def check_saturation(vdsq_v: float, vgsq_v: float, vp_v: float) -> tuple[bool, str]:
    """Check JFET saturation condition.

    Inputs:
        vdsq_v: Drain-source voltage VDSQ in V.
        vgsq_v: Gate-source voltage VGSQ in V.
        vp_v: Pinch-off voltage VP in V (negative).

    Output:
        (is_saturation, message):
            - is_saturation: True when VDS >= VGS - VP and VDS >= 0.
            - message: status or WARNING message.
    """
    saturation_limit_v = vgsq_v - vp_v  # VGS - VP (positive when in normal range)
    if vdsq_v < 0:
        return (
            False,
            "WARNING: VDSQ is negative; circuit is outside valid operating region.",
        )
    if vdsq_v < saturation_limit_v:
        return (
            False,
            (
                "WARNING: Outside saturation region "
                f"(VDSQ={vdsq_v:.3f} V < VGSQ-VP={saturation_limit_v:.3f} V)."
            ),
        )
    return (True, "STATUS: VALID (Saturation)")
