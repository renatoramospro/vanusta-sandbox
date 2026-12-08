import random

# Simulação de um registro crítico (ex: Setpoint de Temperatura)
CRITICAL_REGISTER_ADDRESS = 40001
NORMAL_OPERATING_WINDOW = (80, 120) # Temperatura normal em Celsius

def check_command_context(address, value, is_write):
    """Verifica se uma escrita é anômala com base em contexto, não apenas na operação."""
    if not is_write:
        return "Normal (Leitura)"

    if address == CRITICAL_REGISTER_ADDRESS:
        # 1. Verificação de valor fora da faixa operacional normal
        if not (NORMAL_OPERATING_WINDOW[0] <= value <= NORMAL_OPERATING_WINDOW[1]):
            return "ANOMALIA: Valor fora da faixa operacional esperada."
        
        # 2. Simulação de contexto temporal/operacional (simplificado)
        # Se for fora do horário de manutenção/operação, seria anômalo.
        # Aqui, assumimos que a escrita está dentro do horário normal.
        return "Normal (Escrita legítima dentro da faixa)."
    
    return "Normal (Outro registro)."

# Cenário 1: Escrita legítima (dentro da faixa)
result_legit = check_command_context(CRITICAL_REGISTER_ADDRESS, 100, True)

# Cenário 2: Escrita anômala (fora da faixa)
result_anomaly = check_command_context(CRITICAL_REGISTER_ADDRESS, 150, True)

print(f"Cenário Legítimo (100): {result_legit}")
print(f"Cenário Anômalo (150): {result_anomaly}")