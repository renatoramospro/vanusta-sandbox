import time
import threading
from collections import deque

# Configurações do Token Bucket
CAPACITY = 10  # Capacidade máxima de tokens
RATE = 2      # Taxa de recarga: 2 tokens por segundo
tokens = CAPACITY
last_refill_time = time.time()

# Estrutura de estado por sessão (simulando jogadores)
session_states = {}
SESSION_ID_ATTACKER = "attacker_123"
SESSION_ID_NORMAL = "player_456"

def refill_tokens():
    """Recarrega tokens com base no tempo decorrido."""
    global tokens, last_refill_time
    now = time.time()
    time_passed = now - last_refill_time
    tokens = min(CAPACITY, tokens + time_passed * RATE)
    last_refill_time = now

def try_consume(session_id, cost=1):
    """Tenta consumir um token para uma sessão específica."""
    refill_tokens()
    
    # Simulação de estado por sessão: cada sessão tem seu próprio bucket (simplificado aqui)
    if session_id not in session_states:
        session_states[session_id] = {'tokens': CAPACITY, 'last_refill': time.time()}
    
    state = session_states[session_id]
    
    # Refill específico da sessão (simplificação: usa o global para demonstração de conceito)
    # Em produção, cada sessão teria seu próprio contador de tempo/tokens.
    
    if state['tokens'] >= cost:
        state['tokens'] -= cost
        return True  # Pacote aceito
    else:
        return False # Pacote rejeitado (mitigado)

def simulate_traffic(session_id, count, delay):
    """Simula o envio de pacotes de uma sessão."""
    accepted = 0
    rejected = 0
    for i in range(count):
        if try_consume(session_id):
            accepted += 1
        else:
            rejected += 1
        time.sleep(delay)
    print(f"--- {session_id} --- Accepted: {accepted}, Rejected: {rejected}")

# --- Cenário de Teste ---
# 1. Jogador Normal: Envia pacotes lentamente (aceito)
t_normal = threading.Thread(target=simulate_traffic, args=(SESSION_ID_NORMAL, 20, 0.1))

# 2. Atacante: Envia pacotes muito rapidamente (deve ser rejeitado após esgotar o bucket)
t_attacker = threading.Thread(target=simulate_traffic, args=(SESSION_ID_ATTACKER, 50, 0.01))

print("Iniciando simulação de ataque de aplicação contra sessão...")
t_normal.start()
t_attacker.start()

t_normal.join()
t_attacker.join()
print("Simulação concluída.")