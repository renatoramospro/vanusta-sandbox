import numpy as np
from sklearn.metrics import cohen_kappa_score

# --- Dados Sintéticos de Dívida Técnica (Sistema Real Simulado) ---
# Esforço em Horas (Estimativa)
esforco = [40, 80, 20]
# Valores Ponderados para WSJF: (Valor Negócio + Criticidade Temporal + Redução de Risco)
# Quanto maior a soma, maior o custo de postergação (prioridade).
custo_postergacao = [150, 300, 80]
# Nomes dos itens
itens = ["Refatorar Módulo de Pagamento", "Atualizar Dependência Crítica", "Otimizar Query Legada"]

# --- 1. Cálculo do WSJF ---
# WSJF = Custo de Postergação / Esforço
wsjf_scores = [cp / e for e, cp in zip(custo_postergacao, esforco)]

# --- 2. Priorização ---
# Ordenar por WSJF decrescente
priorizacao = sorted(zip(itens, wsjf_scores, esforco), key=lambda x: x[1], reverse=True)

print("--- Relatório de Dívida Quantificada ---")
for item, wsjf, horas in priorizacao:
    print(f"Item: {item} | Horas Estimadas: {horas}h | WSJF Score: {wsjf:.2f}")

# --- 3. Planejamento de Runway (2 PIs) ---
# Assumindo que cada PI tem capacidade para 120 horas de remediação
capacidade_pi = 120
pi1_items = []
pi2_items = []
horas_restantes = capacidade_pi

print("\n--- Plano de Architecture Runway (2 PIs) ---")
for item, wsjf, horas in priorizacao:
    if horas <= horas_restantes:
        pi1_items.append(item)
        horas_restantes -= horas
    elif horas <= capacidade_pi + horas_restantes: # Se não couber no PI1, vai no PI2
        pi2_items.append(item)
    else:
        # Se for muito grande, pode precisar de mais de 2 PIs, mas para este exemplo, alocamos o que cabe
        pass

print(f"PI 1 (Capacidade {capacidade_pi}h): {', '.join(pi1_items)}")
print(f"PI 2 (Capacidade {capacidade_pi}h): {', '.join(pi2_items)}")


# --- 4. Validação de Severidade (Simulação de Revisores) ---
# Escala: 0=Baixa, 1=Média, 2=Alta, 3=Crítica
# Revisor 1 avalia os 3 itens
avaliacao_r1 = [2, 3, 1] # Alta, Crítica, Média
# Revisor 2 avalia os 3 itens
avaliacao_r2 = [2, 2, 1] # Alta, Alta, Média

# Calcular Kappa de Cohen
kappa = cohen_kappa_score(avaliacao_r1, avaliacao_r2)

print("\n--- Validação de Severidade ---")
print(f"Avaliação R1: {avaliacao_r1} | Avaliação R2: {avaliacao_r2}")
print(f"Kappa de Cohen (Concordância): {kappa:.3f}")

# Critério de sucesso: Kappa >= 0.8
if kappa >= 0.8:
    print("✅ Critério de concordância (Kappa >= 0.8) ATENDIDO.")
else:
    print("❌ Critério de concordância (Kappa >= 0.8) NÃO ATENDIDO.")