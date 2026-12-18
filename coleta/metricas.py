#!/usr/bin/env python3
"""
Métricas básicas da primeira entrega.

Lê o CSV de eventos do coletor e o log do simulador e calcula:
  - total de eventos por tipo
  - eventos por segundo (média e pico em janelas de 1 s)
  - tempo de execução do ataque (do "inicio" ao "fim" no log do simulador)
  - número de arquivos cifrados (linhas "criptografar" no log do simulador)

Sem argumentos, usa os arquivos mais recentes de dados/.
"""

import argparse
import csv
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ_PROJETO / "dados"


def mais_recente(padrao):
    """O arquivo mais novo de dados/ que segue o padrão (o nome tem data e hora)."""
    candidatos = sorted(PASTA_DADOS.glob(padrao))
    if not candidatos:
        sys.exit(f"Nenhum arquivo {padrao} em {PASTA_DADOS}.")
    return candidatos[-1]


def ler_csv(caminho):
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def ler_horario(texto):
    return datetime.fromisoformat(texto)


def metricas_eventos(eventos):
    """Contagem por tipo, média e pico de eventos por segundo."""
    por_tipo = Counter(evento["tipo"] for evento in eventos)
    em_arquivos = sum(1 for evento in eventos if evento["diretorio"] == "0")

    horarios = [ler_horario(evento["horario"]) for evento in eventos]
    primeiro, ultimo = min(horarios), max(horarios)
    duracao = (ultimo - primeiro).total_seconds()

    # Pico: agrupa os eventos pelo segundo em que ocorreram (janela de 1 s)
    por_segundo = Counter(horario.replace(microsecond=0) for horario in horarios)
    segundo_pico, eventos_no_pico = por_segundo.most_common(1)[0]

    # Se todos os eventos caem no mesmo milissegundo, a duração é zero e a
    # média não faz sentido; nesse caso mostramos só o pico.
    media = len(eventos) / duracao if duracao > 0 else None

    return {
        "por_tipo": por_tipo,
        "total": len(eventos),
        "em_arquivos": em_arquivos,
        "em_diretorios": len(eventos) - em_arquivos,
        "duracao": duracao,
        "media_por_segundo": media,
        "segundo_pico": segundo_pico,
        "eventos_no_pico": eventos_no_pico,
    }


def metricas_simulador(linhas):
    """Tempo de execução e arquivos cifrados, a partir do gabarito do simulador."""
    inicio = next(ler_horario(l["horario"]) for l in linhas if l["operacao"] == "inicio")
    fins = [ler_horario(l["horario"]) for l in linhas if l["operacao"] == "fim"]
    fim = fins[0] if fins else ler_horario(linhas[-1]["horario"])  # ataque interrompido
    cifrados = sum(1 for l in linhas if l["operacao"] == "criptografar")
    return {"tempo_execucao": (fim - inicio).total_seconds(),
            "arquivos_cifrados": cifrados,
            "concluido": bool(fins)}


def main():
    parser = argparse.ArgumentParser(
        description="Calcula as métricas básicas a partir do CSV de eventos e do log do simulador.")
    parser.add_argument("--eventos", default=None,
                        help="CSV do coletor (padrão: o eventos_*.csv mais recente em dados/)")
    parser.add_argument("--log-simulador", default=None,
                        help="log do simulador (padrão: o simulador_*.csv mais recente em dados/)")
    args = parser.parse_args()

    caminho_eventos = Path(args.eventos) if args.eventos else mais_recente("eventos_*.csv")
    caminho_log = Path(args.log_simulador) if args.log_simulador else mais_recente("simulador_*.csv")

    eventos = ler_csv(caminho_eventos)
    if not eventos:
        sys.exit(f"{caminho_eventos} não tem eventos.")
    ev = metricas_eventos(eventos)
    sim = metricas_simulador(ler_csv(caminho_log))

    print(f"Eventos:   {caminho_eventos.name}")
    print(f"Simulador: {caminho_log.name}")
    print()
    print("Eventos por tipo:")
    for tipo, quantidade in ev["por_tipo"].most_common():
        print(f"  {tipo:<16} {quantidade:>6}")
    print(f"  {'TOTAL':<16} {ev['total']:>6}  "
          f"({ev['em_arquivos']} em arquivos, {ev['em_diretorios']} em diretórios)")
    print()
    print(f"Janela de eventos:      {ev['duracao']:.3f} s (do primeiro ao último evento)")
    if ev["media_por_segundo"] is not None:
        print(f"Média de eventos/s:     {ev['media_por_segundo']:.0f}")
    print(f"Pico em janela de 1 s:  {ev['eventos_no_pico']} eventos "
          f"(segundo {ev['segundo_pico'].strftime('%H:%M:%S')})")
    print()
    print(f"Tempo de execução:      {sim['tempo_execucao']:.3f} s"
          + ("" if sim["concluido"] else " (ataque interrompido, sem linha 'fim')"))
    print(f"Arquivos cifrados:      {sim['arquivos_cifrados']}")


if __name__ == "__main__":
    main()
