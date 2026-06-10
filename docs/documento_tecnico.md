# Documento Tecnico - RTOS Simulator

## 1. Descricao do sistema

O projeto implementa um simulador de Sistema Operacional de Tempo Real usando Python. A tematica escolhida foi uma central hospitalar em tempo real, na qual processos simulam tarefas criticas como Alarme de Emergencia, Ventilador Mecanico, Monitor Cardiaco, Controle de Medicamentos, Tomografia e Prontuario Eletronico.

O objetivo e demonstrar, de forma pratica, conceitos de sistemas operacionais: gerencia de processos, escalonamento, concorrencia, sincronizacao, deadlock, memoria e compartilhamento de recursos.

## 2. Arquitetura do projeto

O sistema foi dividido por responsabilidade:

- `models.py`: define o processo e seus estados.
- `process_manager.py`: gerencia criacao, bloqueio, desbloqueio, prioridade e finalizacao.
- `schedulers.py`: implementa os algoritmos de escalonamento.
- `simulation.py`: executa o ciclo de simulacao em uma thread real.
- `metrics.py`: calcula estatisticas avancadas dos escalonadores.
- `reporting.py`: compara algoritmos, gera graficos e exporta relatorio.
- `memory.py`: gerencia memoria paginada com FIFO e LRU.
- `resources.py`: implementa recursos compartilhados, mutex, semaforos e deadlock.
- `demo.py`: agrupa cenarios demonstraveis.
- `cli.py`: oferece interface via terminal.

## 3. Funcionalidades implementadas

### Gerencia de processos

Cada processo possui:

- PID.
- Nome.
- Prioridade.
- Tempo total de execucao.
- Tempo restante.
- Deadline.
- Quantum.
- Estado.
- Tempo de espera.
- Tempo de resposta.
- Sequencia de paginas de memoria.

Estados exibidos ao usuario:

- `NOVO`.
- `PRONTO`.
- `EXECUTANDO`.
- `BLOQUEADO`.
- `FINALIZADO`.

Internamente, o codigo mantem os enums tecnicos `NEW`, `READY`, `RUNNING`, `BLOCKED` e `FINISHED`.

O menu permite criar, listar, bloquear, desbloquear, alterar prioridade e finalizar processos.

O cenario hospitalar padrao usa processos com prioridades e deadlines coerentes:

| Processo | Prioridade | Execucao | Deadline | Quantum |
|---|---:|---:|---:|---:|
| Alarme Emergencia | 1 | 2 | 3 | 1 |
| Ventilador Mecanico | 1 | 4 | 7 | 1 |
| Monitor Cardiaco | 2 | 5 | 9 | 1 |
| Controle Medicamentos | 2 | 4 | 16 | 1 |
| Tomografia | 4 | 7 | 13 | 2 |
| Prontuario Eletronico | 5 | 3 | 28 | 2 |

### Threads e multithreading

O projeto usa `threading.Thread` em varios pontos:

- `SimulationEngine`: thread que executa o escalonador.
- `ProcessMonitor`: thread de monitoramento em background.
- Demos de corrida: varias threads acessando o mesmo contador.
- Produtor-consumidor: produtores e consumidores executando em paralelo.
- Deadlock: duas threads disputando recursos em ordem inversa.

### Escalonamento

Foram implementados cinco escalonadores:

- FIFO: executa primeiro o processo criado antes.
- Round Robin: alterna os processos por quantum.
- Prioridade: menor numero significa maior prioridade.
- EDF: escolhe o processo com menor deadline.
- SJF: escolhe o menor tempo restante.

O simulador exibe:

- Fila/ordem de execucao.
- Estados `PRONTO`, `EXECUTANDO`, `BLOQUEADO` e `FINALIZADO`.
- Tempo de espera.
- Tempo de resposta.
- Processos concluidos.
- Deadlines atendidas ou perdidas.

### Concorrencia e exclusao mutua

A demo de corrida mostra o problema de uma regiao critica sem protecao. Varias threads incrementam o mesmo contador. Sem mutex, incrementos sao perdidos. Com `threading.Lock`, o resultado final fica correto.

### Sincronizacao com semaforos

A demo produtor-consumidor usa um buffer limitado:

- Um semaforo controla espacos vazios.
- Outro semaforo controla itens disponiveis.
- Um mutex protege a fila interna.

Esse cenario demonstra coordenacao entre threads e evita acesso simultaneo incorreto.

### Deadlock

O sistema simula dois processos tentando obter dois recursos em ordens opostas:

- Processo 1: ventilador depois leito.
- Processo 2: leito depois ventilador.

Esse caso representa uma espera circular. O simulador usa timeout para detectar que o deadlock ocorreria. Depois demonstra a prevencao por ordenacao global: todos os processos devem adquirir recursos na mesma ordem.

### Memoria

A memoria simula quadros de pagina fixos. Quando um processo solicita uma pagina:

- Se a pagina ja esta carregada, ocorre `hit`.
- Se nao esta carregada, ocorre `page fault`.
- Se a memoria esta cheia, uma pagina e substituida.

Algoritmos:

- FIFO: remove a pagina carregada ha mais tempo.
- LRU: remove a pagina menos usada recentemente.

### Estatisticas avancadas

O modulo `metrics.py` calcula:

