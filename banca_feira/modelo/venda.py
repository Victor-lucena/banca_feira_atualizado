from datetime import datetime
from .excecoes import ValorInvalidoError, VendaVaziaError


class ItemVenda:
    def __init__(self, produto, quantidade):
        self.produto = produto
        self.quantidade = quantidade
        self.calcular_valor()  # valida a quantidade já na criação do item

    def subtotal(self):
        return self.produto.calcular_valor(self.quantidade)

    def calcular_valor(self):
        return self.subtotal()

    def __str__(self):
        return (f"{self.produto.get_nome()} | {self.quantidade:g} {self.produto.unidade()} "
                f"| R$ {self.subtotal():.2f}")


class Venda:
    FORMAS_PAGAMENTO = ("Dinheiro", "Pix", "Cartão")

    def __init__(self, numero):
        self.numero = int(numero)
        self.data = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.forma_pagamento = "Dinheiro"
        self.itens = []

    def adicionar_item(self, produto, quantidade):
        item = ItemVenda(produto, quantidade)
        self.itens.append(item)
        return item

    def remover_item(self, posicao):
        if 0 <= posicao < len(self.itens):
            return self.itens.pop(posicao)
        return None

    def definir_pagamento(self, forma):
        if forma not in self.FORMAS_PAGAMENTO:
            raise ValorInvalidoError(forma, "Forma de pagamento inválida")
        self.forma_pagamento = forma

    def total_bruto(self):
        return sum(item.subtotal() for item in self.itens)

    def desconto(self):
        if self.forma_pagamento == "Pix":
            return self.total_bruto() * 0.05
        return 0.0

    def total(self):
        return self.total_bruto() - self.desconto()

    def para_linha(self):
        return (f"{self.numero};{self.data};{self.forma_pagamento};"
                f"{self.total():.2f};{len(self.itens)}")

    def finalizar(self):
        if not self.itens:
            raise VendaVaziaError()
