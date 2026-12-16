class FlowSensitiveEngine:
    def __init__(self):
        # Estado por ponto de programa: {pc: {var: set(locs)}}
        self.state = {0: {}} 

    def strong_update(self, pc_in, pc_out, ptr, val):
        # Verifica se ptr é singleton no estado atual
        current_pts = self.state[pc_in].get(ptr, set())
        if len(current_pts) == 1:
            target = list(current_pts)[0]
            self.state[pc_out] = {k: set(v) for k, v in self.state[pc_in].items()}
            self.state[pc_out][target] = {val} # KILL do valor antigo
            return True
        return False

# Experimento: Demonstração de Strong Update
engine = FlowSensitiveEngine()
# Estado inicial: p aponta apenas para 'a'
engine.state[0] = {'p': {'a'}, 'a': {'old_val'}}

# Executa *p = 'new_val'
success = engine.strong_update(0, 1, 'p', 'new_val')

print(f"Strong update realizado: {success}")
print(f"Estado final de 'a': {engine.state[1].get('a')}")
assert engine.state[1]['a'] == {'new_val'}