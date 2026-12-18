"""Modo --preparar: cria arquivos sintéticos (sem dados pessoais) na pasta de testes."""

import random

PALAVRAS = (
    "relatorio projeto reuniao orcamento cliente contrato prazo equipe "
    "entrega revisao versao planilha resultado analise proposta servidor "
    "backup rede usuario sistema documento anotacao tarefa semana mes"
).split()


def gerar_texto(gerador, tamanho_bytes):
    """Texto com palavras comuns: entropia baixa, como documentos reais.
    Se os arquivos já fossem aleatórios, cifrar não mudaria a entropia."""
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
    """Cria arquivos em subpastas, com tamanhos entre 2 e 64 KB."""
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