- Tempo medio de espera.
- Tempo medio de resposta.
- Tempo medio de turnaround.
- Throughput.
- Quantidade de processos concluidos.
- Quantidade de deadlines cumpridas.
- Quantidade de deadlines perdidas.

### Comparacao automatica

O modulo `reporting.py` executa o mesmo conjunto de processos nos escalonadores FIFO, Round Robin, Prioridade, EDF e SJF. Ao final, exibe uma tabela comparativa com as metricas coletadas, permitindo justificar tecnicamente qual algoritmo teve melhor desempenho em cada criterio.

### Graficos e relatorio

A comparacao automatica dos escalonadores usa o cenario hospitalar padrao para fins demonstrativos. Ja a opcao `15` do menu gera um relatorio em PDF em `reports/rtos_session_report.pdf` usando exclusivamente os processos da sessao atual da aplicacao. Ela nao cria novos processos e nao usa cenarios pre-definidos para alimentar o PDF.

Quando `matplotlib` esta instalado, a rotina de comparacao tambem consegue gerar graficos de:

- Tempo medio de espera.
- Tempo medio de resposta.
- Turnaround medio.
- Throughput.
- Deadlines cumpridas.

### Monitoramento visual

A opcao `16` exibe snapshots em tempo real da simulacao, incluindo processos `PRONTO`, `EXECUTANDO`, `BLOQUEADO`, `FINALIZADO`, fila estimada do escalonador, uso de memoria e recursos compartilhados.

## 4. Algoritmos utilizados

O projeto implementa diretamente os seguintes algoritmos e mecanismos:

- FIFO para escalonamento de processos.
- Round Robin com quantum configuravel.
- Escalonamento por prioridade.
- EDF, escolhendo a tarefa com deadline mais proximo.
- SJF, escolhendo o menor tempo restante.
- FIFO para substituicao de paginas.
- LRU para substituicao de paginas.
- Mutex para exclusao mutua em regioes criticas.
- Semaforos para sincronizacao produtor-consumidor.
- Ordenacao global de recursos para prevencao de deadlock.
- Calculo de metricas agregadas para comparacao de desempenho.

## 5. Explicação técnica

O ciclo de simulacao e executado por `SimulationEngine`, que roda em uma thread real. A cada tick, o motor consulta o `ProcessManager`, recebe a lista de processos prontos, chama o escalonador selecionado e move o processo escolhido para execucao.

Durante a execucao, o processo consome CPU de acordo com seu quantum, solicita uma pagina ao `MemoryManager` e registra eventos em um log protegido por mutex. Se o tempo restante chega a zero, o processo passa para finalizado; caso contrario, retorna para pronto.

O `ProcessMonitor` roda em background e registra periodicamente a quantidade de processos por estado e os quadros de memoria carregados. As demonstracoes de concorrencia usam threads reais para mostrar corrida, exclusao mutua, semaforos e disputa por recursos.

As estatisticas sao calculadas apos a execucao de cada algoritmo, usando os dados ja registrados nos processos. A comparacao automatica recria o mesmo cenario inicial para cada escalonador, garantindo que FIFO, Round Robin, Prioridade, EDF e SJF sejam avaliados nas mesmas condicoes.

## 6. Analise de desempenho

Os algoritmos possuem caracteristicas diferentes:

- FIFO tem implementacao simples, mas pode prejudicar processos curtos ou urgentes.
- Round Robin distribui melhor a CPU, mas pode aumentar trocas de contexto.
- Prioridade favorece tarefas criticas, mas pode causar starvation em tarefas de baixa prioridade.
- EDF e adequado para tempo real porque considera deadline.
- SJF reduz tempo medio de espera, mas exige estimativa do tempo restante.

Complexidades principais:

- FIFO: selecao `O(n)` na implementacao atual.
- Round Robin: manutencao da fila `O(n)` para sincronizar processos prontos.
- Prioridade: selecao `O(n)`.
- EDF: selecao `O(n)`.
- SJF: selecao `O(n)`.
- LRU: escolha de vitima `O(f)`, onde `f` e o numero de quadros.
- Calculo de metricas: `O(n)`, onde `n` e o numero de processos.

## 7. Bibliotecas utilizadas

O projeto usa apenas a biblioteca padrao do Python:

- `threading`.
- `time`.
- `dataclasses`.
- `enum`.
- `collections`.
- `itertools`.
- `pathlib`.
- `textwrap`.

Funcionalidade opcional:

- `matplotlib`, usado para gerar graficos do relatorio.

Nao foram usados simuladores prontos nem bibliotecas que implementem automaticamente os algoritmos exigidos.

## 8. Dificuldades Encontradas

As principais dificuldades tecnicas do projeto sao:

- Manter estados de processos consistentes durante a execucao concorrente.
- Demonstrar condicao de corrida de forma simples e visivel.
- Separar simulacao didatica de execucao real da CPU.
- Representar deadlock sem travar permanentemente o programa.
- Comparar FIFO e LRU com uma sequencia de paginas compreensivel.

## 9. Conclusão

O projeto atende aos requisitos da avaliacao ao implementar um simulador modular, navegavel por terminal e com demonstracoes praticas dos principais conceitos de sistemas operacionais de tempo real. A central hospitalar mostra como tarefas criticas competem por CPU, memoria e recursos compartilhados, exigindo escalonamento, sincronizacao e controle de concorrencia.
