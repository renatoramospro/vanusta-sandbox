import hashlib
import hmac
import random
import json
import time
import pytest

# Chave secreta compartilhada entre produtor e consumidor
SECRET_KEY = b"super_secret_key_for_vanusta_mission"

def generate_hmac(payload: bytes) -> str:
    """Gera o HMAC-SHA256 para o payload."""
    return hmac.new(SECRET_KEY, payload, hashlib.sha256).hexdigest()

def create_message(payload_data: dict) -> dict:
    """Cria a mensagem completa (Payload + HMAC)."""
    payload_bytes = json.dumps(payload_data).encode('utf-8')
    hmac_tag = generate_hmac(payload_bytes)
    return {
        "payload": payload_data,
        "hmac_tag": hmac_tag
    }

def corrupt_message(message: dict, corruption_type: str = 'byte_flip') -> dict:
    """Simula corrupção controlada (alteração do payload, mantendo o HMAC original)."""
    # 1. Serializa o payload original
    original_payload_str = json.dumps(message['payload'])
    original_bytes = original_payload_str.encode('utf-8')
    
    corrupted_bytes = bytearray(original_bytes)
    
    # 2. Aplica corrupção
    if corruption_type == 'byte_flip' and len(corrupted_bytes) > 0:
        idx = random.randint(0, len(corrupted_bytes) - 1)
        corrupted_bytes[idx] = (corrupted_bytes[idx] + 1) % 256
    elif corruption_type == 'truncation' and len(corrupted_bytes) > 5:
        corrupted_bytes = corrupted_bytes[:-5]
    else:
        return message.copy() # Não corrompido se a operação for impossível

    # 3. Tenta desserializar o payload corrompido (simulando falha de parsing)
    corrupted_payload_str = corrupted_bytes.decode('utf-8', errors='ignore')
    
    # Reconstruir a mensagem corrompida (o HMAC original não será válido para este payload)
    return {
        "payload": json.loads(corrupted_payload_str) if corrupted_payload_str else {},
        "hmac_tag": message['hmac_tag'] # O HMAC original é mantido, mas o payload mudou
    }

def validate_message(message: dict) -> tuple[bool, float]:
    """Valida a integridade da mensagem e mede a latência."""
    start_time = time.perf_counter()
    
    try:
        # Recria o payload bytes a partir do payload da mensagem recebida
        payload_bytes = json.dumps(message['payload']).encode('utf-8')
        
        # Recalcula o HMAC esperado
        expected_hmac = generate_hmac(payload_bytes)
        
        # Compara com o tag recebido
        is_valid = hmac.compare_digest(expected_hmac, message['hmac_tag'])
        
    except Exception:
        # Falha na desserialização ou estrutura, tratada como inválida
        is_valid = False
        
    end_time = time.perf_counter()
    latency_ms = (end_time - start_time) * 1000
    return is_valid, latency_ms

def run_stress_test(total_messages: int, corruption_rate: float):
    """Executa o teste de estresse completo e verifica os critérios de sucesso."""
    
    # 1. Geração de mensagens
    valid_messages = [create_message({"id": i, "data": f"message_{i}"}) for i in range(total_messages)]
    
    # 2. Introdução de corrupção (10% do total)
    num_corrupted = int(total_messages * corruption_rate)
    corrupted_messages = []
    
    # Seleciona aleatoriamente as mensagens para corromper
    indices_to_corrupt = random.sample(range(total_messages), num_corrupted)
    
    for i in indices_to_corrupt:
        # Corrompe a cópia da mensagem original
        corrupted_messages.append(corrupt_message(valid_messages[i], corruption_type='byte_flip'))
        
    # Combina para o teste de estresse
    test_stream = valid_messages[:total_messages - num_corrupted] + corrupted_messages
    random.shuffle(test_stream)
    
    # 3. Execução e Medição
    accepted_valid = 0
    rejected_corrupted = 0
    total_latency = 0.0
    total_messages_processed = 0
    
    for message in test_stream:
        is_valid, latency = validate_message(message)
        total_latency += latency
        total_messages_processed += 1
        
        if is_valid:
            accepted_valid += 1
        else:
            # Se for inválida, verificamos se era uma mensagem corrompida (para contagem de rejeição)
            # Nota: Em um sistema real, a fonte de verdade seria o registro de envio. Aqui, assumimos que se falhou a validação, é um alvo de rejeição.
            if message in corrupted_messages:
                 rejected_corrupted += 1
            # Se for inválida, mas não estava na lista de corrompidas, é um Falso Negativo de Validade (erro de implementação)
            
    # 4. Verificação dos Critérios de Sucesso (Asserts do Pytest)
    
    # Critério 1: 100% das mensagens válidas aceitas (Sem Falso Negativo de Validade)
    assert accepted_valid == (total_messages - num_corrupted), "Falha: Mensagens válidas foram rejeitadas (Falso Negativo de Validade)."
    
    # Critério 2: 100% das mensagens corrompidas rejeitadas (Sem Falso Positivo de Integridade)
    assert rejected_corrupted == num_corrupted, "Falha: Mensagens corrompidas não foram rejeitadas (Falso Positivo de Integridade)."
    
    # Critério 3: Latência <= 5ms por mensagem (Verificação da média)
    average_latency = total_latency / total_messages_processed
    assert average_latency <= 5.0, f"Falha: Latência média ({average_latency:.3f}ms) excede o limite de 5ms."

    print("\n✅ TESTE DE SUCESSO CONCLUÍDO:")
    print(f"Total de Mensagens: {total_messages}")
    print(f"Mensagens Válidas Processadas: {accepted_valid} (100% OK)")
    print(f"Mensagens Corrompidas: {num_corrupted}")
    print(f"Mensagens Corrompidas Rejeitadas: {rejected_corrupted} (100.00%)")
    print(f"Latência Média de Validação: {average_latency:.3f} ms (Limite: 5ms)")
    print("Critério de Sucesso (100% rejeição de corrompidos, 100% aceitação de válidos, Latência <= 5ms) ATENDIDO.")

# Nota: Não há bloco if __name__ == "__main__" pois o pytest o executa.