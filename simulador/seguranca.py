"""Guarda de segurança: garante que o simulador só toque na pasta de testes."""

import os
import sys
from pathlib import Path

from config import DIRETORIOS_PROIBIDOS, PASTA_TESTES


def validar_alvo(caminho_informado):
    """Devolve o caminho absoluto do alvo ou encerra o programa se ele for perigoso.

    O resolve() segue links simbólicos e resolve "..", então um caminho como
    ~/sandbox_ransomware/../Documentos vira ~/Documentos e é recusado.
    """
    # Se a própria pasta de testes for um link, ela pode apontar para qualquer lugar
    if PASTA_TESTES.is_symlink():
        sys.exit(f"RECUSADO: {PASTA_TESTES} é um link simbólico.")

    alvo = Path(caminho_informado).expanduser().resolve()
    pasta_permitida = PASTA_TESTES.resolve()

    if alvo in DIRETORIOS_PROIBIDOS:
        sys.exit(f"RECUSADO: '{alvo}' é a raiz, a home ou um diretório do sistema.")

    if alvo != pasta_permitida and pasta_permitida not in alvo.parents:
        sys.exit(f"RECUSADO: '{alvo}' está fora da pasta de testes ({pasta_permitida}).")

    if Path.home().resolve() not in alvo.parents:
        sys.exit(f"RECUSADO: '{alvo}' não está dentro da home do usuário.")

    return alvo


def recusar_root():
    """Rodando como root, um erro de caminho teria efeito no sistema todo."""
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        sys.exit("RECUSADO: não rode o simulador como root (sem sudo).")


def percorrer_arquivos(alvo):
    """Todos os arquivos comuns da pasta, em ordem alfabética.

    Links simbólicos (de pasta ou de arquivo) são ignorados, para que um link
    dentro da pasta de testes não leve o simulador para fora dela.
    """
    for pasta_atual, subpastas, arquivos in os.walk(alvo, followlinks=False):
        subpastas.sort()
        for nome in sorted(arquivos):
            caminho = Path(pasta_atual) / nome
            if caminho.is_file() and not caminho.is_symlink():
                yield caminho
