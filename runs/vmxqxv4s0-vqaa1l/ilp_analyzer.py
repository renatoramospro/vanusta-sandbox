class ILPAnalyzer:
    def __init__(self, issue_width=2):
        self.issue_width = issue_width
        # Latências fictícias: ADD=1, MUL=3, LOAD=2
        self.latencies = {'ADD': 1, 'MUL': 3, 'LOAD': 2}

    def analyze(self, instructions):
        """
        instructions: lista de tuplas (op, dest, src1, src2)
        Retorna o tempo de término de cada instrução.
        """
        finish_times = {}  # {reg: tempo_disponivel}
        instr_finish = []
        
        # Simulação simplificada de agendamento
        current_cycle = 0
        for i, (op, dest, s1, s2) in enumerate(instructions):
            # O início depende da disponibilidade dos operandos
            ready_time = max(finish_times.get(s1, 0), finish_times.get(s2, 0))
            
            # O término é o início + latência
            finish_time = ready_time + self.latencies[op]
            
            # Considera o limite de largura de emissão (simplificado)
            # Em um pipeline real, isso envolveria buffers de reordenação (ROB)
            finish_times[dest] = finish_time
            instr_finish.append(finish_time)
            
        return instr_finish

# Experimento: Comparação de dependência
# Código A: Sequencial (dependente) vs Código B: Paralelo (independente)
analyzer = ILPAnalyzer()

code_seq = [('LOAD', 'R1', None, None), ('ADD', 'R2', 'R1', None), ('MUL', 'R3', 'R2', None)]
code_par = [('LOAD', 'R1', None, None), ('LOAD', 'R2', None, None), ('ADD', 'R3', 'R1', 'R2')]

print(f"Tempo total (Sequencial): {max(analyzer.analyze(code_seq))} ciclos")
print(f"Tempo total (Paralelo): {max(analyzer.analyze(code_par))} ciclos")