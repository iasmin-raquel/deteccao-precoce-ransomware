#!/usr/bin/env python3
"""
Simulador de comportamento de ransomware, para fins acadêmicos.

NÃO é malware: só atua dentro da pasta de testes (~/sandbox_ransomware),
usa criptografia reversível com a chave salva em arquivo e tem o modo
--restore, que desfaz tudo.

Este arquivo é só o ponto de entrada: lê os argumentos, passa pela guarda
de segurança e chama o módulo de cada modo.
  --preparar N   sinteticos.py
  --atacar       ataque.py
  --restore      restauracao.py
"""

import argparse
import sys

from ataque import atacar
from config import PASTA_TESTES, PAUSA_POR_PERFIL
from restauracao import restaurar
from seguranca import recusar_root, validar_alvo
from sinteticos import preparar


def main():
    parser = argparse.ArgumentParser(
        description="Simulador de comportamento de ransomware (acadêmico, reversível). "
                    f"Só atua em {PASTA_TESTES}.")
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--preparar", type=int, metavar="N",
                      help="cria N arquivos sintéticos na pasta de testes")
    modo.add_argument("--atacar", action="store_true",
                      help="executa o ataque simulado")
    modo.add_argument("--restore", action="store_true",
                      help="decifra tudo e devolve a pasta ao estado original")
    parser.add_argument("--alvo", default=str(PASTA_TESTES),
                        help=f"pasta alvo (padrão e única permitida: {PASTA_TESTES})")
    parser.add_argument("--perfil", choices=sorted(PAUSA_POR_PERFIL), default="rapido",
                        help="rapido: sem pausa; lento: 1 s entre arquivos (padrão: rapido)")
    parser.add_argument("--semente", type=int, default=42,
                        help="semente dos arquivos sintéticos, para reprodutibilidade (padrão: 42)")
    args = parser.parse_args()

    # A guarda roda antes de qualquer modo
    recusar_root()
    alvo = validar_alvo(args.alvo)

    if args.preparar is not None:
        if args.preparar <= 0:
            sys.exit("Informe um número de arquivos maior que zero.")
        alvo.mkdir(parents=True, exist_ok=True)
        preparar(alvo, args.preparar, args.semente)
        return

    if not alvo.is_dir():
        sys.exit(f"A pasta {alvo} não existe. Rode antes com --preparar.")

    if args.atacar:
        atacar(alvo, args.perfil)
    else:
        restaurar(alvo)


if __name__ == "__main__":
    main()
