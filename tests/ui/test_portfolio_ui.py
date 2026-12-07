
"""Testes de UI da carteira de investimentos (US02).

A carteira acumula aportes de outros integrantes, então os testes de
cadastro comparam a quantidade de linhas antes e depois da operação.
"""

import pytest
from playwright.sync_api import expect

from pages.portfolio_page import PortfolioPage


def cadastrar_e_validar_aporte(
    navbar,
    portfolio_page,
    ativo: str,
    quantidade: str,
    preco: str,
    dias_inv: str,
    dias_plan: str,
):
    """Cadastra um aporte e confere a linha criada e o total da tabela."""
    quantidade_carregada = navbar.navegar_para_carteira()

    total_inicial = portfolio_page.total_de_ativos_listados(
        quantidade_esperada=quantidade_carregada
    )

    portfolio_page.cadastrar_aporte(
        ativo=ativo,
        quantidade=quantidade,
        preco=preco,
        dias_inv=dias_inv,
        dias_plan=dias_plan,
    )

    expect(portfolio_page.linhas_de_ativos).to_have_count(
        total_inicial + 1, timeout=60000
    )

    linha = portfolio_page.obter_linha_por_ativo(ativo)
    expect(linha).to_be_visible()
    expect(linha).to_contain_text(f"{dias_inv} / {dias_plan} dias")

    expect(portfolio_page.obter_alerta_erro()).not_to_be_visible()


def test_cadastrar_novo_aporte_carteira(
    logged_page, navbar, portfolio_page
):
    """US02: cadastra um aporte em Poupança."""
    cadastrar_e_validar_aporte(
        navbar,
        portfolio_page,
        ativo="Poupança",
        quantidade="2500.00",
        preco="1.00",
        dias_inv="0",
        dias_plan="365",
    )


@pytest.mark.parametrize(
    "ativo, quantidade, preco, dias_inv, dias_plan",
    [
        ("CDB", "1000.00", "1.00", "45", "720"),
        ("Ações Petrobras", "10", "38.50", "7", "90"),
    ],
    ids=["cdb-prazo-longo", "acoes-prazo-curto"],
)
def test_cadastrar_aporte_outros_ativos_e_prazos(
    logged_page,
    navbar,
    portfolio_page,
    ativo,
    quantidade,
    preco,
    dias_inv,
    dias_plan,
):
    """US02: valida aportes em outros ativos e prazos."""
    cadastrar_e_validar_aporte(
        navbar,
        portfolio_page,
        ativo=ativo,
        quantidade=quantidade,
        preco=preco,
        dias_inv=dias_inv,
        dias_plan=dias_plan,
    )


def test_remover_ativo_recalcula_patrimonio(
    logged_page, navbar, portfolio_page
):
    """US02: exclui um aporte e valida o recálculo do patrimônio."""
    carteira = portfolio_page

    navbar.navegar_para_carteira()

    card = carteira.card_patrimonio_total
    expect(card).to_be_visible()
    patrimonio_inicial = card.inner_text()

    ativo = "Poupança"
    dias_investidos = "0"
    dias_planejados = "417"

    linha = carteira.obter_linha_por_ativo_e_prazo(
        ativo, dias_investidos, dias_planejados
    )

    expect(linha).to_have_count(0)

    carteira.cadastrar_aporte(
        ativo=ativo,
        quantidade="1000.00",
        preco="1.00",
        dias_inv=dias_investidos,
        dias_plan=dias_planejados,
    )

    expect(linha).to_have_count(1, timeout=10000)

    # Valida se o patrimônio foi atualizado após o cadastro.
    expect(card).not_to_have_text(
        patrimonio_inicial, timeout=10000
    )

    carteira.excluir_aporte(linha)

    expect(linha).to_have_count(0, timeout=10000)

    # Valida se o patrimônio voltou ao valor inicial.
    expect(card).to_have_text(
        patrimonio_inicial, timeout=10000
    )
