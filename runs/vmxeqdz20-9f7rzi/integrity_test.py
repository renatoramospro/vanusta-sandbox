import hashlib
import hmac
import random
import json
import time
import sys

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

    # 3. Tenta desserializar o payload corrompido (usando errors='ignore' para simular falha de parsing)
    corrupted_payload_str = corrupted_bytes.decode('utf-8', errors='ignore')
    
    # 4. Cria a mensagem corrompida, mantendo o HMAC original para forçar a falha de validação
    corrupted_message = message.copy()
    try:
        # Tenta reconstruir o payload a partir do dado corrompido
        corrupted_message['payload'] = json.loads(corrupted_payload_str)
    except json.JSONDecodeError:
        # Se a corrupção for severa, o payload pode não ser JSON válido. 
        # Para o teste, garantimos que o payload seja um dicionário vazio se falhar a desserialização.
        corrupted_message['payload'] = {} 
        
    return corrupted_message

def validate_message(message: dict) -> tuple[bool, float]:
    """Valida a integridade da mensagem e mede a latência por mensagem."""
    start_time = time.perf_counter()
    
    try:
        # 1. Recalcula o HMAC sobre o payload recebido
        payload_bytes = json.dumps(message['payload']).encode('utf-8')
        expected_hmac = generate_hmac(payload_bytes)
        
        # 2. Compara com o tag recebido
        is_valid = hmac.compare_digest(expected_hmac, message.get('hmac_tag', ''))
        
        # 3. Mede latência
        latency = (time.perf_counter() - start_time) * 1000 # em ms
        return is_valid, latency
    except Exception:
        # Qualquer erro durante a validação (ex: payload ausente) é considerado inválido
        return False, (time.perf_counter() - start_time) * 1000


def run_stress_test(total_messages: int, corruption_rate: float):
    """Executa o teste de estresse completo, medindo latência por mensagem."""
    
    # 1. Geração de mensagens
    base_payload = {"id": 1, "data": "test_message"}
    valid_messages = [create_message(base_payload) for _ in range(int(total_messages * (1 - corruption_rate)))]
    corrupted_messages = [
        corrupt_message(create_message(base_payload), corruption_type='byte_flip') 
        for _ in range(int(total_messages * corruption_rate))
    ]
    
    # Mistura para simular fluxo real
    test_stream = valid_messages + corrupted_messages
    random.shuffle(test_stream)
    
    # 2. Execução e coleta de métricas
    accepted_valid = 0
    rejected_corrupted = 0
    total_latency = 0.0
    total_messages_processed = 0
    
    for message in test_stream:
        is_valid, latency = validate_message(message)
        total_latency += latency
        total_messages_processed += 1
        
        # Classificação baseada no estado esperado (válido vs corrompido)
        is_expected_valid = message in valid_messages
        
        if is_expected_valid:
            if is_valid:
                accepted_valid += 1
            # Se esperado válido e rejeitado -> Falso Negativo de Validade
        else: # Esperado corrompido
            if not is_valid:
                rejected_corrupted += 1
            # Se esperado corrompido e aceito -> Falso Positivo de Integridade
            
    # 3. Verificação dos Critérios de Sucesso
    
    # Critério 1: Aceitação de válidos = 100% (Sem Falso Negativo de Validade)
    assert accepted_valid == len(valid_messages), "Falha: Mensagens válidas foram rejeitadas (Falso Negativo de Validade)."
    
    # Critério 2: Rejeição de corrompidos >= 99.9% (No teste de 10% de corrupção, deve ser 100%)
    total_corrupted = len(corrupted_messages)
    rejection_rate = rejected_corrupted / total_corrupted if total_corrupted > 0 else 1.0
    assert rejection_rate >= 0.999, f"Falha: Taxa de rejeição de corrompidos ({rejection_rate:.2f}) abaixo do limite."
    
    # Critério 3: Latência <= 5ms por mensagem (Verificação da média)
    average_latency = total_latency / total_messages_processed
    assert average_latency <= 5.0, f"Falha: Latência média ({average_latency:.3f}ms) excede o limite de 5ms."

    print("\n✅ TESTE DE SUCESSO CONCLUÍDO:")
    print(f"Total de Mensagens: {total_messages}")
    print(f"Mensagens Válidas Processadas: {accepted_valid} (100% OK)")
    print(f"Mensagens Corrompidas: {total_corrupted}")
    print(f"Mensagens Corrompidas Rejeitadas: {rejected_corrupted} ({rejection_rate*100:.2f}%)")
    print(f"Latência Média de Validação: {average_latency:.3f} ms (Limite: 5ms)")
    print("Critério de Sucesso (100% rejeição de corrompidos, 100% aceitação de válidos, Latência <= 5ms) ATENDIDO.")


if __name__ == "__main__":
    # Configuração de teste conforme refinamento: 10% de corrupção
    TOTAL_MESSAGES = 10000
    CORRUPTION_RATE = 0.10 
    
    # O teste deve terminar com código 0 e imprimir o resultado observável
    run_stress_test(TOTAL_MESSAGES, CORRUPTION_RATE)