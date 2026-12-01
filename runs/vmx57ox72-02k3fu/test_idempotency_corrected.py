import pytest
from processor import MessageProcessor
from typing import Dict, Any

# Define a mensagem de teste
TEST_MESSAGE: Dict[str, Any] = {"eventId": "unique-order-123", "data": "payload"}
NUM_ATTEMPTS = 5
EXPECTED_COUNT = 1

def test_idempotency_single_effect_on_multiple_retries():
    """
    Valida o critério de sucesso: 5 tentativas consecutivas resultam em um único efeito de negócio.
    Isto testa a idempotência sob reenvio.
    """
    processor = MessageProcessor()
    
    # Executa o processamento N vezes
    for _ in range(NUM_ATTEMPTS):
        processor.process_message(TEST_MESSAGE)
        
    # Verifica o estado final do sistema (efeito de negócio aplicado exatamente uma vez)
    final_count = processor.get_count()
    
    # Assertiva que valida o critério de sucesso
    assert final_count == EXPECTED_COUNT, \
        f"Falha de idempotência: Esperado {EXPECTED_COUNT} efeito, mas obtido {final_count} após {NUM_ATTEMPTS} tentativas."

def test_idempotency_with_different_events():
    """
    Valida que mensagens diferentes geram efeitos de negócio distintos (cenário 2 do Arquiteto).
    """
    processor = MessageProcessor()
    
    # Mensagem 1
    processor.process_message({"eventId": "event-A", "data": "dataA"})
    # Mensagem 2
    processor.process_message({"eventId": "event-B", "data": "dataB"})
    
    assert processor.get_count() == 2, "Diferentes eventos não geraram contagem correta."

def test_idempotency_with_missing_event_id():
    """
    Valida o tratamento de borda: mensagens sem eventId não devem ser processadas nem contadas.
    """
    processor = MessageProcessor()
    
    # Mensagem sem ID
    processor.process_message({"data": "no_id"})
    
    assert processor.get_count() == 0, "Mensagem sem eventId foi processada indevidamente."