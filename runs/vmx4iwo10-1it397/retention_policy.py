import datetime
import time
import logging
from typing import Dict, Any

# Configuração do Logger Auditável
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
AUDIT_LOGGER = logging.getLogger("AUDIT")
AUDIT_LOGGER.setLevel(logging.INFO)

# Estrutura de Artefato
class Artifact:
    def __init__(self, artifact_id: str, artifact_type: str, creation_date: datetime.datetime):
        self.id = artifact_id
        self.type = artifact_type
        self.creation_date = creation_date

# Estrutura de Política
# { "artifact_type": dias_de_retencao }
RETENTION_POLICIES: Dict[str, int] = {
    "test_record": 7,  # Política de teste de 7 dias (para o critério original)
    "production_data": 30 # Exemplo de política mais robusta
}

def apply_retention_policy(artifact: Artifact, current_time: datetime.datetime) -> bool:
    """
    Verifica se o artefato deve ser excluído com base na política configurada.
    Retorna True se deve ser excluído, False caso contrário.
    """
    if artifact.type not in RETENTION_POLICIES:
        AUDIT_LOGGER.warning(f"Tipo de artefato '{artifact.type}' não possui política configurada. Mantido.")
        return False

    retention_days = RETENTION_POLICIES[artifact.type]
    
    # Cálculo: Data de criação + Duração < Data Atual
    retention_expiry_date = artifact.creation_date + datetime.timedelta(days=retention_days)
    
    if retention_expiry_date < current_time:
        # Executa Hard Delete e registra auditoria
        print(f"--- EXCLUINDO ARTEFATO {artifact.id} ({artifact.type}) ---")
        AUDIT_LOGGER.info(
            f"HARD_DELETE | ArtifactID={artifact.id} | Type={artifact.type} | RetentionDays={retention_days} | Expiry={retention_expiry_date.isoformat()}"
        )
        return True
    else:
        AUDIT_LOGGER.info(f"Artefato {artifact.id} ({artifact.type}) ainda dentro do prazo. Expira em: {retention_expiry_date.isoformat()}")
        return False

# --- Teste de Execução ---
if __name__ == "__main__":
    # 1. Simulação de Tempo: Definimos um ponto de referência atual
    NOW = datetime.datetime.now()
    
    # 2. Artefato Vencido (Criado há 10 dias, política é 7 dias)
    expired_time = NOW - datetime.timedelta(days=10)
    expired_artifact = Artifact("T1001", "test_record", expired_time)
    
    print("\n[TESTE 1: Artefato Vencido (Deve ser excluído)]")
    should_delete_1 = apply_retention_policy(expired_artifact, NOW)
    print(f"Resultado de exclusão T1001: {should_delete_1}")

    # 3. Artefato Válido (Criado há 5 dias, política é 7 dias)
    valid_time = NOW - datetime.timedelta(days=5)
    valid_artifact = Artifact("P2002", "production_data", valid_time)
    
    print("\n[TESTE 2: Artefato Válido (Não deve ser excluído)]")
    should_delete_2 = apply_retention_policy(valid_artifact, NOW)
    print(f"Resultado de exclusão P2002: {should_delete_2}")

    # 4. Ataque ao Equívoco Comum: Artefato sem política configurada
    unknown_artifact = Artifact("U3003", "unknown_type", NOW - datetime.timedelta(days=100))
    print("\n[TESTE 3: Artefato sem política (Não deve ser excluído)]")
    should_delete_3 = apply_retention_policy(unknown_artifact, NOW)
    print(f"Resultado de exclusão U3003: {should_delete_3}")
    
    # Verificação final de sucesso
    assert should_delete_1 == True
    assert should_delete_2 == False
    assert should_delete_3 == False
    print("\n--- VERIFICAÇÃO DE SUCESSO: Todos os testes passaram e a lógica de retenção foi aplicada corretamente. ---")