class MessageProcessor:
    """Simula um processador de mensagens com lógica de idempotência."""
    def __init__(self):
        # Simula um armazenamento persistente de IDs processados
        self.processed_events = set()
        self.business_effect_count = 0

    def process_message(self, message: dict) -> bool:
        """
        Processa a mensagem se o eventId não foi visto antes.
        Retorna True se o efeito de negócio foi aplicado, False caso contrário.
        """
        event_id = message.get("eventId")
        if not event_id:
            # Em um sistema real, isso seria um erro de validação, não um retorno de idempotência
            return False

        # Lógica de idempotência: checar o registro persistente
        if event_id in self.processed_events:
            # print(f"INFO: EventId {event_id} já processado. Ignorando reenvio.") # Removido print para teste limpo
            return False  # Não aplica efeito de negócio adicional

        # Aplica o efeito de negócio (simulado)
        self.processed_events.add(event_id)
        self.business_effect_count += 1
        # print(f"SUCESSO: EventId {event_id} processado. Contagem de efeito: {self.business_effect_count}") # Removido print para teste limpo
        return True

    def get_count(self):
        return self.business_effect_count