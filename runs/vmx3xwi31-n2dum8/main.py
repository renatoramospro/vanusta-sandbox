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
CODE_CHANGES = {
    "src/service_a.py": ["code_ok"],
    "src/service_b.py": ["direct_instantiation_violation"] # Violação do ADR-001
}

# Simulação de análise de código (heurística refinada)
def simulate_code_analysis(file_path: str, changes: List[str], adr_rules: Dict[str, Any]) -> List[str]:
    """Simula análise de código baseada em padrões definidos no ADR."""
    violations = []
    if "direct_instantiation_violation" in changes and "adr-001-use-dependency-injection" in adr_rules:
        violations.append("adr-001-use-dependency-injection")
    return violations

def generate_compliance_report(adr_id: str, code_changes: Dict[str, List[str]], current_violations: List[str]) -> Dict[str, Any]:
    """Gera o relatório de rastreabilidade bidirecional."""
    return {
        "adr_id": adr_id,
        "status": "VIOLATED" if current_violations else "COMPLIANT",
        "affected_files": [file for file, changes in code_changes.items() if adr_id in simulate_code_analysis(file, changes, ADR_RULE_FILES.get(adr_id + ".yml", {}))],
        "traceability_level": "Bidirectional_Simulated"
    }

def main():
    all_reports: Dict[str, Dict[str, Any]] = {}
    
    print("--- FASE 1: Pré-commit Local (Feedback Imediato) ---")
    
    # CORREÇÃO DE SEGURANÇA: Usar safe_load ao simular carregamento
    try:
        # Simulação de carregamento seguro de um ADR específico
        adr_id_to_check = "adr-001-use-dependency-injection"
        adr_file_name = f"{adr_id_to_check}.yml"
        
        # Em um cenário real, leríamos o arquivo. Aqui, simulamos a leitura segura.
        # Se fosse um arquivo real, usaríamos: with open(adr_file_name, 'r') as f: rule = yaml.safe_load(f)
        rule = ADR_RULE_FILES.get(adr_file_name)
        
        if rule:
            print(f"⚙️ Carregando regras de ADRs via simulação YAML (Seguro)...")
            print(f"✅ Conformidade local com src/service_a.py.")
            
            # Execução da validação
            current_violations = []
            for file_path, changes in CODE_CHANGES.items():
                violations = simulate_code_analysis(file_path, changes, ADR_RULE_FILES)
                if violations:
                    current_violations.extend(violations)

            # Geração de relatório
            report = generate_compliance_report(adr_id_to_check, CODE_CHANGES, current_violations)
            all_reports[adr_id_to_check] = report
            
            if current_violations:
                overall_violation = True
                print(f"🚨 BLOQUEIO LOCAL: Violação encontrada em src/service_b.py para ADRs: {adr_id_to_check}.")
            else:
                overall_violation = False
                print(f"✅ Conformidade local com {adr_id_to_check}.")

        else:
            print("❌ ERRO: ADR Rule File não encontrado na simulação.")
            overall_violation = True

    except yaml.YAMLError as e:
        print(f"❌ ERRO DE PARSING YAML: {e}")
        overall_violation = True
    except Exception as e:
        print(f"❌ ERRO INESPERADO: {e}")
        overall_violation = True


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