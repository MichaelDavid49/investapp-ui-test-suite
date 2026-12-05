"""Testes de UI do cadastro de novos aportes na carteira (US02).

A carteira acumula aportes de outros integrantes, então nenhum teste
assume a tabela vazia: comparamos a quantidade de linhas antes e depois
e usamos o prazo (dias decorridos / dias planejados) para validar a linha.
"""

import pytest
from playwright.sync_api import expect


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

    # A tabela deve ganhar exatamente uma linha em relação ao estado inicial.
    expect(portfolio_page.linhas_de_ativos).to_have_count(
        total_inicial + 1, timeout=60000
    )

    # A linha do novo aporte mostra o ativo e o prazo informado.
    linha = portfolio_page.obter_linha_por_ativo(ativo)
    expect(linha).to_be_visible()
    expect(linha).to_contain_text(f"{dias_inv} / {dias_plan} dias")

    # Nenhum erro de validação deve ter sido exibido.
    expect(portfolio_page.obter_alerta_erro()).not_to_be_visible()


def test_cadastrar_novo_aporte_carteira(
    logged_page, navbar, portfolio_page
):
    """US02: cadastra um aporte em Poupança e o vê na tabela da carteira."""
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
    """US02: aportes em outros ativos e prazos também entram na tabela."""
    cadastrar_e_validar_aporte(
        navbar,
        portfolio_page,
        ativo=ativo,
        quantidade=quantidade,
        preco=preco,
        dias_inv=dias_inv,
        dias_plan=dias_plan,
    )
