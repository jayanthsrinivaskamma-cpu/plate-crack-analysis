"""Crack analysis of a finite-width plate with a central hole in remote tension.
Through-thickness crack(s) at the hole edge, normal to the load. LEFM.
Units: m, MPa, MPa*sqrt(m). Material defaults are illustrative, NOT design allowables.
"""
import argparse
from dataclasses import dataclass
from math import pi, sqrt, cos


@dataclass
class Plate:
    W: float = 0.100    # full width
    R: float = 0.005    # hole radius
    cracks: int = 1     # 1 or 2 (symmetric)

    def ligament_limit(self):
        """Crack length at which a tip reaches the plate edge."""
        return self.W / 2 - self.R


@dataclass
class Material:
    Kc: float = 37.0      # fracture toughness
    Sy: float = 324.0     # yield strength
    C: float = 1.0e-10    # Paris constant, m/cycle
    m: float = 3.0        # Paris exponent


def geometry_factor(p, a):
    """F = Bowie hole factor (Grandt fit) x finite-width secant correction."""
    if p.cracks not in (1, 2):
        raise ValueError("cracks must be 1 or 2")
    if not (0 < a < p.ligament_limit()) or not (0 < p.R < p.W / 2):
        raise ValueError("invalid geometry")
    r = a / p.R
    if p.cracks == 1:
        bowie = 0.8733 / (0.3245 + r) + 0.6762
        arg = pi * (2 * p.R + a) / (2 * (p.W - a))
    else:
        bowie = 0.6865 / (0.2772 + r) + 0.9439
        arg = pi * (p.R + a) / p.W
    fw = sqrt(1 / cos(pi * p.R / p.W) / cos(arg))
    return bowie * fw


def K(p, a, stress):
    return stress * sqrt(pi * a) * geometry_factor(p, a)


def net_section_stress(p, a, stress):
    return stress * p.W / (p.W - 2 * p.R - p.cracks * a)


def residual_strength(p, mat, a):
    """Remote failure stress: the lower of fracture and net-section yield."""
    fracture = mat.Kc / (sqrt(pi * a) * geometry_factor(p, a))
    yielding = mat.Sy / net_section_stress(p, a, 1.0)
    return min(fracture, yielding)


def fatigue_life(p, mat, a0, smax, R_ratio=0.0, da=1e-5):
    """Integrate Paris law from a0 until failure. Returns (cycles, final a, history)."""
    if not 0 <= R_ratio < 1:
        raise ValueError("R_ratio must be in [0, 1)")
    a, N, history = a0, 0.0, [(0.0, a0)]
    while a + da < p.ligament_limit() and residual_strength(p, mat, a) > smax:
        dK = K(p, a + da / 2, smax * (1 - R_ratio))
        N += da / (mat.C * dK ** mat.m)
        a += da
        history.append((N, a))
    return N, a, history


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--width", type=float, default=100, help="mm")
    ap.add_argument("--radius", type=float, default=5, help="mm")
    ap.add_argument("--crack", type=float, default=2, help="initial crack, mm")
    ap.add_argument("--cracks", type=int, choices=(1, 2), default=1)
    ap.add_argument("--stress", type=float, default=100, help="max remote stress, MPa")
    ap.add_argument("--ratio", type=float, default=0.0, help="fatigue R ratio")
    ap.add_argument("--plot", action="store_true", help="save crack_growth.png")
    x = ap.parse_args()

    p, mat = Plate(x.width / 1000, x.radius / 1000, x.cracks), Material()
    a0 = x.crack / 1000
    k = K(p, a0, x.stress)
    print(f"Geometry factor F : {geometry_factor(p, a0):.3f}")
    print(f"K at max stress   : {k:.2f} MPa*sqrt(m)")
    print(f"Margin of safety  : {residual_strength(p, mat, a0) / x.stress - 1:.2f}")
    N, af, history = fatigue_life(p, mat, a0, x.stress, x.ratio)
    print(f"Critical crack    : {af * 1000:.2f} mm")
    print(f"Fatigue life      : {N:,.0f} cycles")

    if x.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.plot([h[0] for h in history], [h[1] * 1000 for h in history])
        plt.xlabel("Cycles")
        plt.ylabel("Crack length a (mm)")
        plt.grid(True)
        plt.title(f"Number of cracks: {x.cracks}")
        plt.savefig("crack_growth.png", dpi=150)


if __name__ == "__main__":
    main()
