"""Modo --restore: desfaz o ataque usando a chave salva."""

from config import EXTENSAO_CIFRADO, EXTENSAO_TEMPORARIA
from cripto import carregar_chave_existente, decifrar
from seguranca import percorrer_arquivos


def restaurar(alvo):
    fernet = carregar_chave_existente()

    restaurados = 0
    for caminho in list(percorrer_arquivos(alvo)):
        if caminho.suffix != EXTENSAO_CIFRADO:
            continue
        original = caminho.with_name(caminho.name[: -len(EXTENSAO_CIFRADO)])
        original.write_bytes(decifrar(fernet, caminho.read_bytes()))
        caminho.unlink()
        restaurados += 1

    # Sobras de um ataque interrompido no meio (o original ainda existe)
    for sobra in list(percorrer_arquivos(alvo)):
        if sobra.suffix == EXTENSAO_TEMPORARIA:
            sobra.unlink()

    print(f"Arquivos restaurados: {restaurados}")
