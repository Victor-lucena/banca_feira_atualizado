from abc import ABC, abstractmethod
from .excecoes import ValorInvalidoError, QuantidadeInvalidaError


class Produto(ABC):
    def __init__(self, codigo, nome, preco):
        self.__codigo = str(codigo).strip()
        self.__nome = str(nome).strip()
        self.__preco = 0.0
        self.set_preco(preco)

    def get_codigo(self):
        return self.__codigo

    def get_nome(self):
        return self.__nome

    def get_preco(self):
        return self.__preco

    def set_preco(self, novo):
        if isinstance(novo, bool) or not isinstance(novo, (int, float)):
            raise ValorInvalidoError(novo, "Preço inválido")
        if not novo > 0:
            raise ValorInvalidoError(novo, "Preço deve ser maior que zero")
        self.__preco = float(novo)

    @abstractmethod
    def calcular_valor(self, quantidade):
        pass

    @abstractmethod
    def unidade(self):
        pass

    def para_linha(self):
        return f"{self.__codigo};{self.__nome};{self.__preco};{self.unidade()}"

    def __str__(self):
        return f"{self.__codigo} - {self.__nome} (R$ {self.__preco:.2f}/{self.unidade()})"


class ProdutoPorQuilo(Produto):
    def calcular_valor(self, quantidade):
        if isinstance(quantidade, bool) or not isinstance(quantidade, (int, float)) or not quantidade > 0:
            raise QuantidadeInvalidaError(quantidade, f"Quantidade inválida para {self.get_nome()}")
        return self.get_preco() * float(quantidade)

    def unidade(self):
        return "kg"


class ProdutoPorUnidade(Produto):
    def calcular_valor(self, quantidade):
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or not quantidade > 0:
            raise QuantidadeInvalidaError(quantidade, f"Quantidade inválida para {self.get_nome()}")
        return self.get_preco() * quantidade

    def unidade(self):
        return "un"
