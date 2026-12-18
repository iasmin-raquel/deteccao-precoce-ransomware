#!/usr/bin/env python3
"""
Simulador de comportamento de ransomware, para fins acadêmicos.

NÃO é malware: só atua dentro da pasta de testes (~/sandbox_ransomware),
usa criptografia reversível com a chave salva em arquivo e tem o modo
--restore, que desfaz tudo.

Modos de uso:
  --preparar N   cria N arquivos sintéticos na pasta de testes
  --atacar       executa o ataque simulado (varredura, cópia, criptografia,
                 renomeação e exclusão dos originais)
  --restore      decifra os arquivos e devolve a pasta ao estado original

Cada operação do ataque vira uma linha no log CSV (dados/), com horário
ISO 8601 em milissegundos, operação, arquivo e fase. Esse log é a
referência ("gabarito") para saber quantos arquivos já estavam cifrados
em cada instante.
"""

import argparse
import base64
import csv
import os
import random
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

from cryptography.fernet import Fernet

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------

# Única pasta em que o simulador pode mexer
PASTA_TESTES = Path.home() / "sandbox_ransomware"

# Raiz do repositório (a pasta acima de simulador/)
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_CHAVE = RAIZ_PROJETO / "simulador" / "chave.key"
PASTA_DADOS = RAIZ_PROJETO / "dados"

EXTENSAO_CIFRADO = ".cifrado"
EXTENSAO_TEMPORARIA = ".tmp"

# Caminhos que nunca podem ser alvo, mesmo que alguém altere PASTA_TESTES
DIRETORIOS_PROIBIDOS = {
    Path("/"), Path("/bin"), Path("/boot"), Path("/dev"), Path("/etc"),
    Path("/home"), Path("/lib"), Path("/lib64"), Path("/media"), Path("/mnt"),
    Path("/opt"), Path("/proc"), Path("/root"), Path("/run"), Path("/sbin"),
    Path("/srv"), Path("/sys"), Path("/tmp"), Path("/usr"), Path("/var"),
    Path.home(),
}

# Pausa entre arquivos em cada perfil de ataque (segundos)
PAUSA_POR_PERFIL = {"rapido": 0.0, "lento": 1.0}


# ---------------------------------------------------------------------------
# Guarda de segurança
# ---------------------------------------------------------------------------

