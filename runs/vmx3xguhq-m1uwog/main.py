import os
import json
from typing import List, Dict

# Simulação de um repositório e ADRs
# Em um cenário real, isso viria de leitura de arquivos (ex: .adr/adr-001.md e .adr/adr-001.yml)
ADR_DECISIONS = {
    "adr-001-use-dependency-injection": {
        "rule_type": "Structural",
        "description": "Todos os serviços devem ser injetados via construtor, não instanciados internamente.",
        "validation_pattern": "constructor_injection" # Padrão que o validador deve procurar
    }
}

# Simulação de alterações de código (diffs)
# Chave: nome do arquivo, Valor: lista de linhas alteradas (simplificado)
CODE_CHANGES = {
    "src/service_a.py": ["def service_a(): return 1"], # Conformidade (assumindo injeção)
    "src/service_b.py": ["service_b = ServiceB() # Instanciação direta"], # Violação
    "src/config.py": ["# Configuração"]
}

def load_adr_rules(adr_id: str) -> Dict:
    """Simula o carregamento de regras de um ADR específico."""
    return ADR_DECISIONS.get(adr_id, {})

def check_code_against_adr(adr_id: str, changes: Dict[str, List[str]]) -> List[str]:
    """
    Valida as mudanças de código contra as regras de um ADR.
    Retorna uma lista de arquivos que violam a regra.
    """
    adr_rule = load_adr_rules(adr_id)
    if not adr_rule:
        return []

    violating_files = []
    # Simulação de validação: se o arquivo contém a string de violação, ele falha.
    violation_signature = "Instanciação direta"
    
    for file_path, lines in changes.items():
        if any(violation_signature in line for line in lines):
            # Em um sistema real, aqui haveria um parser AST/Regex complexo
            violating_files.append(file_path)
            
    return violating_files

def generate_compliance_report(adr_id: str, changes: Dict[str, List[str]], violations: List[str]) -> Dict:
    """Gera o relatório de rastreabilidade."""
    
    # 100% de rastreabilidade simulada: Mapeamento ADR -> Arquivos Afetados
    report = {
        "adr_id": adr_id,
        "adr_description": ADR_DECISIONS.get(adr_id, {}).get("description", "N/A"),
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
    """Executa o fluxo de validação CI/CD."""
    ADR_TO_TEST = "adr-001-use-dependency-injection"
    
    # 1. Validação
    violations = check_code_against_adr(ADR_TO_TEST, CODE_CHANGES)
    
    # 2. Geração de Relatório
    report = generate_compliance_report(ADR_TO_TEST, CODE_CHANGES, violations)
    
    # 3. Bloqueio (Critério de Sucesso)
    if violations:
        print(f"🚨 BLOQUEIO DE COMMIT: Violação encontrada para {ADR_TO_TEST}.")
        print(f"Arquivos violadores: {violations}")
        # Em CI/CD, isso resultaria em exit(1)
        exit(1) 
    else:
        print("✅ Conformidade total com ADRs. Commit permitido.")
        
    # 4. Saída de Relatório (JSON)
    print("\n--- Relatório de Conformidade ---")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()