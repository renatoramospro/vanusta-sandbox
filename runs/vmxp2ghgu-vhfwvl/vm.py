class VM:
    def __init__(self):
        self.stack = []
        self.pc = 0

    def run(self, bytecode, constants):
        self.stack = []
        self.pc = 0
        while self.pc < len(bytecode):
            op, arg = bytecode[self.pc]
            if op == "PUSH": self.stack.append(constants[arg])
            elif op == "ADD": self.stack.append(self.stack.pop() + self.stack.pop())
            elif op == "STORE": self.stack.pop() # Simulação
            self.pc += 1
        return self.stack[-1] if self.stack else 0

# Exemplo de loop: 1 + 2 + 3
# Bytecode: PUSH 1, PUSH 2, ADD, PUSH 3, ADD
bytecode = [("PUSH", 0), ("PUSH", 1), ("ADD", None), ("PUSH", 2), ("ADD", None)]
constants = [1, 2, 3]
vm = VM()
print(f"Resultado: {vm.run(bytecode, constants)}")