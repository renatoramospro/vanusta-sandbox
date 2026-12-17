class StackFrameAnalyzer:
    """
    Motor de análise de custo de stack frame.
    Métricas:
    - register_save_bytes: Custo de salvamento de registradores (callee-saved).
    - local_data_bytes: Espaço de variáveis locais (alinhado a 16 bytes).
    - total_overhead: Custo total de bytes na pilha.
    """
    def __init__(self, arch_word_size=8):
        self.word_size = arch_word_size

    def get_abi_registers(self, convention):
        # Mapeamento de registradores callee-saved por ABI (x86_64)
        abis = {
            'sysv': ['rbx', 'r12', 'r13', 'r14', 'r15'],
            'ms': ['rbx', 'rdi', 'rsi', 'r12', 'r13', 'r14', 'r15']
        }
        return abis.get(convention, [])

    def calculate_frame_cost(self, convention, local_vars_size, depth=1):
        regs = self.get_abi_registers(convention)
        reg_cost = len(regs) * self.word_size
        
        # Alinhamento obrigatório de 16 bytes para o frame
        aligned_locals = (local_vars_size + 15) & ~15
        
        # O custo de uma função recursiva é o custo do seu frame * profundidade
        total = (reg_cost + aligned_locals) * depth
        
        return {
            "register_save_bytes": reg_cost * depth,
            "local_data_bytes": aligned_locals * depth,
            "total_overhead": total
        }

# Benchmarks
analyzer = StackFrameAnalyzer()

# Caso 1: Função simples (sysv, 12 bytes locais)
c1 = analyzer.calculate_frame_cost('sysv', 12)
# 5 regs * 8 = 40. 12 bytes -> 16 alinhado. Total = 56.
assert c1['total_overhead'] == 56, f"Erro: {c1['total_overhead']}"

# Caso 2: Função recursiva (profundidade 3, 40 bytes locais)
c2 = analyzer.calculate_frame_cost('sysv', 40, depth=3)
# 5 regs * 8 = 40. 40 bytes -> 48 alinhado. Frame = 88. 88 * 3 = 264.
assert c2['total_overhead'] == 264, f"Erro: {c2['total_overhead']}"

print(f"Caso 1 (Simples): {c1}")
print(f"Caso 2 (Recursiva): {c2}")
print("Testes passaram com sucesso.")