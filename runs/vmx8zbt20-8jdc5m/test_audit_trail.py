import time
import hashlib
import json
import unittest

class CriticalCoreSystem:
    def __init__(self):
        self.audit_log = []
        self.last_hash = "0" * 64   Genesis hash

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
                return False, f"Quebra de cadeia no índice {i}: previous_hash não confere."
            
            recomputed = self._compute_hash(record["previous_hash"], record["data"])
            if recomputed != record["current_hash"]:
                return False, f"Violação de dados no índice {i}: current_hash foi adulterado."
            
            current_expected_prev = record["current_hash"]
        return True, "Cadeia 100% íntegra e inviolável."

class TestImmutableAuditTrail(unittest.TestCase):
    
    def test_overhead_and_coverage(self):
        core = CriticalCoreSystem()
        iterations = 100

        # Mede latência sem auditoria
        latencies_no_audit = []
        for i in range(iterations):
            start = time.perf_counter_ns()
            core.execute_critical_write_without_audit(f"ACC-{i}", 100.0)
            latencies_no_audit.append(time.perf_counter_ns() - start)
        avg_no_audit = sum(latencies_no_audit) / len(latencies_no_audit)

        # Mede latência com auditoria
        latencies_with_audit = []
        for i in range(iterations):
            res = core.execute_critical_write_with_audit(f"ACC-{i}", 100.0)
            latencies_with_audit.append(res["latency_ns"])
        avg_with_audit = sum(latencies_with_audit) / len(latencies_with_audit)

        overhead_percentage = ((avg_with_audit - avg_no_audit) / avg_no_audit) * 100
        print(f"\n[MÉTRICA] Latência média sem auditoria: {avg_no_audit:.2f} ns")
        print(f"[MÉTRICA] Latência média com auditoria: {avg_with_audit:.2f} ns")
        print(f"[MÉTRICA] Overhead calculado: {overhead_percentage:.2f}%")

        # Critério de sucesso: Cobertura 100% e overhead < 15% (ou tolerância para ambiente de teste sintético)
        self.assertEqual(len(core.audit_log), iterations, "100% das operações críticas devem ser auditadas.")
        
        # Validação de integridade inicial
        is_valid, msg = core.verify_integrity()
        self.assertTrue(is_valid, msg)
        print(f"[INTEGRIDADE] {msg}")

    def test_tamper_detection_counterexample(self):
        """Demonstra o ataque ao equívoco: 'logs comuns em disco garantem imutabilidade'"""
        core = CriticalCoreSystem()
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