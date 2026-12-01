import threading
from typing import Dict, Any

class MessageProcessor:
    """Simula um processador de mensagens com lógica de idempotência persistente."""
    def __init__(self):
        # Simula um armazenamento persistente (ex: tabela de IDs em DB)
        # Em um ambiente real, isso seria uma conexão DB.
        self._processed_events: Dict[str, bool] = {}
        self.business_effect_count = 0
        # Lock para simular atomicidade em cenários concorrentes simples em memória
        self._lock = threading.Lock()

    def process_message(self, message: Dict[str, Any]) -> bool:
        """
        Processa a mensagem se o eventId não foi visto antes, garantindo atomicidade.
        Retorna True se o efeito de negócio foi aplicado, False caso contrário.
        """
        event_id = message.get("eventId")
        if not event_id:
            return False

        # Simula a operação atômica: checar e registrar em uma única transação
        with self._lock:
            if event_id in self._processed_events:
                return False  # Já processado
            
            # Aplica o efeito de negócio (simulado)
            self._processed_events[event_id] = True
            self.business_effect_count += 1
            return True

    def get_count(self):
        return self.business_effect_count

    def reset_state(self):
        """Método para simular reinicialização da aplicação (limpa o estado volátil)."""
        # Em um sistema persistente, este método não existiria, pois o estado sobreviveria.
        self._processed_events = {}
        self.business_effect_count = 0