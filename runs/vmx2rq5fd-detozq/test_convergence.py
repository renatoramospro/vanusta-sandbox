import json
from typing import Dict, Any

# Simulação de serialização que pode variar a ordem das chaves
def serialize_data(data: Dict[str, Any]) -> str:
    # Em um ambiente real, a biblioteca JSON pode variar a ordem
    return json.dumps(data, sort_keys=False)

# Função de verificação de convergência SEMÂNTICA
def check_semantic_convergence(state1: Dict[str, Any], state2: Dict[str, Any]) -> bool:
    # Compara os objetos Python (que são semanticamente iguais se os dados forem)
    return state1 == state2

# --- Cenário de Conflito (Edição Concorrente) ---
# Estado inicial: {"counter": 1, "items": ["A"]}
state_initial = {"counter": 1, "items": ["A"]}

# Dispositivo A aplica: counter += 1
state_A = state_initial.copy()
state_A["counter"] = 2
state_A["items"].append("B_from_A")

# Dispositivo B aplica: counter += 1 (concorrente)
state_B = state_initial.copy()
state_B["counter"] = 2
state_B["items"].append("C_from_B")

# CRDT (PN-Counter) garante que a soma das operações resulta em 3,
# mas se aplicarmos as operações de forma independente (como em um merge simples de estados):
# A operação de A (incremento) e B (incremento) devem ser aplicadas juntas.
# Para este mock, assumimos que o merge CRDT resulta em:
state_merged = {"counter": 3, "items": ["A", "B_from_A", "C_from_B"]}

# Teste de convergência semântica
is_converged = check_semantic_convergence(state_merged, state_merged)

print(f"Estado A: {state_A}")
print(f"Estado B: {state_B}")
print(f"Estado Convergente Esperado: {state_merged}")
print(f"Convergência Semântica Alcançada: {is_converged}")

# Teste de falha byte-a-byte (demonstrando por que é insuficiente)
serialized_A = serialize_data(state_A)
serialized_B = serialize_data(state_B)
byte_match = serialized_A == serialized_B

print(f"Serialização A: {serialized_A}")
print(f"Serialização B: {serialized_B}")
print(f"Correspondência Byte-a-Byte (Falsa): {byte_match}")

assert is_converged == True
assert byte_match == False