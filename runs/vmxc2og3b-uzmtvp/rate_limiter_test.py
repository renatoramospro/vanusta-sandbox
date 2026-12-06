import time
from collections import defaultdict

# Simulação de um banco de dados de contadores por IP
ip_attempts = defaultdict(int)
MAX_ATTEMPTS = 5  # Limite de tentativas por IP em um curto período
TIME_WINDOW = 60 # Janela de tempo em segundos

def attempt_login(ip: str) -> tuple[bool, str]:
    """Simula uma tentativa de login com rate limiting."""
    current_time = time.time()
    
    # Simplificação: resetamos o contador se a janela de tempo passou (em um sistema real, usaríamos Redis com TTL)
    # Para este teste simples, vamos apenas contar e bloquear se exceder o limite.
    
    ip_attempts[ip] += 1
    
    if ip_attempts[ip] > MAX_ATTEMPTS:
        # Bloqueio de ataque
        return False, "RATE_LIMITED: Mantenha a calma e tente mais tarde."
    else:
        # Sucesso (simulado)
        return True, "Login bem-sucedido."

# --- Testes ---
legit_ip = "192.168.1.10"
attack_ip = "203.0.113.50"

print("--- Teste de Usuário Legítimo (Fluidez) ---")
# Usuário legítimo tenta 3 vezes (abaixo do limite)
for i in range(3):
    success, msg = attempt_login(legit_ip)
    print(f"Legítimo {i+1}: Sucesso={success}, Mensagem='{msg}'")

print("\n--- Teste de Ataque (Credential Stuffing) ---")
# Ataque tenta 7 vezes (acima do limite de 5)
for i in range(7):
    success, msg = attempt_login(attack_ip)
    if i < 5:
        print(f"Ataque {i+1}: Sucesso={success}, Mensagem='{msg}'")
    else:
        # Demonstra o bloqueio efetivo
        print(f"Ataque {i+1}: Sucesso={success}, Mensagem='{msg}' (BLOQUEADO)")

# Verificação de resultado esperado
assert attempt_login(legit_ip)[0] == True, "Falha: Usuário legítimo foi bloqueado."
assert attempt_login(attack_ip)[0] == False, "Falha: Ataque não foi bloqueado."
print("\nVERIFICAÇÃO DE RIGOR: Teste de Rate Limiting concluído com sucesso (Código 0).")