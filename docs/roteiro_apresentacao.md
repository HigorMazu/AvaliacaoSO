# Roteiro de Apresentacao

Tempo sugerido: 8 a 12 minutos.

## 1. Abertura

Falar:

> Nosso projeto e um simulador de Sistema Operacional de Tempo Real em Python, com a tematica de uma central hospitalar. Os processos representam tarefas criticas, como Alarme de Emergencia, Ventilador Mecanico, Monitor Cardiaco, Controle de Medicamentos, Tomografia e Prontuario Eletronico.

## 2. Arquitetura

Mostrar a estrutura da pasta e explicar:

- `models.py`: processo e estados.
- `process_manager.py`: ciclo de vida.
- `schedulers.py`: algoritmos.
- `simulation.py`: motor em thread.
- `memory.py`: paginacao.
- `resources.py`: mutex, semaforos e deadlock.
- `cli.py`: menu.

## 3. Demonstracao no terminal

Executar:

```bash
python run.py
```

Passos:

1. Escolher `1 - Create process`.
2. Criar um processo manual com prioridade e deadline.
3. Escolher `2 - List processes`.
4. Escolher `3 - Block process`.
5. Escolher `4 - Unblock process`.
6. Escolher `5 - Change priority`.
7. Escolher `8 - Run scheduler demo`.
8. Usar `rr` ou opcao `2` para Round Robin.
9. Escolher `9 - Compare schedulers`.

## 4. Concorrencia

Executar:

- `10 - Race condition / mutex demo`.

Explicar:

- Varias threads alteram o mesmo contador.
- Sem mutex, a regiao critica perde incrementos.
- Com mutex, o valor final fica correto.

## 5. Semaforos

Executar:

- `11 - Producer-consumer / semaphore demo`.

Explicar:

- O buffer possui capacidade limitada.
- Semaforo de espacos impede produzir alem do limite.
- Semaforo de itens impede consumir vazio.
- Mutex protege a fila.

## 6. Deadlock

Executar:

- `12 - Deadlock demo`.

Explicar:

- Dois processos tentam pegar recursos em ordem inversa.
- O timeout mostra que um deadlock ocorreria.
- A prevencao usa ordenacao global de recursos.

## 7. Memoria

Executar:

- `13 - Memory FIFO/LRU demo`.

Explicar:

- A sequencia de paginas gera hits e page faults.
- FIFO remove a pagina mais antiga.
- LRU remove a pagina menos usada recentemente.

## 8. Fechamento

Falar:

> O projeto atende aos requisitos porque implementa gerencia de processos, escalonamento, threads reais, concorrencia, exclusao mutua, sincronizacao, deadlock, memoria paginada e interface por terminal.

## Divisao sugerida para 5 integrantes

- Integrante 1: tema, objetivo e arquitetura.
- Integrante 2: processos e estados.
- Integrante 3: escalonamento e metricas.
- Integrante 4: concorrencia, mutex e semaforos.
- Integrante 5: memoria, deadlock e conclusao.
