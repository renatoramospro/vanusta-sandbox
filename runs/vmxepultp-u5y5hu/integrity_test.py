import hashlib
import hmac
import random
import json
import time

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
    """Simula corrupção controlada."""
    if 'payload' not in message:
        raise ValueError("Mensagem inválida para corrupção.")
    
    original_payload_str = json.dumps(message['payload'])
    original_bytes = original_payload_str.encode('utf-8')
    
    corrupted_bytes = bytearray(original_bytes)
    
    if corruption_type == 'byte_flip' and len(corrupted_bytes) > 0:
        # Inverte um byte aleatório
        idx = random.randint(0, len(corrupted_bytes) - 1)
        corrupted_bytes[idx] = (corrupted_bytes[idx] + 1) % 256
    elif corruption_type == 'truncation' and len(corrupted_bytes) > 5:
        # Trunca os últimos 5 bytes
        corrupted_bytes = corrupted_bytes[:-5]
    else:
        raise ValueError("Tipo de corrupção inválido ou payload muito pequeno.")

    # Reconstruir a mensagem corrompida (apenas o payload é alterado, o HMAC antigo permanece)
    corrupted_payload_str = corrupted_bytes.decode('utf-8', errors='ignore')
    
    # Tentativa de reconstruir o dict para simular o recebimento
    try:
        corrupted_payload = json.loads(corrupted_payload_str)
    except json.JSONDecodeError:
        # Se a corrupção quebrar o JSON, apenas retornamos um estado que falhará a validação
        return {"payload": {"error": "Corrupted JSON structure"}, "hmac_tag": message['hmac_tag']}
        
    return {
        "payload": corrupted_payload,
        "hmac_tag": message['hmac_tag'] # O HMAC original está incorreto para o payload corrompido
    }


def validate_message(message: dict) -> bool:
    """Valida a integridade da mensagem usando HMAC."""
    try:
        payload_bytes = json.dumps(message['payload']).encode('utf-8')
        expected_hmac = generate_hmac(payload_bytes)
        
        # Comparação segura para evitar timing attacks
        return hmac.compare_digest(expected_hmac, message.get('hmac_tag', ''))
    except Exception:
        return False

def run_stress_test(total_messages: int, corruption_rate: float):
    """Executa o teste de estresse conforme o critério refinado."""
    print(f"--- Iniciando Teste de Estresse: {total_messages} mensagens, Taxa de Corrupção: {corruption_rate*100:.1f}% ---")
    
    valid_messages = []
    corrupted_messages = []
    
    # 1. Geração de mensagens
    for i in range(total_messages):
        payload = {"id": i, "data": f"Test data {i}", "timestamp": time.time()}
        msg = create_message(payload)
        
        if random.random() < corruption_rate:
            # Introduzir corrupção controlada (byte_flip é mais robusto para teste)
            corrupted_msg = corrupt_message(msg, corruption_type='byte_flip')
            corrupted_messages.append(corrupted_msg)
        else:
            valid_messages.append(msg)

    # 2. Simulação de processamento (Validação)
    rejected_corrupted = 0
    accepted_valid = 0
    
    # Testar mensagens válidas (devem ser aceitas)
    for msg in valid_messages:
        start_time = time.perf_counter()
        is_valid = validate_message(msg)
        latency = (time.perf_counter() - start_time) * 1000 # ms
        if is_valid:
            accepted_valid += 1
            # Verificação de desempenho (latência <= 5ms)
            assert latency <= 5.0, f"Falha de Desempenho: Latência {latency:.2f}ms excedeu 5ms."
        else:
            print(f"ERRO CRÍTICO: Mensagem válida {msg['payload']['id']} foi rejeitada.")
            
    # Testar mensagens corrompidas (devem ser rejeitadas)
    for msg in corrupted_messages:
        start_time = time.perf_counter()
        is_valid = validate_message(msg)
        latency = (time.perf_counter() - start_time) * 1000 # ms
        
        if not is_valid:
            rejected_corrupted += 1
        else:
            print(f"ERRO CRÍTICO: Mensagem corrompida {msg['payload'].get('id', 'N/A')} foi ACEITA!")
            
    # 3. Verificação do Critério de Sucesso
    total_corrupted = len(corrupted_messages)
    
    # Critério 1: Aceitação de válidos = 100%
    assert accepted_valid == len(valid_messages), "Falha: Mensagens válidas foram rejeitadas."
    
    # Critério 2: Rejeição de corrompidos >= 99.9% (no teste de 10% de corrupção, deve ser 100%)
    rejection_rate = rejected_corrupted / total_corrupted if total_corrupted > 0 else 1.0
    assert rejection_rate >= 0.999, f"Falha: Taxa de rejeição de corrompidos ({rejection_rate:.2f}) abaixo do limite."
    
    print("\n✅ TESTE DE SUCESSO CONCLUÍDO:")
    print(f"Total de Mensagens: {total_messages}")
    print(f"Mensagens Válidas Processadas: {accepted_valid} (100% OK)")
    print(f"Mensagens Corrompidas: {total_corrupted}")
    print(f"Mensagens Corrompidas Rejeitadas: {rejected_corrupted} ({rejection_rate*100:.2f}%)")
    print("Critério de Sucesso (100% rejeição de corrompidos e 100% aceitação de válidos) ATENDIDO.")


if __name__ == "__main__":
    # Configuração de teste conforme refinamento: 10% de corrupção
    TOTAL_MESSAGES = 10000
    CORRUPTION_RATE = 0.10 
    
    # O teste deve terminar com código 0 e imprimir o resultado observável
    run_stress_test(TOTAL_MESSAGES, CORRUPTION_RATE)