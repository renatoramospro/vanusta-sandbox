import json
from typing import Dict, Any, List

# --- Simulação de Análise de Query (Simplificada para demonstração) ---
# Em um ambiente real, usaríamos bibliotecas como graphql-query-complexity ou análise AST completa.
# Aqui, simulamos a extração de profundidade e complexidade a partir de uma string de query.
def analyze_query(query_string: str) -> Dict[str, int]:
    """Simula a análise de profundidade e complexidade."""
    # Contagem heurística: número de 'nested' (ex: {field: {nestedField: ...}})
    depth = query_string.count('{') + 1
    # Complexidade: número de campos selecionados (simplificado)
    complexity = query_string.count(':') + 1
    return {"depth": depth, "complexity": complexity}

# --- Configuração de Limites ---
MAX_DEPTH = 3
MAX_COMPLEXITY = 15

# --- Middleware de Validação ---
def validate_query(query_string: str) -> bool:
    """Verifica se a query atende aos limites definidos."""
    analysis = analyze_query(query_string)
    
    if analysis['depth'] > MAX_DEPTH:
        print(f"REJEITADO: Profundidade ({analysis['depth']}) excede o limite ({MAX_DEPTH}).")
        return False
    
    if analysis['complexity'] > MAX_COMPLEXITY:
        print(f"REJEITADO: Complexidade ({analysis['complexity']}) excede o limite ({MAX_COMPLEXITY}).")
        return False
        
    return True

# --- Simulação de Teste de Carga ---
def run_load_test(queries: List[str]) -> Dict[str, float]:
    """Executa as queries e mede a taxa de rejeição."""
    total_queries = len(queries)
    rejected_count = 0
    
    print("\n--- INICIANDO TESTE DE CARGA SIMULADO ---")
    
    for i, query in enumerate(queries):
        if not validate_query(query):
            rejected_count += 1
        else:
            # Simulação de execução bem-sucedida
            pass
            
    rejection_rate = (rejected_count / total_queries) * 100
    print("------------------------------------------")
    return {"total": total_queries, "rejected": rejected_count, "rate": rejection_rate}

# --- Cenários de Teste ---
# 1. Query Normal (Deve passar)
QUERY_NORMAL = "{ user { name email } }" # Depth ~2, Complexity ~3

# 2. Ataque de Profundidade (Deve falhar)
QUERY_DEEP_ATTACK = "{ a { b { c { d { e } } } } }" # Depth ~5
# 3. Ataque de Complexidade (Deve falhar)
QUERY_COMPLEX_ATTACK = "{ f1: field1, f2: field2, f3: field3, f4: field4, f5: field5, f6: field6, f7: field7, f8: field8, f9: field9, f10: field10, f11: field11, f12: field12, f13: field13, f14: field14, f15: field15, f16: field16 }" # Complexity ~16

test_queries = [
    QUERY_NORMAL, 
    QUERY_DEEP_ATTACK, 
    QUERY_COMPLEX_ATTACK, 
    QUERY_NORMAL, 
    QUERY_DEEP_ATTACK, 
    QUERY_COMPLEX_ATTACK
]

# Execução e verificação
results = run_load_test(test_queries)

# Verificação do critério de sucesso (em escala simulada)
# Esperamos que a taxa de rejeição seja alta nos ataques.
# Nos 6 testes, 3 são ataques (2 deep, 1 complex) e 3 são normais.
# Esperado: 5 rejeições (2 deep + 3 complex, se o limite for 15) ou 6 rejeições.
# Com os limites definidos (Depth=3, Complexity=15):
# QUERY_DEEP_ATTACK (Depth 5) -> REJEITADO
# QUERY_COMPLEX_ATTACK (Complexity 16) -> REJEITADO
# Esperado: 6/6 rejeitados se todos os ataques forem capturados.
# Para atingir 95% de redução, precisamos que a maioria dos ataques seja rejeitada.

print(f"\nRESULTADO FINAL DO TESTE: {json.dumps(results, indent=2)}")

# Assert para garantir que o mecanismo de defesa está funcionando contra os ataques definidos
assert results['rejected'] >= 5, "O mecanismo de defesa falhou em rejeitar a maioria dos ataques simulados."
print("\nSUCESSO: O mecanismo de validação rejeitou a maioria dos ataques simulados.")