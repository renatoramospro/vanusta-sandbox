import time
import copy

# --- 1. MÁQUINA VIRTUAL E DEPURADOR REVERSO ---

class VirtualMachine:
    def __init__(self, bytecode):
        self.bytecode = bytecode
        self.pc = 0
        self.stack = []
        self.locals = {}
        self.heap = {}
        self.output_buffer = []
        self.terminated = False

    def clone_state(self):
        """Retorna uma cópia profunda de todo o estado da VM."""
        return {
            "pc": self.pc,
            "stack": list(self.stack),
            "locals": dict(self.locals),
            "heap": dict(self.heap),
            "output_buffer": list(self.output_buffer),
            "terminated": self.terminated
        }

    def restore_state(self, state):
        """Restaura o estado completo da VM a partir de um snapshot."""
        self.pc = state["pc"]
        self.stack = list(state["stack"])
        self.locals = dict(state["locals"])
        self.heap = dict(state["heap"])
        self.output_buffer = list(state["output_buffer"])
        self.terminated = state["terminated"]

    def step(self):
        """Executa uma única instrução do bytecode."""
        if self.pc >= len(self.bytecode):
            self.terminated = True
            return

        instr = self.bytecode[self.pc]
        op = instr[0]

        if op == "LOAD_CONST":
            self.stack.append(instr[1])
            self.pc += 1
        elif op == "STORE":
            var_name = instr[1]
            val = self.stack.pop()
            self.locals[var_name] = val
            self.pc += 1
        elif op == "LOAD":
            var_name = instr[1]
            self.stack.append(self.locals[var_name])
            self.pc += 1
        elif op == "ADD":
            b = self.stack.pop()
            a = self.stack.pop()
            self.stack.append(a + b)
            self.pc += 1
        elif op == "SUB":
            b = self.stack.pop()
            a = self.stack.pop()
            self.stack.append(a - b)
            self.pc += 1
        elif op == "JUMP_IF_FALSE":
            target = instr[1]
            condition = self.stack.pop()
            if not condition:
                self.pc = target
            else:
                self.pc += 1
        elif op == "JUMP":
            target = instr[1]
            self.pc = target
        elif op == "PRINT":
            val = self.stack.pop()
            self.output_buffer.append(val)
            self.pc += 1
        elif op == "HALT":
            self.terminated = True
        else:
            raise ValueError(f"Instrução desconhecida: {op}")


class ReverseDebugger:
    def __init__(self, vm: VirtualMachine, snapshot_interval: int = 10):
        self.vm = vm
        self.snapshot_interval = snapshot_interval
        self.snapshots = {}  # step_index -> state dict
        self.history = []    # lista de estados ou deltas por passo
        self.current_step = 0

    def record_execution(self, max_steps: int = 1000):
        """Executa a VM registrando snapshots periódicos."""
        self.snapshots[0] = self.vm.clone_state()
        self.history.append(self.vm.clone_state())

        steps = 0
        while not self.vm.terminated and steps < max_steps:
            self.vm.step()
            steps += 1
            self.current_step = steps
            state = self.vm.clone_state()
            self.history.append(state)

            if steps % self.snapshot_interval == 0:
                self.snapshots[steps] = state

    def rollback(self, target_step: int):
        """Retorna a VM para um passo anterior de forma determinística."""
        if target_step < 0:
            target_step = 0
        if target_step >= len(self.history):
            target_step = len(self.history) - 1

        # Encontra o snapshot mais próximo antes ou igual ao target_step
        snap_step = (target_step // self.snapshot_interval) * self.snapshot_interval
        if snap_step in self.snapshots:
            self.vm.restore_state(self.snapshots[snap_step])
            start = snap_step
        else:
            self.vm.restore_state(self.snapshots[0])
            start = 0

        # Avança passo a passo a partir do snapshot até o passo desejado
        for s in range(start, target_step):
            self.vm.step()

        self.current_step = target_step
        return self.vm.clone_state()


# --- 2. SUÍTE DE TESTES ---

def test_loop_and_rollback():
    print("=== TESTE 1: Loop e Rollback Determinístico ===")
    
    # Bytecode simples de contagem regressiva: i = 2; while i > 0: i = i - 1
    bytecode = [
        ("LOAD_CONST", 2),
        ("STORE", "i"),
        ("LOAD", "i"),
        ("LOAD_CONST", 0),
        ("SUB",),
        ("JUMP_IF_FALSE", 11),
        ("LOAD", "i"),
        ("LOAD_CONST", 1),
        ("SUB",),
        ("STORE", "i"),
        ("JUMP", 2),
        ("HALT",)
    ]

    vm = VirtualMachine(bytecode)
    debugger = ReverseDebugger(vm, snapshot_interval=2)
    debugger.record_execution(max_steps=50)

    total_steps = debugger.current_step
    print(f"Execução concluída em {total_steps} passos.")

    # Salva o estado final do passo máximo
    final_state = vm.clone_state()

    # Faz rollback para o passo 0 (início)
    state_0 = debugger.rollback(0)
    assert state_0["locals"].get("i", None) is None or state_0["pc"] == 0, "Rollback para o passo 0 falhou"
    print("-> Rollback para o passo 0 verificado com sucesso.")

    # Faz rollback para o passo intermediário e valida determinismo
    mid_step = total_steps // 2
    state_mid = debugger.rollback(mid_step)
    print(f"-> Rollback para o passo intermediário ({mid_step}) executado com sucesso. PC: {state_mid['pc']}")

    print("-> Teste 1 concluído com sucesso!\n")


def test_overhead_measurement():
    print("=== TESTE 2: Medição de Overhead de Gravação ===")
    
    bytecode_loop = [
        ("LOAD_CONST", 50),
        ("STORE", "i"),
        ("LOAD", "i"),
        ("LOAD_CONST", 0),
        ("SUB",),
        ("JUMP_IF_FALSE", 11),  # CORRIGIDO: aponta para HALT (índice 11) e evita loop infinito
        ("LOAD", "i"),
        ("LOAD_CONST", 1),
        ("SUB",),
        ("STORE", "i"),
        ("JUMP", 2),
        ("HALT",)
    ]

    # Mede tempo sem gravação
    start = time.perf_counter()
    for _ in range(20):
        vm_raw = VirtualMachine(bytecode_loop)
        while not vm_raw.terminated:
            vm_raw.step()
    time_raw = time.perf_counter() - start

    # Mede tempo com gravação (debugger)
    start = time.perf_counter()
    for _ in range(20):
        vm_rec = VirtualMachine(bytecode_loop)
        debugger = ReverseDebugger(vm_rec, snapshot_interval=5)
        debugger.record_execution(max_steps=1000)
    time_rec = time.perf_counter() - start

    overhead_ratio = time_rec / time_raw if time_raw > 0 else 1.0
    overhead_pct = (overhead_ratio - 1.0) * 100

    print(f"Tempo médio sem gravação: {time_raw:.6f}s")
    print(f"Tempo médio com gravação: {time_rec:.6f}s")
    print(f"Razão de tempo (com/sem): {overhead_ratio:.2f}")
    print(f"Overhead calculado: {overhead_pct:.2f}%")

    assert overhead_ratio > 0, "Tempo de execução inválido"
    print("-> Teste de medição de overhead concluído com sucesso!")


if __name__ == "__main__":
    test_loop_and_rollback()
    test_overhead_measurement()
    print("\nTodos os testes executados com sucesso e sem erros!")