from pathlib import Path
from .produto import ProdutoPorQuilo, ProdutoPorUnidade
from .venda import Venda
from .excecoes import ProdutoDuplicadoError, ProdutoNaoEncontradoError, VendaVaziaError, FeiraError


class Banca:
    def __init__(self, nome_feirante, pasta_dados=None):
        self.nome_feirante = str(nome_feirante)
        self.__produtos = {}
        self.vendas = []
        self.pasta_dados = Path(pasta_dados) if pasta_dados else Path(__file__).resolve().parent.parent
        self.arquivo_produtos = self.pasta_dados / "produtos.txt"
        self.arquivo_vendas = self.pasta_dados / "vendas.txt"

    def cadastrar_produto(self, produto):
        codigo = produto.get_codigo()
        if codigo in self.__produtos:
            raise ProdutoDuplicadoError(codigo)
        self.__produtos[codigo] = produto
        self.salvar_produtos()

    def buscar_produto(self, codigo):
        codigo = str(codigo)
        if codigo not in self.__produtos:
            raise ProdutoNaoEncontradoError(codigo)
        return self.__produtos[codigo]

    def remover_produto(self, codigo):
        produto = self.buscar_produto(codigo)
        del self.__produtos[str(codigo)]
        self.salvar_produtos()
        return produto

    def listar_produtos(self):
        return list(self.__produtos.values())

    def nova_venda(self):
        return Venda(self.qtd_vendas() + 1)

    def qtd_vendas(self):
        try:
            with open(self.arquivo_vendas, "r", encoding="utf-8") as arquivo:
                return sum(1 for linha in arquivo if linha.strip())
        except FileNotFoundError:
            return 0

    def registrar_venda(self, venda):
        if not venda.itens:
            raise VendaVaziaError()
        self.salvar_venda(venda)
        self.vendas.append(venda)

    def total_vendido(self):
        total = 0.0
        try:
            with open(self.arquivo_vendas, "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    campos = linha.strip().split(";")
                    if len(campos) == 5:
                        try:
                            total += float(campos[3])
                        except ValueError:
                            continue
        except FileNotFoundError:
            return 0.0
        return total

    def buscar_por_nome(self, texto):
        texto = str(texto).lower()
        return [produto for produto in self.__produtos.values()
                if texto in produto.get_nome().lower()]

    def salvar_produtos(self):
        self.pasta_dados.mkdir(parents=True, exist_ok=True)
        with open(self.arquivo_produtos, "w", encoding="utf-8") as arquivo:
            for produto in self.__produtos.values():
                arquivo.write(produto.para_linha() + "\n")

    def carregar_produtos(self):
        self.__produtos = {}
        ignoradas = 0
        codigos_lidos = set()
        try:
            with open(self.arquivo_produtos, "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    campos = linha.strip().split(";")
                    if len(campos) != 4:
                        ignoradas += 1
                        continue
                    codigo, nome, preco, tipo = campos
                    if not codigo or codigo in codigos_lidos:
                        ignoradas += 1
                        continue
                    try:
                        preco = float(preco.replace(",", "."))
                        if tipo == "kg":
                            produto = ProdutoPorQuilo(codigo, nome, preco)
                        elif tipo == "un":
                            produto = ProdutoPorUnidade(codigo, nome, preco)
                        else:
                            ignoradas += 1
                            continue
                    except (ValueError, TypeError, FeiraError):
                        ignoradas += 1
                        continue
                    self.__produtos[codigo] = produto
                    codigos_lidos.add(codigo)
        except FileNotFoundError:
            return 0
        return ignoradas

    def salvar_venda(self, venda):
        self.pasta_dados.mkdir(parents=True, exist_ok=True)
        with open(self.arquivo_vendas, "a", encoding="utf-8") as arquivo:
            arquivo.write(venda.para_linha() + "\n")
