"""Page Object da aba Gerenciar Taxas (AssetManager.jsx - US05). Integrante 2."""

from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class AssetManagerPage(BasePage):

    def __init__(self, page: Page):
        super().__init__(page)

        self.tabela_taxas = page.get_by_test_id("table-asset-rates")
        self.linhas_tabela = self.tabela_taxas.locator("tbody tr")

    def obter_linha_por_ativo(self, nome_ativo: str) -> Locator:
        """Retorna a linha da tabela do ativo informado."""
        return self.linhas_tabela.filter(has_text=nome_ativo).first

    def campo_taxa_do_ativo(self, nome_ativo: str) -> Locator:
        """Campo onde se digita a taxa anual do ativo."""
        return self.obter_linha_por_ativo(nome_ativo).locator("input")

    def botao_salvar_do_ativo(self, nome_ativo: str) -> Locator:
        """Botão de salvar da linha do ativo."""
        return self.obter_linha_por_ativo(nome_ativo).get_by_role(
            "button", name="Salvar"
        )

    def total_de_ativos_listados(self) -> int:
        """Quantidade de linhas da tabela de taxas."""
        expect(self.linhas_tabela.first).to_be_visible(timeout=10000)
        return self.linhas_tabela.count()

    def obter_taxa(self, nome_ativo: str) -> float:
        """Lê a taxa digitada no campo do ativo, como número."""
        valor = self.campo_taxa_do_ativo(nome_ativo).input_value()
        return float(valor.replace(",", "."))

    def alterar_taxa(self, nome_ativo: str, nova_taxa: str):
        """Digita a nova taxa, clica em salvar e espera o servidor responder."""
        self.campo_taxa_do_ativo(nome_ativo).fill(nova_taxa)
        with self.page.expect_response(
            lambda resposta: resposta.request.method in ("PUT", "PATCH", "POST")
        ) as info_resposta:
            self.botao_salvar_do_ativo(nome_ativo).click()
        return info_resposta.value

    def mensagem_sucesso_do_ativo(self, nome_ativo: str) -> Locator:
        """Mensagem verde exibida depois de salvar a taxa do ativo."""
        return self.page.get_by_text(
            f"Sua taxa personalizada para {nome_ativo} foi salva com sucesso!"
        )

    def obter_taxa_salva_exibida(self, nome_ativo: str) -> float:
        """Lê a coluna 'Taxa anual salva' da linha do ativo."""
        texto = self.obter_linha_por_ativo(nome_ativo).locator("td").nth(2).inner_text()
        return float(texto.replace("% a.a.", "").replace(",", ".").strip())