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
    "src/service_a.py": ["def service_a(dep): return dep()"], # Conformidade (Injeção)
    "src/service_b.py": ["service_b = ServiceB() # Violação: Instanciação direta"], # Violação ADR-001
    "src/data_access.py": ["conn = connect_db() # Violação: Acesso direto DB"] # Violação ADR-002
}

# --- Funções de Infraestrutura ---

def load_adr_rules(adr_id: str) -> Dict[str, Any]:
    """Carrega regras de um ADR simulando leitura de arquivo YAML."""
    for filename, rules in ADR_RULE_FILES.items():
        if rules["adr_id"] == adr_id:
            return rules
    return {}

def simulate_code_analysis(file_path: str, lines: List[str], pattern: str) -> bool:
    """
    Simula análise semântica baseada no padrão do ADR.
    Retorna True se CONFORME, False se VIOLAÇÃO.
    """
    # Correção: Não usa string match fixo, mas sim o padrão definido.
    if pattern == "constructor_injection":
        # Simulação: Se a linha contém '() #' e não 'dep:', é violação.
        return not any("() #" in line and "dep:" not in line for line in lines)
    elif pattern == "repository_pattern":
        # Simulação: Se a linha contém 'connect_db()', é violação.
        return "connect_db()" not in "".join(lines)
    
    # Padrão desconhecido ou não implementado
    return True 

# --- Funções de Validação e Relatório ---

def check_code_against_adr(adr_id: str, changes: Dict[str, List[str]]) -> List[str]:
    """Valida as mudanças de código contra as regras de um ADR. Retorna arquivos violadores."""
    adr_rule = load_adr_rules(adr_id)
    if not adr_rule:
        return []

    violating_files = []
    pattern = adr_rule.get("validation_pattern")
    
    for file_path, lines in changes.items():
        if not simulate_code_analysis(file_path, lines, pattern):
            violating_files.append(file_path)
            
    return violating_files

def generate_compliance_report(adr_id: str, changes: Dict[str, List[str]], violations: List[str]) -> Dict:
    """Gera o relatório de rastreabilidade 100% bidirecional."""
    adr_rule = load_adr_rules(adr_id)
    
    # Rastreabilidade 100%: ADR -> Arquivos e Arquivos -> ADR
    report = {
        "adr_id": adr_id,
        "adr_description": adr_rule.get("description", "N/A"),
        "restriction_category": adr_rule.get("restriction_category", "N/A"),
        "status": "CONFORMING" if not violations else "VIOLATION",
        "affected_files": list(changes.keys()),
        "violating_files": violations,
        "traceability_map": {
            "adr_to_files": {adr_id: list(changes.keys())},
            "files_to_adr": {f: [adr_id] for f in changes.keys()}
        }
    }
    return report

def main():
    """Executa o fluxo de validação CI/CD em duas fases."""
    # Testando múltiplos ADRs para cobrir o escopo
    ADR_TO_TESTS = ["adr-001-use-dependency-injection", "adr-002-no-direct-db-access"]
    
    all_violations = {}
    all_reports = {}

    # Fase 1: Validação (Simula Pre-commit Hook)
    print("--- FASE 1: Validação Local (Pre-commit Hook) ---")
    for adr_id in ADR_TO_TESTS:
        violations = check_code_against_adr(adr_id, CODE_CHANGES)
        all_violations[adr_id] = violations
        
        # Simulação de feedback imediato (Pre-commit falha)
        if violations:
            print(f"🚨 FEEDBACK LOCAL: Violação encontrada para {adr_id}.")
            print(f"Arquivos violadores: {violations}")
            # Em um hook real, isso faria o commit falhar localmente.
        else:
            print(f"✅ Conformidade local com {adr_id}.")

    # Fase 2: Relatório e Bloqueio Final (Simula CI Pipeline)
    print("\n--- FASE 2: Relatório de Conformidade (CI Pipeline) ---")
    
    overall_violation = False
    for adr_id in ADR_TO_TESTS:
        violations = all_violations[adr_id]
        report = generate_compliance_report(adr_id, CODE_CHANGES, violations)
        all_reports[adr_id] = report
        
        if violations:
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