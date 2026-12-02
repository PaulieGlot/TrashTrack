
import client_side.main

from unittest.mock import Mock, patch
from types import SimpleNamespace


#   def test_fetch_plot_success():
#       """Test that FastAPI successfully returns a graph image."""
#   
#       # Create a fake screen without initializing Kivy
#       screen = SimpleNamespace(
#           display_plot=Mock(),
#           show_plot_error=Mock()
#       )
#   
#       mock_response = Mock()
#       mock_response.content = b"fake_png_image"
#   
#       scheduled_callbacks = []
#   
#       with patch("client_side.main.requests.get", return_value=mock_response), \
#            patch(
#                "client_side.main.Clock.schedule_once",
#                side_effect=lambda callback, *args: scheduled_callbacks.append(callback)
#            ):
#   
#           client_side.main.LowLevelReportScreen.fetch_plot(screen)
#   
#           scheduled_callbacks[0](0)
#   
#           screen.display_plot.assert_called_once_with(b"fake_png_image")


def test_display_plot_success():
    """Test that the PNG image is converted and displayed."""

    screen = SimpleNamespace(
        ids=SimpleNamespace(
            graph_image=SimpleNamespace(texture=None),
            graph_status=SimpleNamespace(text="")
        )
    )

    fake_texture = object()
    fake_image = Mock()
    fake_image.texture = fake_texture

    with patch("client_side.main.CoreImage", return_value=fake_image):

        client_side.main.LowLevelReportScreen.display_plot(
            screen, b"fake_png_image"
        )

        assert screen.ids.graph_image.texture is fake_texture

        assert screen.ids.graph_status.text == (
            "Report loaded successfully!"
        )


#   def test_fetch_plot_failure():
#       """Test that the application handles a failed graph request."""
#   
#       screen = SimpleNamespace(
#           display_plot=Mock(),
#           show_plot_error=Mock()
#       )
#   
#       scheduled_callbacks = []
#   
#       with patch(
#           "client_side.main.requests.get",
#           side_effect=client_side.main.requests.RequestException("Connection failed")
#       ), patch(
#           "client_side.main.Clock.schedule_once",
#           side_effect=lambda callback, *args: scheduled_callbacks.append(callback)
#       ):
#   
#           client_side.main.LowLevelReportScreen.fetch_plot(screen)
#   
#           scheduled_callbacks[0](0)
#   
#           screen.show_plot_error.assert_called_once()
#   
#           screen.display_plot.assert_not_called()
#   