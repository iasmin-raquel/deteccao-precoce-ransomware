#!/usr/bin/env python3
"""
Coletor de eventos de arquivo, usando watchdog (inotify no Linux).

Fica observando a pasta de testes e grava cada evento em um CSV em dados/,
com horario (ISO 8601 em milissegundos), tipo de evento, caminho, destino
(só para renomeações) e se o alvo é diretório.

Uso típico, com dois terminais:
  terminal 1:  python3 coleta/coletor.py
  terminal 2:  python3 simulador/simulador.py --atacar
  terminal 1:  Ctrl+C para encerrar (ou use --duracao)

O CSV fica em dados/, fora da pasta observada, para que a própria escrita
do coletor não gere eventos e contamine a coleta.
"""

import argparse
import csv
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

PASTA_TESTES = Path.home() / "sandbox_ransomware"
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ_PROJETO / "dados"


class GravadorDeEventos(FileSystemEventHandler):
    """Recebe cada evento do watchdog e escreve uma linha no CSV.

    O watchdog chama on_any_event a partir de uma thread própria, por isso a
    escrita fica protegida por um lock.
    """

    def __init__(self, caminho_csv):
        self.caminho_csv = caminho_csv
        self.arquivo = open(caminho_csv, "w", newline="", encoding="utf-8")
        self.escritor = csv.writer(self.arquivo)
        self.escritor.writerow(["horario", "tipo", "caminho", "destino", "diretorio"])
        self.lock = threading.Lock()
        self.contagem_por_tipo = {}

    def on_any_event(self, evento):
        # O horário é o momento em que o evento chega ao coletor. A diferença
        # para o instante real da operação é pequena (fração de milissegundo).
        horario = datetime.now().astimezone().isoformat(timespec="milliseconds")
        destino = getattr(evento, "dest_path", "") or ""
        with self.lock:
            self.escritor.writerow([horario, evento.event_type, evento.src_path,
                                    destino, int(evento.is_directory)])
            self.arquivo.flush()
            self.contagem_por_tipo[evento.event_type] = (
                self.contagem_por_tipo.get(evento.event_type, 0) + 1)

    def fechar(self):
        with self.lock:
            self.arquivo.close()


def main():
    parser = argparse.ArgumentParser(
        description="Coleta eventos de arquivo (watchdog/inotify) e grava em CSV.")
    parser.add_argument("--pasta", default=str(PASTA_TESTES),
                        help=f"pasta observada, incluindo subpastas (padrão: {PASTA_TESTES})")
    parser.add_argument("--duracao", type=float, default=None,
                        help="encerra sozinho depois de N segundos (padrão: até Ctrl+C)")
    parser.add_argument("--saida", default=None,
                        help="caminho do CSV (padrão: dados/eventos_<data>_<hora>.csv)")
    args = parser.parse_args()

    pasta = Path(args.pasta).expanduser().resolve()
    if not pasta.is_dir():
        sys.exit(f"A pasta {pasta} não existe. Rode antes o simulador com --preparar.")

    PASTA_DADOS.mkdir(exist_ok=True)
    if args.saida:
        caminho_csv = Path(args.saida)
    else:
        carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho_csv = PASTA_DADOS / f"eventos_{carimbo}.csv"

    # Se o CSV ficasse dentro da pasta observada, cada linha gravada geraria
    # um evento novo, que geraria outra linha, sem fim.
    if pasta == caminho_csv.resolve().parent or pasta in caminho_csv.resolve().parents:
        sys.exit("O CSV de saída não pode ficar dentro da pasta observada.")

    gravador = GravadorDeEventos(caminho_csv)
    observador = Observer()
    observador.schedule(gravador, str(pasta), recursive=True)
    observador.start()

    print(f"Observando {pasta} (Ctrl+C para parar)")
    print(f"Gravando em {caminho_csv}")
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
        observador.join()  # espera os eventos pendentes serem gravados
        gravador.fechar()

    total = sum(gravador.contagem_por_tipo.values())
    print(f"\nTotal de eventos: {total}")
    for tipo, quantidade in sorted(gravador.contagem_por_tipo.items()):
        print(f"  {tipo}: {quantidade}")


if __name__ == "__main__":
    main()
