import sys
from pathlib import Path
from PySide6.QtCore import QFile
from PySide6.QtGui import QPixmap, QIcon
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QMessageBox, QButtonGroup

from modelo.banca import Banca
from modelo.produto import ProdutoPorQuilo, ProdutoPorUnidade
from modelo.excecoes import FeiraError

PASTA = Path(__file__).resolve().parent


def dinheiro(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def numero(texto):
    return float(texto.strip().replace(",", "."))


class AplicacaoBanca:
    def __init__(self, janela):
        self.janela = janela
        self.banca = Banca("Dona Lúcia", PASTA)
        ignoradas = self.banca.carregar_produtos()
        self.venda_atual = self.banca.nova_venda()
        self.grupo_tipo = QButtonGroup(janela)
        self.grupo_tipo.addButton(janela.rad_quilo)
        self.grupo_tipo.addButton(janela.rad_unidade)
        janela.cmb_pagamento.addItems(list(self.venda_atual.FORMAS_PAGAMENTO))
        self._conectar_sinais()
        self._atualizar_tudo()
        self._limpar_formulario()
        if ignoradas:
            QMessageBox.warning(janela, "Arquivo de produtos", f"{ignoradas} linha(s) inválida(s) foram ignoradas ao carregar produtos.")

    def _conectar_sinais(self):
        j = self.janela
        j.btn_menu_inicio.clicked.connect(lambda: self._ir_para(0))
        j.btn_menu_produtos.clicked.connect(lambda: self._ir_para(1))
        j.btn_menu_vendas.clicked.connect(lambda: self._ir_para(2))
        j.btn_atalho_produtos.clicked.connect(lambda: self._ir_para(1))
        j.btn_atalho_vendas.clicked.connect(lambda: self._ir_para(2))
        j.btn_cadastrar.clicked.connect(self.cadastrar_produto)
        j.txt_busca.textChanged.connect(self.buscar_produtos)
        j.btn_remover.clicked.connect(self.remover_produto)
        j.btn_adicionar_item.clicked.connect(self.adicionar_item)
        j.btn_remover_item.clicked.connect(self.remover_item)
        j.cmb_pagamento.currentIndexChanged.connect(self.atualizar_total)
        j.btn_finalizar.clicked.connect(self.finalizar_venda)
        j.btn_cancelar.clicked.connect(self.cancelar_venda)

    def _ir_para(self, indice):
        self.janela.stk_paginas.setCurrentIndex(indice)
        if indice == 2:
            self.atualizar_combo_produtos()

    def _aviso_erro(self, erro):
        QMessageBox.warning(self.janela, "Atenção", str(erro))

    def _limpar_formulario(self):
        self.janela.txt_codigo.clear()
        self.janela.txt_nome.clear()
        self.janela.txt_preco.clear()
        self.janela.rad_quilo.setChecked(True)

    def cadastrar_produto(self):
        j = self.janela
        codigo = j.txt_codigo.text().strip()
        nome = j.txt_nome.text().strip()
        if not codigo or not nome:
            QMessageBox.warning(j, "Dados incompletos", "Informe o código e o nome do produto.")
            return
        try:
            preco = numero(j.txt_preco.text())
            if j.rad_quilo.isChecked():
                produto = ProdutoPorQuilo(codigo, nome, preco)
            else:
                produto = ProdutoPorUnidade(codigo, nome, preco)
            self.banca.cadastrar_produto(produto)
            self._limpar_formulario()
            self._atualizar_tudo()
            QMessageBox.information(j, "Cadastro", "Produto cadastrado com sucesso.")
        except (ValueError, FeiraError) as erro:
            self._aviso_erro(erro)

    def buscar_produtos(self, texto):
        produtos = self.banca.buscar_por_nome(texto)
        self.janela.lst_produtos.clear()
        for produto in produtos:
            self.janela.lst_produtos.addItem(str(produto))

    def remover_produto(self):
        item = self.janela.lst_produtos.currentItem()
        if item is None:
            QMessageBox.warning(self.janela, "Remover produto", "Selecione um produto da lista.")
            return
        codigo = item.text().split(" - ", 1)[0]
        resposta = QMessageBox.question(self.janela, "Confirmar", f"Deseja remover o produto {codigo}?")
        if resposta == QMessageBox.StandardButton.Yes:
            try:
                self.banca.remover_produto(codigo)
                self._atualizar_tudo()
            except FeiraError as erro:
                self._aviso_erro(erro)

    def atualizar_combo_produtos(self):
        combo = self.janela.cmb_produto
        codigo_atual = combo.currentData()
        combo.clear()
        for produto in self.banca.listar_produtos():
            combo.addItem(f"{produto.get_codigo()} - {produto.get_nome()} ({dinheiro(produto.get_preco())}/{produto.unidade()})", produto.get_codigo())
        indice = combo.findData(codigo_atual)
        if indice >= 0:
            combo.setCurrentIndex(indice)

    def adicionar_item(self):
        j = self.janela
        codigo = j.cmb_produto.currentData()
        if codigo is None:
            QMessageBox.warning(j, "Venda", "Cadastre ou selecione um produto primeiro.")
            return
        try:
            produto = self.banca.buscar_produto(codigo)
            texto_qtd = j.txt_quantidade.text().strip().replace(",", ".")
            quantidade = float(texto_qtd)
            if produto.unidade() == "un" and quantidade.is_integer():
                quantidade = int(quantidade)
            self.venda_atual.adicionar_item(produto, quantidade)
            self.atualizar_lista_itens()
            j.txt_quantidade.clear()
        except (ValueError, FeiraError) as erro:
            self._aviso_erro(erro)

    def atualizar_lista_itens(self):
        self.janela.lst_itens.clear()
        for item in self.venda_atual.itens:
            self.janela.lst_itens.addItem(str(item))
        self.atualizar_total()

    def remover_item(self):
        indice = self.janela.lst_itens.currentRow()
        if indice < 0:
            QMessageBox.warning(self.janela, "Venda", "Selecione um item para remover.")
            return
        self.venda_atual.remover_item(indice)
        self.atualizar_lista_itens()

    def atualizar_total(self, *_):
        if not hasattr(self, "venda_atual"):
            return
        forma = self.janela.cmb_pagamento.currentText()
        try:
            self.venda_atual.definir_pagamento(forma)
            total = self.venda_atual.total()
            desconto = self.venda_atual.desconto()
            complemento = f" (Pix: -{dinheiro(desconto)})" if desconto else ""
            self.janela.lbl_total.setText(dinheiro(total) + complemento)
        except FeiraError as erro:
            self._aviso_erro(erro)

    def finalizar_venda(self):
        try:
            self.venda_atual.definir_pagamento(self.janela.cmb_pagamento.currentText())
            self.banca.registrar_venda(self.venda_atual)
            QMessageBox.information(self.janela, "Venda finalizada", f"Venda registrada. Total: {dinheiro(self.venda_atual.total())}")
            self.venda_atual = self.banca.nova_venda()
            self.janela.lst_itens.clear()
            self.atualizar_total()
            self._atualizar_resumo()
        except FeiraError as erro:
            self._aviso_erro(erro)

    def cancelar_venda(self):
        self.venda_atual = self.banca.nova_venda()
        self.janela.lst_itens.clear()
        self.janela.cmb_pagamento.setCurrentIndex(0)
        self.atualizar_total()

    def _atualizar_resumo(self):
        j = self.janela
        j.lbl_qtd_produtos.setText(str(len(self.banca.listar_produtos())))
        j.lbl_qtd_vendas.setText(str(self.banca.qtd_vendas()))
        j.lbl_total_vendido_inicio.setText(dinheiro(self.banca.total_vendido()))
        j.lbl_total_vendido.setText("Total vendido: " + dinheiro(self.banca.total_vendido()))

    def _atualizar_tudo(self):
        self.buscar_produtos(self.janela.txt_busca.text())
        self.atualizar_combo_produtos()
        self._atualizar_resumo()
        self.janela.lbl_boas_vindas.setText(f"Bem-vinda à banca, {self.banca.nome_feirante}!")
        self.janela.lbl_feirante.setText(f"Feirante: {self.banca.nome_feirante}")


def carregar_janela():
    arquivo = QFile(str(PASTA / "telas" / "janela_banca.ui"))
    if not arquivo.open(QFile.OpenModeFlag.ReadOnly):
        raise RuntimeError("Não foi possível abrir telas/janela_banca.ui")
    loader = QUiLoader()
    janela = loader.load(arquivo)
    arquivo.close()
    if janela is None:
        raise RuntimeError("Não foi possível carregar a interface do Qt Designer.")
    # Facilita o acesso aos widgets pelo nome definido no Qt Designer.
    from PySide6.QtWidgets import QWidget
    for widget in janela.findChildren(QWidget):
        nome = widget.objectName()
        if nome:
            setattr(janela, nome, widget)
    return janela


def main():
    app = QApplication(sys.argv)
    janela = carregar_janela()
    icone = PASTA / "imagens" / "icone.ico"
    if icone.exists():
        janela.setWindowIcon(QIcon(str(icone)))
        app.setWindowIcon(QIcon(str(icone)))
    janela.setStyleSheet("""
        QMainWindow, QWidget { background: #eeeeea; color: #202820; font-family: Arial; font-size: 10pt; }
        QFrame#menu_lateral { background: #284b35; border-radius: 4px; }
        QFrame#menu_lateral QLabel, QFrame#menu_lateral QPushButton { color: #f4f2e9; }
        QFrame#menu_lateral QPushButton { background: #365f43; border: 0; padding: 11px; text-align: left; }
        QFrame#menu_lateral QPushButton:hover { background: #47734f; }
        QPushButton { background: #365f43; color: white; border: 1px solid #294a34; padding: 8px 12px; border-radius: 3px; }
        QPushButton:hover { background: #47734f; }
        QLineEdit, QComboBox, QListWidget { background: #fafaf7; border: 1px solid #aeb5aa; padding: 6px; }
        QGroupBox, QFrame#card_produtos, QFrame#card_vendas, QFrame#card_total { border: 1px solid #b9c0b5; border-radius: 4px; margin-top: 8px; padding: 8px; }
        QLabel#lbl_boas_vindas, QLabel#titulo_produtos, QLabel#titulo_vendas { font-size: 18pt; font-weight: bold; }
        QLabel#lbl_qtd_produtos, QLabel#lbl_qtd_vendas, QLabel#lbl_total_vendido_inicio { font-size: 20pt; font-weight: bold; color: #284b35; }
    """)
    logo = PASTA / "imagens" / "logo.png"
    if logo.exists():
        janela.lbl_logo.setPixmap(QPixmap(str(logo)))
        janela.lbl_logo.setScaledContents(True)
    AplicacaoBanca(janela)
    janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
