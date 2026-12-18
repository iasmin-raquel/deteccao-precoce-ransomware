# Detecção precoce de ransomware a partir de eventos de arquivo

Projeto da disciplina Segurança de Informação, UFAPE, 2026.2. Grupo 2, Tema 4.

## Equipe

- Iasmin: Scrum Master e desenvolvimento (ambiente, simulador, coleta)
- [preencher]: redação do artigo e fichamento

## Pergunta de pesquisa

Com que antecedência é possível detectar um ransomware simulado, em ambiente controlado, a partir de eventos de arquivo, e qual é o custo em falsos positivos?

## Escopo

**Primeira entrega (18/12/2026):** VM Linux isolada e sem rede, simulador de comportamento de ransomware em Python (sem malware real), coleta inicial de eventos de arquivo e métricas básicas.

**Segunda entrega (data a confirmar):** segundo perfil de ataque, carga normal, extração de características, Random Forest comparado com regra de limiar, métricas finais e artigo completo.

## Estrutura

```
simulador/   simulador de ataque
coleta/      coleta de eventos e cálculo de métricas
deteccao/    detector de teste (protótipo) e avaliação do alerta
dados/       logs e CSVs gerados (não versionados)
docs/        metodologia, ambiente e anotações
```

## Segurança

Nenhum malware real é usado. O simulador só atua em uma pasta de testes dedicada, sua criptografia é reversível (modo `--restore`) e os testes rodam apenas na VM isolada, sem rede.

## Como executar

Somente na VM isolada. Na raiz do repositório:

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
- [x] Simulador (testado na VM: 200 arquivos cifrados em 0,10 s e restaurados com conteúdo idêntico)
- [x] Coletor (testado na VM)
- [x] Métricas básicas (testado na VM: 3.612 eventos em 0,108 s para 200 arquivos)
- [x] Detector de teste, perfil rápido (testado na VM: alerta com 13 de 10.000 arquivos cifrados)
- [ ] Detector de teste, perfil lento (não testado)
