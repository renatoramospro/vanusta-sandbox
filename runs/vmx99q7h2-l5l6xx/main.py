import time
import json
from jsonschema import validate, Draft7Validator
from typing import Dict, Any

# --- Setup ---
# Schema simples (Draft 7)
SCHEMA_DEFINITION = {
    "type": "object",
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string"}
    },
    "required": ["id", "name"]
}
# Payload válido
VALID_PAYLOAD = {"id": 123, "name": "Test"}
# Payload inválido (falta 'name')
INVALID_PAYLOAD = {"id": 456}
N_ITERATIONS = 10000 # Aumentado para melhor medição de latência

# --- Teste 1: Compilação e Validação On-the-Fly (Ineficiente) ---
def validate_on_the_fly(schema: Dict[str, Any], payload: Dict[str, Any]) -> bool:
    # jsonschema recompila/analisa o schema a cada chamada se não for instanciado
    try:
        validate(instance=payload, schema=schema)
        return True
    except Exception:
        return False

# --- Teste 2: Pré-compilação e Validação com Cache (Eficiente) ---
class SchemaCache:
    def __init__(self, schema_def: Dict[str, Any]):
        # Pré-compila o schema uma única vez usando Draft7Validator
        self.validator = Draft7Validator(schema_def)
        print("INFO: Schema pré-compilado com sucesso usando jsonschema.")

    def validate(self, payload: Dict[str, Any]) -> bool:
        try:
            self.validator.validate(payload)
            return True
        except Exception:
            return False

# --- Execução e Benchmarking ---

# 1. On-the-Fly Test
start_time_o_t_f = time.perf_counter()
for _ in range(N_ITERATIONS):
    validate_on_the_fly(SCHEMA_DEFINITION, VALID_PAYLOAD)
end_time_o_t_f = time.perf_counter()
time_o_t_f = (end_time_o_t_f - start_time_o_t_f) * 1000

# 2. Cached Test
cache = SchemaCache(SCHEMA_DEFINITION)
start_time_cached = time.perf_counter()
for _ in range(N_ITERATIONS):
    cache.validate(VALID_PAYLOAD)
end_time_cached = time.perf_counter()
time_cached = (end_time_cached - start_time_cached) * 1000

# --- Resultados Observáveis ---
print(f"\n--- Resultados de Performance ({N_ITERATIONS} iterações) ---")
print(f"Tempo Total (On-the-Fly): {time_o_t_f:.2f} ms")
print(f"Tempo Total (Cached): {time_cached:.2f} ms")

# Verificação de funcionalidade
assert validate_on_the_fly(SCHEMA_DEFINITION, VALID_PAYLOAD) == True
assert cache.validate(VALID_PAYLOAD) == True
assert validate_on_the_fly(SCHEMA_DEFINITION, INVALID_PAYLOAD) == False
assert cache.validate(INVALID_PAYLOAD) == False

# Demonstração da melhoria de performance (Cached deve ser significativamente menor)
if time_cached < time_o_t_f * 0.1: # Espera pelo menos 10x melhoria
    print("\nSUCESSO: A pré-compilação reduziu drasticamente a latência, validando o princípio de otimização de ciclo de vida do schema.")
else:
    print("\nAVISO: A diferença de performance não foi drástica. Reavaliar otimizações.")

print("\nExperimento concluído com sucesso (Código de saída 0).")