import json
import os
import random

class VM:
    def __init__(self):
        self.pc = 0
        self.stack = []
        self.registers = {"a": 0, "b": 0}
        self.halted = False

    def execute_step(self, program):
        if self.pc >= len(program):
            self.halted = True
            return
        
        instr = program[self.pc]
        op = instr[0]
        if op == "PUSH": self.stack.append(instr[1])
        elif op == "ADD": self.stack.append(self.stack.pop() + self.stack.pop())
        elif op == "STORE": self.registers[instr[1]] = self.stack.pop()
        self.pc += 1
        if self.pc >= len(program): self.halted = True

    def save_state(self, filename):
        state = {"pc": self.pc, "stack": self.stack, "registers": self.registers, "halted": self.halted}
        tmp = filename + ".tmp"
        # Escrita atômica com garantia de durabilidade (fsync)
        with open(tmp, "w") as f:
            json.dump(state, f)
            f.flush()
            os.fsync(f.fileno())
        
        # Garante que o diretório contenha a entrada do arquivo
        dir_fd = os.open(os.path.dirname(os.path.abspath(filename)), os.O_RDONLY)
        os.replace(tmp, filename)
        os.fsync(dir_fd)
        os.close(dir_fd)

    def load_state(self, filename):
        with open(filename, "r") as f:
            state = json.load(f)
            self.pc = state["pc"]
            self.stack = state["stack"]
            self.registers = state["registers"]
            self.halted = state["halted"]

# Harness de Teste
program = [("PUSH", 10), ("PUSH", 20), ("ADD", None), ("STORE", "a")]
for i in range(50):
    vm = VM()
    # Interrompe em ponto aleatório
    interrupt_at = random.randint(0, len(program))
    while vm.pc < interrupt_at:
        vm.execute_step(program)
    
    vm.save_state("checkpoint.json")
    
    vm2 = VM()
    vm2.load_state("checkpoint.json")
    while not vm2.halted:
        vm2.execute_step(program)
    
    assert vm2.registers["a"] == 30, f"Falha no ciclo {i}: resultado {vm2.registers['a']}"

print("Sucesso: 50 ciclos de interrupção validados com persistência garantida.")