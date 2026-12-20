# Detecção precoce de ransomware em Linux a partir de eventos de arquivo

Projeto da disciplina Segurança de Informação, UFAPE, 2026.2. Grupo 2, Tema 4.

## Equipe

- Maria Isabel Tenório de Oliveira
- Iasmin Raquel de Souza Barros (Scrum Master e desenvolvimento do ambiente, simulador e coleta)
- Thiago Ferreira da Silva (thiago.fsilva2@ufape.edu.br)

## Perguntas de pesquisa

1. Quanto tempo decorreu do início da simulação até o primeiro alerta?
2. Quantos arquivos já estavam cifrados no alerta e qual era a fração do total?

Na execução oficial, o detector alertou em **212 ms**, com **11 de 10.000 arquivos cifrados (0,11%)**. O resultado vem de uma única execução no perfil rápido. A medição de falsos positivos em carga normal fica para a próxima etapa.

## Escopo

**Primeira entrega (18/12/2026):** VM Linux isolada e sem rede, simulador de comportamento de ransomware em Python (sem malware real), coleta inicial de eventos de arquivo e métricas básicas.

**Segunda entrega (data a confirmar):** segundo perfil de ataque, carga normal, extração de características, Random Forest comparado com regra de limiar, métricas finais e artigo completo.

## Estrutura

```
simulador/   simulador de ataque
coleta/      coleta de eventos e cálculo de métricas
deteccao/    detector de teste (protótipo) e avaliação do alerta
dados/       dados consolidados e registros locais do experimento
docs/        proposta, ambiente, resultados e fontes do artigo
tests/       testes da regra de limiar e dos dados consolidados
```

## Segurança

Nenhum malware real é usado. O simulador só atua em uma pasta de testes dedicada, sua criptografia é reversível (modo `--restore`) e os testes rodam apenas na VM isolada, sem rede.

## Demonstração em um comando

Com Python 3 e watchdog 7.1.1 instalados, execute na raiz do repositório.

```bash
python reproduzir.py
```

A demonstração lê os [totais consolidados](dados/consolidados/README.md), recalcula os percentuais do artigo e envia eventos artificiais à classe do detector. O teste não executa o simulador e não precisa da máquina virtual. Apenas o CSV do alerta é criado temporariamente. Se precisar instalar a dependência da demonstração, use `python -m pip install watchdog==7.1.1` em um ambiente virtual.

O resultado esperado é de 20.000 renomeações e exclusões entre 180.017 eventos (11,11%). O detector ignora a sequência de modificações e avisa quando a sequência seguinte atinge 21 eventos aceitos dentro da janela. A demonstração verifica a regra e os cálculos. A latência de 212 ms é uma entrada dos dados publicados.

Para conferir os testes automatizados, use `python -m unittest discover -s tests -v`.

- [Proposta, escopo e riscos](docs/proposta.md)
- [Ambiente experimental](docs/ambiente.md)
- [Resultados e comparação](docs/resultados_preliminares.md)
- [Diagrama](docs/artigo/arquitetura.pdf) e [gráfico](docs/artigo/eventos.pdf)
- [Artigo em LaTeX](docs/artigo/main.tex) e [referências em BibTeX](docs/artigo/referencias.bib)

## Experimento original na VM isolada

As instruções abaixo descrevem os exemplos do projeto na VM. O exemplo com 200 arquivos é de preparação. A execução oficial utilizou 10.000 arquivos, com coleta e detecção em paralelo, sem rede e sem SSH. A configuração limitada a cinco segundos abaixo é uma demonstração curta. Na raiz do repositório:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# cria 200 arquivos sintéticos em ~/sandbox_ransomware
python3 simulador/simulador.py --preparar 200

# ataque simulado (perfil rápido); o log vai para dados/simulador_<data>_rapido.csv
python3 simulador/simulador.py --atacar

# desfaz tudo usando a chave em simulador/chave.key
python3 simulador/simulador.py --restore
```

Coleta de eventos durante o ataque, com dois terminais:

```bash
# terminal 1: começa a observar ~/sandbox_ransomware
python3 coleta/coletor.py

# terminal 2: roda o ataque
python3 simulador/simulador.py --atacar

# terminal 1: Ctrl+C. Os eventos ficam em dados/eventos_<data>_<hora>.csv
```

Métricas básicas (usa os arquivos mais recentes de dados/):

```bash
python3 coleta/metricas.py
```

Detector de teste (protótipo, regra de limiar em janela deslizante), num terminal só:

```bash
python3 deteccao/detector.py --duracao 5 &
sleep 1
python3 simulador/simulador.py --atacar
wait
python3 deteccao/avaliar.py      # tempo até o alerta e % de arquivos cifrados no alerta
```

## Status

- [x] Estrutura do repositório
- [x] VM isolada, sem placa de rede, com snapshot `vm-sem-rede`
- [x] Simulador (preparação na VM: 200 arquivos cifrados em 0,111 s e restaurados com conteúdo idêntico)
- [x] Coletor (testado na VM)
- [x] Métricas básicas (testado na VM: 3.612 eventos em 0,108 s para 200 arquivos)
- [x] Detector de teste, perfil rápido (execução oficial: alerta em 212 ms com 11 de 10.000 arquivos cifrados)
- [x] Demonstração da regra com eventos sintéticos e testes automatizados
- [x] Consolidação dos resultados das duas execuções de 10.000 arquivos
- [ ] Detector de teste, perfil lento (não testado)
- [ ] Medições com uso normal e repetição dos testes na VM
