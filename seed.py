from datetime import date, timedelta
from decimal import Decimal
from models import db, Usuario, Cliente, Produto, VendaFiado
from security import gerar_hash_senha


def popular_dados_iniciais():
    if Usuario.query.count() > 0:
        return
    u_prop = Usuario(
        nome_usuario="Gil (Proprietária)",
        login_email="gil@gilcmb.com.br",
        senha_hash=gerar_hash_senha("GilCMB2026"),
        perfil_acesso="proprietaria",
        ativo=True,
    )
    u_atend = Usuario(
        nome_usuario="Estefani (Atendente)",
        login_email="atendente@gilcmb.com.br",
        senha_hash=gerar_hash_senha("Balcao2026"),
        perfil_acesso="atendente",
        ativo=True,
    )
    db.session.add_all([u_prop, u_atend])
    db.session.commit()

    if Cliente.query.count() == 0:
        c1 = Cliente(
            nome_completo="Maria Aparecida Souza",
            telefone_whatsapp="(61) 99999-0001",
            apelido_referencia="Dona Cida",
            saldo_devedor_atual=Decimal("100.00"),
            status_cadastro="ativo",
        )
        c2 = Cliente(
            nome_completo="Ana Clara Lima",
            telefone_whatsapp="(61) 99999-0002",
            apelido_referencia="Vizinha",
            saldo_devedor_atual=Decimal("50.00"),
            status_cadastro="ativo",
        )
        db.session.add_all([c1, c2])
        db.session.commit()

    if Produto.query.count() == 0:
        p1 = Produto(
            nome_item="Jogo de Cama Queen 4 Peças",
            categoria="cama",
            preco_unitario=Decimal("90.00"),
            quantidade_estoque=5,
            estoque_minimo=2,
            ativo=True,
        )
        p2 = Produto(
            nome_item="Toalha de Banho Felpuda",
            categoria="banho",
            preco_unitario=Decimal("45.00"),
            quantidade_estoque=2,
            estoque_minimo=2,
            ativo=True,
        )
        db.session.add_all([p1, p2])
        db.session.commit()

    if VendaFiado.query.count() == 0:
        c1, c2 = Cliente.query.order_by(Cliente.id_cliente).all()[:2]
        p1, p2 = Produto.query.order_by(Produto.id_produto).all()[:2]
        v1 = VendaFiado(
            id_cliente=c1.id_cliente,
            id_produto=p1.id_produto,
            id_usuario=u_prop.id_usuario,
            quantidade=1,
            valor_total=Decimal("100.00"),
            valor_pago=Decimal("0.00"),
            data_venda=date.today(),
            data_vencimento=date.today() + timedelta(days=25),
            tipo_registro="fiado",
            status_pagamento="pendente",
        )
        v2 = VendaFiado(
            id_cliente=c2.id_cliente,
            id_produto=p2.id_produto,
            id_usuario=u_prop.id_usuario,
            quantidade=2,
            valor_total=Decimal("90.00"),
            valor_pago=Decimal("40.00"),
            data_venda=date.today(),
            data_vencimento=date.today() + timedelta(days=10),
            tipo_registro="fiado",
            status_pagamento="parcial",
        )
        db.session.add_all([v1, v2])
        db.session.commit()


if __name__ == "__main__":
    from app import app
    with app.app_context():
        db.create_all()
        popular_dados_iniciais()
