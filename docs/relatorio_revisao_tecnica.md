# Relatorio de Revisao Tecnica - RTOS Simulator

## Objetivo

Revisar integralmente o projeto antes de novas mudancas estruturais, validando requisitos obrigatorios, comportamento dos algoritmos, calculo de metricas, concorrencia, memoria, organizacao e qualidade da demonstracao.

## Problemas encontrados

- `simulation.py` continha um bloco residual de estatisticas fora de qualquer funcao, usando variaveis inexistentes (`processos`, `arrival_time`). Esse trecho poderia quebrar a importacao do modulo em um ambiente limpo.
- O cenario padrao ainda usava nomes genericos em ingles, menos aderentes ao contexto hospitalar pedido para a apresentacao.
- A visualizacao textual em tempo real podia mostrar um processo ja finalizado como `RUNNING` durante uma amostragem intermediaria.
- Os PDFs de documentacao estavam desatualizados em relacao ao novo cenario hospitalar.

## Correcoes realizadas

- Removido o bloco residual invalido de `simulation.py`.
- Adicionado snapshot de estados ao log da simulacao: `READY`, `RUNNING`, `BLOCKED` e `FINISHED`.
- Ajustado o monitor visual para nao exibir o mesmo PID simultaneamente como `RUNNING` e `FINISHED`.
- Atualizado o calculo de deadlines perdidas para considerar tambem processos nao finalizados quando o tempo final ultrapassa o deadline.
- Atualizado o cenario padrao para processos hospitalares realistas:
  - Alarme Emergencia.
  - Ventilador Mecanico.
  - Monitor Cardiaco.
  - Controle Medicamentos.
  - Tomografia.
  - Prontuario Eletronico.
- Atualizados README, documento tecnico, slides e roteiro para refletir o cenario atual.

## Requisitos obrigatorios validados

| Requisito | Status | Evidencia |
|---|---|---|
| Gerencia de processos | Atendido | Criacao, listagem, bloqueio, desbloqueio, prioridade e finalizacao no `ProcessManager` e no menu. |
| Estados dos processos | Atendido | `NEW`, `READY`, `RUNNING`, `BLOCKED`, `FINISHED` em `models.py`. |
| Prioridades | Atendido | Campo `priority`, alteracao via menu e escalonador por prioridade. |
| Deadline e quantum | Atendido | Campos `deadline` e `quantum` em cada processo; quantum aplicado na execucao. |
| Threads reais | Atendido | `SimulationEngine`, `ProcessMonitor` e demos com `threading.Thread`. |
| Concorrencia | Atendido | Demos de corrida, produtor-consumidor, monitor e simulador concorrentes. |
| Escalonamento | Atendido | FIFO, Round Robin, Prioridade, EDF e SJF. |
| Exclusao mutua e mutex | Atendido | `threading.Lock` no log, contador, buffer e recursos. |
| Semaforos | Atendido | `BoundedBuffer` usa `threading.Semaphore`. |
| Sincronizacao | Atendido | Produtor-consumidor com buffer limitado. |
| Deadlock | Atendido | Simulacao de espera circular e prevencao por ordenacao global de recursos. |
| Gerenciamento de memoria | Atendido | Page hit/fault, quadros e substituicao FIFO/LRU. |
| Interface de operacao | Atendido | Menu navegavel via terminal. |

## Algoritmos de escalonamento

Todos os algoritmos foram executados com o mesmo conjunto de processos:

- FIFO: seleciona o processo com menor `created_at` e PID.
- Round Robin: usa fila rotativa e respeita quantum por processo.
- Prioridade: menor numero indica maior prioridade.
- EDF: seleciona menor deadline.
- SJF: seleciona menor tempo restante.

Foi validada a invariante para todos os processos concluidos:

```text
turnaround = tempo de espera + tempo total de execucao
```

## Metricas validadas

- Tempo de espera: incrementado para processos em `READY` enquanto outro processo executa.
- Tempo de resposta: registrado na primeira entrada em `RUNNING`.
- Turnaround: calculado como `finish_time - created_at`.
- Deadline: considerada cumprida quando `finish_time <= deadline`.
- Quantum: usado como quantidade maxima de ticks consumidos por execucao.

## Melhorias implementadas

- Cenario hospitalar mais realista e apresentavel.
- Visualizacao mais clara de estados nos logs e no monitor visual.
- Documentacao alinhada com os processos atuais.
- Relatorio tecnico desta revisao.

## Possiveis riscos restantes para a apresentacao

- A simulacao e didatica: ticks representam unidades abstratas de tempo, nao tempo real de CPU.
- O deadlock e demonstrado com timeout para evitar travar a apresentacao; isso deve ser explicado.
- `matplotlib` e necessario apenas para graficos opcionais. Sem ele, o relatorio textual em PDF continua sendo gerado.

## Recomendacoes

- Antes da aula, executar `python run.py` e testar as opcoes 9, 14, 15 e 16.
- Durante a explicacao, mostrar a tabela comparativa dos algoritmos para justificar as metricas.
- Explicar que prioridade e deadline podem levar a decisoes diferentes, especialmente no caso da Tomografia.
