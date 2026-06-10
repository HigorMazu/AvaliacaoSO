# RTOS Simulator - Central Hospitalar em Tempo Real

Projeto em Python para a Avaliacao Parcial 2 de Sistemas Operacionais de Tempo Real.

O sistema simula uma central hospitalar em tempo real, onde processos representam tarefas criticas como Alarme de Emergencia, Ventilador Mecanico, Monitor Cardiaco, Controle de Medicamentos, Tomografia e Prontuario Eletronico. O simulador implementa gerencia de processos, escalonamento, threads reais, concorrencia, exclusao mutua, semaforos, deadlock e memoria paginada.

## Como executar

Requisito:

- Python 3.10 ou superior
- `matplotlib` para gerar graficos opcionais

Passo a passo para executar do zero:

1. Extraia o arquivo `.zip`.
2. Abra um terminal dentro da pasta extraida.
3. Instale as dependencias:

```bash
pip install -r requirements.txt
```

4. Execute:

```bash
python run.py
```

Tambem e possivel executar como modulo:

```bash
python -m src.rtos_sim
```

Para uma apresentacao rapida, entre no menu e escolha:

```text
14 - Demonstracao automatica completa
```

Se o comando `python` nao existir no computador, instale Python 3.10+ ou use o comando equivalente configurado na maquina, como `py run.py` em algumas instalacoes do Windows.

Sem `matplotlib`, o simulador principal continua funcionando. Apenas os graficos da opcao de relatorio ficam indisponiveis.

## O que demonstrar na apresentacao

1. Abrir o sistema pelo terminal.
2. Criar um processo manualmente no menu.
3. Listar processos e mostrar PID, prioridade, tempo, estado e deadline.
4. Bloquear, desbloquear e alterar prioridade de um processo.
5. Rodar os escalonadores FIFO, Round Robin, Prioridade e EDF.
6. Mostrar tempos de espera, resposta, deadlines e processos concluidos.
7. Executar a corrida sem mutex e depois com mutex.
8. Executar produtor-consumidor com semaforos.
9. Executar simulacao de deadlock e prevencao por ordenacao de locks.
10. Executar gerencia de memoria com FIFO e LRU.
11. Mostrar a comparacao automatica dos cinco escalonadores.
12. Mostrar o monitor visual textual com PRONTO, EXECUTANDO, BLOQUEADO e FINALIZADO.

## Cenario hospitalar padrao

| Processo | Prioridade | Execucao | Deadline | Quantum |
|---|---:|---:|---:|---:|
| Alarme Emergencia | 1 | 2 | 3 | 1 |
| Ventilador Mecanico | 1 | 4 | 7 | 1 |
| Monitor Cardiaco | 2 | 5 | 9 | 1 |
| Controle Medicamentos | 2 | 4 | 16 | 1 |
| Tomografia | 4 | 7 | 13 | 2 |
| Prontuario Eletronico | 5 | 3 | 28 | 2 |

## Estrutura

```text
run.py
requirements.txt
src/
  rtos_sim/
    cli.py
    demo.py
    memory.py
    models.py
    process_manager.py
    resources.py
    schedulers.py
    simulation.py
    metrics.py
    reporting.py
docs/
  pdf/
    documento_tecnico.pdf
    slides.pdf
  checklist_requisitos.md
  documento_tecnico.md
  perguntas_tecnicas.md
  roteiro_apresentacao.md
  slides.md
```

## Funcionalidades implementadas

- Criacao, finalizacao, bloqueio, desbloqueio e mudanca de prioridade de processos.
- Estados exibidos: NOVO, PRONTO, EXECUTANDO, BLOQUEADO e FINALIZADO.
- Processos com PID, prioridade, tempo de execucao, deadline, quantum e paginas de memoria.
- Threads reais com `threading.Thread` para motor de simulacao, monitoramento e demos concorrentes.
- Escalonadores FIFO, Round Robin, Prioridade, EDF e SJF.
- Tempo de espera, tempo de resposta, deadline e finalizacao.
- Regiao critica com contador compartilhado e mutex.
- Produtor-consumidor com semaforos.
- Simulacao de deadlock e prevencao por ordenacao de recursos.
- Memoria paginada com substituicao FIFO e LRU.
- Interface de terminal com menus navegaveis.
- Estatisticas avancadas: medias de espera, resposta, turnaround, throughput e deadlines.
- Comparacao automatica entre FIFO, Round Robin, Prioridade, EDF e SJF.
- Relatorio PDF da sessao atual com metricas, graficos, valores e conclusao automatica.
- Graficos opcionais da comparacao automatica com `matplotlib`.
- Monitor visual textual em tempo real.

## Opcoes principais do menu

- `9`: compara automaticamente todos os escalonadores.
- `14`: executa a demonstracao completa.
- `15`: gera relatorio PDF da sessao atual em `reports/`, usando somente os processos criados/listados no gerenciador.
- `16`: executa o monitor visual em tempo real.

## Entrega

O arquivo final de entrega deve conter:

- Codigo-fonte completo em `src/` e `run.py`.
- Instrucoes de execucao neste `README.md`.
- Dependencias em `requirements.txt`.
- Documento tecnico em `docs/pdf/documento_tecnico.pdf`.
- Slides em `docs/pdf/slides.pdf`.

Os arquivos `checklist_requisitos.md`, `roteiro_apresentacao.md` e `perguntas_tecnicas.md` sao materiais de apoio para a equipe. Eles ajudam na preparacao, mas nao sao obrigatorios para o pacote final de avaliacao.
