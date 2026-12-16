import time

class ValueDescriptor:
    def __init__(self, type, value=None, reg=None):
        self.type = type # 'constant', 'register', 'scalar_replaced'
        self.value = value
        self.reg = reg

class DeoptFrameDescriptor:
    def __init__(self, pc, locals_desc, stack_desc):
        self.pc = pc
        self.locals_desc = locals_desc # Lista de ValueDescriptor
        self.stack_desc = stack_desc

def rematerialize(desc):
    if desc.type == 'constant': return desc.value
    if desc.type == 'register': return f"reg_{desc.reg}_val"
    return None

class DeoptEngine:
    def deoptimize(self, metadata_list):
        start_time = time.perf_counter()
        # metadata_list: [Frame_Interno, Frame_Externo]
        reconstructed_stack = []
        for desc in metadata_list:
            frame = {
                "pc": desc.pc,
                "locals": [rematerialize(d) for d in desc.locals_desc],
                "stack": [rematerialize(d) for d in desc.stack_desc]
            }
            reconstructed_stack.append(frame)
        
        duration = (time.perf_counter() - start_time) * 1000
        return reconstructed_stack, duration

# Cenário: Inlining de 2 níveis com constante eliminada e registrador
# Frame 0 (Interno): PC 10, Local0=Constante(100), Stack=[Reg(rax)]
# Frame 1 (Externo): PC 50, Local0=Constante(50)
metadata = [
    DeoptFrameDescriptor(10, [ValueDescriptor('constant', 100)], [ValueDescriptor('register', reg='rax')]),
    DeoptFrameDescriptor(50, [ValueDescriptor('constant', 50)], [])
]

engine = DeoptEngine()
frames, duration = engine.deoptimize(metadata)

print(f"Frames lógicos reconstruídos: {len(frames)}")
print(f"Frame 0 (Interno) Local 0: {frames[0]['locals'][0]}")
print(f"Frame 0 (Interno) Stack 0: {frames[0]['stack'][0]}")
print(f"Tempo de deopt: {duration:.4f} ms")

assert len(frames) == 2
assert frames[0]['locals'][0] == 100
assert duration < 5.0