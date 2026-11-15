from unittest.mock import MagicMock, patch

with patch("psycopg2.pool.ThreadedConnectionPool", return_value=MagicMock()):
    from database.db_manager import DBManager


def test_buscar_resumo_agrega_metricas_do_monitoramento():
    connection = MagicMock()
    connection.cursor.return_value.fetchone.return_value = (
        3,
        2,
        8,
        4.99,
        "15/11/2026 17:00:00",
    )

    with patch("database.db_manager.connection_pool.getconn", return_value=connection), patch(
        "database.db_manager.connection_pool.putconn"
    ) as putconn:
        resultado = DBManager.buscar_resumo(DBManager.__new__(DBManager))

    assert resultado == {
        "total_jogos": 3,
        "jogos_com_historico": 2,
        "total_registros": 8,
        "menor_preco_registrado": 4.99,
        "ultima_verificacao": "15/11/2026 17:00:00",
    }
    putconn.assert_called_once_with(connection)
