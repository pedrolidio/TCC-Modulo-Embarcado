# Makefile para Linux (Raspberry Pi)
VENV = .venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip

.PHONY: help setup install dev start clean

help:
	@echo "--- Comandos Disponiveis ---"
	@echo "  make install  - Cria o ambiente virtual e instala dependencias"
	@echo "  make start    - Roda a aplicacao"
	@echo "  make dev      - Roda a aplicacao (atalho para start)"
	@echo "  make clean    - Remove arquivos de cache e o ambiente virtual"

# Instalação do Projeto (cria a pasta .venv e instala as dependências)
install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo ">>> Setup concluido! Use 'make dev' para rodar."

# Execução
start:
	$(PYTHON) -m src.main

# Atalho para desenvolvimento
dev: start

# Limpeza de diretório
clean:
	rm -rf $(VENV)
	find . -type d -name "__pycache__" -exec rm -rf {} +
