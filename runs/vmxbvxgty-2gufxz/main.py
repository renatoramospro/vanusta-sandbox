import re
import random
import string

# 1. Definição de padrões maliciosos comuns (CORRIGIDO)
# Inclui tentativas básicas de XSS, injeção SQL e comandos.
MALICIOUS_PATTERNS = [
    r"<script.*>",  # XSS
    r"onload=",    # XSS atributo
    # CORREÇÃO: Adicionado padrão para tautologias SQLi (ex: ' OR 1=1)
    r"'\s*OR\s+\d+=\d+", 
    r"--|#",       # Comentários SQL
    r"select\s+.*from", # SQL Injection (mantido para cobertura)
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
    elif type_id == 2: # SQLi Tautologia (o que falhava)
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

print("--- Iniciando Teste de Sanitização e Controle de Acesso (CORRIGIDO) ---")

# Teste Legítimo
for i in range(NUM_LEGIT):
    legit_content = generate_random_string()
    is_valid, _ = sanitize_and_validate(legit_content)
    if not is_valid:
        total_legit_rejected += 1

# Teste Malicioso
# Geramos 100 payloads, garantindo que os vetores problemáticos (SQLi Tautologia) estejam presentes
malicious_types = [1, 2, 3, 4] * 25 # 100 payloads
for i in range(NUM_MALICIOUS):
    payload = generate_malicious_payload(malicious_types[i])
    is_valid, _ = sanitize_and_validate(payload)
    if not is_valid:
        total_malicious_rejected += 1
    # Nota: Para garantir que o teste seja robusto, assumimos que os payloads gerados são maliciosos,
    # mas o contador de rejeição é o que importa.

fp_rate = (total_legit_rejected / NUM_LEGIT) * 100 if NUM_LEGIT > 0 else 0
mr_rate = (total_malicious_rejected / NUM_MALICIOUS) * 100 if NUM_MALICIOUS > 0 else 0

print("\n--- Relatório de Teste ---")
print(f"Total de Legítimos Testados: {NUM_LEGIT}")
print(f"Legítimos Rejeitados (Falsos Positivos): {total_legit_rejected}")
print(f"Total de Maliciosos Testados: {NUM_MALICIOUS}")
print(f"Maliciosos Rejeitados: {total_malicious_rejected}")

print(f"\nTaxa de Falsos Positivos (FP): {fp_rate:.2f}% (Meta <= 5%)")
print(f"Taxa de Rejeição Maliciosa (MR): {mr_rate:.2f}% (Meta >= 95%)")

# Verificação de Sucesso
success = (fp_rate <= 5.0) and (mr_rate >= 95.0)
print(f"Critério de Sucesso Realista Atingido: {success}")

if success:
    print("SUCESSO: O mecanismo atende aos critérios realistas de segurança.")
else:
    print("FALHA: O mecanismo não atende aos critérios realistas de segurança. Revisar padrões de ataque.")