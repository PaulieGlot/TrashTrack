from unittest.mock import MagicMock, patch
from utils.location_engine import LocationEngineABC


# testing ABC logic
class DummyLocationEngine(LocationEngineABC):
    def __init__(self, coords):
        self.coords = coords
    def get_user_lat_long(self):
        return self.coords

def test_abc_success():
    """ensure the debug method prints coordinates when it has them"""
    engine = DummyLocationEngine((41.85, -87.65))
    
    with patch('builtins.print') as mock_print:
        engine.lat_long_test()       
        mock_print.assert_called_once_with("(41.85, -87.65)")

def test_abc_failure():
    """ensure the debug method prints an error message when no coordinates exist"""
    engine = DummyLocationEngine(None)
    
    with patch('builtins.print') as mock_print:
        engine.lat_long_test()
        mock_print.assert_called_once_with("Could not detect location.")