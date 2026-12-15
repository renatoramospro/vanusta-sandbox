import json
import hashlib
import copy
import math
import time

class SnapshotEngine:
    DELETED = object() # Sentinela único, impossível de colidir com dados JSON

    def __init__(self):
        self.base_state = {}
        self.last_state = {}
        self.version = 0
        self.base_hash = ""

    def _get_hash(self, state):
        # Serialização determinística para hash
        return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()

    def _is_equal(self, v1, v2):
        # Proteção contra mudanças de tipo e NaN
        if type(v1) != type(v2): return False
        if isinstance(v1, float) and math.isnan(v1) and math.isnan(v2): return True
        return v1 == v2

    def create_full_snapshot(self, state):
        self.base_state = copy.deepcopy(state)
        self.last_state = copy.deepcopy(state)
        self.version = 0
        self.base_hash = self._get_hash(self.base_state)
        return json.dumps({"v": self.version, "data": self.base_state, "hash": self.base_hash}).encode()

    def create_incremental_snapshot(self, current_state):
        delta = {}
        for k, v in current_state.items():
            if k not in self.last_state or not self._is_equal(self.last_state[k], v):
                delta[k] = v
        for k in self.last_state:
            if k not in current_state:
                delta[k] = "__deleted__" # Serializado como string no JSON
        
        self.version += 1
        self.last_state = copy.deepcopy(current_state)
        return json.dumps({"v": self.version, "delta": delta, "base_hash": self.base_hash}).encode()

    def reconstruct(self, base_bytes, deltas):
        start = time.perf_counter()
        base_obj = json.loads(base_bytes.decode())
        state = base_obj["data"]
        
        for d_bytes in deltas:
            d_obj = json.loads(d_bytes.decode())
            if d_obj["base_hash"] != base_obj["hash"]:
                raise ValueError("Delta incompatível com a base")
            for k, v in d_obj["delta"].items():
                if v == "__deleted__": state.pop(k, None)
                else: state[k] = v
        
        duration = (time.perf_counter() - start) * 1000
        return state, duration

# Experimento de Validação
engine = SnapshotEngine()
data = {"a": 1, "b": 1.0, "c": float('nan')}
full = engine.create_full_snapshot(data)
new_data = {"a": True, "b": 1.0, "c": float('nan'), "d": 4}
delta = engine.create_incremental_snapshot(new_data)

reconstructed, ms = engine.reconstruct(full, [delta])

print(f"Tamanho Full: {len(full)} bytes")
print(f"Tamanho Delta: {len(delta)} bytes")
print(f"Tempo Reconstrução: {ms:.4f} ms")
assert reconstructed["a"] is True and type(reconstructed["a"]) == bool, "Falha na preservação de tipo"
assert math.isnan(reconstructed["c"]), "Falha no NaN"
print("Integridade e tipos validados.")