import sys
import re
from typing import List, Dict, Tuple

# Simulação de dados: ADRs ativos e seus impactos declarados
ADR_MAP: Dict[str, List[str]] = {
    "ADR-001": ["src/services/auth", "src/config/security.py"],
    "ADR-002": ["src/data/db_connector"],
}

# Função auxiliar para normalizar caminhos (lidar com / e \)
def normalize_path(path: str) -> str:
    return path.replace('\\', '/')

def analyze_pr(modified_files: List[str], pr_context: str) -> Tuple[bool, str]:
    """
    Verifica se alterações em módulos sensíveis estão vinculadas a TODOS os ADRs afetados.
    Retorna (True, "OK") se válido, (False, "REJEITADO") se inválido.
    """
    # 1. Mapear quais ADRs são afetados por quais arquivos
    affected_adrs: Dict[str, List[str]] = {} # {ADR_ID: [files_affected]}
    
    # Normalizar arquivos de entrada para consistência
    normalized_files = [normalize_path(f) for f in modified_files]
    
    for adr_id, modules in ADR_MAP.items():
        affected_adrs[adr_id] = []
        for module in modules:
            # Usar regex flexível para casar caminhos (Ponto 2)
            if any(re.search(re.escape(module), normalized_file) for normalized_file in normalized_files):
                affected_adrs[adr_id].append(module)

    # 2. Identificar ADRs que foram realmente tocados
    touched_adr_ids = {adr_id for adr_id, files in affected_adrs.items() if files}

    if not touched_adr_ids:
        # Caso de controle: PR não toca módulos sensíveis -> OK (0 falsos positivos)
        return True, "OK (Controle)"

    # 3. Verificar granularidade e contexto (Pontos 1 e 3)
    # Extrair todas as referências de ADR no contexto do PR (ex: ADR-XXX)
    referenced_adr_ids = set(re.findall(r"(ADR-\d+)", pr_context))

    # CRITÉRIO DE SUCESSO: Todos os ADRs tocados devem estar referenciados no PR
    missing_refs = touched_adr_ids - referenced_adr_ids
    
    if missing_refs:
        return False, f"REJEITADO: Módulos de ADRs {missing_refs} alterados sem referência no PR."
    
    # Se todos os ADRs tocados foram referenciados, é OK
    return True, "OK"

# --- Testes de Correção ---

print("--- Executando Teste 1 (Falha Esperada - Múltiplos ADRs, Referência Incompleta) ---")
# Cenário 1 do Testador: Toca ADR-001 e ADR-002, mas só menciona ADR-001 no contexto.
files_t1 = ["src/services/auth/login.py", "src/data/db_connector/pool.py"]
context_t1 = "Fixing auth logic based on ADR-001."
result_t1, msg_t1 = analyze_pr(files_t1, context_t1)
print(f"Resultado T1: {msg_t1}")
assert not result_t1, "Teste 1 falhou: Esperava REJEITADO (granularidade), mas passou."

print("\n--- Executando Teste 2 (Sucesso Esperado - Múltiplos ADRs, Referência Completa) ---")
# Cenário de Sucesso: Toca ADR-001 e ADR-002, e menciona ambos.
files_t2 = ["src/services/auth/login.py", "src/data/db_connector/pool.py"]
context_t2 = "Implementing changes for ADR-001 and ADR-002."
result_t2, msg_t2 = analyze_pr(files_t2, context_t2)
print(f"Resultado T2: {msg_t2}")
assert result_t2, "Teste 2 falhou: Esperava OK, mas rejeitou."

print("\n--- Executando Teste 3 (Controle - 0 FP - Sem módulo sensível alterado) ---")
# Cenário de Controle: Não toca módulos sensíveis.
files_t3 = ["src/app/main.py", "tests/test_logic.py"]
context_t3 = "Minor bug fix in main loop."
result_t3, msg_t3 = analyze_pr(files_t3, context_t3)
print(f"Resultado T3: {msg_t3}")
assert result_t3, "Teste 3 falhou: Esperava OK (0 FP), mas falhou."

print("\n--- Executando Teste 4 (Adversarial - Bypass Genérico) ---")
# Cenário Adversarial: Toca módulo sensível (ADR-001), mas a menção no contexto é genérica e não específica ao ADR-001.
# Nota: O script agora só falha se o ADR *tocado* não for referenciado.
files_t4 = ["src/config/security.py"] # Toca ADR-001
context_t4 = "General security update, no specific ADR reference." # Não menciona ADR-001
result_t4, msg_t4 = analyze_pr(files_t4, context_t4)
print(f"Resultado T4: {msg_t4}")
assert not result_t4, "Teste 4 falhou: Esperava REJEITADO (bypass), mas passou."


print("\nTodos os testes de correção foram concluídos com sucesso.")
sys.exit(0)