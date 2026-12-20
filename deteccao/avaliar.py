#!/usr/bin/env python3
"""
Avalia um alerta do detector usando o log do simulador como gabarito.

Responde: quanto tempo depois do início do ataque o alerta saiu, e quantos
arquivos já estavam cifrados naquele instante?

Um arquivo conta como cifrado quando a linha "criptografar" dele no log tem
horário menor ou igual ao do alerta. Como os dois horários têm resolução de
milissegundo, empates contam como já cifrados (estimativa conservadora: na
dúvida, considera o pior caso).

Sem argumentos, usa os arquivos mais recentes de dados/.
"""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ_PROJETO / "dados"


def mais_recente(padrao):
    candidatos = sorted(PASTA_DADOS.glob(padrao))
    if not candidatos:
        sys.exit(f"Nenhum arquivo {padrao} em {PASTA_DADOS}.")
    return candidatos[-1]


def ler_csv(caminho):
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def main():
    parser = argparse.ArgumentParser(
        description="Cruza o alerta do detector com o log do simulador.")
    parser.add_argument("--alertas", default=None,
                        help="CSV do detector (padrão: o alertas_*.csv mais recente em dados/)")
    parser.add_argument("--log-simulador", default=None,
                        help="log do simulador (padrão: o simulador_*.csv mais recente em dados/)")
    args = parser.parse_args()

    caminho_log = Path(args.log_simulador) if args.log_simulador else mais_recente("simulador_*.csv")
    log = ler_csv(caminho_log)
    inicio = datetime.fromisoformat(next(l["horario"] for l in log if l["operacao"] == "inicio"))
    horarios_cifrados = [datetime.fromisoformat(l["horario"])
                         for l in log if l["operacao"] == "criptografar"]
    total = len(horarios_cifrados)

    print(f"Simulador: {caminho_log.name} ({total} arquivos cifrados no total)")

    candidatos = sorted(PASTA_DADOS.glob("alertas_*.csv"))
    if args.alertas is None and not candidatos:
        print("Resultado: NÃO DETECTADO (nenhum alerta gravado)")
        return
    caminho_alertas = Path(args.alertas) if args.alertas else candidatos[-1]
    alertas = ler_csv(caminho_alertas)
    if not alertas:
        sys.exit(f"{caminho_alertas} está vazio.")
    alerta = alertas[0]
    horario_alerta = datetime.fromisoformat(alerta["horario"])

    print(f"Alerta:    {caminho_alertas.name}")
    if horario_alerta < inicio:
        # O alerta mais recente é de uma execução anterior: nesta, ninguém alertou
        print("Resultado: NÃO DETECTADO (o alerta mais recente é de uma execução anterior)")
        return

    cifrados_no_alerta = sum(1 for h in horarios_cifrados if h <= horario_alerta)
    percentual = 100 * cifrados_no_alerta / total if total else 0
    tempo_ms = (horario_alerta - inicio).total_seconds() * 1000

    print()
    print(f"Regra:                     mais de {alerta['limiar']} eventos em {alerta['janela_ms']} ms")
    print(f"Tempo até o alerta:        {tempo_ms:.0f} ms após o início do ataque")
    print(f"Cifrados no alerta:        {cifrados_no_alerta} de {total} ({percentual:.2f}%)")
    print(f"Detectou antes de 10%?     {'sim' if percentual < 10 else 'não'}")
    print(f"Detectou antes de 50%?     {'sim' if percentual < 50 else 'não'}")


if __name__ == "__main__":
    main()
