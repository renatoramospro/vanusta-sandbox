import json

# Estrutura simplificada de Version Vector (VV)
# {device_id: counter}
def increment_vv(vv, device_id):
    vv[device_id] = vv.get(device_id, 0) + 1
    return vv

def is_causally_after(vv_a, vv_b):
    # A é causalmente após B se todos os contadores de B são <= A, e pelo menos um é <
    a_dominates_b = all(vv_a.get(d, 0) >= vv_b.get(d, 0) for d in vv_b)
    b_strictly_less = any(vv_a.get(d, 0) > vv_b.get(d, 0) for d in vv_b)
    return a_dominates_b and b_strictly_less

# --- Cenário Adversarial: Relógios Dessincronizados ---
# Dispositivo A (Tempo Falso: 10:00) e Dispositivo B (Tempo Falso: 10:01)
# A escreve, B escreve, mas o tempo de parede de A é maior que o de B (erro de relógio).
# Se usarmos LWW por tempo, B perde. Com VV, a causalidade prevalece.

# Estado inicial: VV = {}
vv_initial = {}

# 1. Dispositivo A escreve (Causa 1)
vv_A = increment_vv(vv_initial.copy(), "A")
# 2. Dispositivo B escreve (Causa 2)
vv_B = increment_vv(vv_initial.copy(), "B")

# Simulação de Conflito: A e B são concorrentes (não causalmente relacionados)
# Para um conflito real, nem vv_A é causalmente após vv_B, nem vice-versa.
# O sistema deve manter AMBOS os estados (convergência semântica via Set/Merge).

# Teste de Causalidade: Eles são concorrentes?
is_concurrent = not is_causally_after(vv_A, vv_B) and not is_causally_after(vv_B, vv_A)

print(f"VV A: {vv_A}")
print(f"VV B: {vv_B}")
print(f"São concorrentes (não causais)? {is_concurrent}")

# Se são concorrentes, a política de resolução deve ser MERGE (ex: Union de Sets, ou manter ambos os valores em um registro CRDT).
if is_concurrent:
    print("Política de Resolução: Merge (Convergência Semântica mantida).")
else:
    print("Política de Resolução: Vencedor Causal (LWW baseado em VV).")

# Assert: O sistema identifica corretamente a concorrência, evitando a perda de dados por tempo de parede.
assert is_concurrent == True
print("\nExperimento concluído com sucesso: Causalidade (VV) detectada, prevenindo perda de dados por relógio dessincronizado.")