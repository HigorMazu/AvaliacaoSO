# Perguntas Tecnicas e Respostas

## Qual algoritmo de escalonamento foi utilizado e por que?

O projeto implementa FIFO, Round Robin, Prioridade, EDF e SJF. Para tempo real, o EDF e o mais adequado porque escolhe o processo com deadline mais proximo. Round Robin tambem foi usado para demonstrar compartilhamento justo de CPU por quantum.

## Como ocorre a sincronizacao entre threads?

A sincronizacao ocorre com `threading.Lock` e `threading.Semaphore`. Locks protegem regioes criticas, como contador compartilhado, log e buffer. Semaforos coordenam produtor-consumidor.

## Onde existem regioes criticas?

Regioes criticas aparecem no contador compartilhado, na fila do buffer, no log e nas estruturas do gerenciador de processos. Elas sao protegidas por mutex para evitar atualizacoes simultaneas incorretas.

## Como o deadlock foi tratado?

O deadlock e simulado com duas threads pegando recursos em ordem inversa. O sistema usa timeout para detectar que uma espera circular ocorreria. A prevencao e feita adquirindo todos os recursos em uma ordem global fixa.

## Como ocorre a substituicao de paginas?

Quando a memoria esta cheia e uma nova pagina precisa entrar, o `MemoryManager` escolhe uma vitima. Em FIFO, sai a pagina carregada ha mais tempo. Em LRU, sai a pagina usada menos recentemente.

## Qual a diferenca entre FIFO e LRU?

FIFO considera apenas a ordem de chegada da pagina na memoria. LRU considera historico de uso recente. Por isso, LRU costuma ser melhor quando ha localidade de referencia, mas precisa manter informacao de ultimo acesso.

## Como o sistema evita condicao de corrida?

O sistema evita corrida usando `threading.Lock`. Na demo, a versao sem mutex perde incrementos. A versao segura envolve a leitura, soma e escrita do contador dentro do lock.

## Qual a complexidade do algoritmo implementado?

Na implementacao atual, FIFO, Prioridade, EDF e SJF fazem selecao em `O(n)`, onde `n` e o numero de processos prontos. Round Robin mantem uma fila e tambem sincroniza os prontos em `O(n)`. LRU escolhe vitima em `O(f)`, onde `f` e o numero de quadros.

## Como ocorre o gerenciamento da memoria?

Cada processo possui uma sequencia de paginas. A cada tick, o processo solicita uma pagina. O gerenciador verifica hit ou page fault. Se faltar espaco, usa FIFO ou LRU para substituir uma pagina.

## Como funciona o compartilhamento de recursos?

Recursos como leito e ventilador sao representados por locks. Um processo precisa adquirir os locks antes de usar os recursos. Para evitar deadlock, a versao segura adquire os locks em ordem definida.

## O que e tempo de resposta?

E o tempo entre a criacao do processo e a primeira vez em que ele recebe CPU. No simulador, esse valor e registrado quando o processo entra em `RUNNING` pela primeira vez.

## O que e tempo de espera?

E o tempo em que o processo permanece pronto, aguardando CPU. O simulador incrementa esse valor para processos em `READY` que nao foram escolhidos no tick.

## O que e deadline perdida?

Uma deadline e perdida quando o processo termina depois do prazo definido. O simulador compara `finish_time` com `deadline`.
