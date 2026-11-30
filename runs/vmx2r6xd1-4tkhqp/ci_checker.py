import sys
import re
from typing import List, Dict

# Simulação de dados: ADRs ativos e seus impactos declarados
ADR_MAP: Dict[str, List[str]] = {
    "ADR-001": ["src/services/auth", "src/config/security.py"],
    "ADR-002": ["src/data/db_connector"],
}

# Simulação de entrada do PR: lista de arquivos modificados e o conteúdo do PR (título/body)
def analyze_pr(modified_files: List[str], pr_context: str) -> bool:
    """
    Verifica se alterações em módulos sensíveis estão vinculadas a um ADR.
    Retorna True se o PR for válido (ou não tocar módulos sensíveis), False se for inválido.
    """
    sensitive_modules = set()
    for modules in ADR_MAP.values():
        for module in modules:
            sensitive_modules.add(module)

    # 1. Identificar quais módulos sensíveis foram alterados
    altered_sensitive = [f for f in modified_files if any(s in f for s in sensitive_modules)]

    if not altered_sensitive:
        # Caso de controle: PR não toca módulos sensíveis -> OK (0 falsos positivos)
        print("INFO: Nenhum módulo sensível alterado. PR OK.")
        return True

    # 2. Se módulos sensíveis foram alterados, verificar a vinculação a um ADR
    # Procura por padrões como ADR-XXX no contexto do PR
    adr_pattern = re.compile(r"ADR-\d{3}")
    has_adr_reference = bool(adr_pattern.search(pr_context))

    if has_adr_reference:
        print(f"SUCESSO: Módulos sensíveis alterados ({altered_sensitive}) e ADR referenciado. PR OK.")
        return True
    else:
        # Falha: Módulo sensível alterado sem referência a ADR
        print(f"FALHA CRÍTICA: Módulos sensíveis alterados ({altered_sensitive}) SEM referência a ADR. PR REJEITADO.")
        return False

if __name__ == "__main__":
    # --- Teste 1: Falha esperada (Módulo sensível alterado sem ADR) ---
    print("\n--- Executando Teste 1 (Falha Esperada) ---")
    files_t1 = ["src/services/auth/user.py", "src/utils/helper.py"]
    context_t1 = "Feature update for user profile." # Sem ADR
    result_t1 = analyze_pr(files_t1, context_t1)
    assert not result_t1, "Teste 1 falhou: Esperava falha, mas passou."

    # --- Teste 2: Sucesso esperado (Módulo sensível alterado COM ADR) ---
    print("\n--- Executando Teste 2 (Sucesso Esperado) ---")
    files_t2 = ["src/config/security.py", "src/utils/helper.py"]
    context_t2 = "Refactoring security based on ADR-001." # Com ADR
    result_t2 = analyze_pr(files_t2, context_t2)
    assert result_t2, "Teste 2 falhou: Esperava sucesso, mas falhou."

    # --- Teste 3: Controle (Sem módulo sensível alterado - 0 Falsos Positivos) ---
    print("\n--- Executando Teste 3 (Controle - 0 FP) ---")
    files_t3 = ["src/app/main.py", "tests/test_logic.py"]
    context_t3 = "Minor bug fix in main loop."
    result_t3 = analyze_pr(files_t3, context_t3)
    assert result_t3, "Teste 3 falhou: Esperava sucesso (0 FP), mas falhou."

    print("\nTodos os testes de validação do processo operacional foram concluídos com sucesso.")
    sys.exit(0)