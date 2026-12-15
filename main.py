"""CLI entry point for JFET transfer curve + DC self-bias analysis."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from src.jfet_model import generate_transfer_curve
from src.self_bias import check_saturation, solve_self_bias_qpoint


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments.

    Inputs:
        None (reads command line).

    Output:
        argparse.Namespace with:
            - idss (float, mA)
            - vp (float, V, negative)
            - vdd (float, V)
            - rd (float, kOhm)
            - rs (float, kOhm)
    """
    parser = argparse.ArgumentParser(
        description="N-Channel JFET self-bias and transfer characteristic analyzer."
    )
    parser.add_argument("--idss", type=float, required=True, help="IDSS in mA (must be > 0)")
    parser.add_argument("--vp", type=float, required=True, help="VP in V (must be < 0)")
    parser.add_argument("--vdd", type=float, required=True, help="VDD in V (must be > 0)")
    parser.add_argument("--rd", type=float, required=True, help="RD in kOhm (must be >= 0)")
    parser.add_argument("--rs", type=float, required=True, help="RS in kOhm (must be >= 0)")
    return parser.parse_args()


def plot_transfer_curve_with_qpoint(
    vgs_values: list[float],
    id_values: list[float],
    idss_ma: float,
    vp_v: float,
    vgsq_v: float,
    idq_ma: float,
    output_path: Path,
) -> Path:
    """Plot transfer curve and mark the Q-point, then save PNG.

    Inputs:
        vgs_values: VGS curve data in V.
        id_values: ID curve data in mA.
        idss_ma: IDSS in mA.
        vp_v: VP in V.
        vgsq_v: Q-point VGS in V.
        idq_ma: Q-point ID in mA.
        output_path: output PNG path.

    Output:
        Saved output_path (Path).
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 5))
    plt.plot(
        vgs_values,
        id_values,
        color="tab:blue",
        linewidth=2,
        label=f"Transfer curve (IDSS={idss_ma} mA, VP={vp_v} V)",
    )
    plt.plot(
        vgsq_v,
        idq_ma,
        marker="o",
        color="tab:red",
        markersize=8,
        label=f"Q-point (VGSQ={vgsq_v:.3f} V, IDQ={idq_ma:.3f} mA)",
    )
    plt.title("N-Channel JFET Transfer Characteristic (Self-Bias)")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    return output_path


def main() -> None:
    """Run self-bias analysis and save transfer curve plot.

    Inputs:
        CLI args: --idss (mA), --vp (V), --vdd (V), --rd (kOhm), --rs (kOhm)

    Output:
        Prints Q-point and status/warning to terminal.
        Saves plot to outputs/transfer_curve.png.
    """
    args = parse_args()

    # Transfer curve data (also validates IDSS/VP)
    vgs_values, id_values = generate_transfer_curve(idss_ma=args.idss, vp_v=args.vp)

    # Self-bias Q-point (validates circuit params and solves physical root)
    qpoint = solve_self_bias_qpoint(
        idss_ma=args.idss,
        vp_v=args.vp,
        vdd_v=args.vdd,
        rd_kohm=args.rd,
        rs_kohm=args.rs,
    )
    is_sat, status_msg = check_saturation(qpoint["vdsq_v"], qpoint["vgsq_v"], args.vp)

    output_path = Path("outputs") / "transfer_curve.png"
    saved_path = plot_transfer_curve_with_qpoint(
        vgs_values=vgs_values,
        id_values=id_values,
        idss_ma=args.idss,
        vp_v=args.vp,
        vgsq_v=qpoint["vgsq_v"],
        idq_ma=qpoint["idq_ma"],
        output_path=output_path,
    )

    print("N-Channel JFET Self-Bias DC Analysis")
    print(f"IDSS = {args.idss} mA, VP = {args.vp} V, VDD = {args.vdd} V, RD = {args.rd} kOhm, RS = {args.rs} kOhm")
    print(f"IDQ  = {qpoint['idq_ma']:.6f} mA")
    print(f"VGSQ = {qpoint['vgsq_v']:.6f} V")
    print(f"VDSQ = {qpoint['vdsq_v']:.6f} V")
    print(status_msg)
    print(f"Plot saved to: {saved_path}")

    # Exit code remains 0 even for WARNING (result is reported, not a crash).
    # Invalid inputs / no physical root raise ValueError before this point.


if __name__ == "__main__":
    main()
