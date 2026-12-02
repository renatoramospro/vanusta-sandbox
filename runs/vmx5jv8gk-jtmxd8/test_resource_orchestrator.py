import unittest
from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass
class ResourcePolicy:
    max_connections: int
    max_memory_mb: float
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

    def can_accommodate(self, req: Request) -> bool:
        next_conn = self.active_connections + req.connections_required
        next_mem = self.active_memory_mb + req.memory_required_mb
        return next_conn <= self.policy.max_connections and next_mem <= self.policy.max_memory_mb

    def handle_request(self, req: Request) -> Dict[str, Any]:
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
        # Política restritiva: máx 2 conexões e 100MB
        policy = ResourcePolicy(max_connections=2, max_memory_mb=100.0, action_on_limit="reject")
        orchestrator = ResourceOrchestrator(policy)

        r1 = Request(request_id="req-1", connections_required=1, memory_required_mb=40.0)
        r2 = Request(request_id="req-2", connections_required=1, memory_required_mb=40.0)
        r3 = Request(request_id="req-3", connections_required=1, memory_required_mb=20.0) # Deve falhar por conexões (1+1+1 > 2)

        res1 = orchestrator.handle_request(r1)
        res2 = orchestrator.handle_request(r2)
        res3 = orchestrator.handle_request(r3)

        self.assertEqual(res1["status"], "ACCEPTED")
        self.assertEqual(res2["status"], "ACCEPTED")
        self.assertEqual(res3["status"], "REJECTED_LIMIT_EXCEEDED")
        print(f"\n[TESTE OK] Limites respeitados. Respostas: {res1['status']}, {res2['status']}, {res3['status']}")

    def test_recovery_after_resource_release(self):
        policy = ResourcePolicy(max_connections=1, max_memory_mb=50.0, action_on_limit="reject")
        orchestrator = ResourceOrchestrator(policy)

        r1 = Request(request_id="req-A", connections_required=1, memory_required_mb=50.0)
        r2 = Request(request_id="req-B", connections_required=1, memory_required_mb=50.0)

        # Primeira requisição esgota o recurso
        self.assertEqual(orchestrator.handle_request(r1)["status"], "ACCEPTED")
        # Segunda deve ser rejeitada
        self.assertEqual(orchestrator.handle_request(r2)["status"], "REJECTED_LIMIT_EXCEEDED")

        # Libera a primeira
        orchestrator.release_request(r1)
        
        # Agora a segunda deve ser aceita
        self.assertEqual(orchestrator.handle_request(r2)["status"], "ACCEPTED")
        print(f"[TESTE OK] Recuperação após liberação validada com sucesso.")

if __name__ == "__main__":
    unittest.main()