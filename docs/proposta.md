# Detecção precoce de ransomware em Linux a partir de eventos de arquivo

## Problema e objetivo

Um alerta só informa quando a atividade foi reconhecida. Para avaliar a antecedência, queremos saber quanto tempo passou e quantos arquivos já tinham sido cifrados. O objetivo é relacionar as duas medidas em uma mesma execução, sob condições controladas, usando eventos de arquivo em Linux.

## Perguntas e hipótese

1. Quanto tempo decorreu do início da simulação até o primeiro alerta?
2. Quantos arquivos já estavam cifrados no alerta e qual era a fração do total?

A hipótese de trabalho é que, no perfil rápido, a regra avise antes da cifragem de 10% dos arquivos. O critério principal da análise é um percentual estritamente inferior a 10%. O marco de 50% é uma referência secundária. A contagem absoluta distingue resultados abaixo de ambos os marcos.

## Escopo e procedimento

O cenário representa um processo com permissão de escrita em uma pasta de arquivos sintéticos, numa VM Linux isolada. A avaliação cobre o alerta durante a cifragem. Acesso inicial, exfiltração e bloqueio automático ficam fora do escopo.

O coletor e o detector observam a pasta de forma independente. A regra ignora diretórios e soma renomeações e exclusões de arquivos em uma janela móvel de 500 ms. O primeiro total superior a 20 gera um alerta. O horário de início e a quantidade de arquivos cifrados vêm do registro de referência. Empates com o horário do alerta contam como cifrados.

## Riscos e limitações

| Risco | Tratamento ou limitação |
|---|---|
| Atingir arquivos pessoais | Usar somente os arquivos sintéticos da máquina virtual isolada. Manter o snapshot e as restrições de pasta. |
| Misturar dados de execuções | Separar preparação e medição oficial. Identificar os registros pelo ensaio e pela data. |
| Confundir coincidência de totais com integridade dos eventos | Limitar a conclusão às duas contagens verificadas. Reservar a comparação individual para os registros brutos. |
| Generalizar a partir de uma execução | Informar ambiente, perfil e tamanho da amostra. Planejar repetições e atividades legítimas para testar falsos positivos. |
| Expor dados de teste | Manter a chave fora do repositório. Revisar caminhos e nomes antes de divulgar registros. |

## Resultados e continuidade

A [comparação](resultados_preliminares.md) separa os resultados de preparação dos oficiais. A demonstração local verifica a regra com eventos artificiais. Teste no perfil lento, medição de falsos positivos com uso normal, repetições e avaliação de um classificador permanecem atividades futuras.
