import json
import os
import hashlib
import fcntl

class VM:
    def __init__(self, program):
        self.program = program
        self.pc = 0
        self.stack = []
        self.registers = {"a": 0, "b": 0}
        self.halted = False
        self.program_hash = hashlib.md5(str(program).encode()).hexdigest()

    def execute_step(self):
        if self.pc >= len(self.program):
            self.halted = True
            return

        # Snapshot para rollback (Atomicidade de Instrução)
        backup = (self.pc, list(self.stack), dict(self.registers))
        try:
            instr = self.program[self.pc]
            op = instr[0]
            if op == "PUSH": self.stack.append(instr[1])
            elif op == "ADD": self.stack.append(self.stack.pop() + self.stack.pop())
            elif op == "STORE": self.registers[instr[1]] = self.stack.pop()
            self.pc += 1
        except Exception as e:
            # Rollback em caso de erro (ex: stack underflow)
            self.pc, self.stack, self.registers = backup
            raise e
        
        if self.pc >= len(self.program): self.halted = True

    def save_state(self, filename):
        state = {"pc": self.pc, "stack": self.stack, "registers": self.registers, 
                 "halted": self.halted, "hash": self.program_hash}
        tmp = filename + ".tmp"
        
        # Lock exclusivo para evitar concorrência
        with open(tmp, "w") as f:
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                json.dump(state, f)
                f.flush()
                os.fsync(f.fileno())
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        
        dir_fd = os.open(os.path.dirname(os.path.abspath(filename)), os.O_RDONLY)
        os.replace(tmp, filename)
        os.fsync(dir_fd)
        os.close(dir_fd)

    def load_state(self, filename, program):
        with open(filename, "r") as f:
            state = json.load(f)
            # Validação de identidade
            if state["hash"] != hashlib.md5(str(program).encode()).hexdigest():
                raise ValueError("Incompatibilidade de programa detectada!")
            self.pc = state["pc"]
            self.stack = state["stack"]
            self.registers = state["registers"]
            self.halted = state["halted"]

# Teste de Atomicidade (Cenário 2 do Tester)
prog = [("ADD", None)]
vm = VM(prog)
try:
    vm.execute_step() # Deve falhar (stack vazia)
except IndexError:
    assert vm.pc == 0, "Rollback falhou: PC avançou após erro"
    print("Atomicidade de instrução: OK")

# Teste de Identidade (Cenário 4 do Tester)
vm2 = VM([("PUSH", 1)])
try:
    vm2.load_state("checkpoint.json", [("PUSH", 99)])
except ValueError:
    print("Validação de identidade: OK")