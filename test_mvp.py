import os
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest
from datetime import date, timedelta
from decimal import Decimal
from app import criar_app
from models import db, Usuario, Cliente, Produto
from security import gerar_hash_senha, verificar_senha, sanitizar_texto, validar_telefone


@pytest.fixture
def client():
    app = criar_app()
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.app_context():
        db.create_all()
        prop = Usuario(
            nome_usuario="Gil Teste",
            login_email="gil@gilcmb.com.br",
            senha_hash=gerar_hash_senha("GilCMB2026"),
            perfil_acesso="proprietaria",
            ativo=True,
        )
        cli = Cliente(
            nome_completo="Maria Aparecida Souza",
            telefone_whatsapp="(61) 99999-0001",
            apelido_referencia="Dona Cida",
            saldo_devedor_atual=Decimal("100.00"),
            status_cadastro="ativo",
        )
        prod = Produto(
            nome_item="Jogo de Cama Queen",
            categoria="cama",
            preco_unitario=Decimal("90.00"),
            quantidade_estoque=5,
            estoque_minimo=2,
            ativo=True,
        )
        db.session.add_all([prop, cli, prod])
        db.session.commit()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_unitario_hash_senha_rnf01():
    hash_gerado = gerar_hash_senha("SenhaSegura2026")
    assert hash_gerado != "SenhaSegura2026"
    assert verificar_senha("SenhaSegura2026", hash_gerado) is True
    assert verificar_senha("SenhaErrada", hash_gerado) is False


def test_unitario_sanitizacao_e_telefone_rnf02():
    texto_limpo = sanitizar_texto("<script>alert('xss')</script>Maria Silva")
    assert "<script>" not in texto_limpo
    assert validar_telefone("(61) 99999-0001") == "(61) 99999-0001"
    with pytest.raises(ValueError):
        validar_telefone("123")


def test_integracao_autenticacao_e_api(client):
    assert client.get("/").status_code == 302
    assert client.post("/login", data={"login_email": "gil@gilcmb.com.br", "senha": "errada"}).status_code == 401

    resp_login = client.post(
        "/login",
        data={"login_email": "gil@gilcmb.com.br", "senha": "GilCMB2026"},
        follow_redirects=True,
    )
    assert resp_login.status_code == 200
    assert "Painel Inicial de Balcão" in resp_login.get_data(as_text=True)
    assert client.get("/api/v1/resumo").get_json()["loja"] == "GIL CMB"


def test_integracao_fluxo_venda_fiado_e_pagamento(client):
    client.post("/login", data={"login_email": "gil@gilcmb.com.br", "senha": "GilCMB2026"})
    vencimento = (date.today() + timedelta(days=30)).isoformat()

    resp_venda = client.post(
        "/vendas/nova",
        data={
            "id_cliente": "1",
            "id_produto": "1",
            "quantidade": "2",
            "tipo_registro": "fiado",
            "data_vencimento": vencimento,
        },
        follow_redirects=True,
    )
    assert resp_venda.status_code == 200
    assert "180,00" in resp_venda.get_data(as_text=True)

    resp_pag = client.post("/vendas/1/pagamento", data={"valor_pagamento": "80.00"}, follow_redirects=True)
    assert resp_pag.status_code == 200
    assert "PARCIAL" in resp_pag.get_data(as_text=True)


def test_integracao_bloqueio_estoque_e_erro_404(client):
    client.post("/login", data={"login_email": "gil@gilcmb.com.br", "senha": "GilCMB2026"})
    vencimento = (date.today() + timedelta(days=15)).isoformat()
    resp_excesso = client.post(
        "/vendas/nova",
        data={
            "id_cliente": "1",
            "id_produto": "1",
            "quantidade": "99",
            "tipo_registro": "fiado",
            "data_vencimento": vencimento,
        },
    )
    assert resp_excesso.status_code == 400
    assert client.get("/rota-inexistente").status_code == 404
