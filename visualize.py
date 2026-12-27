"""Animate crack growth: plate drawn to scale plus the growth curve."""
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle, Rectangle
from crack import Plate, Material, K, fatigue_life

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--width", type=float, default=100, help="mm")
ap.add_argument("--radius", type=float, default=5, help="mm")
ap.add_argument("--crack", type=float, default=2, help="initial crack, mm")
ap.add_argument("--cracks", type=int, choices=(1, 2), default=1)
ap.add_argument("--stress", type=float, default=100, help="MPa")
ap.add_argument("--ratio", type=float, default=0.0)
x = ap.parse_args()

p, mat = Plate(x.width / 1000, x.radius / 1000, x.cracks), Material()
_, _, history = fatigue_life(p, mat, x.crack / 1000, x.stress, x.ratio)
N = [h[0] for h in history]
a = [h[1] * 1000 for h in history]
W, R = x.width, x.radius

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 5))
left.add_patch(Rectangle((-W / 2, -W / 2), W, W, fc="#cfd8dc", ec="black"))
left.add_patch(Circle((0, 0), R, fc="white", ec="black"))
for dx in (-0.3 * W, 0, 0.3 * W):
    for sign in (1, -1):
        left.annotate("", xy=(dx, sign * 0.68 * W), xytext=(dx, sign * 0.52 * W),
                      arrowprops=dict(arrowstyle="->", color="blue"))
left.set_xlim(-0.55 * W, 0.55 * W)
left.set_ylim(-0.72 * W, 0.72 * W)
left.set_aspect("equal")
left.set_xlabel("mm")
cracks = [left.plot([], [], color="red", lw=2.5)[0] for _ in range(x.cracks)]

right.plot(N, a, color="lightgray")
line, = right.plot([], [], color="red")
dot, = right.plot([], [], "ro")
right.set_xlabel("Cycles")
right.set_ylabel("Crack length a (mm)")
right.grid(True)


def update(i):
    for side, c in zip((1, -1), cracks):
        c.set_data([side * R, side * (R + a[i])], [0, 0])
    line.set_data(N[:i + 1], a[:i + 1])
    dot.set_data([N[i]], [a[i]])
    k = K(p, a[i] / 1000, x.stress)
    left.set_title(f"a = {a[i]:.1f} mm,  K = {k:.1f} MPa√m")
    right.set_title(f"{N[i]:,.0f} cycles")


# frames evenly spaced in cycles, holding the last one
frames, j = [], 0
for step in range(60):
    while j < len(N) - 1 and N[j] < N[-1] * step / 59:
        j += 1
    frames.append(j)
frames += [len(N) - 1] * 10

update(0)
fig.tight_layout()
FuncAnimation(fig, update, frames=frames).save("crack_growth.gif", writer=PillowWriter(fps=12))
update(len(N) - 1)
fig.savefig("preview.png", dpi=100)
print("Saved crack_growth.gif")
