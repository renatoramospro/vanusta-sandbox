class InstructionModel:
    def __init__(self):
        # Latências típicas (em ciclos) para arquitetura x86_64
        self.latencies = {
            "ADD": 1,
            "IMUL": 3,
            "MOV": 1,
            "NOP": 1
        }

    def estimate_cost(self, instructions):
        """
        Modelo de custo estático simples: soma das latências.
        Nota: Este modelo ignora o IPC (Instructions Per Cycle) > 1, 
        que é o equívoco comum de assumir que execução = soma de latências.
        """
        return sum(self.latencies.get(instr, 1) for instr in instructions)

def test_model():
    model = InstructionModel()
    code_block = ["MOV", "ADD", "IMUL", "ADD"]
    
    # Previsão estática
    predicted = model.estimate_cost(code_block)
    
    # Medição real (simulada via lógica de pipeline)
    # Em um processador superescalar, MOV e ADD podem rodar em paralelo.
    # O equívoco comum é achar que o custo real é sempre a soma.
    print(f"Previsão estática (soma): {predicted} ciclos")
    
    # Contraexemplo: Execução paralela
    # Se o processador tem 2 unidades ALU, MOV e ADD rodam em 1 ciclo total.
    actual_parallel = 2 
    print(f"Custo real em hardware superescalar (estimado): {actual_parallel} ciclos")
    
    assert predicted > actual_parallel, "O modelo estático falhou em considerar paralelismo!"

if __name__ == "__main__":
    test_model()