from client_side.utils.location_engine import LocationEngineABC
import logging

class DummyLocationEngine(LocationEngineABC):
    """mocked LocationEngineABC."""
    def __init__(self, coords: tuple[float, float]):
        self.coords: tuple[float, float]= coords

    def get_user_lat_long(self) -> tuple[float, float]:
        return self.coords


def test_abc_success(caplog):
    """ensure debug method prints coordinates when it has them."""
    engine = DummyLocationEngine((41.85, -87.65))
    with caplog.at_level(logging.INFO):
        engine.lat_long_test()

    assert "(41.85, -87.65)" in caplog.text


def test_abc_failure(caplog):
    """ensure debug method prints an error message when no coordinates exist."""
    engine = DummyLocationEngine(None)
    with caplog.at_level(logging.INFO):
        engine.lat_long_test()

    assert "Could not detect location." in caplog.text