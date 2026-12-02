py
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
        
        # 2. Validação lógica de negócio dependente de criptografia (ex: expiração ou nonce)
        if data.get("revoked", False):
            raise CryptographicOrchestrationError("Falha de Negócio: Transação revogada.")

        return data

# ==========================================
# MOTOR DE ORQUESTRAÇÃO DE FLUXOS
# ==========================================

class WorkflowOrchestrator:
    def __init__(self, crypto_core: VanustaCryptoCore):
        self.crypto_core = crypto_core
        self.success_count = 0
        self.failure_count = 0
        self.handled_failures = 0

    def execute_scenario(self, serialized: str, signature: str, should_fail: bool) -> bool:
        try:
            result = self.crypto_core.verify_and_process(serialized, signature)
            if should_fail:
                # O cenário deveria falhar, mas passou indevidamente
                return False
            else:
                self.success_count += 1
                return True
        except CryptographicOrchestrationError as e:
            self.handled_failures += 1
            if should_fail:
                # Falhou conforme esperado pelo cenário de ataque/corrupção
                return True
            else:
                # Deveria passar, mas falhou
                return False
        except Exception as e:
            # Erro não tratado de orquestração
            self.failure_count += 1
            return False

# ==========================================
# EXECUÇÃO DOS 100 CENÁRIOS DE TESTE
# ==========================================

def run_simulation():
    master_key = os.urandom(32)
    core = VanustaCryptoCore(master_key)
    orchestrator = WorkflowOrchestrator(core)

    total_cenarios = 100
    cenarios_maliciosos_ou_corrompidos = 30

    print(f"Iniciando execução de {total_cenarios} cenários de fluxo criptografado...")

    for i in range(total_cenarios):
        is_malicious = i < cenarios_maliciosos_ou_corrompido
        
        payload = {"transaction_id": i, "amount": 100.0 + i, "revoked": False}
        serialized, signature = core.sign_payload(payload)

        if is_malicious:
            # Simula ataque de tamper ou corrupção de dados/assinatura
            if i % 2 == 0:
                serialized = json.dumps({"transaction_id": i, "amount": 99999.0, "revoked": False}, sort_keys=True) # Tamper no payload
            else:
                signature = "a" * 64 # Assinatura corrompida/falsa
            
            passed = orchestrator.execute_scenario(serialized, signature, should_fail=True)
        else:
            passed = orchestrator.execute_scenario(serialized, signature, should_fail=False)

        if not passed:
            print(f"[ERRO] Cenário {i} falhou no comportamento esperado.")
            exit(1)

    print("\n--- RELATÓRIO DE EXECUÇÃO ---")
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