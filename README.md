# Cracked single-hole plate (LEFM)

Finite-width plate, central hole, one or two through cracks, remote tension.

## Model
- Stress intensity: K = S * sqrt(pi*a) * F
- F = Bowie solution (Grandt curve fit) x secant width correction
  - one crack: 0.8733/(0.3245 + a/R) + 0.6762
  - two cracks: 0.6865/(0.2772 + a/R) + 0.9439
- Failure: lower of K = Kc and net-section yield
- Growth: Paris law da/dN = C * (dK)^m

`a` is measured from the hole edge; `W` is the full width.

## Run
    pip install -r requirements.txt
    python crack.py --width 100 --radius 5 --crack 2 --stress 100 --plot
    python -m pytest

## Limitations
- Material constants are placeholders. Replace with data for your alloy, temper, thickness and R ratio.
- No plasticity correction, threshold, retardation, corner/part-through cracks, pin loading or bypass load.
- Secant width correction is approximate; check large crack or hole-to-width ratios against FEM or handbook data.
- After one ligament fails, continued growth is not modelled.
- Educational use only, not for certification.

## Example result

![Crack growth](crack_growth.png)

One 2 mm crack, 100 MPa, placeholder material data.
