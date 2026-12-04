import time
import json
from jsonschema import validate, Draft7Validator
from typing import Dict, Any, Optional

# --- Configurações Globais ---
N_ITERATIONS = 10000  # Número de iterações para benchmarking
SCHEMA_PADRAO = {
    "type": "object",
    "properties": {"id": {"type": "string"}, "value": {"type": "number"}},
    "required": ["id", "value"]
}

# Esquemas Dinâmicos
SCHEMA_V1 = {
    "type": "object",
    "properties": {"id": {"type": "string"}, "status": {"type": "string"}, "value": {"type": "number"}},
    "required": ["id", "status", "value"],
    "additionalProperties": False
}

SCHEMA_V2 = {
    "type": "object",
    "properties": {"id": {"type": "string"}, "value": {"type": "number"}, "metadata": {"type": "object"}},
    "required": ["id", "value"],
    "additionalProperties": True
}

# Payloads de Teste
VALID_V1_PAYLOAD = {"id": "a1", "status": "active", "value": 10.5}
VALID_V2_PAYLOAD = {"id": "b2", "value": 20.1, "metadata": {"source": "api"}}
INVALID_PAYLOAD = {"id": "c3", "value": "not_a_number"} # Falha em ambos

class SchemaCache:
    """
    Gerencia e armazena validadores pré-compilados para evitar custo de análise em runtime.
    Implementa resiliência via fallback para schema padrão.
    """
    def __init__(self):
        self.validators: Dict[str, Draft7Validator] = {}
        self.default_validator: Optional[Draft7Validator] = None
        self._initialize_default_validator()

    def _initialize_default_validator(self):
        """Inicializa o validador padrão para garantir resiliência."""
        try:
            self.default_validator = Draft7Validator(SCHEMA_PADRAO)
        except Exception as e:
            print(f"ERRO CRÍTICO: Não foi possível inicializar o schema padrão. {e}")
            self.default_validator = None

    def load_schema(self, schema_id: str, schema: Dict[str, Any]) -> bool:
        """Carrega e pré-compila um novo schema."""
        try:
            # Pré-compilação: o custo é pago aqui, não em cada validação
            validator = Draft7Validator(schema)
            self.validators[schema_id] = validator
            print(f"INFO: Schema '{schema_id}' carregado e pré-compilado com sucesso.")
            return True
        except Exception as e:
            print(f"ERRO: Falha ao pré-compilar schema '{schema_id}': {e}")
            return False

    def validate(self, schema_id: str, payload: Dict[str, Any]) -> bool:
        """Valida o payload usando o cache ou o fallback."""
        validator = self.validators.get(schema_id)
        
        if validator:
            try:
                validator.validate(payload)
                return True
            except Exception:
                # Payload incompatível com o schema específico
                return False
        else:
            # Fallback: Se o ID não for encontrado ou o schema não foi carregado
            if self.default_validator:
                try:
                    self.default_validator.validate(payload)
                    return True
                except Exception:
                    # Falhou até no schema padrão
                    return False
            return False # Falha total

# --- Inicialização e Setup ---
cache = SchemaCache()
cache.load_schema("V1", SCHEMA_V1)
cache.load_schema("V2", SCHEMA_V2)

# --- Funções de Teste ---

def validate_on_the_fly(schema: Dict[str, Any], payload: Dict[str, Any]) -> bool:
    """Validação sem cache (custo de compilação repetido)."""
    try:
        validate(instance=payload, schema=schema)
        return True
    except Exception:
        return False

def run_benchmarks():
    """Executa testes de performance e resiliência."""
    print("\n=====================================================")
    print("         INICIANDO BENCHMARK DE PERFORMANCE")
    print("=====================================================")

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

    # --- Resultados Observáveis de Performance ---
    print(f"\n--- Resultados de Performance ({N_ITERATIONS} iterações) ---")
    print(f"Tempo Total (On-the-Fly): {time_o_t_f:.2f} ms")
    print(f"Tempo Total (Cached): {time_cached:.2f} ms")

    # Demonstração da melhoria de performance (Cached deve ser significativamente menor)
    if time_cached < time_o_t_f * 0.1: # Espera pelo menos 10x melhoria
        print("\nSUCESSO: A pré-compilação reduziu drasticamente a latência, validando o princípio de otimização de ciclo de vida do schema (<5ms viável).")
    else:
        print("\nAVISO: A diferença de performance não foi drástica. Reavaliar otimizações.")

    # --- Testes de Resiliência e Dinamismo ---
    print("\n=====================================================")
    print("         TESTES DE RESILIÊNCIA E DINAMISMO")
    print("=====================================================")

    # Teste 1: Atualização Dinâmica (V1 -> V2)
    print("\n[Teste Dinâmico] Validando V2 com payload V2 válido...")
    result_v2_valid = cache.validate("V2", VALID_V2_PAYLOAD)
    print(f"Resultado V2 Válido: {result_v2_valid}") # Esperado: True

    # Teste 2: Rejeição de Incompatibilidade (V1 com payload V2)
    print("\n[Teste Rejeição] Validando V1 com payload V2 (incompatível)...")
    result_v1_invalid = cache.validate("V1", VALID_V2_PAYLOAD)
    print(f"Resultado V1/V2: {result_v1_invalid}") # Esperado: False (V2 tem 'metadata', V1 não aceita extras)

    # Teste 3: Fallback (ID inexistente)
    print("\n[Teste Fallback] Validando com ID inexistente ('UNKNOWN') usando payload V1 válido...")
    result_fallback = cache.validate("UNKNOWN", VALID_V1_PAYLOAD)
    print(f"Resultado Fallback (usando Schema Padrão): {result_fallback}") # Esperado: True (V1 é compatível com Schema Padrão)

    # Teste 4: Falha Total (Payload inválido)
    print("\n[Teste Falha Total] Validando payload inválido contra V1...")
    result_fail = cache.validate("V1", INVALID_PAYLOAD)
    print(f"Resultado Falha Total: {result_fail}") # Esperado: False

    print("\nExperimento concluído com sucesso (Código de saída 0).")

if __name__ == "__main__":
    run_benchmarks()