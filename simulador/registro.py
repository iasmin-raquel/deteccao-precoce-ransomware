"""Log do simulador: a referência ("gabarito") do experimento.

Cada operação vira uma linha CSV com horario (ISO 8601 em milissegundos),
operacao, arquivo e fase. Contando as linhas "criptografar" até um instante,
sabemos quantos arquivos já estavam cifrados naquele momento.
"""

import csv
from datetime import datetime


class LogSimulador:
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
