"""US05 - UI da aba Gerenciar Taxas. Integrante 2."""

from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.asset_manager_page import AssetManagerPage

ATIVO_TESTE = "Poupança"


def test_visualizar_tabela_de_taxas(logged_page: Page):
    """A tabela de taxas é exibida com ativos cadastrados."""
    navbar = NavbarComponent(logged_page)
    taxas = AssetManagerPage(logged_page)

    navbar.acessar_gerenciar_taxas()

    expect(taxas.tabela_taxas).to_be_visible(timeout=10000)
    assert taxas.total_de_ativos_listados() > 0


def test_salvar_taxa_exibe_mensagem_de_sucesso(logged_page: Page):
    """Ao salvar uma nova taxa, o sistema confirma com mensagem de sucesso."""
    navbar = NavbarComponent(logged_page)
    taxas = AssetManagerPage(logged_page)

    navbar.acessar_gerenciar_taxas()
    expect(taxas.tabela_taxas).to_be_visible(timeout=10000)

    taxa_original = taxas.obter_taxa(ATIVO_TESTE)
    nova_taxa = 7.5 if taxa_original != 7.5 else 8.0

    try:
        resposta = taxas.alterar_taxa(ATIVO_TESTE, str(nova_taxa))
        assert resposta.status in (200, 201, 204)
        expect(taxas.mensagem_sucesso_do_ativo(ATIVO_TESTE)).to_be_visible(timeout=5000)
    finally:
        # Devolve o valor original para não alterar o ambiente do grupo
        taxas.alterar_taxa(ATIVO_TESTE, str(taxa_original))


def test_taxa_alterada_persiste_apos_recarregar(logged_page: Page):
    """Após salvar e recarregar, a taxa salva deve continuar com o novo valor."""
    navbar = NavbarComponent(logged_page)
    taxas = AssetManagerPage(logged_page)

    navbar.acessar_gerenciar_taxas()
    expect(taxas.tabela_taxas).to_be_visible(timeout=10000)

    taxa_original = taxas.obter_taxa(ATIVO_TESTE)
    nova_taxa = 7.5 if taxa_original != 7.5 else 8.0

    try:
        resposta = taxas.alterar_taxa(ATIVO_TESTE, str(nova_taxa))
        print("ENVIADO ->", resposta.request.post_data)
        print("RESPOSTA ->", resposta.status, resposta.text()[:200])
        assert resposta.status in (200, 201, 204)

        taxas.recarregar()
        expect(navbar.botao_sair).to_be_visible(timeout=10000)
        navbar.acessar_gerenciar_taxas()
        expect(taxas.tabela_taxas).to_be_visible(timeout=10000)
        expect(taxas.obter_linha_por_ativo(ATIVO_TESTE)).to_be_visible(timeout=10000)

        taxa_exibida = taxas.obter_taxa_salva_exibida(ATIVO_TESTE)
        assert taxa_exibida == nova_taxa, (
            f"O servidor respondeu {resposta.status} ao salvar {nova_taxa}, "
            f"mas a coluna 'Taxa anual salva' mostra {taxa_exibida} após recarregar"
        )
    finally:
        # Devolve o valor original para não alterar o ambiente do grupo
        taxas.alterar_taxa(ATIVO_TESTE, str(taxa_original))