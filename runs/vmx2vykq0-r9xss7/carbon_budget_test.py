# Simulação de Carbon Budgeting para 3 serviços
# Unidade: kWh/m²/ano

# 1. Baseline (Consumo antes da aplicação de padrões)
baseline_services = {
    "HVAC": 150,  # kWh/m²/ano
    "Iluminacao": 75, # kWh/m²/ano
    "Sistemas_Agua": 20  # kWh/m²/ano
}

# 2. Padrões de Design Aplicados (Reduções típicas esperadas)
# HVAC: Otimização de zona/VRF -> 30% de redução
# Iluminação: Sensores/LEDs -> 50% de redução
# Sistemas de Água: Recuperação de calor -> 20% de redução
reduction_factors = {
    "HVAC": 0.70,
    "Iluminacao": 0.50,
    "Sistemas_Agua": 0.80
}

# 3. Cálculo do Novo Consumo
new_consumption = {}
for service, baseline in baseline_services.items():
    reduction_factor = reduction_factors[service]
    new_consumption[service] = baseline * reduction_factor

# 4. Validação do Critério de Sucesso (Redução mínima de 20%)
target_reduction_factor = 0.80 # 1 - 0.20

print("--- Baseline de Consumo (kWh/m²/ano) ---")
for service, val in baseline_services.items():
    print(f"{service}: {val}")

print("\n--- Consumo Pós-Design (kWh/m²/ano) ---")
for service, val in new_consumption.items():
    print(f"{service}: {val:.2f}")

# Verificação da meta global (média ponderada ou soma, aqui usaremos a média simples para demonstração)
total_baseline = sum(baseline_services.values())
total_new = sum(new_consumption.values())
overall_reduction = (total_baseline - total_new) / total_baseline

print(f"\nConsumo Total Baseline: {total_baseline:.2f} kWh/m²/ano")
print(f"Consumo Total Novo: {total_new:.2f} kWh/m²/ano")
print(f"Redução Global Alcançada: {overall_reduction:.2%}")

if overall_reduction >= 0.20:
    print("\n✅ SUCESSO: O critério de redução de 20% foi validado.")
else:
    print("\n❌ FALHA: A meta de 20% não foi atingida.")