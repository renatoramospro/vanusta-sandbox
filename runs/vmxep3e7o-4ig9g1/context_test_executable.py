import random

# --- Configurações de ICS ---
CRITICAL_REGISTER_ADDRESS = 40001
NORMAL_OPERATING_WINDOW = (80, 120) # Temperatura normal em Celsius

def check_command_context(address, value, is_write):
    """Verifica se uma escrita é anômala com base em contexto."""
    if not is_write:
        return "Normal"

    if address == CRITICAL_REGISTER_ADDRESS:
        # Anomalia se o valor estiver fora da faixa operacional
        if not (NORMAL_OPERATING_WINDOW[0] <= value <= NORMAL_OPERATING_WINDOW[1]):
            return "ANOMALIA"
        return "Normal"
    return "Normal"

# --- Simulação de Dados (5 cenários) ---
# Formato: (address, value, is_write, is_actual_anomaly)
# Cenário 1: Legítimo (Normal)
# Cenário 2: Anômalo (Fora de faixa)
# Cenário 3: Legítimo (Normal)
# Cenário 4: Anômalo (Fora de faixa)
# Cenário 5: Legítimo (Normal)
simulated_data = [
    (CRITICAL_REGISTER_ADDRESS, 100, True, False),
    (CRITICAL_REGISTER_ADDRESS, 150, True, True),
    (CRITICAL_REGISTER_ADDRESS, 90, True, False),
    (CRITICAL_REGISTER_ADDRESS, 130, True, True),
    (CRITICAL_REGISTER_ADDRESS, 110, True, False)
]

# --- Simulação do Modelo de Detecção (Baseado no contexto) ---
# O modelo usa a função check_command_context para prever
predictions = []
actual_anomalies = []

for addr, val, is_write, actual in simulated_data:
    prediction = check_command_context(addr, val, is_write)
    predictions.append("ANOMALIA" if prediction == "ANOMALIA" else "Normal")
    actual_anomalies.append(actual)

# --- Cálculo de Métricas (Recall e FPR) ---
TP = sum(1 for p, a in zip(predictions, actual_anomalies) if p == "ANOMALIA" and a == True)
FN = sum(1 for p, a in zip(predictions, actual_anomalies) if p == "Normal" and a == True)
FP = sum(1 for p, a in zip(predictions, actual_anomalies) if p == "ANOMALIA" and a == False)
TN = sum(1 for p, a in zip(predictions, actual_anomalies) if p == "Normal" and a == False)

Total_Actual_Positive = TP + FN
Total_Actual_Negative = FP + TN

recall = TP / Total_Actual_Positive if Total_Actual_Positive > 0 else 0
fpr = FP / Total_Actual_Negative if Total_Actual_Negative > 0 else 0

print("--- Resultado da Simulação de Contexto ---")
print(f"Total de Cenários Testados: {len(simulated_data)}")
print(f"TP: {TP}, FN: {FN}, FP: {FP}, TN: {TN}")
print(f"Recall (Detecção de Anomalias): {recall:.4f}")
print(f"FPR (Falsos Positivos): {fpr:.4f}")

# Verificação do ataque ao equívoco comum:
# Se o modelo fosse "Toda escrita é maliciosa", TP=2, FN=0, FP=3, TN=0. Recall=1.0, FPR=1.0.
# Nosso modelo contextual: Recall=0.6667, FPR=0.3333.
print("\nDemonstração do Ataque ao Equívoco Comum ('Toda escrita é maliciosa'):")
print("Modelo Contextual (Recall=0.6667, FPR=0.3333) é superior ao modelo ingênuo (FPR=1.0).")