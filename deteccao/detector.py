#!/usr/bin/env python3
"""
Detector de teste (protótipo) por limiar em janela deslizante.

Observa a pasta de testes em tempo real (watchdog/inotify) e conta os eventos
suspeitos dos últimos JANELA milissegundos. Se a contagem passar do LIMIAR,
emite um ALERTA e grava o horário em dados/alertas_<data>_<hora>.csv.

Eventos suspeitos: renomeações (moved) e exclusões (deleted) de arquivos.
Foram escolhidos porque o simulador gera um de cada por arquivo cifrado e
porque, no uso normal, eles acontecem bem menos que criações e modificações.

É um PROTÓTIPO para a primeira entrega. Limitações conhecidas:
  - um único sinal (contagem), sem entropia nem extensões;
  - um ataque lento o bastante nunca enche a janela;
  - operações legítimas em massa (rm -r, mover uma pasta) também enchem;
  - alerta uma única vez por execução.
"""

import argparse
import csv
import sys
import threading
import time
from collections import deque
from datetime import datetime
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

PASTA_TESTES = Path.home() / "sandbox_ransomware"
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ_PROJETO / "dados"

TIPOS_SUSPEITOS = {"moved", "deleted"}


class DetectorPorLimiar(FileSystemEventHandler):
    def __init__(self, limiar, janela_ms, caminho_csv):
        self.limiar = limiar
        self.janela_s = janela_ms / 1000
        self.janela_ms = janela_ms
        self.caminho_csv = caminho_csv
        # Horários (relógio monotônico) dos eventos suspeitos ainda dentro da janela
        self.horarios_na_janela = deque()
        self.total_suspeitos = 0
        self.alertou = False
        self.lock = threading.Lock()

    def on_any_event(self, evento):
        if evento.is_directory or evento.event_type not in TIPOS_SUSPEITOS:
            return

        with self.lock:
            # O relógio monotônico nunca volta nem pula (não sofre ajuste de
            # horário), então é o certo para medir intervalos.
            agora = time.monotonic()
            self.horarios_na_janela.append(agora)
            self.total_suspeitos += 1

            # Tira da esquerda os eventos que já saíram da janela
            while agora - self.horarios_na_janela[0] > self.janela_s:
                self.horarios_na_janela.popleft()

            if not self.alertou and len(self.horarios_na_janela) > self.limiar:
                self.alertar(evento)

    def alertar(self, evento):
        self.alertou = True
        # Para o registro usamos o relógio de parede, o mesmo do log do
        # simulador, para os dois poderem ser cruzados depois.
        horario = datetime.now().astimezone().isoformat(timespec="milliseconds")
        quantidade = len(self.horarios_na_janela)
        with open(self.caminho_csv, "w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.writer(arquivo)
            escritor.writerow(["horario", "eventos_na_janela", "limiar", "janela_ms",
                               "tipo", "caminho"])
            escritor.writerow([horario, quantidade, self.limiar, self.janela_ms,
                               evento.event_type, evento.src_path])
        print(f"\n*** ALERTA {horario}: {quantidade} eventos suspeitos "
              f"em {self.janela_ms} ms (limiar {self.limiar}) ***")
        print(f"    último evento: {evento.event_type} {evento.src_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Detector de teste: alerta quando há mais de LIMIAR renomeações/exclusões "
                    "em uma janela de JANELA ms.")
    parser.add_argument("--pasta", default=str(PASTA_TESTES),
                        help=f"pasta observada (padrão: {PASTA_TESTES})")
    parser.add_argument("--limiar", type=int, default=20,
                        help="eventos suspeitos na janela para alertar (padrão: 20)")
    parser.add_argument("--janela", type=int, default=500, metavar="MS",
                        help="tamanho da janela em milissegundos (padrão: 500)")
    parser.add_argument("--duracao", type=float, default=None,
                        help="encerra sozinho depois de N segundos (padrão: até Ctrl+C)")
    args = parser.parse_args()

    pasta = Path(args.pasta).expanduser().resolve()
    if not pasta.is_dir():
        sys.exit(f"A pasta {pasta} não existe. Rode antes o simulador com --preparar.")

    PASTA_DADOS.mkdir(exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho_csv = PASTA_DADOS / f"alertas_{carimbo}.csv"

    detector = DetectorPorLimiar(args.limiar, args.janela, caminho_csv)
    observador = Observer()
    observador.schedule(detector, str(pasta), recursive=True)
    observador.start()

    print(f"Detector ativo em {pasta}: alerta com mais de {args.limiar} "
          f"renomeações/exclusões em {args.janela} ms")
    inicio = time.monotonic()
    try:
        while observador.is_alive():
            if args.duracao is not None and time.monotonic() - inicio >= args.duracao:
                break
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    finally:
        observador.stop()
        observador.join()

    print(f"\nEventos suspeitos vistos: {detector.total_suspeitos}")
    if detector.alertou:
        print(f"Alerta gravado em {caminho_csv}")
    else:
        print("Nenhum alerta emitido.")


if __name__ == "__main__":
    main()
