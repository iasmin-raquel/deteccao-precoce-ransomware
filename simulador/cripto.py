"""Criptografia reversível do simulador (Fernet, da biblioteca cryptography)."""

import base64
import sys

from cryptography.fernet import Fernet

from config import ARQUIVO_CHAVE


def carregar_ou_criar_chave():
    """Reaproveita a chave existente; só cria uma nova se não houver nenhuma.

    Se uma segunda execução gerasse chave nova por cima da antiga, os arquivos
    cifrados na primeira ficariam irrecuperáveis.
    """
    if ARQUIVO_CHAVE.exists():
        return Fernet(ARQUIVO_CHAVE.read_bytes())
    chave = Fernet.generate_key()
    ARQUIVO_CHAVE.write_bytes(chave)
    print(f"Chave nova salva em {ARQUIVO_CHAVE}")
    return Fernet(chave)


def carregar_chave_existente():
    """Usada no restore: sem a chave salva não há como decifrar."""
    if not ARQUIVO_CHAVE.exists():
        sys.exit(f"Chave não encontrada em {ARQUIVO_CHAVE}. Sem ela não há como decifrar.")
    return Fernet(ARQUIVO_CHAVE.read_bytes())


def cifrar(fernet, dados):
    """O Fernet devolve o resultado em base64 (só letras e números), o que baixa
    a entropia para uns 6 bits por byte. Decodificamos para bytes brutos, que
    ficam perto de 8 bits por byte, como o conteúdo gerado por ransomware real.
    """
    return base64.urlsafe_b64decode(fernet.encrypt(dados))


def decifrar(fernet, dados_cifrados):
    """Faz o caminho inverso: volta para base64 e decifra."""
    return fernet.decrypt(base64.urlsafe_b64encode(dados_cifrados))
