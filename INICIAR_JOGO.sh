#!/bin/bash

cd -- "$(dirname -- "${BASH_SOURCE[0]}")" || exit 1

finalizar() {
    echo
    read -n 1 -s -r -p "Pressione qualquer tecla para fechar."
    echo
    exit "$1"
}

erro() {
    echo
    echo "ERRO: $1"
    echo
    echo "----- Diagnostico -----"
    command -v python3
    python3 --version 2>/dev/null
    echo "-----------------------"

    finalizar 1
}

echo "=============================================="
echo "       OPERACAO CAPTURA - MODERNO 2D"
echo "=============================================="
echo

# Procurar Python
PY_CMD=""

for cmd in python3.13 python3.12 python3 python; do
    if command -v "$cmd" >/dev/null 2>&1; then
        if "$cmd" -c 'import sys; sys.exit(sys.version_info < (3, 12))' >/dev/null 2>&1; then
            PY_CMD="$cmd"
            break
        fi
    fi
done

if [ -z "$PY_CMD" ]; then
    erro "Python 3.12 ou mais recente nao encontrado."
fi

echo "[1/3] Python encontrado."
"$PY_CMD" --version

# Criar ambiente virtual
if [ ! -x ".venv/bin/python" ]; then
    echo "Criando ambiente virtual..."

    "$PY_CMD" -m venv .venv || \
        erro "Nao foi possivel criar o ambiente virtual."
fi

PY_CMD="./.venv/bin/python"

# Verificar Pygame
if ! "$PY_CMD" -c "import pygame" >/dev/null 2>&1; then
    echo "[2/3] Pygame nao encontrado. Instalando..."

    "$PY_CMD" -m pip install pygame==2.6.1 || \
        erro "Nao foi possivel instalar o Pygame."
else
    echo "[2/3] Pygame encontrado."
fi

# Executar jogo
echo "[3/3] Iniciando o jogo..."
echo

"$PY_CMD" operacao_captura.py || \
    erro "O jogo encontrou um problema durante a execucao."

echo
echo "O jogo foi encerrado normalmente."

finalizar 0