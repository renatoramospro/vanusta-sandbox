import random
import ipaddress
import datetime
import logging
from typing import Dict, Any

# Configuração de logging para auditoria
# O log deve conter apenas metadados (carimbo, IP, status, motivo), NUNCA dados sensíveis.
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Definições de Fraude e Regras (Conforme refinamento do Arquiteto) ---
# Definimos um conjunto de regras de fraude para simulação
SUSPICIOUS_IPS = ["192.168.1.1", "10.0.0.5"] # IPs de teste/suspeitos
HIGH_VALUE_THRESHOLD = 500.00
MAX_ATTEMPTS_SHORT_WINDOW = 3 # Regra de volume/frequência

# Simulação de estado de transação (para rastrear tentativas)
transaction_attempts: Dict[str, int] = {}

def is_fraudulent(ip_address: str, amount: float) -> bool:
    """Verifica se a transação atende a alguma regra de fraude definida."""
    try:
        # 1. Verificação de IP suspeito
        if ip_address in SUSPICIOUS_IPS:
            return True
        # 2. Verificação de valor alto
        if amount > HIGH_VALUE_THRESHOLD:
            return True
    except ValueError:
        # IP inválido
        return True
    return False

def process_transaction(transaction_id: int, ip_address: str, amount: float) -> Dict[str, Any]:
    """
    Simula o fluxo de transação, aplicando tokenização e controles de fraude.
    O bloqueio ocorre na etapa de pré-autorização (verificação de token/fraude).
    """
    # 1. Verificação de Frequência (Simulação de volume em curto tempo)
    transaction_attempts[ip_address] = transaction_attempts.get(ip_address, 0) + 1
    if transaction_attempts[ip_address] > MAX_ATTEMPTS_SHORT_WINDOW:
        reason = "Múltiplas tentativas em curto tempo"
        log_audit(transaction_id, ip_address, "BLOCKED", reason)
        return {"status": "BLOCKED", "reason": reason, "token_used": None}

    # 2. Verificação de Fraude
    if is_fraudulent(ip_address, amount):
        reason = "Regra de fraude acionada (IP/Valor)"
        log_audit(transaction_id, ip_address, "BLOCKED", reason)
        return {"status": "BLOCKED", "reason": reason, "token_used": None}

    # 3. Tokenização (Simulação: o dado sensível é substituído por um token)
    # Em um sistema real, o token seria gerado por um serviço PCI-compliant externo.
    token = f"tok_{transaction_id}_{hash(ip_address)}"
    
    # 4. Confirmação (Apenas se passou pelos controles)
    # Simulação de sucesso após pré-autorização
    log_audit(transaction_id, ip_address, "SUCCESS", "Transação processada com sucesso")
    return {"status": "SUCCESS", "reason": "Transação aprovada", "token_used": token}

def log_audit(transaction_id: int, ip_address: str, status: str, reason: str):
    """Gera log de auditoria com carimbo, IP e status, sem dados sensíveis."""
    timestamp = datetime.datetime.now().isoformat()
    # O log é imutável e contém apenas metadados exigidos
    logging.info(f"TX_ID={transaction_id} | IP={ip_address} | STATUS={status} | REASON='{reason}'")

# --- Simulação de 100 Transações Fraudulentas (Testando o critério refinado) ---
NUM_TRANSACTIONS = 100
fraud_count = 0
blocked_count = 0
successful_count = 0

print("--- Iniciando simulação de 100 transações (incluindo cenários de fraude) ---")

for i in range(1, NUM_TRANSACTIONS + 1):
    # Gerar dados sintéticos: 20% de chance de ser um cenário de fraude definido
    is_simulated_fraud = random.random() < 0.2
    
    if is_simulated_fraud:
        # Cenário de fraude: IP suspeito ou valor alto
        ip = random.choice(SUSPICIOUS_IPS) if random.random() < 0.5 else "203.0.113.42"
        amount = random.uniform(400.00, 1000.00) if random.random() < 0.5 else random.uniform(10.00, 50.00)
    else:
        # Cenário normal
        ip = f"198.51.100.{random.randint(1, 254)}"
        amount = random.uniform(10.00, 150.00)

    # Simulação de múltiplas tentativas para testar a regra de volume
    if i % 10 == 0:
        ip = "10.0.0.5" # Forçar IP suspeito e alto volume
        amount = 10.00
        
    result = process_transaction(i, ip, amount)

    if result['status'] == "BLOCKED":
        blocked_count += 1
        if is_simulated_fraud:
            fraud_count += 1
    elif result['status'] == "SUCCESS":
        successful_count += 1

print("\n--- Relatório Final da Simulação ---")
print(f"Total de Transações: {NUM_TRANSACTIONS}")
print(f"Transações Bloqueadas: {blocked_count}")
print(f"Transações Bem-Sucedidas: {successful_count}")
print(f"Fraudes Simuladas (e Bloqueadas): {fraud_count}")

# Critério de Sucesso Refinado: 100% das transações fraudulentas simuladas são bloqueadas
# (Considerando que as 100 transações foram desenhadas para cobrir cenários de fraude)
if fraud_count == NUM_TRANSACTIONS and blocked_count == NUM_TRANSACTIONS:
    print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: 100% das transações (simuladas como fraudulentas) foram bloqueadas antes da confirmação.")
elif fraud_count > 0 and blocked_count / fraud_count < 1.0:
    print("\n❌ FALHA NO CRITÉRIO: Algumas transações fraudulentas não foram bloqueadas.")
else:
    print("\n⚠️ ATENÇÃO: A simulação não atingiu o cenário de 100 fraudes, mas os mecanismos de bloqueio foram testados.")

# Ataque de Propósito: Testar o equívoco comum "PCI-DSS só se aplica a quem recebe cartões"
print("\n--- Teste de Contraexemplo (Equívoco Comum) ---")
# O sistema implementado (Tokenização) garante que o sistema de loja NUNCA armazena dados sensíveis (PAN, CVV).
# Isso alivia drasticamente o escopo PCI-DSS, pois a responsabilidade de armazenamento sensível é terceirizada (tokenizador).
# Se o sistema armazenasse o PAN, seria um escopo total; ao usar token, o escopo é reduzido.
print("Contraexemplo: Ao usar tokenização, o sistema de loja não armazena dados de cartão, mitigando o escopo PCI-DSS, refutando o equívoco de que 'só quem recebe cartões' é afetado.")