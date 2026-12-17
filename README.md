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
dados/       logs e CSVs gerados (não versionados)
docs/        metodologia, ambiente e anotações
```

## Segurança

Nenhum malware real é usado. O simulador só atua em uma pasta de testes dedicada, sua criptografia é reversível (modo `--restore`) e os testes rodam apenas na VM isolada, sem rede.

## Como executar

Em construção.

## Status

- [x] Estrutura do repositório
- [ ] VM isolada com snapshot
- [ ] Simulador
- [ ] Coletor
- [ ] Métricas básicas
