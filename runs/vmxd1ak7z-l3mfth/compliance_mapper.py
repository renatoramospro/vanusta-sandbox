# Simulação de um cenário híbrido (On-Prem e Cloud)
# Requisitos: R1 (LGPD - Proteção em Trânsito), R2 (LGPD - Registro de Acesso)
# Controles: C1 (TLS 1.2+), C2 (Logging Centralizado)

# Mapeamento real:
# R1 é coberto por C1 (TP)
# R2 é coberto por C2 (TP)
# Cenário de Falha (Falso Positivo): C1 é avaliado como cobrindo R2 (FP)
# Cenário de Falha (Falso Negativo): R2 não é detectado (FN)

# Vamos simular um conjunto de avaliações:
# Verdadeiros Positivos (TP): 2 (R1 por C1, R2 por C2)
# Falsos Positivos (FP): 1 (C1 erroneamente mapeado para R2)
# Falsos Negativos (FN): 1 (R2 não detectado, embora C2 exista, simulando falha de detecção)
# Verdadeiros Negativos (TN): 0 (Para simplificar o foco em cobertura)

TP = 2
FP = 1
FN = 1

# Cálculo de Acurácia (Precisão e Recuperação)
# Precisão = TP / (TP + FP)
precision = TP / (TP + FP) if (TP + FP) > 0 else 0

# Recuperação = TP / (TP + FN)
recall = TP / (TP + FN) if (TP + FN) > 0 else 0

print(f"--- Relatório de Conformidade Simulado ---")
print(f"TP: {TP}, FP: {FP}, FN: {FN}")
print(f"Precisão (Correspondência Correta): {precision:.4f}")
print(f"Recuperação (Requisitos Detectados): {recall:.4f}")

# Verificação do Critério de Sucesso (Precisão >= 0.95 E Recuperação >= 0.95)
if precision >= 0.95 and recall >= 0.95:
    print("\n✅ Critério de Sucesso (95% Precisão/Recuperação) ATENDIDO.")
else:
    print("\n❌ Critério de Sucesso (95% Precisão/Recuperação) NÃO ATENDIDO.")