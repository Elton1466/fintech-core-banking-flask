from decimal import Decimal
from unittest.mock import MagicMock, patch
import pytest

from src.app import create_app, format_currency
from src.app.data_classes.pix import PIX
from src.app.data_classes.ted import TED
from src.app.routes.conta_routes import converter_valor
from src.app.services import (
    chave_pix_services,
    cliente_services,
    pix_services,
    ted_services,
)


@pytest.fixture
def app():
    return create_app({"TESTING": True, "SECRET_KEY": "test-secret-key"})


@pytest.fixture
def client(app):
    return app.test_client()


# ---------------------------------------------------------------------------
# 1. Health, Public Routes & Session Protection
# ---------------------------------------------------------------------------


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok", "service": "fintech-core-banking-flask"}


@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/faq",
        "/sobre-nos",
        "/seguranca",
        "/termos-de-uso",
        "/politica-de-privacidade",
        "/contato",
        "/auth/login",
        "/auth/abrir-conta",
    ],
)
def test_public_pages_render(client, path):
    resp = client.get(path)
    assert resp.status_code == 200


@pytest.mark.parametrize(
    "path",
    [
        "/conta/area-do-cliente",
        "/conta/extrato",
        "/conta/transferencia",
        "/conta/chaves-pix",
        "/conta/meu-perfil",
    ],
)
def test_restricted_routes_redirect_when_unauthenticated(client, path):
    resp = client.get(path)
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]


# ---------------------------------------------------------------------------
# 2. Currency Formatting & Parsing
# ---------------------------------------------------------------------------


def test_format_currency_brl():
    assert format_currency(Decimal("1250.50")) == "1.250,50"
    assert format_currency(0) == "0,00"
    assert format_currency(None) == "0,00"


def test_converter_valor_supports_brl_and_standard_formats():
    assert converter_valor("R$ 1.250,50") == Decimal("1250.50")
    assert converter_valor("1250.50") == Decimal("1250.50")
    assert converter_valor("100") == Decimal("100")
    with pytest.raises(ValueError):
        converter_valor("valor-invalido")


def test_cliente_data_sanitizers():
    assert cliente_services._limpar_valor_monetario("R$ 4.500,75") == 4500.75
    assert cliente_services._limpar_valor_monetario("4500.75") == 4500.75
    assert cliente_services._limpar_cep("01109-010") == "01109010"
    assert cliente_services._limpar_telefone("(11) 98765-4321") == "11987654321"


# ---------------------------------------------------------------------------
# 3. PIX Key Detection & Key CRUD Contract
# ---------------------------------------------------------------------------


def test_detectar_tipo_chave_matches_schema_check_constraint():
    assert pix_services.detectar_tipo_chave("12345678901") == "cpf"
    assert pix_services.detectar_tipo_chave("elton@example.com") == "email"
    assert pix_services.detectar_tipo_chave("+55 11 98765-4321") == "telefone"
    assert pix_services.detectar_tipo_chave("550e8400-e29b-41d4-a716-446655440000") == "aleatoria"


def test_criar_chave_pix_normalizes_celular_to_telefone_and_returns_dict():
    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_db.cursor.return_value = mock_cursor

    with patch.object(chave_pix_services, "get_db", return_value=mock_db):
        result = chave_pix_services.criar_chave_pix(1, "celular", "11987654321")

    assert result["sucesso"] is True
    sql, params = mock_cursor.execute.call_args[0]
    assert "INSERT INTO chaves_pix" in sql
    assert params == ("11987654321", "telefone", 1)
    mock_db.commit.assert_called_once()


def test_criar_chave_pix_generates_uuid_for_aleatoria():
    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_db.cursor.return_value = mock_cursor

    with patch.object(chave_pix_services, "get_db", return_value=mock_db):
        result = chave_pix_services.criar_chave_pix(1, "aleatoria", None)

    assert result["sucesso"] is True
    assert len(result["chave"]) == 36


def test_excluir_chave_pix_returns_structured_dict():
    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.rowcount = 1
    mock_db.cursor.return_value = mock_cursor

    with patch.object(chave_pix_services, "get_db", return_value=mock_db):
        ok_result = chave_pix_services.excluir_chave_pix(10, 1)
    assert ok_result["sucesso"] is True

    mock_cursor.rowcount = 0
    with patch.object(chave_pix_services, "get_db", return_value=mock_db):
        missing_result = chave_pix_services.excluir_chave_pix(999, 1)
    assert missing_result["sucesso"] is False


# ---------------------------------------------------------------------------
# 4. PIX & TED Transactional Validation + Schema Constraint Compliance
# ---------------------------------------------------------------------------


def test_realizar_pix_rejects_invalid_amounts_and_limits():
    mock_db = MagicMock()
    with patch.object(pix_services, "get_db", return_value=mock_db):
        res_neg = pix_services.realizar_pix(1, PIX(valor=Decimal("-10.00"), chave_destino="a@b.com"))
        res_max = pix_services.realizar_pix(1, PIX(valor=Decimal("5000.01"), chave_destino="a@b.com"))

    assert res_neg["sucesso"] is False
    assert res_max["sucesso"] is False


def test_realizar_pix_internal_transfer_inserts_schema_valid_types():
    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_db.cursor.return_value = mock_cursor
    # fetchone sequence: (1) origin account balance, (2) destination account lookup
    mock_cursor.fetchone.side_effect = [
        (Decimal("1000.00"), "ativa", "Alice"),
        (2, "ativa", "Bob"),
    ]

    with (
        patch.object(pix_services, "get_db", return_value=mock_db),
        patch.object(pix_services, "validar_limite_pix_diario", return_value=True),
    ):
        result = pix_services.realizar_pix(1, PIX(valor=Decimal("250.00"), chave_destino="bob@bank.local"))

    assert result["sucesso"] is True
    assert result["interno"] is True
    executed_sqls = [call.args[0] for call in mock_cursor.execute.call_args_list]
    assert any("PIX ENVIADO" in sql for sql in executed_sqls)
    assert any("PIX RECEBIDO" in sql for sql in executed_sqls)
    mock_db.commit.assert_called_once()


def test_realizar_ted_inserts_ted_enviada_matching_schema_constraint():
    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_db.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = (Decimal("2000.00"), "ativa")

    ted_data = TED(
        valor=Decimal("500.00"),
        num_conta_destino="12345-6",
        agencia_destino="0001",
        tipo_conta_destino="corrente",
        instituicao_destino="Banco Exemplo",
        nome_destino="Bob Silva",
        cpf_cnpj_destino="12345678901",
    )

    with (
        patch.object(ted_services, "get_db", return_value=mock_db),
        patch.object(ted_services, "validar_limite_ted_diario", return_value=True),
        patch.object(ted_services, "validar_horario_ted", return_value=True),
    ):
        result = ted_services.realizar_ted(1, ted_data)

    assert result["sucesso"] is True
    executed_sqls = [call.args[0] for call in mock_cursor.execute.call_args_list]
    assert any("TED ENVIADA" in sql for sql in executed_sqls)
    mock_db.commit.assert_called_once()


def test_validar_login_uses_generic_error_message_to_prevent_cpf_enumeration():
    mock_db = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchone.return_value = None
    mock_db.cursor.return_value = mock_cursor

    with patch.object(cliente_services, "get_db", return_value=mock_db):
        msg = cliente_services.validar_login("123.456.789-01", "123456")

    assert msg == "CPF ou senha inválidos."
    assert "12345678901" not in msg
