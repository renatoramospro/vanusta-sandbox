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
    """Simula corrupção controlada."""
    if 'payload' not in message:
        raise ValueError("Mensagem inválida para corrupção.")
    
    # Recria o payload string para garantir que a corrupção afete o dado serializado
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
        # Se a corrupção não puder ser aplicada, retorna a cópia original
        return message.copy()

    # Re-serializa o payload corrompido e recalcula o HMAC incorretamente (simulando o erro de transmissão)
    corrupted_payload_str = corrupted_bytes.decode('utf-8', errors='ignore')
    
    # IMPORTANTE: Para simular a corrupção de *transmissão* (onde o HMAC original é mantido, mas o payload muda),
    # precisamos recriar a mensagem com o payload corrompido, mas manter o HMAC original.
    # No entanto, para testar a validação, o consumidor recalcula o HMAC sobre o payload *corrompido*.
    
    # Vamos simular a corrupção do payload, mas manter o HMAC original para forçar a falha de validação.
    corrupted_message = message.copy()
    corrupted_message['payload'] = json.loads(corrupted_payload_str) # Tenta desserializar o payload corrompido
    
    # O HMAC_TAG original permanece, mas o payload mudou, forçando a rejeição.
    return corrupted_message

def validate_message(message: dict) -> tuple[bool, float]:
    """Valida a integridade da mensagem e mede a latência."""
    start_time = time.perf_counter()
    
    try:
        # 1. Recalcula o HMAC sobre o payload recebido
        payload_bytes = json.dumps(message['payload']).encode('utf-8')
        expected_hmac = generate_hmac(payload_bytes)
        
        # 2. Compara com o tag recebido
        is_valid = (expected_hmac == message['hmac_tag'])
        
    except Exception:
        # Falha na desserialização ou estrutura
        is_valid = False
    finally:
        latency = (time.perf_counter() - start_time) * 1000 # ms
        return is_valid, latency

def run_stress_test(total_messages: int, corruption_rate: float):
    """Executa o teste de estresse simulando produção, corrupção e consumo."""
    print("--- Iniciando Teste de Estresse de Integridade ---")
    
    valid_messages = []
    corrupted_messages = []
    
    # 1. Produção (Criação de mensagens válidas)
    for i in range(total_messages):
        payload = {"id": i, "data": f"Test data {i}", "timestamp": time.time()}
        msg = create_message(payload)
        valid_messages.append(msg)
        
    # 2. Simulação de Transmissão (Introdução de corrupção)
    # Seleciona aleatoriamente as mensagens a serem corrompidas
    corrupt_indices = random.sample(range(total_messages), int(total_messages * corruption_rate))
    
    for i in range(total_messages):
        msg = valid_messages[i]
        if i in corrupt_indices:
            # Introduz corrupção (byte_flip ou truncamento)
            corrupted_msg = corrupt_message(msg, corruption_type='byte_flip')
            corrupted_messages.append(corrupted_msg)
        else:
            # Mensagem válida passa direto
            pass

    # 3. Consumo (Validação)
    accepted_valid = 0
    rejected_corrupted = 0
    total_latency = 0.0
    
    # Processa mensagens válidas
    for msg in valid_messages:
        is_valid, latency = validate_message(msg)
        total_latency += latency
        if is_valid:
            accepted_valid += 1
        else:
            # Isso indica um Falso Positivo (erro no mecanismo)
            print(f"ERRO CRÍTICO: Mensagem VÁLIDA {msg['payload'].get('id', 'N/A')} foi REJEITADA!")

    # Processa mensagens corrompidas
    for msg in corrupted_messages:
        is_valid, latency = validate_message(msg)
        total_latency += latency
        if not is_valid:
            rejected_corrupted += 1
        else:
            # Isso indica um Falso Negativo (falha no mecanismo)
            print(f"ERRO CRÍTICO: Mensagem CORROMPIDA {msg['payload'].get('id', 'N/A')} foi ACEITA!")

    # 4. Verificação do Critério de Sucesso
    total_corrupted = len(corrupted_messages)
    
    # Critério 1: Aceitação de válidos = 100%
    assert accepted_valid == len(valid_messages), "Falha: Mensagens válidas foram rejeitadas (Falso Negativo de Validade)."
    
    # Critério 2: Rejeição de corrompidos >= 99.9% (no teste de 10% de corrupção, deve ser 100%)
    rejection_rate = rejected_corrupted / total_corrupted if total_corrupted > 0 else 1.0
    assert rejection_rate >= 0.999, f"Falha: Taxa de rejeição de corrompidos ({rejection_rate:.2f}) abaixo do limite."
    
    # Critério 3: Latência <= 5ms por mensagem
    average_latency = total_latency / total_messages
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