class StackFrameAnalyzer:
    def __init__(self, arch_word_size=8):
        self.word_size = arch_word_size

    def calculate_cost(self, saved_registers, local_vars_size):
        # Custo de registradores: cada registrador salvo ocupa uma word
        reg_cost = len(saved_registers) * self.word_size
        
        # Alinhamento: a maioria das ABIs exige alinhamento de 16 bytes
        # O custo real é o espaço alocado (variáveis + padding)
        aligned_locals = (local_vars_size + 15) & ~15
        
        # Overhead total em bytes
        return {
            "register_save_bytes": reg_cost,
            "local_data_bytes": aligned_locals,
            "total_overhead": reg_cost + aligned_locals
        }

# Teste: Comparação entre convenções
analyzer = StackFrameAnalyzer(arch_word_size=8)

# Caso 1: Função simples (sem registradores, 12 bytes de locais)
# Equívoco comum: achar que o custo é 12. O alinhamento força 16.
c1 = analyzer.calculate_cost([], 12)

# Caso 2: Função pesada (4 registradores, 40 bytes de locais)
c2 = analyzer.calculate_cost(['rbx', 'r12', 'r13', 'r14'], 40)

print(f"Caso 1 (Simples): {c1}")
print(f"Caso 2 (Pesada): {c2}")

assert c1['local_data_bytes'] == 16, "Erro de alinhamento no Caso 1"
assert c2['total_overhead'] == 32 + 40, "Erro de cálculo no Caso 2"