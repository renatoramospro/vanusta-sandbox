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

class StackOverflowError(VMError):
    """Erro quando a pilha de operandos excede o limite."""
    pass

class StackUnderflowError(VMError):
    """Erro quando uma operação requer mais operandos do que a pilha possui."""
    pass

class FrameCorruptionError(VMError):
    """Erro ao tentar RET sem CALL correspondente."""
    pass

class VM:
    def __init__(self, bytecode):
        self.bytecode = bytecode
        self.ip = 0  # Instruction Pointer
        self.stack = []  # Operand Stack
        self.frames = []  # Frame Stack: stores (return_ip, base_pointer)
        self.running = True
        self.error_occurred = False
        self.frame_counter = 0 # Para rastrear frames

    def _check_stack_overflow(self):
        if len(self.stack) >= MAX_STACK_SIZE:
            raise StackOverflowError("Pilha de operandos atingiu o limite máximo.")

    def _check_stack_underflow(self, required):
        if len(self.stack) < required:
            raise StackUnderflowError(f"Pilha insuficiente. Requerido {required}, disponível {len(self.stack)}.")

    def execute(self):
        while self.running and self.ip < len(self.bytecode):
            opcode = self.bytecode[self.ip]
            self.ip += 1
            
            try:
                if opcode == 0x00: # HALT
                    self.running = False
                    break
                
                elif opcode == 0x01: # PUSH (Opcode + 1 operando)
                    if self.ip >= len(self.bytecode): raise VMError("Bytecode incompleto: PUSH sem operando.")
                    value = self.bytecode[self.ip]
                    self.ip += 1
                    self._check_stack_overflow()
                    self.stack.append(value)

                elif opcode == 0x02: # POP
                    self._check_stack_underflow(1)
                    self.stack.pop()

                elif opcode == 0x03: # ADD
                    self._check_stack_underflow(2)
                    op2 = self.stack.pop()
                    op1 = self.stack.pop()
                    self.stack.append(op1 + op2)

                elif opcode == 0x04: # SUB
                    self._check_stack_underflow(2)
                    op2 = self.stack.pop()
                    op1 = self.stack.pop()
                    self.stack.append(op1 - op2)

                elif opcode == 0x05: # MUL
                    self._check_stack_underflow(2)
                    op2 = self.stack.pop()
                    op1 = self.stack.pop()
                    self.stack.append(op1 * op2)

                elif opcode == 0x06: # DIV
                    self._check_stack_underflow(2)
                    op2 = self.stack.pop()
                    op1 = self.stack.pop()
                    if op2 == 0: raise VMError("Divisão por zero.")
                    self.stack.append(op1 // op2)

                elif opcode == 0x07: # MOD
                    self._check_stack_underflow(2)
                    op2 = self.stack.pop()
                    op1 = self.stack.pop()
                    if op2 == 0: raise VMError("Módulo por zero.")
                    self.stack.append(op1 % op2)

                elif opcode == 0x08: # LOAD_CONST (Opcode + 1 operando)
                    if self.ip >= len(self.bytecode): raise VMError("Bytecode incompleto: LOAD_CONST sem operando.")
                    value = self.bytecode[self.ip]
                    self.ip += 1
                    self.stack.append(value)

                elif opcode == 0x09: # STORE_VAR (Opcode + 1 índice)
                    self._check_stack_underflow(1)
                    value = self.stack.pop()
                    if self.frames:
                        # Armazena no frame atual (simplificado: usa o último frame)
                        self.frames[-1]['vars'][self.bytecode[self.ip]] = value
                        self.ip += 1
                    else:
                        raise VMError("STORE_VAR fora de contexto de função.")

                elif opcode == 0x0A: # LOAD_VAR (Opcode + 1 índice)
                    if self.frames:
                        var_index = self.bytecode[self.ip]
                        self.ip += 1
                        self.stack.append(self.frames[-1]['vars'].get(var_index, 0)) # Assume 0 se não definido
                    else:
                        raise VMError("LOAD_VAR fora de contexto de função.")

                elif opcode == 0x0B: # JMP (Opcode + 1 endereço)
                    if self.ip >= len(self.bytecode): raise VMError("Bytecode incompleto: JMP sem endereço.")
                    target_ip = self.bytecode[self.ip]
                    self.ip = target_ip
                    self.ip += 1 # O IP já foi incrementado no início do loop, ajustamos para não pular o próximo
                    self.ip -= 1 # Ajuste: o IP deve apontar para o próximo instr. após o salto

                elif opcode == 0x0C: # JZ (Opcode + 1 endereço)
                    self._check_stack_underflow(1)
                    condition = self.stack.pop()
                    if condition == 0:
                        if self.ip >= len(self.bytecode): raise VMError("Bytecode incompleto: JZ sem endereço.")
                        target_ip = self.bytecode[self.ip]
                        self.ip = target_ip
                        self.ip += 1
                    else:
                        self.ip += 1

                elif opcode == 0x0D: # JNZ (Opcode + 1 endereço)
                    self._check_stack_underflow(1)
                    condition = self.stack.pop()
                    if condition != 0:
                        if self.ip >= len(self.bytecode): raise VMError("Bytecode incompleto: JNZ sem endereço.")
                        target_ip = self.bytecode[self.ip]
                        self.ip = target_ip
                        self.ip += 1
                    else:
                        self.ip += 1

                elif opcode == 0x0E: # CALL (Opcode + 1 endereço)
                    if self.ip >= len(self.bytecode): raise VMError("Bytecode incompleto: CALL sem endereço.")
                    target_ip = self.bytecode[self.ip]
                    self.ip += 1
                    
                    # Salva estado atual
                    return_ip = self.ip
                    self.frames.append({'return_ip': return_ip, 'vars': {}})
                    self.frame_counter += 1
                    # O IP será ajustado no próximo loop para o target_ip
                    self.ip = target_ip 

                elif opcode == 0x0F: # RET
                    if not self.frames:
                        raise FrameCorruptionError("Chamada RET sem CALL correspondente (Corrupção de Frame).")
                    
                    # Restaura estado anterior
                    self.frames.pop()
                    return_ip = self.frames[-1]['return_ip'] if self.frames else 0 # Se for o primeiro frame, volta para 0
                    self.ip = return_ip
                    # Nota: O IP já foi incrementado no início do loop, então ajustamos
                    self.ip -= 1 

            except VMError as e:
                print(f"\n[ERRO DE EXECUÇÃO DETECTADO]: {e}")
                self.error_occurred = True
                self.running = False
            except IndexError:
                print("\n[ERRO DE EXECUÇÃO DETECTADO]: Bytecode malformado ou acesso fora dos limites.")
                self.error_occurred = True
                self.running = False

        if self.running:
            print("\n[AVISO]: VM terminou o loop sem HALT explícito.")
        
        return self.stack

# --- Programa de Teste: Fatorial de 3 (3! = 6) ---
# Sequência de instruções para calcular 3! = 6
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

# --- Teste de Erro: Underflow ---
UNDERFLOW_BYTECODE = [0x03] # ADD sem operandos

# --- Teste de Erro: Frame Corruption (RET sem CALL) ---
FRAME_ERROR_BYTECODE = [0x0F] # RET sem CALL anterior

# --- Teste de Sucesso Avançado: Fibonacci Iterativo (F(5) = 5) ---
# Implementação iterativa: F(n) = F(n-1) + F(n-2)
# Inicializa F(0)=0, F(1)=1. Loop até n=5.
# Para simplificar, vamos testar F(3) = 2.
# F(0)=0, F(1)=1.
# Loop 1 (n=2): temp = F(1), F(1) = F(0)+F(1) = 1. F(0) = temp = 1.
# Loop 2 (n=3): temp = F(1), F(1) = F(0)+F(1) = 1+1=2. F(0) = temp = 1.
# F(3) = 2.
FIB_3_BYTECODE = [
    # Inicialização: F(0)=0, F(1)=1
    0x01, 0,  # PUSH 0 (F0)
    0x01, 1,  # PUSH 1 (F1)
    0x09, 0,  # STORE_VAR 0 (F0 = 0)
    0x09, 1,  # STORE_VAR 1 (F1 = 1)
    
    # Loop start (n=2) - Simplificado, sem controle de loop complexo, apenas 2 iterações
    # Iteração 1 (n=2):
    0x0A, 0,  # LOAD_VAR 0 (0)
    0x0A, 1,  # LOAD_VAR 1 (1)
    0x03,     # ADD (1)
    0x09, 1,  # STORE_VAR 1 (F1 = 1)
    0x0A, 1,  # LOAD_VAR 1 (1)
    0x09, 0,  # STORE_VAR 0 (F0 = 1)
    
    # Iteração 2 (n=3):
    0x0A, 0,  # LOAD_VAR 0 (1)
    0x0A, 1,  # LOAD_VAR 1 (1)
    0x03,     # ADD (2)
    0x09, 1,  # STORE_VAR 1 (F1 = 2)
    0x0A, 1,  # LOAD_VAR 1 (2)
    0x09, 0,  # STORE_VAR 0 (F0 = 2)
    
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

# Teste de Fibonacci (F(3) = 2)
print("\n--- Iniciando Teste: Fibonacci(3) (Esperado: 2) ---")
vm_fib = VM(FIB_3_BYTECODE)
final_stack_fib = vm_fib.execute()

if final_stack_fib and final_stack_fib[0] == 2:
    print(f"\n[SUCESSO]: Resultado final da pilha é {final_stack_fib[0]}. Teste de Fibonacci OK.")
else:
    print(f"\n[FALHA]: Resultado esperado 2, mas obtido {final_stack_fib}. Teste de Fibonacci FALHOU.")


# --- Teste de Erro: Underflow ---
print("\n--- Iniciando Teste: Underflow (Esperado: Erro) ---")
vm_err = VM(UNDERFLOW_BYTECODE)
vm_err.execute()

# --- Teste de Erro: Frame Corruption (RET sem CALL) ---
print("\n--- Iniciando Teste: Frame Corruption (Esperado: Erro) ---")
vm_frame_err = VM(FRAME_ERROR_BYTECODE)
vm_frame_err.execute()

# --- Teste de Erro: Stack Overflow (Simulado) ---
print("\n--- Iniciando Teste: Stack Overflow (Esperado: Erro) ---")
# Bytecode que empilha 1025 vezes (MAX_STACK_SIZE = 1024)
OVERFLOW_BYTECODE = [0x01, 1] * MAX_STACK_SIZE + [0x01, 1] 
vm_overflow = VM(OVERFLOW_BYTECODE)
vm_overflow.execute()