class ScoreboardModel:
    def __init__(self):
        # Latências: (ciclos_execucao, dependencias_de_escrita)
        self.instr_info = {
            "MOV": {"lat": 1, "writes": True},
            "ADD": {"lat": 1, "writes": True},
            "IMUL": {"lat": 3, "writes": True}
        }
        self.alu_count = 2

    def estimate_cycles(self, instructions):
        # Estado: {registrador: ciclo_em_que_estara_pronto}
        ready_at = {}
        # Ciclo em que cada ALU estará livre
        alu_free_at = [0] * self.alu_count
        
        current_cycle = 0
        for instr, dest, src in instructions:
            # Dependência RAW: a instrução só começa quando o src estiver pronto
            start_cycle = max(ready_at.get(src, 0), min(alu_free_at))
            
            # Execução
            lat = self.instr_info[instr]["lat"]
            finish_cycle = start_cycle + lat
            
            # Atualiza disponibilidade da ALU usada
            alu_idx = alu_free_at.index(min(alu_free_at))
            alu_free_at[alu_idx] = finish_cycle
            
            # Atualiza disponibilidade do registrador destino
            ready_at[dest] = finish_cycle
            
            current_cycle = max(current_cycle, finish_cycle)
            
        return current_cycle

def test_scoreboard():
    model = ScoreboardModel()
    # Programa: MOV R1, R0; ADD R2, R1; IMUL R3, R2
    # R1 depende de MOV, R2 depende de ADD, R3 depende de IMUL
    code = [("MOV", "R1", "R0"), ("ADD", "R2", "R1"), ("IMUL", "R3", "R2")]
    
    # Soma estática errada: 1 + 1 + 3 = 5
    # Scoreboard: 
    # MOV (1 ciclo) -> R1 pronto no ciclo 1
    # ADD (1 ciclo) -> começa no ciclo 1, termina no 2
    # IMUL (3 ciclos) -> começa no ciclo 2, termina no 5
    
    predicted = model.estimate_cycles(code)
    print(f"Previsão com Scoreboard: {predicted} ciclos")
    
    # Contraexemplo: Se ignorássemos dependências, poderíamos achar que 
    # o IMUL roda em paralelo com o MOV, o que é impossível (RAW).
    assert predicted == 5, "O modelo deveria prever 5 ciclos devido às dependências RAW"

if __name__ == "__main__":
    test_scoreboard()