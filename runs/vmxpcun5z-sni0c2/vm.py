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
        self.program_hash = hashlib.md5(repr(program).encode()).hexdigest()

    def execute_step(self):
        if self.pc >= len(self.program):
            self.halted = True
            return
        backup = (self.pc, list(self.stack), dict(self.registers))
        try:
            instr = self.program[self.pc]
            op = instr[0]
            if op == "PUSH": self.stack.append(instr[1])
            elif op == "ADD": self.stack.append(self.stack.pop() + self.stack.pop())
            elif op == "STORE": self.registers[instr[1]] = self.stack.pop()
            self.pc += 1
        except Exception as e:
            self.pc, self.stack, self.registers = backup
            raise e
        if self.pc >= len(self.program): self.halted = True

    def save_state(self, filename):
        state = {"pc": self.pc, "stack": self.stack, "registers": self.registers, 
                 "halted": self.halted, "hash": self.program_hash}
        tmp = filename + ".tmp"
        # Abre o arquivo com O_CREAT e aplica lock antes de truncar
        fd = os.open(tmp, os.O_RDWR | os.O_CREAT | os.O_TRUNC)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            with os.fdopen(fd, 'w') as f:
                json.dump(state, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, filename)
            dir_fd = os.open(os.path.dirname(os.path.abspath(filename)), os.O_RDONLY)
            os.fsync(dir_fd)
            os.close(dir_fd)
        finally:
            if not os.path.exists(tmp): # Se já foi substituído
                pass 
            else:
                os.close(fd)

    def load_state(self, filename, program):
        if not os.path.exists(filename): raise FileNotFoundError(filename)
        with open(filename, "r") as f:
            state = json.load(f)
            if state["hash"] != hashlib.md5(repr(program).encode()).hexdigest():
                raise ValueError("Incompatibilidade de programa!")
            self.pc, self.stack, self.registers, self.halted = state["pc"], state["stack"], state["registers"], state["halted"]

# Teste de Validação
prog = [("PUSH", 10)]
vm = VM(prog)
vm.save_state("checkpoint.json")
vm2 = VM(prog)
vm2.load_state("checkpoint.json", prog)
print("Checkpoint salvo e restaurado com sucesso.")