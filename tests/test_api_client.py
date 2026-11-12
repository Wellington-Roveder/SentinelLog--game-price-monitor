from unittest.mock import MagicMock, patch

import requests

from api.client import APIClient


def test_get_envia_url_completa_e_retorna_json():
    response = MagicMock()
    response.json.return_value = {"status": "ok"}
    client = APIClient("https://example.test/api")
    client.session.get = MagicMock(return_value=response)

    resultado = client.get("games?title=Hades")

    assert resultado == {"status": "ok"}
    client.session.get.assert_called_once_with(
        "https://example.test/api/games?title=Hades", timeout=10
    )
    response.raise_for_status.assert_called_once_with()


def test_get_reexecuta_requisicao_apos_erro_temporario():
    response = MagicMock()
    response.json.return_value = [{"gameID": "1"}]
    client = APIClient("https://example.test")
    client.session.get = MagicMock(
        side_effect=[requests.ConnectionError("indisponivel"), response]
    )

    with patch("api.client.time.sleep") as sleep:
        resultado = client.get("games")

    assert resultado == [{"gameID": "1"}]
    assert client.session.get.call_count == 2
    sleep.assert_called_once_with(2)


def test_get_preserva_erro_http_fora_da_lista_de_retry():
    response = MagicMock()
    response.raise_for_status.side_effect = requests.HTTPError(
        response=MagicMock(status_code=404)
    )
    client = APIClient("https://example.test")
    client.session.get = MagicMock(return_value=response)

    with patch("api.client.time.sleep") as sleep:
        try:
            client.get("missing")
        except requests.HTTPError:
            pass
        else:
            raise AssertionError("A APIClient deveria propagar o HTTPError")

    client.session.get.assert_called_once()
    sleep.assert_not_called()
