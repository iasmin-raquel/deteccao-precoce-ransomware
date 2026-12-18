# Resultados preliminares (primeira entrega)

Execuções feitas na VM descrita em `ambiente.md`, ainda com rede ativa (fase de preparação, antes do snapshot isolado). Servem para validar as ferramentas, não são os resultados finais do artigo.

## Simulador e coleta, perfil rápido, 200 arquivos

| Medida | Valor |
|---|---|
| Arquivos cifrados | 200 |
| Tempo de execução do ataque | 0,111 s |
| Total de eventos coletados | 3.612 (2.612 em arquivos, 1.000 em diretórios) |
| Janela do primeiro ao último evento | 0,108 s |
| Eventos por arquivo cifrado | cerca de 18 |
| Restore | 200 arquivos, conteúdo idêntico ao original (verificado com md5sum) |

Eventos por tipo: modified 1.412, opened 800, closed 400, closed_no_write 400, created 200, moved 200, deleted 200.

Validação da coleta: o log do simulador registra 200 renomeações e 200 exclusões, e o coletor registrou 200 `moved` e 200 `deleted`, sem perda de eventos nessa escala.

## Detector de teste, perfil rápido, 10.000 arquivos

Regra: mais de 20 renomeações/exclusões em uma janela de 500 ms.

| Medida | Valor |
|---|---|
| Tempo até o alerta | 166 ms após o início do ataque |
| Arquivos cifrados no alerta | 13 de 10.000 (0,1%) |
| Detectou antes de 10% / 50% | sim / sim |

A maior parte dos 166 ms corresponde à fase de varredura, que não gera renomeações nem exclusões; depois que a criptografia começa, o alerta sai em poucos arquivos.

## Não testado ainda

- Detector no perfil lento (expectativa teórica: não detecta, porque a janela nunca acumula mais de 2 eventos suspeitos).
- Falsos positivos: não há carga normal ainda. Operações legítimas em massa (por exemplo `rm -r` ou o próprio `--restore`) devem disparar a regra.
- Execuções repetidas: cada medida acima vem de uma única execução.
