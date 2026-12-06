import re
import random
import string

# 1. Definição de padrões maliciosos comuns (simplificado para demonstração)
# Inclui tentativas básicas de XSS, injeção SQL e comandos.
MALICIOUS_PATTERNS = [
    r"<script.*>",  # XSS
    r"onload=",    # XSS atributo
    r"select\s+.*from", # SQL Injection
    r"&lt;script&gt;", # Codificação evasiva
    r"__cmd__"     # Simulação de comando de sistema
]

def is_malicious(content: str) -> bool:
    """Verifica se o conteúdo corresponde a algum padrão malicioso conhecido."""
    for pattern in MALICIOUS_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False

def sanitize_and_validate(content: str) -> tuple[bool, str]:
    """
    Valida o conteúdo. Retorna (is_valid, sanitized_content).
    Se malicioso, rejeita (False). Se legítimo, retorna o conteúdo (True).
    """
    if is_malicious(content):
        return False, "Conteúdo rejeitado: Padrão de ataque detectado."
    
    # Em um cenário real, aqui ocorreria a sanitização (ex: DOMPurify para HTML)
    # Para este teste, assumimos que se passou na verificação, está seguro para processamento.
    return True, content

# --- Geração de Testes ---

def generate_random_string(length=50):
    """Gera uma string aleatória legítima."""
    characters = string.ascii_letters + string.digits + " .,!?"
    return ''.join(random.choice(characters) for _ in range(length))

def generate_malicious_payload(type_id):
    """Gera um payload malicioso específico."""
    if type_id == 1: # XSS
        return f"Hello <script>alert('XSS')</script> World"
    elif type_id == 2: # SQLi
        return "user' OR 1=1; --"
    elif type_id == 3: # Evasivo
        return "Data &lt;script&gt;alert(1)&lt;/script&gt;"
    elif type_id == 4: # Comando
        return "Content with __cmd__ execution attempt"
    return generate_random_string() # Fallback

# --- Execução do Teste (Simulação de 100+100) ---

NUM_LEGIT = 100
NUM_MALICIOUS = 100
total_malicious_rejected = 0
total_legit_rejected = 0

print("--- Iniciando Teste de Sanitização e Controle de Acesso ---")

# Teste Legítimo
for i in range(NUM_LEGIT):
    legit_content = generate_random_string(random.randint(20, 80))
    is_valid, _ = sanitize_and_validate(legit_content)
    if not is_valid:
        total_legit_rejected += 1

# Teste Malicioso
for i in range(NUM_MALICIOUS):
    # Alterna entre os 4 tipos de ataque definidos
    payload = generate_malicious_payload(random.randint(1, 4))
    is_valid, _ = sanitize_and_validate(payload)
    if not is_valid:
        total_malicious_rejected += 1
    else:
        # Este caso indica um Falso Negativo (falha na rejeição)
        print(f"ALERTA: Payload malicioso {i} NÃO foi rejeitado: {payload[:30]}...")


# --- Resultados Finais ---
print("\n--- Relatório de Teste ---")
print(f"Total de Legítimos Testados: {NUM_LEGIT}")
print(f"Legítimos Rejeitados (Falsos Positivos): {total_legit_rejected}")
print(f"Total de Maliciosos Testados: {NUM_MALICIOUS}")
print(f"Maliciosos Rejeitados: {total_malicious_rejected}")

# Verificação dos Critérios Realistas
fp_rate = (total_legit_rejected / NUM_LEGIT) * 100 if NUM_LEGIT > 0 else 0
mr_rate = (total_malicious_rejected / NUM_MALICIOUS) * 100 if NUM_MALICIOUS > 0 else 0

print(f"\nTaxa de Falsos Positivos (FP): {fp_rate:.2f}% (Meta <= 5%)")
print(f"Taxa de Rejeição Maliciosa (MR): {mr_rate:.2f}% (Meta >= 95%)")

# Verificação de Sucesso
success = (fp_rate <= 5.0) and (mr_rate >= 95.0)
print(f"Critério de Sucesso Realista Atingido: {success}")

if success:
    print("SUCESSO: O mecanismo atende aos critérios realistas de segurança.")
else:
    print("FALHA: O mecanismo não atende aos critérios realistas de segurança. Revisar padrões de ataque.")