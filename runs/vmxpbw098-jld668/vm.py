import json
import os

class VM:
    def __init__(self):
        self.pc = 0
        self.stack = []
        self.registers = {"a": 0, "b": 0}
        self.halted = False

    def execute(self, program):
        while self.pc < len(program) and not self.halted:
            instr = program[self.pc]
            op = instr[0]
            
            if op == "PUSH": self.stack.append(instr[1])
            elif op == "ADD": self.stack.append(self.stack.pop() + self.stack.pop())
            elif op == "STORE": self.registers[instr[1]] = self.stack.pop()
            
            self.pc += 1
            # Simulação de interrupção externa após cada instrução
            if self.pc == 2: return False # Interrompido
        return True

    def save_state(self, filename):
        state = {"pc": self.pc, "stack": self.stack, "registers": self.registers}
        tmp = filename + ".tmp"
        with open(tmp, "w") as f:
            json.dump(state, f)
        os.replace(tmp, filename) # Operação atômica no SO

    def load_state(self, filename):
        with open(filename, "r") as f:
            state = json.load(f)
            self.pc = state["pc"]
            self.stack = state["stack"]
            self.registers = state["registers"]

# Teste de resiliência
program = [("PUSH", 10), ("PUSH", 20), ("ADD", None), ("STORE", "a")]
vm = VM()
vm.execute(program) # Roda até o PC=2
vm.save_state("checkpoint.json")

# Restauração
vm2 = VM()
vm2.load_state("checkpoint.json")
vm2.execute(program)
print(f"Estado final: {vm2.registers['a']}")
assert vm2.registers['a'] == 30
print("Sucesso: Execução retomada corretamente.")