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
from .reporting import generate_report_bundle
from .schedulers import scheduler_options


class ConsoleApp:
    def __init__(self) -> None:
        self.manager = ProcessManager()

    def run(self) -> None:
        print("RTOS Simulator - Central Hospitalar em Tempo Real")
        print("Use 'demo' from the menu for a complete guided execution.")
        while True:
            self._print_menu()
            option = input("Option: ").strip().lower()
            if option in {"0", "exit", "sair"}:
                print("Closing simulator.")
                return
            self._handle(option)

    def _print_menu(self) -> None:
        print("\nMenu")
        print("1 - Create process")
        print("2 - List processes")
        print("3 - Block process")
        print("4 - Unblock process")
        print("5 - Change priority")
        print("6 - Terminate process")
        print("7 - Seed hospital scenario")
        print("8 - Run scheduler demo")
        print("9 - Compare schedulers")
        print("10 - Race condition / mutex demo")
        print("11 - Producer-consumer / semaphore demo")
        print("12 - Deadlock demo")
        print("13 - Memory FIFO/LRU demo")
        print("14 - Complete automatic demo")
        print("15 - Generate PDF report and charts")
        print("16 - Real-time visual monitor demo")
        print("0 - Exit")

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
                print("Default hospital processes created.")
            elif option == "8":
                algorithm = input(f"Scheduler ({scheduler_options()}): ")
                if not self.manager.list_processes():
                    seed_processes(self.manager)
                    print("No manual processes found; default scenario was created.")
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
                print(run_full_demo())
            elif option == "15":
                print(generate_report_bundle())
            elif option == "16":
                algorithm = input(f"Scheduler ({scheduler_options()}): ")
                print(run_visual_monitor_demo(algorithm or "rr"))
            else:
                print("Unknown option.")
        except Exception as exc:
            print(f"Error: {exc}")

    def _create_process(self) -> None:
        name = input("Name: ").strip() or "manual task"
        priority = self._read_int("Priority (1 is highest): ", default=3)
        total_time = self._read_int("Execution time in ticks: ", default=4)
        deadline = self._read_int("Deadline tick: ", default=10)
        quantum = self._read_int("Quantum: ", default=1)
        process = self.manager.create_process(name, priority, total_time, deadline, quantum)
        print(f"Created PID {process.pid}.")

    def _list_processes(self) -> None:
        processes = self.manager.list_processes()
        if not processes:
            print("No processes.")
            return
        print("\n".join(format_process_table(processes)))

    def _block_process(self) -> None:
        pid = self._read_int("PID: ")
        reason = input("Reason: ").strip() or "manual block"
        print("Blocked." if self.manager.block_process(pid, reason) else "PID not found.")

    def _unblock_process(self) -> None:
        pid = self._read_int("PID: ")
        print("Unblocked." if self.manager.unblock_process(pid) else "PID not blocked/found.")

    def _change_priority(self) -> None:
        pid = self._read_int("PID: ")
        priority = self._read_int("New priority: ")
        print("Priority changed." if self.manager.change_priority(pid, priority) else "PID not found.")

    def _terminate_process(self) -> None:
        pid = self._read_int("PID: ")
        print("Terminated." if self.manager.terminate_process(pid) else "PID not found.")

    @staticmethod
    def _read_int(prompt: str, default: int | None = None) -> int:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        return int(raw)


def main() -> None:
    ConsoleApp().run()
