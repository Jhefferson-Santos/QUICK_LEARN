#!/bin/bash

cd -- "$(dirname -- "${BASH_SOURCE[0]}")" || exit 1

falhar() {
    printf 'Erro: %s\n' "$1" >&2
    exit "${2:-1}"
}

instalar_uv() (
    instalador=$(mktemp "${TMPDIR:-/tmp}/quick-learn-uv.XXXXXX") || exit 1
    trap 'rm -f -- "$instalador"' EXIT
    url='https://astral.sh/uv/install.sh'

    if command -v curl >/dev/null 2>&1; then
        curl -fsSL --output "$instalador" "$url" || exit "$?"
    elif command -v wget >/dev/null 2>&1; then
        wget -O "$instalador" "$url" || exit "$?"
    else
        falhar 'Instale curl ou wget para que o iniciador possa baixar o uv.'
    fi

    UV_UNMANAGED_INSTALL="$1" sh "$instalador"
)

uv_dir="${XDG_DATA_HOME:-$HOME/.local/share}/quick-learn/bin"
uv_bin=$(command -v uv)
if [[ -z "$uv_bin" ]]; then
    for candidato in "$uv_dir/uv" "${XDG_BIN_HOME:-$HOME/.local/bin}/uv"; do
        if [[ -x "$candidato" ]]; then
            uv_bin="$candidato"
            break
        fi
    done
fi

if [[ -z "$uv_bin" ]]; then
    printf '%s\n' 'Instalando o uv para o usuário atual...'
    instalar_uv "$uv_dir" || falhar 'Não foi possível instalar o uv. Confira sua conexão com a internet.' "$?"
    uv_bin="$uv_dir/uv"
    [[ -x "$uv_bin" ]] || falhar 'O executável do uv não foi encontrado após a instalação.'
fi

printf '%s\n' 'Preparando o Python e as dependências do Quick Learn...'
"$uv_bin" sync --locked --inexact || falhar 'Não foi possível preparar o ambiente do Quick Learn.' "$?"

printf '%s\n' 'Iniciando o Quick Learn...'
"$uv_bin" run --no-sync quick-learn || falhar 'O Quick Learn terminou com erro.' "$?"
