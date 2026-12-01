from unittest.mock import Mock

import pytest

from clioraOps_cli.web_interface import WebInterface


@pytest.fixture
def web_interface_with_mocked_gradio(monkeypatch):
    web_interface = object.__new__(WebInterface)
    gradio_interface = Mock()
    create_interface = Mock(return_value=gradio_interface)
    monkeypatch.setattr(web_interface, "create_interface", create_interface)
    return web_interface, create_interface, gradio_interface


def test_launch_defaults_to_localhost_without_public_sharing(
    web_interface_with_mocked_gradio,
):
    web_interface, create_interface, gradio_interface = (
        web_interface_with_mocked_gradio
    )

    web_interface.launch()

    create_interface.assert_called_once_with()
    gradio_interface.launch.assert_called_once_with(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
    )


@pytest.mark.parametrize("share", [True, False])
def test_launch_forwards_explicit_share_value(
    web_interface_with_mocked_gradio, share
):
    web_interface, _, gradio_interface = web_interface_with_mocked_gradio

    web_interface.launch(share=share)

    gradio_interface.launch.assert_called_once_with(
        server_name="127.0.0.1",
        server_port=7860,
        share=share,
    )
