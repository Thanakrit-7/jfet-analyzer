"""JFET transfer characteristic model (N-channel, Shockley equation)."""

from __future__ import annotations


def validate_transfer_parameters(idss_ma: float, vp_v: float) -> None:
    """Validate JFET transfer parameters.

    Inputs:
        idss_ma: Drain-source saturation current IDSS in mA. Must be > 0.
        vp_v: Pinch-off voltage VP in V. Must be < 0 for N-channel JFET.

    Output:
        None. Raises ValueError with a clear message when invalid.
    """
    if idss_ma <= 0:
        raise ValueError(f"Invalid IDSS={idss_ma} mA. IDSS must be > 0 mA.")
    if vp_v >= 0:
        raise ValueError(
            f"Invalid VP={vp_v} V. VP must be < 0 V for an N-channel JFET."
        )


def shockley_id(vgs_v: float, idss_ma: float, vp_v: float) -> float:
    """Calculate drain current ID using the Shockley equation.

    Inputs:
        vgs_v: Gate-source voltage VGS in V.
        idss_ma: Drain-source saturation current IDSS in mA.
        vp_v: Pinch-off voltage VP in V (negative for N-channel).

    Output:
        id_ma: Drain current ID in mA.
            - Uses ID = IDSS * (1 - VGS/VP)^2 for VP <= VGS <= 0
            - Returns 0.0 when VGS <= VP (cutoff)
    """
    validate_transfer_parameters(idss_ma, vp_v)

    if vgs_v <= vp_v:
        return 0.0

    # Valid Shockley region: VP < VGS <= 0 (also handles VGS slightly above 0 safely by formula)
    id_ma = idss_ma * (1 - (vgs_v / vp_v)) ** 2
    return float(id_ma)


def generate_transfer_curve(
    idss_ma: float, vp_v: float, points: int = 200
) -> tuple[list[float], list[float]]:
    """Generate transfer-curve data for VP <= VGS <= 0.

    Inputs:
        idss_ma: Drain-source saturation current IDSS in mA.
        vp_v: Pinch-off voltage VP in V (negative).
        points: Number of points in the curve (must be >= 2).

    Output:
        (vgs_values, id_values): Two lists of equal length.
            - vgs_values: VGS points in V from VP to 0.
            - id_values: corresponding ID points in mA.
    """
    validate_transfer_parameters(idss_ma, vp_v)
    if points < 2:
        raise ValueError("points must be >= 2.")

    vgs_values: list[float] = []
    id_values: list[float] = []
    step = (0 - vp_v) / (points - 1)  # vp_v is negative, so step is positive

    for i in range(points):
        vgs = vp_v + i * step
        # Avoid floating-point drift at the end point.
        if i == points - 1:
            vgs = 0.0
        id_ma = shockley_id(vgs, idss_ma, vp_v)
        vgs_values.append(vgs)
        id_values.append(id_ma)

    return vgs_values, id_values
