# Relatorio de Auditoria - RTOS Simulator

## Escopo

Auditoria realizada comparando codigo-fonte, documentacao, dependencias, estrutura e ZIP final com os requisitos da avaliacao de Sistemas Operacionais de Tempo Real.

## Status dos requisitos obrigatorios

| Requisito | Status | Evidencia |
|---|---|---|
| Simulador de Sistema Operacional de Tempo Real | Atendido | Tema e fluxo implementados em `README.md`, `demo.py` e `cli.py`. |
| Criacao de processos | Atendido | `ProcessManager.create_process` e menu `1 - Create process`. |
| Finalizacao de processos | Atendido | `terminate_process`, `finish` e finalizacao automatica no `SimulationEngine`. |
| Alteracao de estados | Atendido | Estados `NEW`, `READY`, `RUNNING`, `BLOCKED`, `FINISHED` em `models.py`. |
| Bloqueio e desbloqueio | Atendido | `block_process`, `unblock_process` e menus 3/4. |
| Controle de prioridades | Atendido | Campo `priority`, `change_priority` e escalonador por prioridade. |
| PID | Atendido | PIDs gerados por `itertools.count` no `ProcessManager`. |
| Prioridade | Atendido | Campo obrigatorio no processo e exibicao na tabela. |
| Tempo de execucao | Atendido | `total_time`, `remaining_time` e `execute`. |
| Estado do processo | Atendido | `ProcessState` e tabela de processos. |
| Deadline ou quantum | Atendido | Ambos implementados: `deadline` e `quantum`. |
| Multithreading real da linguagem | Atendido | `SimulationEngine`, `ProcessMonitor` e demos com `threading.Thread`. |
| Concorrencia | Atendido | Demos de corrida, produtor-consumidor e motor/monitor concorrentes. |
| Compartilhamento de recursos | Atendido | Contador, buffer, log e locks de recursos compartilhados. |
| Pelo menos 2 escalonadores | Atendido | FIFO, Round Robin, Prioridade, EDF e SJF. |
| Fila/ordem de execucao | Atendido | Round Robin mantem fila interna; eventos exibem ordem de execucao. |
| Tempo de espera | Atendido | Campo `waiting_time` calculado no motor. |
| Tempo de resposta | Atendido | Campo `response_time` registrado na primeira execucao. |
| Processos concluidos | Atendido | Estado `FINISHED` e `finish_time` exibidos. |
| Mutex | Atendido | `threading.Lock` em contador, log, buffer e recursos. |
| Semaforos | Atendido | `BoundedBuffer` usa `threading.Semaphore`. |
| Condicao de corrida | Atendido | `run_race_condition_demo` compara contador sem/com mutex. |
| Protecao de recurso compartilhado | Atendido | Locks em contador seguro, log, buffer e gerenciador de processos. |
| Cenario de sincronizacao | Atendido | Produtor-consumidor com buffer limitado. |
| Simulacao ou prevencao de deadlock | Atendido | `run_deadlock_demo` simula espera circular e previne por ordenacao. |
| Implementacao propria | Atendido | Algoritmos escritos no projeto; apenas biblioteca padrao usada. |
| Modularizacao | Atendido | Codigo separado em modelos, gerencia, escalonadores, memoria, recursos, simulacao e CLI. |
| Interface por terminal | Atendido | Menu navegavel em `cli.py`. |
| Exibicao de estados/resultados | Atendido | Tabela de processos, logs, estatisticas e demos. |
| Gerenciamento de memoria na demonstracao | Atendido | `MemoryManager`, page hit/fault, FIFO e LRU. |

## Consistencia entre artefatos

| Item | Status | Observacao |
|---|---|---|
| Codigo-fonte x Documento tecnico | Atendido | Documento descreve apenas funcionalidades presentes no codigo. |
| Codigo-fonte x Slides | Atendido | Slides citam os mesmos modulos e algoritmos implementados. |
| README x Estrutura | Atendido | README atualizado com `docs/pdf/`, `src/`, `run.py` e dependencias. |
| Dependencias x Codigo | Atendido | `requirements.txt` informa uso exclusivo da biblioteca padrao. |
| ZIP x Entregaveis | Atendido apos correcao | ZIP final foi reduzido aos entregaveis obrigatorios. |

## Itens corrigidos

- README atualizado para orientar execucao do zero apos extrair o ZIP.
- README atualizado para apontar explicitamente `docs/pdf/documento_tecnico.pdf` e `docs/pdf/slides.pdf`.
- Documento tecnico ajustado para conter secoes explicitas de `Algoritmos utilizados` e `Explicação técnica`.
- Documento tecnico confirmado com `Dificuldades Encontradas` e `Conclusão`.
- PDFs do documento tecnico e dos slides regenerados apos ajustes.
- ZIP final recompactado com estrutura correta e somente entregaveis relevantes.

## Itens ja conformes

- Codigo compila sem erro.
- Menu abre corretamente por `python run.py`.
- Demos obrigatorias executam: FIFO, Round Robin, EDF, mutex, semaforos, deadlock e memoria FIFO/LRU.
- Projeto usa apenas biblioteca padrao.
- Separacao de responsabilidades esta clara.
- Materiais de apoio existem fora do pacote final para preparacao da equipe.

## Possiveis riscos para a avaliacao

- A demonstracao de deadlock usa timeout para evitar travar o programa. Isso deve ser explicado como simulacao controlada de uma espera circular.
- A fila de execucao aparece principalmente pelos eventos/logs da simulacao. Durante a apresentacao, e importante mostrar a ordem dos eventos para evidenciar o escalonamento.
- O projeto e via terminal, nao grafico. Isso atende ao enunciado, mas a fluidez visual depende da clareza da demonstracao no menu.

## Recomendacoes antes da entrega final

- Testar `python run.py` no computador que sera usado em sala.
- Demonstrar a opcao `14 - Complete automatic demo` antes da apresentacao para confirmar ambiente.
- Na apresentacao, dividir as falas por modulo: processos, escalonamento, concorrencia, memoria e deadlock.
- Entregar o ZIP final `RTOS_Simulator_AvaliacaoSO.zip`.
