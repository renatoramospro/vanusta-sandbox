import pytest
from processor import MessageProcessor

# pytest espera que as funções de teste comecem com 'test_'
def test_idempotency_single_effect_on_multiple_retries():
    """
    Testa a idempotência enviando a mesma mensagem 5 vezes.
    Deve resultar em um único efeito de negócio (contagem = 1).
    """
    processor = MessageProcessor()
    
    # Mensagem única com um ID específico
    message = {"eventId": "unique-order-123", "data": "payload"}
    
    num_attempts = 5
    
    # Executa o processamento repetidamente
    for i in range(num_attempts):
        # Chamada repetida
        processor.process_message(message)
    
    final_count = processor.get_count()
    
    # Critério de sucesso: Efeito de negócio aplicado exatamente uma vez
    expected_count = 1
    
    # Assert que o estado final do sistema é o esperado
    assert final_count == expected_count, f"Falha de idempotência: Esperado {expected_count}, mas obteve {final_count}."

# O bloco if __name__ == "__main__": foi removido, pois o preset usa 'pytest'