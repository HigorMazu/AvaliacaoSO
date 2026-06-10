from __future__ import annotations

from .demo import (
    compare_schedulers,
    format_process_table,
    run_deadlock_demo,
    run_full_demo,
    run_memory_demo,
    run_producer_consumer_demo,
    run_race_condition_demo,
    run_scheduler_on_manager,
    run_visual_monitor_demo,
    seed_processes,
)
from .process_manager import ProcessManager
from .reporting import generate_session_report
from .schedulers import scheduler_options


class ConsoleApp:
    def __init__(self) -> None:
        self.manager = ProcessManager()

    def run(self) -> None:
        print("RTOS Simulator - Central Hospitalar em Tempo Real")
        print("Use a opcao 14 para uma demonstracao completa guiada.")
        while True:
            self._print_menu()
            option = input("Opcao: ").strip().lower()
            if option in {"0", "exit", "sair"}:
                print("Encerrando simulador.")
                return
            self._handle(option)

    def _print_menu(self) -> None:
        print("\nMenu")
        print("1 - Criar processo")
        print("2 - Listar processos")
        print("3 - Bloquear processo")
        print("4 - Desbloquear processo")
        print("5 - Alterar prioridade")
        print("6 - Finalizar processo")
        print("7 - Carregar cenario hospitalar")
        print("8 - Executar escalonador")
        print("9 - Comparacao de escalonadores")
        print("10 - Demonstracao de corrida / Mutex")
        print("11 - Produtor-consumidor / Semaphore")
        print("12 - Demonstracao de Deadlock")
        print("13 - Demonstracao de memoria FIFO/LRU")
        print("14 - Demonstracao automatica completa")
        print("15 - Gerar relatorio PDF da sessao atual")
        print("16 - Monitor visual em tempo real")
        print("0 - Sair")

    def _handle(self, option: str) -> None:
        try:
            if option == "1":
                self._create_process()
            elif option == "2":
                self._list_processes()
            elif option == "3":
                self._block_process()
            elif option == "4":
                self._unblock_process()
            elif option == "5":
                self._change_priority()
            elif option == "6":
                self._terminate_process()
            elif option == "7":
                seed_processes(self.manager)
                print("Cenario hospitalar padrao carregado.")
            elif option == "8":
                algorithm = input(f"Escalonador ({scheduler_options()}): ")
                if not self.manager.list_processes():
                    seed_processes(self.manager)
                    print("Nenhum processo manual encontrado; cenario padrao carregado.")
                print(run_scheduler_on_manager(self.manager, algorithm or "rr"))
            elif option == "9":
                print(compare_schedulers())
            elif option == "10":
                print(run_race_condition_demo())
            elif option == "11":
                print(run_producer_consumer_demo())
            elif option == "12":
                print(run_deadlock_demo())
            elif option == "13":
                print(run_memory_demo())
            elif option in {"14", "demo"}:
                self.manager = ProcessManager()
                print(run_full_demo(self.manager))
                print("")
                print("Processos da demonstracao automatica carregados na sessao atual para a opcao 15.")
            elif option == "15":
                print(generate_session_report(self.manager))
            elif option == "16":
                algorithm = input(f"Escalonador ({scheduler_options()}): ")
                print(run_visual_monitor_demo(algorithm or "rr"))
            else:
                print("Opcao desconhecida.")
        except Exception as exc:
            print(f"Erro: {exc}")

    def _create_process(self) -> None:
        name = input("Nome: ").strip() or "tarefa manual"
        priority = self._read_int("Prioridade (1 e a maior): ", default=3)
        total_time = self._read_int("Tempo de execucao em ticks: ", default=4)
        deadline = self._read_int("Deadline tick: ", default=10)
        quantum = self._read_int(
            "Quantum (fatia de tempo usada pelo Round Robin. Valor sugerido: 2 ou 3): ",
            default=1,
        )
        process = self.manager.create_process(name, priority, total_time, deadline, quantum)
        print(f"Processo criado com PID {process.pid}.")

    def _list_processes(self) -> None:
        processes = self.manager.list_processes()
        if not processes:
            print("Nenhum processo cadastrado.")
            return
        print("\n".join(format_process_table(processes)))

    def _block_process(self) -> None:
        pid = self._read_int("PID: ")
        reason = input("Motivo: ").strip() or "bloqueio manual"
        print("Processo bloqueado." if self.manager.block_process(pid, reason) else "PID nao encontrado.")

    def _unblock_process(self) -> None:
        pid = self._read_int("PID: ")
        print("Processo desbloqueado." if self.manager.unblock_process(pid) else "PID nao bloqueado/encontrado.")

    def _change_priority(self) -> None:
        pid = self._read_int("PID: ")
        priority = self._read_int("Nova prioridade: ")
        print("Prioridade alterada." if self.manager.change_priority(pid, priority) else "PID nao encontrado.")

    def _terminate_process(self) -> None:
        pid = self._read_int("PID: ")
        print("Processo finalizado." if self.manager.terminate_process(pid) else "PID nao encontrado.")

    @staticmethod
    def _read_int(prompt: str, default: int | None = None) -> int:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        return int(raw)


def main() -> None:
    ConsoleApp().run()
