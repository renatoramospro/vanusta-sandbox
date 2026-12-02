import os
import hashlib
import hmac
import json
from typing import Dict, Any, Tuple

# ==========================================
# SIMULAÇÃO DO CORE E MÓDULO CRIPTOGRÁFICO
# ==========================================

class CryptographicOrchestrationError(Exception):
    """Exceção customizada para falhas de orquestração ligadas a criptografia."""
    pass

class VanustaCryptoCore:
    def __init__(self, master_key: bytes):
        self.master_key = master_key

    def sign_payload(self, payload: dict) -> Tuple[str, str]:
        """Gera um payload serializado e sua assinatura HMAC-SHA256 (Garantia de Integridade e Autenticidade)."""
        serialized = json.dumps(payload, sort_keys=True).encode('utf-8')
        signature = hmac.new(self.master_key, serialized, hashlib.sha256).hexdigest()
        return serialized.decode('utf-8'), signature

    def verify_and_process(self, serialized_payload: str, signature: str) -> dict:
        """
        Orquestra a verificação criptográfica antes de permitir a transição de negócio.
        Combate ao equívoco: Validar que hash puro sem chave secreta (HMAC) não garante autenticidade.
        """
        # 1. Validação de Integridade/Autenticidade por HMAC
        expected_sig = hmac.new(
            self.master_key, 
            serialized_payload.encode('utf-8'), 
            hashlib.sha256
        ).hexdigest()

        # Usamos hmac.compare_digest para evitar timing attacks
        if not hmac.compare_digest(expected_sig, signature):
            raise CryptographicOrchestrationError("Falha de Integridade: Assinatura criptográfica inválida.")

        data = json.loads(serialized_payload)
        
        # 2. Validação lógica de negócio dependente de criptografia estrita (correção de coerção de tipos)
        # Evita que strings truthy como "false" acionem falsos positivos de revogação.
        if data.get("revoked") is True:
            raise CryptographicOrchestrationError("Falha de Negócio: Transação revogada.")

        return data

# ==========================================
# MOTOR DE ORQUESTRAÇÃO DE FLUXOS
# ==========================================

class VanustaOrchestrator:
    def __init__(self, crypto_core: VanustaCryptoCore):
        self.crypto_core = crypto_core
        self.success_count = 0
        self.handled_failures = 0
        self.failure_count = 0

    def process_workflow(self, serialized_payload: str, signature: str) -> str:
        """
        Orquestra o fluxo de transação. Diferencia falhas tratadas (negócio/segurança)
        de falhas de orquestração (bugs de infraestrutura/código).
        """
        try:
            data = self.crypto_core.verify_and_process(serialized_payload, signature)
            self.success_count += 1
            return f"PROCESSADO: {data.get('tx_id')}"
        except CryptographicOrchestrationError as e:
            # Falhas tratadas de segurança e negócio (esperadas em ataques/cenários de borda)
            self.handled_failures += 1
            return f"BLOQUEADO_POR_SEGURANCA: {str(e)}"
        except Exception as e:
            # Falhas inesperadas de orquestração (bugs, exceções não tratadas)
            self.failure_count += 1
            return f"ERRO_ORQUESTRAÇÃO: {str(e)}"

# ==========================================
# EXECUÇÃO DE TESTES (100 CENÁRIOS)
# ==========================================

def run_simulation():
    master_key = b"vanusta-secret-master-key-2025"
    crypto_core = VanustaCryptoCore(master_key)
    orchestrator = VanustaOrchestrator(crypto_core)

    total_cenarios = 100
    print(f"Iniciando simulação de {total_cenarios} cenários de orquestração criptográfica...")

    for i in range(total_cenarios):
        # Geração de cenários variados (legítimos, adulterados, revogados e com strings truthy maliciosas)
        tx_id = f"tx-{i:03d}"
        is_revoked = True if i % 10 == 0 else False
        
        # Inserção de caso adversarial no cenário i = 25: string "false" tentando enganar coerção fraca
        if i == 25:
            payload = {"tx_id": tx_id, "amount": 500, "revoked": "false"}
        else:
            payload = {"tx_id": tx_id, "amount": 100 + i, "revoked": is_revoked}

        serialized, signature = crypto_core.sign_payload(payload)

        # Injeção de falhas intencionais em cenários específicos para testar robustez
        if i % 5 == 0 and i > 0:
            # Simula ataque de adulteração de payload em trânsito (quebra o HMAC)
            serialized = serialized.replace(str(100 + i), "9999")
        
        result = orchestrator.process_workflow(serialized, signature)
        
        # Opcional: imprimir amostra dos primeiros 10
        if i < 10 or i == 25:
            print(f"Cenário {i:03d} -> {result}")

    print("\n==========================================")
    print("RELATÓRIO DE EXECUÇÃO DOS CENÁRIOS")
    print("==========================================")
    print(f"Total de cenários executados: {total_cenarios}")
    print(f"Sucessos legítimos: {orchestrator.success_count}")
    print(f"Falhas tratadas corretamente (ataques/corrupções barrados): {orchestrator.handled_failures}")
    print(f"Falhas inesperadas de orquestração (bugs): {orchestrator.failure_count}")
    
    taxa_falha_inesperada = (orchestrator.failure_count / total_cenarios) * 100
    print(f"Taxa de falha de orquestração não tratada: {taxa_falha_inesperada}%")

    assert taxa_falha_inesperada < 1.0, "Critério de sucesso violado: taxa de falha superior a 1%!"
    print("\n[SUCESSO] Todos os cenários executados dentro do critério de tolerância (<1% de falha de orquestração).")

if __name__ == "__main__":
    run_simulation()