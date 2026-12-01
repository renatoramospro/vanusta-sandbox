import time
from typing import Callable

class FlowState:
    PENDENTE = "PENDENTE"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

class CoreOrchestrator:
    def __init__(self, timer_duration_seconds: int = 300):
        self.state = FlowState.PENDENTE
        self.timer_duration = timer_duration_seconds
        self._timer_callback: Callable = self._default_timer_callback

    def _default_timer_callback(self):
        # Simula a lógica de negócio após o tempo expirar
        if self.state == FlowState.PENDENTE:
            self.state = FlowState.CONCLUIDO
            return True
        return False

    def start_flow(self):
        # Em um ambiente real, isso iniciaria um thread/scheduler.
        # Aqui, apenas define o estado inicial.
        pass

    def set_timer_callback(self, callback: Callable):
        self._timer_callback = callback

    def advance_time(self, elapsed_seconds: int):
        # Método simulado para avançar o tempo sem esperar
        if elapsed_seconds >= self.timer_duration:
            print(f"--- Timer expirou após {elapsed_seconds}s ---")
            self._timer_callback()
        else:
            print(f"--- Tempo avançado: {elapsed_seconds}s. Timer ainda ativo. ---")

    def cancel_flow(self):
        self.state = FlowState.CANCELADO
        print("--- Fluxo cancelado ---")
