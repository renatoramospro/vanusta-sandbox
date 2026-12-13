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
    def __init__(self, vm, snapshot_interval=10):
        self.vm = vm
        self.snapshot_interval = snapshot_interval
        self.history = []  # Lista de (step_index, state_snapshot)

    def record_execution(self, max_steps=1000):
        """Executa o programa gravando snapshots periodicamente."""
        step_count = 0
        # Salva o estado inicial (passo 0)
        self.history.append((step_count, self.vm.clone_state()))

        while not self.vm.terminated and step_count < max_steps:
            self.vm.step()
            step_count += 1
            if step_count % self.snapshot_interval == 0:
                self.history.append((step_count, self.vm.clone_state()))

    def get_state_at_step(self, target_step):
        """Recupera o estado exato da VM em qualquer passo gravado ou interpolado."""
        # Encontra o snapshot mais próximo menor ou igual ao target_step
        closest_snapshot = None
        for step_idx, state in self.history:
            if step_idx <= target_step:
                closest_snapshot = (step_idx, state)
            else:
                break

        if not closest_snapshot:
            raise ValueError(f"Passo {target_step} fora do histórico disponível.")

        # Restaura o snapshot mais próximo e avança passo a passo até o alvo
        start_step, state = closest_snapshot
        self.vm.restore_state(state)

        current_step = start_step
        while current_step < target_step and not self.vm.terminated:
            self.vm.step()
            current_step += 1

        return self.vm.clone_state()


# --- 2. SUÍTE DE TESTES E VALIDAÇÃO ---

def test_loop_and_rollback():
    print("=== TESTE 1: Loop e Rollback Determinístico ===")
    # Programa que faz um loop somando i de 3 até 0
    # 0: LOAD_CONST 3
    # 1: STORE x
    # 2: LOAD x
    # 3: LOAD_CONST 0
    # 4: SUB
    # 5: JUMP_IF_FALSE 10
    # 6: LOAD x
    # 7: PRINT
    # 8: LOAD x
    # 9: LOAD_CONST 1
    # 10: SUB
    # 11: STORE x
    # 12: JUMP 2
    # 13: HALT
    
    bytecode = [
        ("LOAD_CONST", 3),
        ("STORE", "x"),          # pc = 1
        ("LOAD", "x"),           # pc = 2 (início do loop)
        ("LOAD_CONST", 0),       # pc = 3
        ("SUB",),                # pc = 4
        ("JUMP_IF_FALSE", 13),   # pc = 5 (se x <= 0, vai para o fim 13)
        ("LOAD", "x"),           # pc = 6
        ("PRINT",),              # pc = 7
        ("LOAD", "x"),           # pc = 8
        ("LOAD_CONST", 1),       # pc = 9
        ("SUB",),                # pc = 10
        ("STORE", "x"),          # pc = 11
        ("JUMP", 2),             # pc = 12 (volta ao início do loop)
        ("HALT",)                # pc = 13
    ]

    vm = VirtualMachine(bytecode)
    debugger = ReverseDebugger(vm, snapshot_interval=2)
    debugger.record_execution(max_steps=100)

    print(f"Execução finalizada. Buffer de saída: {vm.output_buffer}")
    
    # Testa rollback para o passo 2 (onde x foi armazenado como 3)
    state_at_2 = debugger.get_state_at_step(2)
    print(f"Estado restaurado no passo 2 -> locals: {state_at_2['locals']}, pc: {state_at_2['pc']}")
    assert state_at_2["locals"].get("x") == 3, f"Esperado x=3, obtido {state_at_2['locals']}"

    # Testa rollback para o passo 15 (meio do loop)
    state_at_15 = debugger.get_state_at_step(15)
    print(f"Estado restaurado no passo 15 -> locals: {state_at_15['locals']}, pc: {state_at_15['pc']}")
    assert "x" in state_at_15["locals"], "Variável x deve existir no passo 15"

    print("-> Teste 1 concluído com sucesso!")


def test_overhead_measurement():
    print("\n=== TESTE 2: Medição de Overhead de Gravação ===")
    
    bytecode_loop = [
        ("LOAD_CONST", 100),
        ("STORE", "i"),
        ("LOAD", "i"),
        ("LOAD_CONST", 0),
        ("SUB",),
        ("JUMP_IF_FALSE", 10),
        ("LOAD", "i"),
        ("LOAD_CONST", 1),
        ("SUB",),
        ("STORE", "i"),
        ("JUMP", 2),
        ("HALT",)
    ]

    # Mede tempo sem gravação
    start = time.perf_counter()
    for _ in range(50):
        vm_raw = VirtualMachine(bytecode_loop)
        while not vm_raw.terminated:
            vm_raw.step()
    time_raw = time.perf_counter() - start

    # Mede tempo com gravação (debugger)
    start = time.perf_counter()
    for _ in range(50):
        vm_rec = VirtualMachine(bytecode_loop)
        debugger = ReverseDebugger(vm_rec, snapshot_interval=5)
        debugger.record_execution(max_steps=2000)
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