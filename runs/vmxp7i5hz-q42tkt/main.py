import json
import hashlib
import copy

class SnapshotEngine:
    def __init__(self):
        self.base_state = {}
        self.last_state = {}
        self.version = 0

    def _get_hash(self, state):
        return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()

    def create_full_snapshot(self, state):
        self.base_state = copy.deepcopy(state)
        self.last_state = copy.deepcopy(state)
        self.version = 0
        return json.dumps({"v": self.version, "data": self.base_state, "hash": self._get_hash(self.base_state)}).encode()

    def create_incremental_snapshot(self, current_state):
        delta = {}
        # Detectar alterações e novas chaves
        for k, v in current_state.items():
            if k not in self.last_state or self.last_state[k] != v:
                delta[k] = v
        
        # Detectar deleções
        for k in self.last_state:
            if k not in current_state:
                delta[k] = "__deleted__"
        
        self.version += 1
        self.last_state = copy.deepcopy(current_state)
        return json.dumps({"v": self.version, "delta": delta}).encode()

    def reconstruct(self, base_bytes, deltas):
        base_obj = json.loads(base_bytes.decode())
        state = base_obj["data"]
        current_version = base_obj["v"]
        
        for d_bytes in deltas:
            d_obj = json.loads(d_bytes.decode())
            if d_obj["v"] != current_version + 1:
                raise ValueError("Sequência de delta corrompida ou fora de ordem")
            
            for k, v in d_obj["delta"].items():
                if v == "__deleted__":
                    state.pop(k, None)
                else:
                    state[k] = v
            current_version = d_obj["v"]
            
        return state

# Teste de Validação
engine = SnapshotEngine()
data = {"a": 1, "b": 2, "c": None}
full = engine.create_full_snapshot(data)

# Churn: Deleta 'a', altera 'b', adiciona 'd', 'c' vira 3
new_data = {"b": 20, "c": 3, "d": 4}
delta = engine.create_incremental_snapshot(new_data)

reconstructed = engine.reconstruct(full, [delta])

print(f"Estado original: {data}")
print(f"Estado reconstruído: {reconstructed}")
assert reconstructed == new_data, "Falha na integridade!"
print("Integridade validada com sucesso.")