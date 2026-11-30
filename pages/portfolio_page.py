import unicodedata

from playwright.sync_api import Page, expect


def _normalizar_texto(texto: str) -> str:
    sem_acentos = unicodedata.normalize("NFD", texto)
    return "".join(
        caractere
        for caractere in sem_acentos
        if unicodedata.category(caractere) != "Mn"
    ).casefold()


class PortfolioPage:
    """Page Object da carteira e do formulário de aportes (US02)."""

    def __init__(self, page: Page):
        self.page = page
        self.select_ativo = page.get_by_test_id("select-asset-name")
        self.input_quantidade = page.get_by_test_id("input-asset-amount")
        self.input_preco_compra = page.get_by_test_id("input-asset-price")
        self.input_dias_investidos = page.get_by_test_id(
            "input-asset-days-invested"
        )
        self.input_dias_planejados = page.get_by_test_id(
            "input-asset-planned-days"
        )
        self.botao_adicionar = page.get_by_test_id("btn-add-asset")
        self.tabela_carteira = page.get_by_test_id("table-portfolio")
        self.linhas_tabela = self.tabela_carteira.locator("tbody tr")
        self.linhas_de_ativos = self.linhas_tabela.filter(
            has_not_text="Nenhum ativo cadastrado"
        )
        self.alerta_erro = page.get_by_test_id("portfolio-error")

    def cadastrar_aporte(
        self,
        ativo: str,
        quantidade: str,
        preco: str,
        dias_inv: str,
        dias_plan: str,
    ):
        """Preenche e submete um aporte pela interface da carteira."""
        self.select_ativo.wait_for(state="visible")
        opcoes = self.select_ativo.locator("option").evaluate_all(
            """elementos => elementos.map(elemento => ({
                valor: elemento.value,
                nome: elemento.label.split("(")[0].trim()
            }))"""
        )
        nome_normalizado = _normalizar_texto(ativo)
        opcao = next(
            (
                item
                for item in opcoes
                if _normalizar_texto(item["nome"]) == nome_normalizado
            ),
            None,
        )
        if opcao is None:
            raise ValueError(f"Ativo não disponível na carteira: {ativo}")
        self.select_ativo.select_option(value=opcao["valor"])
        self.input_quantidade.fill(quantidade)
        self.input_preco_compra.fill(preco)
        self.input_dias_investidos.fill(dias_inv)
        self.input_dias_planejados.fill(dias_plan)
        with self.page.expect_response(
            lambda resposta: (
                "/api/investments" in resposta.url
                and resposta.request.method == "POST"
            ),
            timeout=60000,
        ):
            self.botao_adicionar.click()

    def obter_linha_por_ativo(self, nome_ativo: str):
        """Retorna a última linha da tabela que corresponde ao ativo."""
        nome_normalizado = _normalizar_texto(nome_ativo)
        textos = self.linhas_tabela.all_text_contents()
        indices = [
            indice
            for indice, texto in enumerate(textos)
            if nome_normalizado in _normalizar_texto(texto)
        ]
        if not indices:
            return self.linhas_tabela.filter(has_text=nome_ativo).last
        return self.linhas_tabela.nth(indices[-1])

    def obter_alerta_erro(self):
        """Expõe o alerta da carteira para asserções do teste."""
        return self.alerta_erro

    def total_de_ativos_listados(self, quantidade_esperada=None) -> int:
        """Conta registros reais, ignorando a mensagem de carteira vazia."""
        self.tabela_carteira.wait_for(state="visible")
        if quantidade_esperada is not None:
            # Aguarda a SPA renderizar a mesma quantidade retornada no GET.
            expect(self.linhas_de_ativos).to_have_count(
                quantidade_esperada, timeout=20000
            )
        return self.linhas_de_ativos.count()
