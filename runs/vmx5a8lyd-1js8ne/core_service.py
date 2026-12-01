import time
from typing import Callable, List, Tuple

class FlowState:
    PENDENTE = "PENDENTE"
    PROCESSANDO = "PROCESSANDO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

class CoreOrchestrator:
    def __init__(self, timeline: List[Tuple[str, int]]):
        # timeline: Lista de (Estado, Duração em segundos)
        self.timeline = timeline
        self.state = FlowState.PENDENTE
        self.current_step_index = 0
        self.time_elapsed = 0
        self.is_running = False

    def start_flow(self):
        if not self.timeline:
            self.state = FlowState.CONCLUIDO # Fluxo vazio é concluído
            return
        self.is_running = True
        self.state = self.timeline[0][0]
        print(f"--- Fluxo iniciado. Estado: {self.state} ---")

    def advance_time(self, elapsed_seconds: int):
        if not self.is_running or self.state == FlowState.CANCELADO:
            return

        self.time_elapsed += elapsed_seconds
        
        # Verifica se o passo atual expirou
        if self.current_step_index < len(self.timeline):
            _, required_duration = self.timeline[self.current_step_index]
            
            if self.time_elapsed >= required_duration:
                # Avança para o próximo estado
                self.current_step_index += 1
                
                if self.current_step_index < len(self.timeline):
                    next_state = self.timeline[self.current_step_index][0]
                    self.state = next_state
                    print(f"--- Transição de estado. Novo Estado: {self.state} ---")
                else:
                    # Fim do fluxo
                    self.state = FlowState.CONCLUIDO
                    self.is_running = False
                    print("--- Fluxo CONCLUÍDO ---")
            else:
                print(f"--- Tempo avançado: {self.time_elapsed}s. Próximo estado ({self.timeline[self.current_step_index][0]}) ainda ativo. ---")

    def cancel_flow(self):
        if self.is_running:
            self.state = FlowState.CANCELADO
            self.is_running = False
            print("--- Fluxo cancelado ---")

    def reset_timer(self):
        self.time_elapsed = 0
        self.current_step_index = 0
        self.state = self.timeline[0][0] if self.timeline else FlowState.PENDENTE
        self.is_running = True
        print("--- Timer resetado. Estado inicial restaurado. ---")
