"""Confere os totais do artigo e demonstra o detector com eventos em memória.

Uso: python reproduzir.py
A demonstração só cria o CSV de alerta em uma pasta temporária.
Os CSVs consolidados não têm horários individuais e não alimentam o detector.
"""
import csv
import io
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

DADOS = Path(__file__).resolve().parent / "dados" / "consolidados"


def tabela(arquivo, chave):
    with (DADOS / arquivo).open(encoding="utf-8-sig", newline="") as f:
        registros = list(csv.DictReader(f, delimiter=";"))
    linhas = {linha[chave]: linha for linha in registros}
    if len(linhas) != len(registros):
        raise ValueError(f"Chave repetida em {arquivo}: {chave}")
    return linhas


def calcular():
    eventos = tabela("eventos.csv", "tipo")
    tipos = {"modified", "opened", "closed", "closed_no_write", "created",
             "moved", "deleted"}
    if set(eventos) != tipos:
        raise ValueError("A lista dos sete tipos de evento está incompleta ou divergente.")
    contagens = {tipo: int(linha["quantidade"]) for tipo, linha in eventos.items()}
    if any(n < 0 for n in contagens.values()) or sum(contagens.values()) <= 0:
        raise ValueError("Contagens inválidas.")
    for tipo, linha in eventos.items():
        esperado = "sim" if tipo in {"moved", "deleted"} else "não"
        if linha["tipo_considerado_pela_regra"] != esperado:
            raise ValueError(f"Classificação incorreta do tipo {tipo}")
    execucoes = tabela("execucoes.csv", "condicao")
    if set(execucoes) != {"preparacao", "oficial"}:
        raise ValueError("São necessárias a preparação e a execução oficial.")
    resultados = {}
    for nome, linha in execucoes.items():
        n = int(linha["total_arquivos"])
        cifrados = int(linha["cifrados_no_alerta"])
        ms = int(linha["tempo_alerta_ms"])
        if n <= 0 or not 0 <= cifrados <= n or ms < 0:
            raise ValueError(f"Valores inconsistentes na condição {nome}.")
        resultados[nome] = (ms, cifrados, n, 100 * cifrados / n)
    return contagens, resultados


def demonstrar(tipos, intervalo_ms=10):
    """Submete eventos artificiais à mesma classe usada pelo observador Linux."""
    from watchdog.events import (FileMovedEvent, FileDeletedEvent, FileModifiedEvent,
                                 DirDeletedEvent)
    from deteccao.detector import DetectorPorLimiar

    def evento(tipo, i):
        nome = f"exemplo_{i}.txt"
        return {
            "moved": lambda: FileMovedEvent(nome, f"revisado_{i}.txt"),
            "deleted": lambda: FileDeletedEvent(nome),
            "modified": lambda: FileModifiedEvent(nome),
            "diretorio": lambda: DirDeletedEvent("pasta_teste"),
        }[tipo]()

    # Nenhum dos arquivos de exemplo é criado, movido ou apagado.
    with TemporaryDirectory() as pasta:
        destino = Path(pasta) / "alerta.csv"
        detector = DetectorPorLimiar(20, 500, destino)
        with redirect_stdout(io.StringIO()), patch("deteccao.detector.time.monotonic") as relogio:
            for i, tipo in enumerate(tipos):
                relogio.return_value = i * intervalo_ms / 1000
                detector.on_any_event(evento(tipo, i))
        if not destino.exists():
            return None
        with destino.open(encoding="utf-8", newline="") as f:
            alertas = list(csv.DictReader(f))
        if len(alertas) != 1:
            raise ValueError("O detector deve registrar um único alerta.")
        return int(alertas[0]["eventos_na_janela"])


def percentual(n):
    return f"{n:.2f}%".replace(".", ",")


def main():
    contagens, resultados = calcular()
    total = sum(contagens.values())
    usados = contagens["moved"] + contagens["deleted"]
    print("Dados agregados do artigo (execução oficial)")
    for tipo, n in contagens.items():
        print(f"  {tipo:16} {n:6}")
    print(f"  {usados} de {total} eventos nos dois tipos da regra "
          f"({percentual(100 * usados / total)})")
    for nome, (ms, cifrados, n, pct) in resultados.items():
        print(f"{nome}: {ms} ms, {cifrados} de {n} arquivos ({percentual(pct)})")
    prep, oficial = resultados["preparacao"], resultados["oficial"]
    print(f"Diferença (oficial menos preparação): {oficial[0]-prep[0]:+d} ms, "
          f"{oficial[1]-prep[1]:+d} arquivos.")
    print("\nDemonstração funcional independente, com eventos sintéticos em memória")
    try:
        sem_alerta = demonstrar(["modified"] * 25)
        alerta = demonstrar(["moved", "deleted"] * 11)
    except ModuleNotFoundError as erro:
        if erro.name != "watchdog":
            raise
        raise SystemExit("Falta o watchdog para a demonstração. Consulte o README.") from erro
    if sem_alerta is not None or alerta != 21:
        raise SystemExit("Falha ao verificar o comportamento esperado do detector.")
    print("25 modificações: sem alerta. Sequência de renomeações e exclusões: "
          "alerta com 21 eventos na janela.")
    print("O teste não estima falsos positivos nem mede a latência da VM.")


if __name__ == "__main__":
    main()
