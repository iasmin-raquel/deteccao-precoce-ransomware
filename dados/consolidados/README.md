# Dados consolidados da primeira entrega

Os valores foram transcritos de [resultados preliminares](../../docs/resultados_preliminares.md) e das Tabelas 1 e 2 do artigo. O vídeo mostra a execução oficial em 18/12/2026. Não foram gerados horários artificiais para preencher registros ausentes.

- `eventos.csv` contém as sete contagens por tipo da execução oficial. A coluna final identifica se aquele tipo é usado pela regra. O detector descarta diretórios. O total do coletor inclui 130.017 eventos em arquivos e 50.000 em diretórios.
- `execucoes.csv` reúne as duas observações do detector no perfil rápido com 10.000 arquivos. A preparação com 200 arquivos, usada para conferir a restauração, é outro teste.
- O separador é ponto e vírgula. As contagens são inteiras. O tempo até o alerta é dado em milissegundos e inclui a varredura inicial.

O percentual de eventos dos tipos considerados usa a soma das renomeações e exclusões dividida pelo total de eventos. O percentual de arquivos cifrados usa a contagem no instante do aviso dividida pelo total de arquivos. Ambos são multiplicados por 100.

Os totais permitem conferir as contas. Para reconstituir os instantes do alerta e verificar a sequência completa, seriam necessários os CSVs originais do coletor, do detector e do simulador da mesma execução. Eles não acompanham este conjunto. As chaves e os registros locais continuam excluídos do versionamento.
