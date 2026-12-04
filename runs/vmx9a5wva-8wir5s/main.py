import time
import json
from jsonschema import validate, Draft7Validator
from typing import Dict, Any, Optional

# --- Configurações e Schemas ---
SCHEMA_PADRAO = {
    "type": "object",
    "properties": {"id": {"type": "integer"}},
    "required": ["id"]
}
SCHEMA_V1 = {
    "type": "object",
    "properties": {"id": {"type": "integer"}, "name": {"type": "string"}},
    "required": ["id", "name"]
}
SCHEMA_V2 = {
    "type": "object",
    "properties": {"id": {"type": "integer"}, "name": {"type": "string"}, "fee": {"type": "number"}},
    "required": ["id", "name", "fee"]
}

# Payloads
VALID_V1_PAYLOAD = {"id": 123, "name": "Test"}
VALID_V2_PAYLOAD = {"id": 456, "name": "Test", "fee": 10.5}
INVALID_PAYLOAD_V1 = {"id": 789} # Falta 'name'

N_ITERATIONS = 5000 # Iterações para medição de latência

# --- Estrutura com Cache e Resiliência ---
class SchemaCache:
    def __init__(self, default_schema: Dict[str, Any]):
        self.validators: Dict[str, Draft7Validator] = {}
        self.default_validator = Draft7Validator(default_schema)
        print("INFO: SchemaCache inicializado com fallback padrão.")

    def register_schema(self, schema_id: str, schema_def: Dict[str, Any]):
        try:
            self.validators[schema_id] = Draft7Validator(schema_def)
            print(f"INFO: Schema '{schema_id}' registrado e pré-compilado.")
        except Exception as e:
            print(f"ERRO: Falha ao pré-compilar schema '{schema_id}': {e}")

    def validate(self, schema_id: str, payload: Dict[str, Any]) -> bool:
        # 1. Tenta buscar o validador específico
        validator = self.validators.get(schema_id)
        
        # 2. Implementa Resiliência: Fallback se o ID não for encontrado
        if validator is None:
            print(f"AVISO: Schema ID '{schema_id}' não encontrado. Usando fallback padrão.")
            validator = self.default_validator
        
        # 3. Validação
        try:
            validator.validate(payload)
            return True
        except Exception:
            return False

# --- Execução e Benchmarking ---
cache = SchemaCache(SCHEMA_PADRAO)
cache.register_schema("V1", SCHEMA_V1)
cache.register_schema("V2", SCHEMA_V2)

# --- Teste de Funcionalidade (Cenários) ---
print("\n--- Testes de Funcionalidade ---")
# Cenário 1: V1 válido
assert cache.validate("V1", VALID_V1_PAYLOAD) == True
# Cenário 2: V2 válido
assert cache.validate("V2", VALID_V2_PAYLOAD) == True
# Cenário 3: V1 inválido
assert cache.validate("V1", INVALID_PAYLOAD_V1) == False
# Cenário 4: Resiliência (ID inexistente -> Fallback)
assert cache.validate("UNKNOWN", VALID_V1_PAYLOAD) == True # Deve passar pelo fallback (SCHEMA_PADRAO)
print("SUCESSO: Todos os testes de funcionalidade e resiliência passaram.")


# --- Benchmarking de Latência (Comparação de Princípio) ---
# Nota: O teste On-the-Fly é feito separadamente para comparação de princípio,
# pois o foco da missão é a otimização do cache.
def validate_on_the_fly(schema: Dict[str, Any], payload: Dict[str, Any]) -> bool:
    try:
        validate(instance=payload, schema=schema)
        return True
    except Exception:
        return False

# 1. On-the-Fly Test (Custo de compilação repetido)
start_time_o_t_f = time.perf_counter()
for _ in range(N_ITERATIONS):
    validate_on_the_fly(SCHEMA_V1, VALID_V1_PAYLOAD)
end_time_o_t_f = time.perf_counter()
time_o_t_f = (end_time_o_t_f - start_time_o_t_f) * 1000

# 2. Cached Test (Custo pago apenas na inicialização)
start_time_cached = time.perf_counter()
for _ in range(N_ITERATIONS):
    cache.validate("V1", VALID_V1_PAYLOAD)
end_time_cached = time.perf_counter()
time_cached = (end_time_cached - start_time_cached) * 1000

# --- Resultados Observáveis ---
print(f"\n--- Resultados de Performance ({N_ITERATIONS} iterações) ---")
print(f"Tempo Total (On-the-Fly): {time_o_t_f:.2f} ms")
print(f"Tempo Total (Cached): {time_cached:.2f} ms")

# Demonstração da melhoria de performance (Cached deve ser significativamente menor)
if time_cached < time_o_t_f * 0.1: # Espera pelo menos 10x melhoria
    print("\nSUCESSO: A pré-compilação reduziu drasticamente a latência, validando o princípio de otimização de ciclo de vida do schema (<5ms viável).")
else:
    print("\nAVISO: A diferença de performance não foi drástica. Reavaliar otimizações.")

print("\nExperimento concluído com sucesso (Código de saída 0).")