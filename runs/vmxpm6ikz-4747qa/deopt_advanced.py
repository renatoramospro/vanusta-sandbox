class DeoptFrame:
    def __init__(self, pc, locals, stack):
        self.pc = pc
        self.locals = locals
        self.stack = stack

class DeoptMetadata:
    def __init__(self, frames):
        self.frames = frames # Lista de frames, do mais interno para o mais externo

class VM:
    def __init__(self):
        self.interpreter_stack = [] # Pilha de frames do interpretador

    def deoptimize(self, metadata):
        # A desotimização reconstrói a pilha de frames do interpretador
        # a partir dos metadados de desotimização.
        for f_meta in metadata.frames:
            self.interpreter_stack.append({
                "pc": f_meta.pc,
                "locals": f_meta.locals,
                "stack": f_meta.stack
            })
        print(f"Frames reconstruídos: {len(self.interpreter_stack)}")
        print(f"Frame topo (PC={self.interpreter_stack[-1]['pc']}): Stack={self.interpreter_stack[-1]['stack']}")

# Simulação de falha em um frame inlined
# Frame 0 (chamador): locals=[10], stack=[]
# Frame 1 (inlined): locals=[20], stack=[5] (valor pendente na pilha de operandos)
meta = DeoptMetadata([
    DeoptFrame(pc=10, locals=[10], stack=[]),
    DeoptFrame(pc=50, locals=[20], stack=[5])
])

vm = VM()
vm.deoptimize(meta)

assert len(vm.interpreter_stack) == 2
assert vm.interpreter_stack[1]['stack'] == [5]
print("Sucesso: Estado completo (frames + stack) restaurado.")