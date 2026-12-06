import pytest

from app.services.haversine import haversine_km


def test_same_point_is_zero():
    assert haversine_km(28.6139, 77.2090, 28.6139, 77.2090) == 0


def test_delhi_to_mumbai():
    assert haversine_km(28.6139, 77.2090, 19.0760, 72.8777) == pytest.approx(1148, abs=5)


def test_distance_is_symmetric():
    a = haversine_km(28.6139, 77.2090, 28.5355, 77.3910)
    b = haversine_km(28.5355, 77.3910, 28.6139, 77.2090)
    assert a == pytest.approx(b)
