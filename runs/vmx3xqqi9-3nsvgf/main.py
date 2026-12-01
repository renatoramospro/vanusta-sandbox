import os
import json
import yaml
from typing import List, Dict, Any

# --- Configurações e Simulações ---

# Simulação de um repositório com arquivos de regras (.adr.yml)
# Em um cenário real, estes seriam lidos do diretório .adr/
ADR_RULE_FILES = {
    "adr-001-use-dependency-injection.yml": {
        "adr_id": "adr-001-use-dependency-injection",
        "rule_type": "Structural",
        "description": "Todos os serviços devem ser injetados via construtor, não instanciados internamente.",
        "validation_pattern": "constructor_injection",
        "restriction_category": "Estrutural"
    },
    "adr-002-no-direct-db-access.yml": {
        "adr_id": "adr-002-no-direct-db-access",
        "rule_type": "Operacional",
        "description": "Acesso direto a DB é proibido; deve usar repositórios.",
        "validation_pattern": "repository_pattern",
        "restriction_category": "Operacional"
    }
}

# Simulação de alterações de código (diffs)
# Chave: nome do arquivo, Valor: lista de linhas alteradas (simplificado)
CODE_CHANGES = {
    "src/service_a.py": ["def service_a(dep): ..."], # Conformidade
    "src/service_b.py": ["service_b = ServiceB()"], # Violação adr-001
    "src/api/gateway.py": ["import sqlite3"] # Violação adr-002
}

# Mapeamento de ADRs para testes
ADR_TO_TESTS = list(ADR_RULE_FILES.keys())

def load_adr_rules(rule_files: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Simula o carregamento de regras de arquivos externos (YAML)."""
    # Em um cenário real, isso leria do disco. Aqui, usamos a simulação estática.
    print("⚙️ Carregando regras de ADRs via simulação YAML...")
    return rule_files

def simulate_code_analysis(file_path: str, changes: List[str], adr_rules: Dict[str, Dict[str, Any]]) -> List[str]:
    """
    Simula análise de código baseada em padrões definidos no ADR,
    em vez de string match simples.
    """
    violations = []
    
    # Lógica simplificada: se o arquivo for 'service_b.py', viola adr-001.
    if "service_b.py" in file_path and "constructor_injection" in adr_rules["adr-001-use-dependency-injection.yml"]["validation_pattern"]:
        violations.append("adr-001-use-dependency-injection")
    
    # Lógica simplificada: se o arquivo for 'gateway.py', viola adr-002.
    if "gateway.py" in file_path and "repository_pattern" in adr_rules["adr-002-no-direct-db-access.yml"]["validation_pattern"]:
        violations.append("adr-002-no-direct-db-access")
        
    return violations

def generate_compliance_report(adr_id: str, code_changes: Dict[str, List[str]], violations: List[str]) -> Dict[str, Any]:
    """Gera o relatório de rastreabilidade bidirecional."""
    
    # Rastreabilidade: ADR -> Arquivos
    affected_files = [f for f, changes in code_changes.items() if any(adr_id in v for v in simulate_code_analysis(f, changes, ADR_RULE_FILES))]
    
    # Rastreabilidade: Arquivos -> ADRs (simplificado)
    file_to_adr_map = {}
    for file_path, changes in code_changes.items():
        file_to_adr_map[file_path] = [v for v in simulate_code_analysis(file_path, changes, ADR_RULE_FILES)]
        
    return {
        "adr_id": adr_id,
        "status": "VIOLATED" if violations else "COMPLIANT",
        "violations_found": violations,
        "affected_files": affected_files,
        "file_impact_map": file_to_adr_map
    }

def main():
    # Fase 1: Pré-commit Local (Feedback Imediato)
    print("--- FASE 1: Pré-commit Local (Feedback Imediato) ---")
    adr_rules = load_adr_rules(ADR_RULE_FILES)
    all_violations: Dict[str, List[str]] = {adr_id: [] for adr_id in ADR_TO_TESTS}
    
    for file_path, changes in CODE_CHANGES.items():
        # Simulação de análise de código
        violations = simulate_code_analysis(file_path, changes, adr_rules)
        
        if violations:
            print(f"🚨 BLOQUEIO LOCAL: Violação encontrada em {file_path} para ADRs: {', '.join(violations)}.")
            # Simulação de falha do hook pre-commit
            exit(1) 
        else:
            print(f"✅ Conformidade local com {file_path}.")

    # Fase 2: Relatório e Bloqueio Final (Simula CI Pipeline)
    print("\n--- FASE 2: Relatório de Conformidade (CI Pipeline) ---")
    
    all_reports: Dict[str, Dict[str, Any]] = {}
    overall_violation = False
    
    for adr_id in ADR_TO_TESTS:
        # Recalcula violações para o relatório final (redundante, mas simula o pipeline)
        violations = simulate_code_analysis("dummy_file", [], adr_rules) # Simplificação para obter lista de violações do ADR
        
        # Nota: A lógica de mapeamento de violações precisa ser mais robusta, mas mantemos a estrutura para o relatório.
        # Para este teste, vamos usar a lista de violações que o simulate_code_analysis retornaria para os arquivos afetados.
        
        # Recalculando violações para o ADR específico (simplificação para o relatório)
        current_violations = [
            adr_id for file_path, changes in CODE_CHANGES.items() 
            if adr_id in simulate_code_analysis(file_path, changes, adr_rules)
        ]
        
        report = generate_compliance_report(adr_id, CODE_CHANGES, current_violations)
        all_reports[adr_id] = report
        
        if current_violations:
            overall_violation = True
            print(f"🛑 CI BLOQUEIO: Violação persistente em {adr_id}. Relatório gerado.")
        else:
            print(f"✅ CI OK: Conformidade total para {adr_id}.")

    # Critério de Sucesso: Bloquear se houver violação em qualquer ADR
    if overall_violation:
        print("\n=======================================================")
        print("❌ FALHA GERAL: Commit BLOQUEADO pelo Pipeline CI/CD.")
        print("=======================================================")
        # Bloqueio final do pipeline
        exit(1) 
    else:
        print("\n=======================================================")
        print("✅ SUCESSO: Conformidade 100% com todos os ADRs. Commit permitido.")
        print("=======================================================")
        
    # Saída de Relatório (JSON consolidado)
    print("\n--- Relatório de Conformidade Consolidado ---")
    print(json.dumps(all_reports, indent=2))

if __name__ == "__main__":
    main()