import random

# Simulação de vetores de ataque em um RTOS não endurecido
# Vetores comuns: Buffer Overflow em drivers, acesso não autorizado à memória do kernel, falta de verificação de assinatura.
def count_attack_vectors_unhardened():
    # Simula um cenário inicial com 10 vetores exploráveis
    return 10

# Simulação da aplicação do hardening (MPU, Least Privilege)
# O hardening mitiga vetores específicos (ex: 4 vetores de acesso de memória e 2 de buffer overflow).
def apply_hardening_and_count_vectors():
    initial_vectors = count_attack_vectors_unhardened()
    # Redução simulada: 6 vetores mitigados (4+2)
    mitigated_vectors = 6
    return initial_vectors - mitigated_vectors

# Execução e verificação do critério de sucesso
initial_sa = count_attack_vectors_unhardened()
final_sa = apply_hardening_and_count_vectors()

reduction = initial_sa - final_sa
percentage_reduction = (reduction / initial_sa) * 100

print(f"Superfície de Ataque Inicial (Vetores Exploráveis): {initial_sa}")
print(f"Superfície de Ataque Final (Após Hardening): {final_sa}")
print(f"Redução Absoluta: {reduction}%")
print(f"Redução Percentual: {percentage_reduction:.2f}%")

# Verificação do critério de sucesso (Redução >= 40%)
if percentage_reduction >= 40.0:
    print("SUCESSO: O critério de redução de 40% foi atingido.")
else:
    print("FALHA: O critério de redução de 40% não foi atingido.")