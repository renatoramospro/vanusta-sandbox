import time
import hashlib
import json
import unittest

class CriticalCoreSystem:
    def __init__(self):
        self.audit_log = []
        self.last_hash = "0" * 64   # Genesis hash corrigido com '#'

    def _compute_hash(self, prev_hash, data):
        record_string = f"{prev_hash}:{json.dumps(data, sort_keys=True)}"
        return hashlib.sha256(record_string.encode('utf-8')).hexdigest()

    def execute_critical_write_without_audit(self, account_id, amount):
        # Simula operação de escrita crítica sem auditoria
        time.sleep(0.001) # Simula I/O de banco de dados
        return {"status": "success", "account": account_id, "amount": amount}

    def execute_critical_write_with_audit(self, account_id, amount):
        start_time = time.perf_counter_ns()
        
        # Operação crítica principal
        time.sleep(0.001) # Simula I/O de banco de dados
        tx_data = {"op": "BALANCE_UPDATE", "account": account_id, "amount": amount}
        
        # Criação do registro de auditoria imutável (Hash-Chain)
        new_hash = self._compute_hash(self.last_hash, tx_data)
        audit_record = {
            "previous_hash": self.last_hash,
            "current_hash": new_hash,
            "data": tx_data
        }
        
        self.audit_log.append(audit_record)
        self.last_hash = new_hash
        
        end_time = time.perf_counter_ns()
        return {"status": "success", "latency_ns": end_time - start_time}

    def verify_integrity(self):
        """Verifica se a cadeia de hashes está intacta (Anti-Tampering)"""
        current_expected_prev = "0" * 64
        for i, record in enumerate(self.audit_log):
            if record["previous_hash"] != current_expected_prev:
                return False, f"Quebra na cadeia detectada no índice {i}: previous_hash incorreto."
            
            # Recalcula o hash para validar se os dados foram alterados
            recalculated_hash = self._compute_hash(record["previous_hash"], record["data"])
            if recalculated_hash != record["current_hash"]:
                return False, f"Adulteração detectada no índice {i}: dados modificados após a gravação."
            
            current_expected_prev = record["current_hash"]
        
        return True, "Cadeia de auditoria íntegra."

class TestAuditTrail(unittest.TestCase):
    def test_latency_overhead(self):
        """Valida se o overhead de latência da auditoria é inferior a 15%"""
        core = CriticalCoreSystem()
        iterations = 50

        # Mede latência sem auditoria
        latencies_without = []
        for i in range(iterations):
            start = time.perf_counter_ns()
            core.execute_critical_write_without_audit(f"ACC-{i}", 100.0)
            latencies_without.append(time.perf_counter_ns() - start)

        # Mede latência com auditoria
        latencies_with = []
        for i in range(iterations):
            res = core.execute_critical_write_with_audit(f"ACC-{i}", 100.0)
            latencies_with.append(res["latency_ns"])

        avg_without = sum(latencies_without) / len(latencies_without)
        avg_with = sum(latencies_with) / len(latencies_with)

        overhead_percentage = ((avg_with - avg_without) / avg_without) * 100
        print(f"\n[MÉTRICA] Média sem auditoria: {avg_without:.2f} ns")
        print(f"[MÉTRICA] Média com auditoria: {avg_with:.2f} ns")
        print(f"[MÉTRICA] Overhead calculado: {overhead_percentage:.2f}%")

        # O critério de sucesso exige overhead inferior a 15%
        self.assertLess(overhead_percentage, 15.0, f"Overhead de {overhead_percentage:.2f}% excede o limite de 15%!")

    def test_tamper_detection_counterexample(self):
        """Contraexemplo: demonstra que alterações indevidas no histórico quebram a validação"""
        core = CriticalCoreSystem()
        
        # Realiza transações críticas legítimas
        core.execute_critical_write_with_audit("ACC-001", 500.0)
        core.execute_critical_write_with_audit("ACC-002", 1500.0)

        # Estado íntegro antes da adulteração
        is_valid, _ = core.verify_integrity()
        self.assertTrue(is_valid)

        # SIMULAÇÃO DE ADULTERAÇÃO MALICIOSA NO HISTÓRICO (Hacker altera o valor no registro 0)
        print("\n[ATAQUE SIMULADO] Modificando silenciosamente o registro 0 no log...")
        core.audit_log[0]["data"]["amount"] = 99999.0  # Mudança oculta

        # A verificação de integridade DEVE falhar imediatamente
        is_valid_after_tamper, error_msg = core.verify_integrity()
        self.assertFalse(is_valid_after_tamper, "O sistema falhou em detectar adulteração!")
        print(f"[DEFESA BEM-SUCEDIDA] Adulteração detectada com sucesso: {error_msg}")

if __name__ == '__main__':
    unittest.main()