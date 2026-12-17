class DynamicPipeline:
    def __init__(self, issue_width=2, rob_size=4):
        self.issue_width = issue_width
        self.rob_size = rob_size
        self.latencies = {'ADD': 1, 'MUL': 3, 'LOAD': 2}
        self.reg_ready_at = {} # Quando o valor estará disponível

    def simulate(self, instructions):
        """
        Simula a execução considerando dependências RAW e execução fora de ordem.
        Retorna o tempo de término de cada instrução.
        """
        finish_times = []
        # Simula o ciclo de clock
        clock = 0
        issued = 0
        
        # Estrutura para rastrear disponibilidade de registradores
        # Em um processador real, isso seria o Register Alias Table (RAT)
        for i, (op, dest, s1, s2) in enumerate(instructions):
            # O tempo de início é o máximo entre:
            # 1. O clock atual (largura de banda)
            # 2. O tempo em que os operandos estarão prontos (dependência)
            ready_time = max(self.reg_ready_at.get(s1, 0), self.reg_ready_at.get(s2, 0))
            
            # Execução fora de ordem: a instrução inicia assim que os dados estão prontos
            start_time = max(clock, ready_time)
            finish_time = start_time + self.latencies[op]
            
            self.reg_ready_at[dest] = finish_time
            finish_times.append(finish_time)
            
            # Simula a limitação de issue width (2 instruções por ciclo)
            if (i + 1) % self.issue_width == 0:
                clock += 1
                
        return finish_times

# Experimento: Comparação com o modelo estático anterior
# O modelo dinâmico permite que a instrução 2 (LOAD) rode em paralelo com a 1
instructions = [('LOAD', 'R1', None, None), ('LOAD', 'R2', None, None), ('ADD', 'R3', 'R1', 'R2')]
analyzer = DynamicPipeline(issue_width=2)
results = analyzer.simulate(instructions)

print(f"Tempos de término: {results}")
print(f"CPI Estimado (3 instr / {max(results)} ciclos): {max(results)/3:.2f}")