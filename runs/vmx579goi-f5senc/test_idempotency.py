from processor import MessageProcessor

def run_idempotency_test():
    """
    Testa a idempotência enviando a mesma mensagem 5 vezes.
    Deve resultar em um único efeito de negócio.
    """
    processor = MessageProcessor()
    
    # Mensagem única com um ID específico
    message = {"eventId": "unique-order-123", "data": "payload"}
    
    num_attempts = 5
    print(f"--- Iniciando teste de idempotência com {num_attempts} tentativas ---")
    
    # Executa o processamento repetidamente
    for i in range(num_attempts):
        print(f"\nTentativa {i+1}/{num_attempts}:")
        processor.process_message(message)
    
    final_count = processor.get_count()
    
    # Critério de sucesso: Efeito de negócio aplicado exatamente uma vez
    expected_count = 1
    
    print("\n--- Resultado Final ---")
    print(f"Contagem final de efeito de negócio: {final_count}")
    
    assert final_count == expected_count, f"Falha de idempotência: Esperado {expected_count}, mas obteve {final_count}."
    print("✅ Teste de Idempotência APROVADO: Efeito de negócio aplicado exatamente uma vez.")

if __name__ == "__main__":
    try:
        run_idempotency_test()
    except AssertionError as e:
        print(f"❌ TESTE FALHOU: {e}")
