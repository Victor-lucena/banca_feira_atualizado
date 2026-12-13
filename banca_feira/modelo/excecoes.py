class FeiraError(Exception):
    """Exceção base do sistema da banca."""


class ValorInvalidoError(FeiraError):
    def __init__(self, valor, mensagem="Valor inválido"):
        self.valor = valor
        super().__init__(f"{mensagem}: {valor}")


class QuantidadeInvalidaError(FeiraError):
    def __init__(self, quantidade, mensagem="Quantidade inválida"):
        self.quantidade = quantidade
        super().__init__(f"{mensagem}: {quantidade}")


class ProdutoDuplicadoError(FeiraError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Já existe um produto com o código {codigo}.")


class ProdutoNaoEncontradoError(FeiraError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Produto com código {codigo} não encontrado.")


class VendaVaziaError(FeiraError):
    def __init__(self):
        super().__init__("Não é possível finalizar uma venda sem itens.")
