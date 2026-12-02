import unittest
from dataclasses import dataclass, field
from typing import Dict, Any
import time

@dataclass
class ResourcePolicy:
    max_connections: int
    max_memory_mb: float
    max_qps: int = 10  # Novo: Limite de requisições por segundo (Rate Limiting)
    action_on_limit: str = "reject" # "reject" ou "throttle"

@dataclass
class Request:
    request_id: str
    connections_required: int
    memory_required_mb: float

class ResourceOrchestrator:
    def __init__(self, policy: ResourcePolicy):
        self.policy = policy
        self.active_connections = 0
        self.active_memory_mb = 0.0
        self.rejections_count = 0
        self.processed_count = 0
        
        # Controle de Taxa (Rate Limiting por janela de 1 segundo)
        self._current_window_start = time.time()
        self._requests_in_current_window = 0

    def _check_rate_limit(self) -> bool:
        now = time.time()
        # Se passou de 1 segundo, resetamos a janela
        if now - self._current_window_start >= 1.0:
            self._current_window_start = now
            self._requests_in_current_window = 0
            
        if self._requests_in_current_window >= self.policy.max_qps:
            return False
            
        self._requests_in_current_window += 1
        return True

    def can_accommodate(self, req: Request) -> bool:
        next_conn = self.active_connections + req.connections_required
        next_mem = self.active_memory_mb + req.memory_required_mb
        return next_conn <= self.policy.max_connections and next_mem <= self.policy.max_memory_mb

    def handle_request(self, req: Request) -> Dict[str, Any]:
        # Primeiro validamos o Rate Limiting (Proteção contra DoS de volume / custo zero)
        if not self._check_rate_limit():
            self.rejections_count += 1
            return {"status": "REJECTED_RATE_LIMIT_EXCEEDED", "request_id": req.request_id}

        # Em seguida validamos os limites de recursos físicos
        if self.can_accommodate(req):
            self.active_connections += req.connections_required
            self.active_memory_mb += req.memory_required_mb
            self.processed_count += 1
            return {"status": "ACCEPTED", "request_id": req.request_id}
        else:
            self.rejections_count += 1
            if self.policy.action_on_limit == "reject":
                return {"status": "REJECTED_LIMIT_EXCEEDED", "request_id": req.request_id}
            else:
                return {"status": "THROTTLED", "request_id": req.request_id}

    def release_request(self, req: Request):
        self.active_connections = max(0, self.active_connections - req.connections_required)
        self.active_memory_mb = max(0.0, self.active_memory_mb - req.memory_required_mb)


class TestResourceOrchestration(unittest.TestCase):
    
    def test_respects_connection_and_memory_limits(self):
        policy = ResourcePolicy(max_connections=2, max_memory_mb=100.0, max_qps=100, action_on_limit="reject")
        orchestrator = ResourceOrchestrator(policy)

        r1 = Request(request_id="req-1", connections_required=1, memory_required_mb=50.0)
        r2 = Request(request_id="req-2", connections_required=2, memory_required_mb=10.0)

        self.assertEqual(orchestrator.handle_request(r1)["status"], "ACCEPTED")
        self.assertEqual(orchestrator.handle_request(r2)["status"], "REJECTED_LIMIT_EXCEEDED")
        print(f"[TESTE OK] Limites de conexão e memória validados.")

    def test_recovery_after_resource_release(self):
        policy = ResourcePolicy(max_connections=1, max_memory_mb=50.0, max_qps=100, action_on_limit="reject")
        orchestrator = ResourceOrchestrator(policy)

        rA = Request(request_id="req-A", connections_required=1, memory_required_mb=50.0)
        rB = Request(request_id="req-B", connections_required=1, memory_required_mb=50.0)

        self.assertEqual(orchestrator.handle_request(rA)["status"], "ACCEPTED")
        self.assertEqual(orchestrator.handle_request(rB)["status"], "REJECTED_LIMIT_EXCEEDED")

        orchestrator.release_request(rA)
        self.assertEqual(orchestrator.handle_request(rB)["status"], "ACCEPTED")
        print(f"[TESTE OK] Recuperação após liberação validada com sucesso.")

    def test_rate_limiting_zero_resource_dos_protection(self):
        # Configura um limite restrito de QPS (ex: max_qps=2)
        policy = ResourcePolicy(max_connections=10, max_memory_mb=1000.0, max_qps=2, action_on_limit="reject")
        orchestrator = ResourceOrchestrator(policy)

        # Requisições com custo ZERO de recursos físicos (conexão=0, memória=0)
        r_zero_1 = Request(request_id="zero-1", connections_required=0, memory_required_mb=0.0)
        r_zero_2 = Request(request_id="zero-2", connections_required=0, memory_required_mb=0.0)
        r_zero_3 = Request(request_id="zero-3", connections_required=0, memory_required_mb=0.0)

        self.assertEqual(orchestrator.handle_request(r_zero_1)["status"], "ACCEPTED")
        self.assertEqual(orchestrator.handle_request(r_zero_2)["status"], "ACCEPTED")
        # A terceira requisição no mesmo segundo excede o QPS e deve ser bloqueada para evitar DoS
        self.assertEqual(orchestrator.handle_request(r_zero_3)["status"], "REJECTED_RATE_LIMIT_EXCEEDED")
        print(f"[TESTE OK] Proteção contra DoS por volume e custo zero validada via Rate Limiting.")

if __name__ == "__main__":
    unittest.main()