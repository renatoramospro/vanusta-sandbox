import time

class Point:
    def __init__(self, x, y): self.x, self.y = x, self.y
    def __repr__(self): return f"Point({self.x}, {self.y})"

class ValueDescriptor:
    def __init__(self, type, value=None, reg=None, fields=None, live=True):
        self.type = type # 'constant', 'register', 'scalar_replaced'
        self.value = value
        self.reg = reg
        self.fields = fields # Para scalar_replaced
        self.live = live

class DeoptEngine:
    def __init__(self, cpu_context):
        self.cpu_context = cpu_context

    def rematerialize(self, desc):
        if not desc.live: return None
        if desc.type == 'constant': return desc.value
        if desc.type == 'register': return self.cpu_context.get(desc.reg)
        if desc.type == 'scalar_replaced':
            return Point(**{k: self.rematerialize(v) for k, v in desc.fields.items()})
        return None

    def deoptimize(self, metadata_list):
        # metadata_list: [Interno, Externo] -> Pilha: [Externo, Interno]
        reconstructed_stack = []
        for desc in reversed(metadata_list):
            frame = {
                "locals": [self.rematerialize(d) for d in desc.locals_desc],
                "stack": [self.rematerialize(d) for d in desc.stack_desc]
            }
            reconstructed_stack.append(frame)
        return reconstructed_stack

# Cenário: Inlining de 2 níveis, objeto scalar-replaced e registrador vivo
cpu_state = {'rax': 42.5}
metadata = [
    # Frame Interno (Topo)
    type('obj', (), {'locals_desc': [ValueDescriptor('scalar_replaced', fields={'x': ValueDescriptor('constant', 3), 'y': ValueDescriptor('constant', 4)})], 'stack_desc': [ValueDescriptor('register', reg='rax')]}),
    # Frame Externo (Base)
    type('obj', (), {'locals_desc': [ValueDescriptor('constant', 50)], 'stack_desc': []})
]

engine = DeoptEngine(cpu_state)
# Stress Test
start = time.perf_counter()
for _ in range(10000):
    frames = engine.deoptimize(metadata)
end = time.perf_counter()

print(f"Frames reconstruídos: {len(frames)}")
print(f"Objeto materializado: {frames[1]['locals'][0]}")
print(f"Valor de registrador: {frames[1]['stack'][0]}")
print(f"Tempo médio (10k iterações): {(end - start)/10000 * 1000:.6f} ms")

assert frames[1]['locals'][0].x == 3
assert frames[1]['stack'][0] == 42.5
assert (end - start)/10000 < 0.005 # Critério < 5ms