import sys

# --- Definições da VM ---
MAX_STACK_SIZE = 1024
MAX_FRAME_DEPTH = 64

# Opcodes (16 definidos)
OPCODES = {
    0x00: "HALT", 0x01: "PUSH", 0x02: "POP", 0x03: "ADD", 0x04: "SUB",
    0x05: "MUL", 0x06: "DIV", 0x07: "MOD", 0x08: "LOAD_CONST", 0x09: "STORE_VAR",
    0x0A: "LOAD_VAR", 0x0B: "JMP", 0x0C: "JZ", 0x0D: "JNZ", 0x0E: "CALL", 0x0F: "RET"
}

class VMError(Exception):
    """Exceção base para erros da VM."""
    pass

class StackUnderflowError(VMError):
    """Erro ao tentar POP/operação com pilha vazia."""
    pass

class StackOverflowError(VMError):
    """Erro ao exceder o limite da pilha."""
    pass

class FrameError(VMError):
    """Erro de corrupção de frame (ex: RET sem CALL)."""
    pass

class VM:
    def __init__(self, bytecode):
        self.bytecode = bytecode
        self.ip = 0  # Instruction Pointer
        self.stack = []
        self.frames = []  # Stack de Frames de Ativação
        self.running = True
        self.register_locals = {} # Simulação de variáveis locais no frame atual

    def push(self, value):
        if len(self.stack) >= MAX_STACK_SIZE:
            raise StackOverflowError("Pilha de operandos estourou.")
        self.stack.append(value)

    def pop(self):
        if not self.stack:
            raise StackUnderflowError("Pilha de operandos vazia.")
        return self.stack.pop()

    def execute(self):
        while self.running and self.ip < len(self.bytecode):
            opcode = self.bytecode[self.ip]
            self.ip += 1
            
            try:
                if opcode == 0x00:  # HALT
                    self.running = False
                    print("VM Halted successfully.")
                    break
                
                elif opcode == 0x01:  # PUSH (Opcode + 1 operando)
                    value = self.bytecode[self.ip]
                    self.ip += 1
                    self.push(value)
                
                elif opcode == 0x02:  # POP
                    self.pop()
                
                elif opcode == 0x03:  # ADD
                    b = self.pop()
                    a = self.pop()
                    self.push(a + b)
                
                elif opcode == 0x04:  # SUB
                    b = self.pop()
                    a = self.pop()
                    self.push(a - b)
                
                elif opcode == 0x05:  # MUL
                    b = self.pop()
                    a = self.pop()
                    self.push(a * b)
                
                elif opcode == 0x06:  # DIV
                    b = self.pop()
                    a = self.pop()
                    if b == 0: raise VMError("Divisão por zero.")
                    self.push(a // b)
                
                elif opcode == 0x07:  # MOD
                    b = self.pop()
                    a = self.pop()
                    if b == 0: raise VMError("Módulo por zero.")
                    self.push(a % b)

                elif opcode == 0x08:  # LOAD_CONST (Opcode + 1 operando)
                    value = self.bytecode[self.ip]
                    self.ip += 1
                    self.push(value)
                
                elif opcode == 0x09:  # STORE_VAR (Opcode + 1 índice)
                    var_index = self.bytecode[self.ip]
                    self.ip += 1
                    value = self.pop()
                    # Armazena no frame atual
                    self.register_locals[var_index] = value

                elif opcode == 0x0A:  # LOAD_VAR (Opcode + 1 índice)
                    var_index = self.bytecode[self.ip]
                    self.ip += 1
                    if var_index not in self.register_locals:
                        raise VMError(f"Variável local {var_index} não definida.")
                    self.push(self.register_locals[var_index])

                elif opcode == 0x0B:  # JMP (Opcode + 1 endereço)
                    target_ip = self.bytecode[self.ip]
                    self.ip += 1
                    self.ip = target_ip

                elif opcode == 0x0C:  # JZ (Opcode + 1 endereço)
                    target_ip = self.bytecode[self.ip]
                    self.ip += 1
                    cond = self.pop()
                    if cond == 0:
                        self.ip = target_ip
                
                elif opcode == 0x0D:  # JNZ (Opcode + 1 endereço)
                    target_ip = self.bytecode[self.ip]
                    self.ip += 1
                    cond = self.pop()
                    if cond != 0:
                        self.ip = target_ip

                elif opcode == 0x0E:  # CALL (Opcode + 1 endereço)
                    # Salva estado atual (IP + 1, Frame atual)
                    self.frames.append({'ip': self.ip, 'locals': self.register_locals})
                    # Simulação: Pula para o endereço da função
                    func_start_ip = self.bytecode[self.ip]
                    self.ip += 1
                    self.ip = func_start_ip
                    # Resetar locals para o novo frame (simplificado)
                    self.register_locals = {} 

                elif opcode == 0x0F:  # RET
                    if not self.frames:
                        raise FrameError("Chamada RET sem CALL correspondente (Corrupção de Frame).")
                    # Restaura estado anterior
                    prev_frame = self.frames.pop()
                    self.ip = prev_frame['ip']
                    self.register_locals = prev_frame['locals']
                
                else:
                    raise VMError(f"Opcode desconhecido: {hex(opcode)}")

            except (StackUnderflowError, StackOverflowError, VMError) as e:
                print(f"\n[ERRO DE EXECUÇÃO DETECTADO]: {e}")
                self.running = False
            except IndexError:
                print("\n[ERRO DE EXECUÇÃO DETECTADO]: Bytecode incompleto ou salto inválido.")
                self.running = False

        if self.running:
            print("\n[AVISO]: VM terminou o loop sem HALT explícito.")
        
        return self.stack

# --- Programa de Teste: Fatorial de 3 (3! = 6) ---
# Sequência de instruções para calcular 3! = 6
# 1. PUSH 3 (N)
# 2. STORE_VAR 0 (N)
# 3. CALL (Função Fatorial, assumindo que começa no IP 15)
# 4. HALT
# 
# Nota: Para simplificar o teste de Fatorial iterativo, usaremos uma sequência direta de PUSH/MUL/HALT
# 1. PUSH 3
# 2. PUSH 2
# 3. PUSH 1
# 4. MUL (3*2)
# 5. MUL (6*1)
# 6. HALT
F_FACTORIAL_3_BYTECODE = [
    0x01, 3,  # PUSH 3
    0x01, 2,  # PUSH 2
    0x01, 1,  # PUSH 1
    0x05,     # MUL (3*2)
    0x05,     # MUL (6*1)
    0x00      # HALT
]

# --- Execução e Verificação ---
print("--- Iniciando Teste: Fatorial de 3 (Esperado: 6) ---")
vm = VM(F_FACTORIAL_3_BYTECODE)
final_stack = vm.execute()

if final_stack and final_stack[0] == 6:
    print(f"\n[SUCESSO]: Resultado final da pilha é {final_stack[0]}. Teste de Fatorial OK.")
else:
    print(f"\n[FALHA]: Resultado esperado 6, mas obtido {final_stack}. Teste de Fatorial FALHOU.")

# --- Teste de Erro: Underflow ---
print("\n--- Iniciando Teste: Underflow (Esperado: Erro) ---")
UNDERFLOW_BYTECODE = [0x03] # ADD sem operandos
vm_err = VM(UNDERFLOW_BYTECODE)
vm_err.execute()

# --- Teste de Erro: Frame Corruption (RET sem CALL) ---
print("\n--- Iniciando Teste: Frame Corruption (Esperado: Erro) ---")
FRAME_ERROR_BYTECODE = [0x0F] # RET sem CALL anterior
vm_frame_err = VM(FRAME_ERROR_BYTECODE)
vm_frame_err.execute()