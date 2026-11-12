from unittest.mock import MagicMock, patch

from api.game_api_client import GameAPI


def test_buscar_nome_jogo_normaliza_resposta_da_api():
    client = GameAPI()
    client.api.get = MagicMock(
        return_value=[
            {
                "gameID": "123",
                "external": "Hades",
                "cheapest": "7.49",
                "cheapestDealID": "deal-1",
            }
        ]
    )

    resultado = client.buscar_nome_jogo("Hades")

    assert resultado == {
        "game_id": "123",
        "nome": "Hades",
        "preco_atual": 7.49,
        "deal_id": "deal-1",
    }
    client.api.get.assert_called_once_with("games?title=Hades")


def test_buscar_nome_jogo_retorna_none_quando_nao_encontra_resultados():
    client = GameAPI()
    client.api.get = MagicMock(return_value=[])

    assert client.buscar_nome_jogo("Jogo inexistente") is None


def test_get_nome_loja_usa_cache_do_redis():
    client = GameAPI()
    client.api.get = MagicMock()
    cache = '[{"storeID": 1, "storeName": "Steam"}]'

    with patch("api.game_api_client.r.get", return_value=cache):
        resultado = client.get_nome_loja(1)

    assert resultado == "Steam"
    client.api.get.assert_not_called()


def test_get_nome_loja_busca_e_persiste_lojas_quando_cache_esta_vazio():
    client = GameAPI()
    client.api.get = MagicMock(
        return_value=[{"storeID": 2, "storeName": "GOG.com"}]
    )

    with patch("api.game_api_client.r.get", return_value=None), patch(
        "api.game_api_client.r.setex"
    ) as setex:
        resultado = client.get_nome_loja(2)

    assert resultado == "GOG.com"
    client.api.get.assert_called_once_with("stores")
    setex.assert_called_once()


def test_get_nome_loja_faz_fallback_para_api_se_redis_falhar():
    client = GameAPI()
    client.api.get = MagicMock(
        return_value=[{"storeID": 3, "storeName": "Epic Games"}]
    )

    with patch("api.game_api_client.r.get", side_effect=RuntimeError("Redis indisponivel")):
        resultado = client.get_nome_loja(3)

    assert resultado == "Epic Games"
    client.api.get.assert_called_once_with("stores")
