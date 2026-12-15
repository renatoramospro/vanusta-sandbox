import json
import time
import copy

class SnapshotEngine:
    def __init__(self):
        self.base_state = {}
        self.last_state = {}

    def create_full_snapshot(self, state):
        self.base_state = copy.deepcopy(state)
        self.last_state = copy.deepcopy(state)
        return json.dumps(self.base_state).encode('utf-8')

    def create_incremental_snapshot(self, current_state):
        delta = {k: v for k, v in current_state.items() if self.last_state.get(k) != v}
        self.last_state = copy.deepcopy(current_state)
        return json.dumps(delta).encode('utf-8')

    def reconstruct(self, base_bytes, deltas):
        state = json.loads(base_bytes.decode('utf-8'))
        for d in deltas:
            state.update(json.loads(d.decode('utf-8')))
        return state

# Simulação
engine = SnapshotEngine()
# Estado com 1000 chaves
full_data = {f"key_{i}": i for i in range(1000)}
full_snapshot = engine.create_full_snapshot(full_data)

# Mudança: apenas 10 chaves alteradas
new_data = full_data.copy()
for i in range(10): new_data[f"key_{i}"] = 999

start = time.perf_counter()
incremental_snapshot = engine.create_incremental_snapshot(new_data)
reconstructed = engine.reconstruct(full_snapshot, [incremental_snapshot])
end = time.perf_counter()

# Verificações
size_full = len(full_snapshot)
size_inc = len(incremental_snapshot)
reduction = (1 - (size_inc / size_full)) * 100

print(f"Tamanho Full: {size_full} bytes")
print(f"Tamanho Incremental: {size_inc} bytes")
print(f"Redução: {reduction:.2f}%")
print(f"Tempo de reconstrução: {(end - start)*1000:.4f} ms")
assert reconstructed == new_data, "Falha na integridade da reconstrução!"