# Makefile para Linux (Raspberry Pi)
VENV = .venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip

.PHONY: help install start dev clean

help:
	@echo "--- Comandos Disponiveis ---"
	@echo "  make install  - Cria o ambiente virtual e instala dependencias"
	@echo "  make start    - Executa a aplicacao"
	@echo "  make dev      - Executa a aplicacao (atalho para start)"
	@echo "  make clean    - Remove arquivos de cache e o ambiente virtual"

# Instalação do Projeto (cria a pasta .venv e instala as dependências)
install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo ">>> Instalação do projeto concluída! Use 'make start' ou 'make dev' para executar."

# Execução
start:
	$(PYTHON) -m src.main

# Atalho para desenvolvimento
dev: start

# Limpeza de diretório
clean:
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +
