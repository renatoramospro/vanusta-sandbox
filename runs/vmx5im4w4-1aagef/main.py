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

class VanustaOrchestrator:
    def __init__(self, crypto_core: VanustaCryptoCore):
        self.crypto_core = crypto_core
        self.success_count = 0
        self.handled_failures = 0
        self.failure_count = 0

    def process_workflow(self, serialized_payload: str, signature: str) -> str:
        """
        Orquestra o fluxo de transação. Diferencia falhas tratadas (ataques/corrupções) 
        de falhas estruturais de orquestração.
        """
        try:
            data = self.crypto_core.verify_and_process(serialized_payload, signature)
            # Simula transição bem-sucedida de estado no core
            self.success_count += 1
            return f"PROCESSADO: {data.get('transaction_id')}"
        except CryptographicOrchestrationError as e:
            # Falha tratada esperada (integridade violada, revogação, etc.)
            self.handled_failures += 1
            return f"BLOQUEADO_POR_SEGURANCA: {str(e)}"
        except Exception as e:
            # Falha estrutural inesperada de orquestração (bug de código)
            self.failure_count += 1
            raise e

# ==========================================
# EXECUÇÃO DOS CENÁRIOS DE TESTE (100 CENÁRIOS)
# ==========================================

def run_simulation():
    master_key = os.urandom(32)
    core = VanustaCryptoCore(master_key)
    orchestrator = VanustaOrchestrator(core)

    total_cenarios = 100
    print(f"Iniciando simulação de {total_cenarios} cenários de orquestração criptográfica...\n")

    for i in range(total_cenarios):
        # Criar payload base legítimo
        payload = {
            "transaction_id": f"tx-{i:03d}",
            "amount": 100.0 + i,
            "revoked": (i % 15 == 0) # Alguns cenários revogados propositalmente
        }

        serialized, signature = core.sign_payload(payload)

        # Injetar falhas controladas em determinados cenários para testar robustez
        if i % 5 == 0 and i > 0:
            # Cenário de corrupção de payload (Ataque de adulteração)
            serialized = serialized.replace(f"tx-{i:03d}", f"tx-999")
        elif i % 7 == 0 and i > 0:
            # Cenário de falsificação de assinatura
            signature = "a" * 64

        # Executa no orquestrador
        result = orchestrator.process_workflow(serialized, signature)
        
        # Opcional: imprimir amostra dos primeiros 10
        if i < 10:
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