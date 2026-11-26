
import pytest
from unittest.mock import MagicMock, patch

# prevent Kivy from loading KV files during initialization - since we are only wanting to test pure logic, we mock Builder.load_file before importing the app
with patch('kivy.lang.Builder.load_file') as mock_load:
    from client_side.main import TrashTrackApp


@pytest.fixture
def mock_app():
    """mocked instance of TrashTrackApp"""
    app = TrashTrackApp()
    
    app.sm = MagicMock()
    app.main_screen = MagicMock()
    app.app_grid = MagicMock()
    
    app.sm.get_screen.return_value = app.main_screen
    app.main_screen.children = [app.app_grid]
    
    return app


#   @patch("main.GeocoderEngine")
#   def test_btn_start_location_success(mock_engine_cls, mock_app):
#       """ensure that the label correctly updates when coordinates are found"""
#       mock_engine_inst = MagicMock()
#       mock_engine_inst.get_user_lat_long.return_value = (41.878123, -87.629789)
#       mock_engine_cls.return_value = mock_engine_inst
#   
#       mock_app.btn_start()
#       expected_text = "Latitude: 41.8781\nLongitude: -87.6298"
#       assert mock_app.app_grid.ids.main_label.text == expected_text


#   @patch("main.GeocoderEngine")
#   def test_btn_start_location_unavailable(mock_engine_cls, mock_app):
#       """ensure the label correctly updates when geolocation returns None"""
#       mock_engine_inst = MagicMock()
#       mock_engine_inst.get_user_lat_long.return_value = None
#       mock_engine_cls.return_value = mock_engine_inst
#   
#       mock_app.btn_start()
#       assert mock_app.app_grid.ids.main_label.text == "Location unavailable"


@patch('client_side.main.ExitPopup')
def test_btn_exit_opens_popup(mock_exit_popup_cls, mock_app):
    """ensure that pressing the exit button triggers the ExitPopup"""
    mock_popup_instance = MagicMock()
    mock_exit_popup_cls.return_value = mock_popup_instance

    mock_app.btn_exit()
    mock_popup_instance.open.assert_called_once()


@patch('client_side.main.Popup')
def test_show_coming_soon_opens_popup(mock_popup_cls, mock_app):
    """ensure that coming soon alerts correctly spawn message popup"""
    mock_popup_instance = MagicMock()
    mock_popup_cls.return_value = mock_popup_instance

    mock_app.show_coming_soon("Analytics")
    mock_popup_instance.open.assert_called_once()


def test_btn_lowlevelrpt_navigation(mock_app):
    """ensure that low level report screen navigation updates current screen manager target."""
    mock_app.btn_lowlevelrpt()
    assert mock_app.sm.current == "low_level_rpt"


def test_btn_highlevelrpt_navigation(mock_app):
    """ensure that high level report screen navigation updates current screen manager target."""
    mock_app.btn_highlevelrpt()
    assert mock_app.sm.current == "high_level_rpt"


def test_btn_userlogin_navigation(mock_app):
    """ensure that user login screen navigation updates current screen manager target."""
    mock_app.btn_userlogin()
    assert mock_app.sm.current == "user_login"
    