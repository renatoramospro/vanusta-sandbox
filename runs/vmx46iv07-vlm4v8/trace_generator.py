import json
import re
import sys
from typing import List, Dict, Any

# --- Dados de Entrada Simulados ---
# Cenário 1: Múltiplos ADRs no commit
COMMIT_MESSAGE_MULTI = "[ADR-001] [ADR-005] Refatora subsistema de autenticação e cache."
# Cenário 2: Commit sem ADR
COMMIT_MESSAGE_NONE = "Correção de bug trivial no módulo X."
# Cenário 3: Commit com ADR, mas sem alteração de código relevante (Falso Positivo a ser evitado)
COMMIT_MESSAGE_VALID = "[ADR-001] Implementa a nova estratégia de cache conforme decidido."
# Simulação de arquivos alterados: se o ADR-001 for implementado, deve haver alteração em 'cache_service.py'
FILES_CHANGED_VALID = ["src/auth.py", "src/cache_service.py"]
# Simulação de arquivos alterados: se for apenas menção textual, mas sem código, o CI falha a rastreabilidade
FILES_CHANGED_INVALID = ["README.md"] 

ADR_ID_REGEX = r"\[(ADR-\d+)\]"

def extract_adr_ids(message: str) -> List[str]:
    """Extrai TODOS os IDs do ADR da mensagem do commit usando findall."""
    return re.findall(ADR_ID_REGEX, message)

def validate_implementation(adr_id: str, files_changed: List[str]) -> bool:
    """
    Simula a validação de implementação: o ADR deve estar ligado a um arquivo
    que contenha referências ou código relevante (simulado aqui por um nome de arquivo).
    """
    if adr_id == "ADR-001":
        # A decisão de cache (ADR-001) deve ter alterado o serviço de cache
        return any("cache_service.py" in f for f in files_changed)
    # Para outros ADRs, assumimos que a presença no commit é suficiente se o arquivo for alterado
    return bool(files_changed)

def generate_traceability_artifact(commit_sha: str, adr_id: str, ci_run_id: str) -> Dict[str, Any]:
    """Gera o artefato de rastreabilidade estruturado."""
    return {
        "commit_sha": commit_sha,
        "adr_id": adr_id,
        "ci_run_id": ci_run_id,
        "timestamp": "2024-01-01T10:00:00Z"
    }

def process_commit(commit_sha: str, ci_run_id: str, message: str, files_changed: List[str]) -> List[Dict[str, Any]]:
    """Processa o commit, extrai IDs e valida a implementação."""
    adr_ids = extract_adr_ids(message)
    artifacts = []
    
    for adr_id in adr_ids:
        # CRÍTICO: A rastreabilidade só é gerada se a implementação for validada pelo CI
        if validate_implementation(adr_id, files_changed):
            artifact = generate_traceability_artifact(commit_sha, adr_id, ci_run_id)
            artifacts.append(artifact)
        else:
            print(f"AVISO: ADR {adr_id} encontrado, mas a implementação não foi validada pelo CI (falso positivo evitado).")
            
    return artifacts

if __name__ == "__main__":
    simulated_sha = "a1b2c3d4e5f67890"
    simulated_ci_run = "ci-run-9988"
    
    print("=====================================================")
    print("TESTE 1: Múltiplos ADRs (Esperado: 2 artefatos)")
    artifacts_multi = process_commit(simulated_sha, simulated_ci_run, COMMIT_MESSAGE_MULTI, FILES_CHANGED_VALID)
    for art in artifacts_multi:
        print(json.dumps(art, indent=2))

    print("\n=====================================================")
    print("TESTE 2: Sem ADR (Esperado: 0 artefatos)")
    artifacts_none = process_commit(simulated_sha, simulated_ci_run, COMMIT_MESSAGE_NONE, FILES_CHANGED_VALID)
    print(f"Total de artefatos gerados: {len(artifacts_none)}")

    print("\n=====================================================")
    print("TESTE 3: Falso Positivo Evitado (Esperado: 0 artefatos)")
    artifacts_fp = process_commit(simulated_sha, simulated_ci_run, COMMIT_MESSAGE_VALID, FILES_CHANGED_INVALID)
    print(f"Total de artefatos gerados: {len(artifacts_fp)}")
    print("=====================================================")