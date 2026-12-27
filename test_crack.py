from crack import Plate, Material, geometry_factor, fatigue_life


def test_short_crack_limit():
    """Tiny crack in a wide plate: F -> 1.12 * Kt(=3)."""
    for n in (1, 2):
        assert abs(geometry_factor(Plate(10, 0.005, n), 1e-7) / 3.36 - 1) < 0.03


def test_two_cracks_more_severe():
    assert geometry_factor(Plate(cracks=2), 0.005) > geometry_factor(Plate(cracks=1), 0.005)


def test_higher_stress_shorter_life():
    p, m = Plate(), Material()
    assert fatigue_life(p, m, 0.002, 120)[0] < fatigue_life(p, m, 0.002, 80)[0]
