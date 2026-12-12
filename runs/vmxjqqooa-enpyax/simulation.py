import socket
import time
import random
from typing import Tuple

# --- Configurações de Simulação ---
COAP_PORT = 5683
DTLS_SIM_PORT = 5684
TARGET_IP = "127.0.0.1"
ATTACK_ATTEMPTS = 100
SUCCESS_THRESHOLD = 70

# Simulação de um estado seguro (idealmente protegido por DTLS/Nonce)
INITIAL_STATE = "Luz Ligada"
STATE_CHANGE_MESSAGE = b"CMD/SET/LIGHT/ON"

# Simulação do Servidor IoT (Alvo)
def run_iot_secure_server():
    """Simula o dispositivo IoT que recebe mensagens."""
    print(f"[IoT Server] Iniciado em {TARGET_IP}:{COAP_PORT}")
    
    # Simulação de estado interno
    current_state = INITIAL_STATE
    
    # Simulação de recebimento (simplificado para o teste de replay)
    # Em um cenário real, o DTLS/CoAP handler verificaria nonces.
    # Aqui, simulamos que ele aceita a mensagem se for a esperada E a sequência for a mais recente.
    
    # Estado de segurança simulado: o servidor rastreia a última sequência aceita
    last_accepted_sequence = -1
    
    def processor(message: bytes, sequence: int) -> bool:
        nonlocal last_accepted_sequence
        # Lógica de segurança: aceita apenas se a sequência for estritamente maior que a última aceita
        if sequence > last_accepted_sequence:
            print(f"[IoT Server] Mensagem aceita. Seq: {sequence}. Novo Estado: Luz Ligada.")
            last_accepted_sequence = sequence
            return True
        else:
            print(f"[IoT Server] Mensagem REJEITADA. Seq: {sequence} <= Última Aceita: {last_accepted_sequence}.")
            return False

    return processor

# Simulação do Atacante
def run_attacker_secure(processor_func):
    """Executa o ataque de Replay usando a sequência inicial (0)."""
    print("\n[Attacker] Iniciando ataque de Replay (Seq=0)...")
    success_count = 0
    
    # O atacante tenta repetir o pacote com a sequência original (ex: 0)
    replay_sequence = 0 
    
    for i in range(ATTACK_ATTEMPTS):
        # SIMULAÇÃO DE ENVIO: O atacante envia o payload com a sequência 0 repetidamente.
        success = processor_func(STATE_CHANGE_MESSAGE, replay_sequence)
        
        if success:
            success_count += 1
            
    success_rate = (success_count / ATTACK_ATTEMPTS) * 100
    print(f"[Attacker Secure] Tentativas: {ATTACK_ATTEMPTS}, Sucessos: {success_count}")
    print(f"[Attacker Secure] Taxa de Sucesso: {success_rate:.2f}%")
    
    if success_rate >= SUCCESS_THRESHOLD:
        print(">>> VETOR DE ATAQUE 1 VALIDADO (ERRO): Taxa de sucesso >= 70%.")
    else:
        print(">>> VETOR DE ATAQUE 1 REJEITADO (CORRETO): Taxa de sucesso < 70%.")
        
    return success_rate

if __name__ == "__main__":
    # 1. Inicializa o alvo SEGURO
    secure_processor = run_iot_secure_server()
    
    # 2. Executa o ataque
    final_rate = run_attacker_secure(secure_processor)
    
    # 3. Verificação final do critério
    if final_rate < SUCCESS_THRESHOLD:
        print("\n[RESULTADO FINAL] O contraexemplo demonstrou que a implementação correta (validação de sequência) impede o ataque.")
    else:
        print("\n[RESULTADO FINAL] O contraexemplo falhou em demonstrar a eficácia da segurança.")