from pathlib import Path
from tempfile import TemporaryDirectory

from modelo.banca import Banca
from modelo.produto import ProdutoPorQuilo, ProdutoPorUnidade
from modelo.venda import Venda, ItemVenda
from modelo.excecoes import (
    ValorInvalidoError, QuantidadeInvalidaError, ProdutoDuplicadoError,
    ProdutoNaoEncontradoError, VendaVaziaError
)


def verificar(condicao, mensagem):
    if not condicao:
        raise AssertionError(mensagem)
    print("[OK]", mensagem)


def executar_testes():
    with TemporaryDirectory() as pasta:
        banca = Banca("Dona Lúcia", pasta)
        tomate = ProdutoPorQuilo("C01", "Tomate", 8.50)
        melancia = ProdutoPorUnidade("U01", "Melancia", 12.00)

        verificar(tomate.calcular_valor(0.75) == 6.375, "Produto por quilo calcula quantidade fracionada")
        verificar(melancia.calcular_valor(2) == 24.0, "Produto por unidade calcula quantidade inteira")

        try:
            ProdutoPorQuilo("X", "Inválido", 0)
        except ValorInvalidoError:
            verificar(True, "ValorInvalidoError: preço zero")

        try:
            melancia.calcular_valor(1.5)
        except QuantidadeInvalidaError:
            verificar(True, "QuantidadeInvalidaError: unidade fracionada")

        banca.cadastrar_produto(tomate)
        banca.cadastrar_produto(melancia)
        try:
            banca.cadastrar_produto(ProdutoPorQuilo("C01", "Outro tomate", 9))
        except ProdutoDuplicadoError:
            verificar(True, "ProdutoDuplicadoError: código repetido")

        try:
            banca.buscar_produto("NAOExiste")
        except ProdutoNaoEncontradoError:
            verificar(True, "ProdutoNaoEncontradoError: código inexistente")

        verificar(len(banca.buscar_por_nome("TOM")) == 1, "Busca por nome não diferencia maiúsculas")
        verificar(len(banca.listar_produtos()) == 2, "Lista produtos cadastrados")

        venda = banca.nova_venda()
        try:
            banca.registrar_venda(venda)
        except VendaVaziaError:
            verificar(True, "VendaVaziaError: venda sem itens")

        venda.adicionar_item(tomate, 0.75)
        venda.adicionar_item(melancia, 2)
        venda.definir_pagamento("Pix")
        verificar(round(venda.desconto(), 2) == 1.52, "Desconto de 5% no Pix")
        verificar(round(venda.total(), 2) == 28.86, "Total da venda com desconto")

        try:
            venda.definir_pagamento("Cheque")
        except ValorInvalidoError:
            verificar(True, "ValorInvalidoError: forma de pagamento fora da tupla")

        venda.definir_pagamento("Pix")
        banca.registrar_venda(venda)
        verificar(banca.qtd_vendas() == 1, "Quantidade de vendas lida do arquivo")
        verificar(round(banca.total_vendido(), 2) == round(venda.total(), 2), "Total vendido lido do arquivo")

        banca_reaberta = Banca("Dona Lúcia", pasta)
        ignoradas = banca_reaberta.carregar_produtos()
        verificar(ignoradas == 0 and len(banca_reaberta.listar_produtos()) == 2, "Produtos continuam salvos após reabrir")
        verificar(banca_reaberta.nova_venda().numero == 2, "Nova venda usa quantidade gravada mais um")

        # Arquivo ausente deve iniciar sem produtos e sem vendas, sem quebrar.
        (Path(pasta) / "produtos.txt").unlink()
        banca_sem_arquivo = Banca("Dona Lúcia", pasta)
        verificar(banca_sem_arquivo.carregar_produtos() == 0, "Ausência de produtos.txt não causa erro")
        verificar(banca_sem_arquivo.total_vendido() > 0, "Total vendido continua lendo vendas.txt após apagar produtos.txt")

        # Arquivo ausente de vendas deve resultar em zero; linhas ruins de produtos são ignoradas.
        pasta_vazia = Path(pasta) / "outro_teste"
        pasta_vazia.mkdir()
        banca_vazia = Banca("Dona Lúcia", pasta_vazia)
        verificar(banca_vazia.qtd_vendas() == 0 and banca_vazia.total_vendido() == 0.0, "Ausência de vendas.txt resulta em zero")
        (pasta_vazia / "produtos.txt").write_text(
            "C10;Produto bom;4.5;kg\nC10;Duplicado;5;kg\nC11;Preço ruim;0;un\nlinha quebrada\n",
            encoding="utf-8"
        )
        qtd_ignoradas = banca_vazia.carregar_produtos()
        verificar(qtd_ignoradas == 3 and len(banca_vazia.listar_produtos()) == 1, "Linhas inválidas e códigos repetidos são ignorados")

    print("\nTodos os testes do modelo foram concluídos.")


if __name__ == "__main__":
    executar_testes()
