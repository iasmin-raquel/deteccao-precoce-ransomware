# Resultados preliminares (primeira entrega)

As medições foram feitas na VM descrita em [ambiente.md](ambiente.md). Há uma observação por condição. Os tempos incluem a varredura inicial.

## Comparação do detector com 10.000 arquivos

| Condição | Rede da VM | Até o alerta | Cifrados no alerta | Percentual |
|---|---|---:|---:|---:|
| Preparação | Ativa | 166 ms | 13 | 0,13% |
| Oficial | Removida | 212 ms | 11 | 0,11% |

Na execução oficial, o alerta levou 46 ms a mais e havia dois arquivos a menos cifrados. O teste de preparação permite uma comparação descritiva. Não há repetições suficientes para medir a variação nem para atribuir o resultado à rede. Em ambos os casos o alerta ocorreu antes de 10% e de 50%. A regra emitiu um aviso e a execução continuou. O número de arquivos preservados por uma intervenção não foi medido.

## Execução oficial: VM isolada, perfil rápido, 10.000 arquivos

Feita na VM já sem placa de rede e sem SSH (18/12/2026, 02:31 UTC), com o coletor e o detector rodando ao mesmo tempo que o simulador.

| Medida | Valor |
|---|---|
| Arquivos cifrados | 10.000 |
| Tempo de execução do ataque | 12,430 s |
| Total de eventos coletados | 180.017 (130.017 em arquivos, 50.000 em diretórios) |
| Eventos por arquivo cifrado | aproximadamente 18 |
| Janela do primeiro ao último evento | 17,544 s |
| Média de eventos por segundo | 10.261 |
| Pico em janela de 1 s | 31.043 eventos |

Eventos por tipo: modified 70.017, opened 40.000, closed 20.000, closed_no_write 20.000, created 10.000, moved 10.000, deleted 10.000.

Validação da coleta: 10.000 `moved` e 10.000 `deleted`, iguais às 10.000 renomeações e 10.000 exclusões do log do simulador. As duas contagens coincidem com os totais do simulador. Essa conferência não comprova o recebimento de todos os eventos individuais.

Somados, os dois tipos representam **20.000 de 180.017 eventos (11,11%)**. A base inclui arquivos e diretórios. Para o alerta o detector considera apenas arquivos e trabalha em paralelo com o coletor. Consulte o [gráfico por tipo](artigo/eventos.pdf).

Detector de teste (mais de 20 renomeações/exclusões em 500 ms):

| Medida | Valor |
|---|---|
| Tempo até o alerta | 212 ms após o início do ataque |
| Arquivos cifrados no alerta | 11 de 10.000 (0,11%) |
| Detectou antes de 10% / 50% | sim / sim |

Observações:

- A janela de eventos (17,5 s) é maior que a duração do ataque (12,4 s). Como o horário de cada evento é o da chegada ao coletor, a diferença é compatível com atraso na coleta. Os intervalos têm origens diferentes, e essa diferença não permite calcular a latência do detector.
- O ataque levou cerca de 1,24 ms por arquivo, contra 0,55 ms no teste com 200 arquivos. Uma causa possível é a disputa de CPU com o coletor e o detector (a VM tem 2 vCPUs), mas isso não foi verificado.

## Testes de preparação (VM ainda com rede)

### Simulador e coleta, perfil rápido, 200 arquivos

| Medida | Valor |
|---|---|
| Arquivos cifrados | 200 |
| Tempo de execução do ataque | 0,111 s |
| Total de eventos coletados | 3.612 (2.612 em arquivos, 1.000 em diretórios) |
| Janela do primeiro ao último evento | 0,108 s |
| Eventos por arquivo cifrado | cerca de 18 |
| Restore | 200 arquivos, conteúdo idêntico ao original (verificado com md5sum) |

Eventos por tipo: modified 1.412, opened 800, closed 400, closed_no_write 400, created 200, moved 200, deleted 200.

Validação da coleta: o log do simulador registra 200 renomeações e 200 exclusões, e o coletor registrou 200 `moved` e 200 `deleted`. Os totais dos dois tipos coincidem.

### Detector de teste, perfil rápido, 10.000 arquivos

Regra: mais de 20 renomeações/exclusões em uma janela de 500 ms.

| Medida | Valor |
|---|---|
| Tempo até o alerta | 166 ms após o início do ataque |
| Arquivos cifrados no alerta | 13 de 10.000 (0,13%) |
| Detectou antes de 10% / 50% | sim / sim |

O tempo inclui a varredura inicial. A contagem de arquivos considera somente operações de cifragem registradas até o alerta.

## Não testado ainda

- Detector no perfil lento (expectativa teórica: não detecta, porque a janela nunca acumula mais de 2 eventos suspeitos).
- Falsos positivos: não há carga normal ainda. Operações legítimas em massa (por exemplo `rm -r` ou o próprio `--restore`) devem disparar a regra.
- Execuções repetidas: cada medida acima vem de uma única execução.
- Restore verificado byte a byte (md5sum) só no teste de 200 arquivos; com 10.000, o restore informou 10.000 arquivos restaurados, sem comparação de md5.
