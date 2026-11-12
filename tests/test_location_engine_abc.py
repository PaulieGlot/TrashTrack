from utils.location_engine import LocationEngineABC
import logging

# Testing ABC logic
class DummyLocationEngine(LocationEngineABC):
    def __init__(self, coords):
        self.coords = coords

    def get_user_lat_long(self):
        return self.coords

def test_abc_success():
    """ensure the debug method prints coordinates when it has them"""
    engine = DummyLocationEngine((41.85, -87.65))
    caplog.set_level(logging.INFO)

    engine.lat_long_test()

    assert "(41.85, -87.65)" in caplog.text


def test_abc_failure():
    """ensure the debug method prints an error message when no coordinates exist"""
    engine = DummyLocationEngine(None)
    caplog.set_level(logging.INFO)
    
    engine.lat_long_test()

    assert "Could not detect location." in caplog.text