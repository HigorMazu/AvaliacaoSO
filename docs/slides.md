# Slide 1 - RTOS Simulator

Central Hospitalar em Tempo Real

- Simulador de Sistema Operacional de Tempo Real em Python.
- Tema: processos criticos de uma central hospitalar.
- Objetivo: demonstrar processos, threads, escalonamento, memoria, concorrencia e sincronizacao.

---

# Slide 2 - Problema simulado

- Uma central hospitalar executa tarefas com prazos.
- Exemplos: Alarme de Emergencia, Ventilador Mecanico, Monitor Cardiaco, Tomografia e Prontuario Eletronico.
- Algumas tarefas sao mais criticas que outras.
- O sistema precisa decidir quem usa CPU, memoria e recursos compartilhados.

---

# Slide 3 - Arquitetura

- `ProcessManager`: gerencia ciclo de vida dos processos.
- `Scheduler`: escolhe o proximo processo.
- `SimulationEngine`: executa ticks de CPU em thread real.
- `MemoryManager`: simula paginas, hits e page faults.
- `ResourceManager`: controla locks, semaforos e deadlock.
- `CLI`: interface via terminal.

---

# Slide 4 - Processos

Cada processo possui:

- PID.
- Prioridade.
- Tempo de execucao.
- Estado.
- Deadline.
- Quantum.
- Tempo de espera e resposta.
- Sequencia de paginas.

Cenario padrao:

- Alarme Emergencia.
- Ventilador Mecanico.
- Monitor Cardiaco.
- Controle Medicamentos.
- Tomografia.
- Prontuario Eletronico.

Estados exibidos:

- NOVO, PRONTO, EXECUTANDO, BLOQUEADO, FINALIZADO.

---

# Slide 5 - Escalonamento

Algoritmos implementados:

- FIFO.
- Round Robin.
- Prioridade.
- EDF.
- SJF como extra.

Metricas exibidas:

- Tempo de espera.
- Tempo de resposta.
- Deadline.
- Processos concluidos.

---

# Slide 6 - Threads e concorrencia

- O motor de simulacao roda em `threading.Thread`.
- Um monitor roda em background.
- A demo de corrida usa varias threads no mesmo contador.
- A demo produtor-consumidor usa produtores e consumidores simultaneos.

Resultado esperado:

- Sem mutex: perda de atualizacoes.
- Com mutex: valor final correto.

---

# Slide 7 - Sincronizacao

Produtor-consumidor:

- Buffer limitado.
- Semaforo de espacos vazios.
- Semaforo de itens cheios.
- Mutex para proteger a fila.

Esse cenario mostra sincronizacao e exclusao mutua em uma regiao critica.

---

# Slide 8 - Deadlock

Simulacao:

- Processo 1 pega ventilador e espera leito.
- Processo 2 pega leito e espera ventilador.
- Isso cria espera circular.

Tratamento:

- Timeout detecta o problema.
- Prevencao por ordenacao global de recursos.
- Todos adquirem locks na mesma ordem.

---

# Slide 9 - Memoria

O simulador implementa memoria paginada:

- Page hit.
- Page fault.
- Quadros limitados.
- Substituicao de paginas.

Algoritmos:

- FIFO: remove a pagina mais antiga.
- LRU: remove a menos usada recentemente.

---

# Slide 10 - Demonstracao pratica

Sequencia sugerida:

- Criar/listar processos.
- Alterar estado e prioridade.
- Rodar Round Robin e EDF.
- Comparar escalonadores.
- Mostrar corrida e mutex.
- Mostrar produtor-consumidor.
- Mostrar deadlock.
- Mostrar FIFO e LRU.
- Mostrar comparacao automatica dos escalonadores.
- Gerar relatorio PDF e graficos.
- Mostrar monitor visual em tempo real.

---

# Slide 11 - Estatisticas e comparacao

Metricas adicionadas:

- Tempo medio de espera.
- Tempo medio de resposta.
- Turnaround medio.
- Throughput.
- Processos concluidos.
- Deadlines cumpridas e perdidas.

Comparacao automatica:

- FIFO.
- Round Robin.
- Prioridade.
- EDF.
- SJF.

---

# Slide 12 - Relatorio e graficos

- Opcao 15 gera relatorio PDF da sessao atual.
- O relatorio usa somente os processos criados/listados no gerenciador.
- O relatorio inclui tabela final, metricas e conclusao automatica.
- O relatorio inclui graficos da sessao atual.
- Graficos: espera, resposta, turnaround, cumprimento de deadlines e resumo da sessao.

---

# Slide 13 - Monitor visual

- Opcao 16 mostra snapshots em tempo real.
- PRONTO.
- EXECUTANDO.
- BLOQUEADO.
- FINALIZADO.
- Fila estimada do escalonador.
- Uso de memoria.
- Recursos compartilhados.

---

# Slide 14 - Analise

- EDF e o mais alinhado a tempo real por considerar deadlines.
- Round Robin melhora distribuicao de CPU.
- Prioridade ajuda tarefas criticas, mas pode causar starvation.
- FIFO e simples, porem pouco flexivel.
- LRU tende a aproveitar melhor localidade de referencia na memoria.

---

# Slide 15 - Conclusao

- O sistema implementa os conceitos principais da disciplina.
- A arquitetura foi modularizada por responsabilidade.
- As demos tornam visiveis concorrencia, deadlock, memoria, escalonamento e desempenho.
- O nucleo usa biblioteca padrao; matplotlib e usado apenas nos graficos opcionais.
