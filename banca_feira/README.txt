BANCA DA FEIRA — Projeto Final de Programação Orientada a Objetos
IFRN — Campus São Paulo do Potengi

INTEGRANTES
Victor Alves, Carlos alexandre e Elton Bruno.

REQUISITOS
- Python 3.10 ou superior
- PySide6-Essentials
- Windows, Linux ou macOS

ESTRUTURA DO PROJETO
- main.py: inicia a interface e conecta os botões às classes do modelo.
- modelo/: classes da banca, produtos, vendas e exceções. Não depende do PySide6.
- telas/janela_banca.ui: interface criada no Qt Designer.
- imagens/logo.png: fotografia exibida no menu lateral.
- imagens/icone.ico: ícone da janela no Windows.
- produtos.txt e vendas.txt: arquivos de dados criados na pasta principal.
- teste_modelo.py: testes das classes do modelo.

COMO PREPARAR NO WINDOWS (RECOMENDADO)
1. Extraia o arquivo ZIP.
2. Abra a pasta banca_feira no VS Code. Ela deve ser a pasta que contém main.py.
3. Abra o terminal integrado (Terminal > Novo Terminal).
4. Crie o ambiente virtual:
   python -m venv .venv
5. Ative o ambiente virtual:
   .venv\Scripts\Activate.ps1
6. Instale as dependências:
   python -m pip install -r requirements.txt
7. Execute os testes do modelo:
   python teste_modelo.py
8. Inicie o programa:
   python main.py

SE O POWERSHELL BLOQUEAR A ATIVAÇÃO DO AMBIENTE
Se aparecer uma mensagem dizendo que a execução de scripts foi desabilitada, há duas opções:

Opção A — usar o Prompt de Comando (CMD):
- No VS Code, abra a seta ao lado do botão + do terminal e escolha Command Prompt.
- Execute: .venv\Scripts\activate.bat

Opção B — liberar somente nesta sessão do PowerShell:
- Execute: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
- Depois execute: .\.venv\Scripts\Activate.ps1
A opção B vale apenas para a janela atual do terminal; não muda a política permanentemente.

SOLUÇÃO DE PROBLEMAS

1. “can't open file ... main.py: No such file or directory”
O terminal está na pasta errada. Use dir para listar os arquivos. Entre na pasta banca_feira que contém main.py com:
   cd .\banca_feira
Se a pasta já contém main.py, não entre novamente em outra pasta.

2. “ModuleNotFoundError: No module named 'PySide6'”
O PySide6 não está instalado no Python/ambiente virtual que está executando o programa. Ative .venv e rode:
   python -m pip install -r requirements.txt
Confira com:
   python -m pip show PySide6-Essentials

3. “python” abre a Microsoft Store ou usa outro Python
Com o ambiente virtual ativado, confira:
   python --version
   python -m pip --version
O começo do terminal deve mostrar (.venv). Se não mostrar, ative o ambiente novamente. Não instale a biblioteca em um Python diferente daquele usado para executar main.py.

4. “No module named ...” ao executar teste_modelo.py ou main.py
Confira se o ambiente virtual está ativo e instale novamente as dependências:
   python -m pip install -r requirements.txt

5. A janela não abre ou informa que não conseguiu abrir telas/janela_banca.ui
Confira se a pasta telas está ao lado de main.py e se dentro dela existe janela_banca.ui. Execute o programa a partir da pasta principal do projeto.

6. A imagem ou o ícone não aparecem
Confira se existem imagens/logo.png e imagens/icone.ico. Não renomeie a pasta imagens. Feche e abra o programa novamente depois de substituir uma imagem.

7. O programa abre, mas os produtos ou vendas não aparecem
Os arquivos produtos.txt e vendas.txt ficam na pasta principal, ao lado de main.py. Não os apague se quiser preservar os dados. Se produtos.txt ainda não existir, o sistema começa sem produtos; cadastre-os pela tela.

8. Um erro aparece em vermelho (Traceback)
Copie a mensagem completa do terminal, desde a linha “Traceback” até a última linha, e verifique em qual arquivo e linha o erro aconteceu. Não apague arquivos nem altere o código antes de identificar a causa.

COMO PREPARAR NO LINUX/macOS
Na pasta principal do projeto, execute:
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python teste_modelo.py
   python main.py