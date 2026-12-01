import json
import re
import sys

# Simulação de um commit que segue a convenção: [ADR-XXX] Descrição da implementação
COMMIT_MESSAGE = "[ADR-001] Implementa a nova estratégia de cache conforme decidido."
ADR_ID_REGEX = r"\[(ADR-\d+)\]"

def extract_adr_id(message: str) -> str | None:
    """Extrai o ID do ADR da mensagem do commit."""
    match = re.search(ADR_ID_REGEX, message)
    return match.group(1) if match else None

def generate_traceability_artifact(commit_sha: str, adr_id: str, ci_run_id: str) -> dict:
    """Gera o artefato de rastreabilidade estruturado."""
    return {
        "commit_sha": commit_sha,
        "adr_id": adr_id,
        "ci_run_id": ci_run_id,
        "timestamp": "2024-01-01T10:00:00Z" # Simplificado
    }

if __name__ == "__main__":
    # Dados simulados de um evento de CI/Git
    simulated_sha = "a1b2c3d4e5f67890"
    simulated_ci_run = "ci-run-9988"
    
    adr_id = extract_adr_id(COMMIT_MESSAGE)
    
    if adr_id:
        artifact = generate_traceability_artifact(simulated_sha, adr_id, simulated_ci_run)
        print("--- ARTEFATO DE RASTREABILIDADE GERADO ---")
        print(json.dumps(artifact, indent=2))
    else:
        print("Erro: ADR ID não encontrado na mensagem do commit.")
        sys.exit(1)

# Execução esperada: O script deve imprimir o JSON estruturado com sucesso.