def validar_alvo(caminho_informado):
    """Devolve o caminho absoluto do alvo ou encerra o programa se ele for perigoso.

    O resolve() segue links simbólicos, então um link que aponte para a home
    ou para /etc é desmascarado aqui e recusado.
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


# ---------------------------------------------------------------------------
# Criptografia
# ---------------------------------------------------------------------------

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


def cifrar(fernet, dados):
    """O Fernet devolve o resultado em base64 (só letras e números), o que baixa
    a entropia para uns 6 bits por byte. Decodificamos para bytes brutos, que
    ficam perto de 8 bits por byte, como o conteúdo gerado por ransomware real.
    """
    return base64.urlsafe_b64decode(fernet.encrypt(dados))


def decifrar(fernet, dados_cifrados):
    return fernet.decrypt(base64.urlsafe_b64encode(dados_cifrados))


# ---------------------------------------------------------------------------
# Log
# ---------------------------------------------------------------------------

class LogSimulador:
    """Escreve uma linha por operação: horario, operacao, arquivo, fase."""

    def __init__(self, caminho):
        self.caminho = caminho
        self.arquivo = open(caminho, "w", newline="", encoding="utf-8")
        self.escritor = csv.writer(self.arquivo)
        self.escritor.writerow(["horario", "operacao", "arquivo", "fase"])

    def registrar(self, operacao, arquivo, fase):
        horario = datetime.now().astimezone().isoformat(timespec="milliseconds")
        self.escritor.writerow([horario, operacao, str(arquivo), fase])
        self.arquivo.flush()  # grava na hora, para não perder linhas se o processo cair

    def fechar(self):
        self.arquivo.close()


# ---------------------------------------------------------------------------
# Modo --preparar: arquivos sintéticos
# ---------------------------------------------------------------------------

PALAVRAS = (
    "relatorio projeto reuniao orcamento cliente contrato prazo equipe "
    "entrega revisao versao planilha resultado analise proposta servidor "
    "backup rede usuario sistema documento anotacao tarefa semana mes"
).split()


def gerar_texto(gerador, tamanho_bytes):
    """Texto com palavras comuns: entropia baixa, como documentos reais."""
    partes = []
    total = 0
    while total < tamanho_bytes:
        linha = " ".join(gerador.choice(PALAVRAS) for _ in range(12)) + "\n"
        partes.append(linha)
        total += len(linha)
    return "".join(partes)


def gerar_csv(gerador, tamanho_bytes):
    linhas = ["data,produto,quantidade,valor\n"]
    total = len(linhas[0])
    while total < tamanho_bytes:
        linha = (f"2026-{gerador.randint(1, 12):02d}-{gerador.randint(1, 28):02d},"
                 f"{gerador.choice(PALAVRAS)},{gerador.randint(1, 500)},"
                 f"{gerador.uniform(1, 9999):.2f}\n")
        linhas.append(linha)
        total += len(linha)
    return "".join(linhas)


def preparar(alvo, quantidade, semente):
    """Cria arquivos sintéticos em subpastas, com tamanhos entre 2 e 64 KB."""
    gerador = random.Random(semente)  # semente fixa: sempre os mesmos arquivos
    tipos = [("documentos", ".txt", gerar_texto),
             ("notas", ".md", gerar_texto),
             ("planilhas", ".csv", gerar_csv)]

    for indice in range(1, quantidade + 1):
        subpasta, extensao, funcao_geradora = tipos[indice % len(tipos)]
        pasta = alvo / subpasta
        pasta.mkdir(parents=True, exist_ok=True)
        tamanho = gerador.randint(2 * 1024, 64 * 1024)
        caminho = pasta / f"arquivo_{indice:04d}{extensao}"
        caminho.write_text(funcao_geradora(gerador, tamanho), encoding="utf-8")

    print(f"{quantidade} arquivos sintéticos criados em {alvo}")


# ---------------------------------------------------------------------------
# Modo --atacar
# ---------------------------------------------------------------------------

def percorrer_arquivos(alvo):
    """Todos os arquivos comuns da pasta, em ordem. Links simbólicos (de pasta
    ou de arquivo) são ignorados, para que um link dentro da pasta de testes
    não leve o simulador para fora dela."""
    for pasta_atual, subpastas, arquivos in os.walk(alvo, followlinks=False):
        subpastas.sort()
        for nome in sorted(arquivos):
            caminho = Path(pasta_atual) / nome
            if caminho.is_file() and not caminho.is_symlink():
                yield caminho


def listar_arquivos_alvo(alvo):
    """Arquivos que ainda não foram cifrados."""
    return [caminho for caminho in percorrer_arquivos(alvo)
            if caminho.suffix not in (EXTENSAO_CIFRADO, EXTENSAO_TEMPORARIA)]


def atacar(alvo, perfil):
    fernet = carregar_ou_criar_chave()
    pausa = PAUSA_POR_PERFIL[perfil]

    PASTA_DADOS.mkdir(exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
    log = LogSimulador(PASTA_DADOS / f"simulador_{carimbo}_{perfil}.csv")

    inicio = time.monotonic()

    # Fase 1: varredura (descobre o que vai ser atacado)
    log.registrar("inicio", alvo, "inicio")
    arquivos = listar_arquivos_alvo(alvo)
    for caminho in arquivos:
        log.registrar("listar", caminho, "varredura")

    if not arquivos:
        log.fechar()
        sys.exit(f"Nenhum arquivo para atacar em {alvo}. Rode antes com --preparar.")

    # Fases 2 a 5, arquivo por arquivo, como um ransomware real faria
    for caminho in arquivos:
        copia = caminho.with_name(caminho.name + EXTENSAO_TEMPORARIA)
        destino = caminho.with_name(caminho.name + EXTENSAO_CIFRADO)

        shutil.copyfile(caminho, copia)                               # fase 2
        log.registrar("copiar", copia, "copia")

        copia.write_bytes(cifrar(fernet, copia.read_bytes()))         # fase 3
        log.registrar("criptografar", copia, "criptografia")

        copia.rename(destino)                                         # fase 4
        log.registrar("renomear", destino, "renomeacao")

        caminho.unlink()                                              # fase 5
        log.registrar("excluir", caminho, "exclusao")

        if pausa:
            time.sleep(pausa)

    log.registrar("fim", alvo, "fim")
    log.fechar()

    duracao = time.monotonic() - inicio
    print(f"Perfil: {perfil}")
    print(f"Arquivos cifrados: {len(arquivos)}")
    print(f"Tempo de execução: {duracao:.2f} s")
    print(f"Log: {log.caminho}")


# ---------------------------------------------------------------------------
# Modo --restore
# ---------------------------------------------------------------------------

def restaurar(alvo):
    if not ARQUIVO_CHAVE.exists():
        sys.exit(f"Chave não encontrada em {ARQUIVO_CHAVE}. Sem ela não há como decifrar.")
    fernet = Fernet(ARQUIVO_CHAVE.read_bytes())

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


# ---------------------------------------------------------------------------
# Linha de comando
# ---------------------------------------------------------------------------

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
