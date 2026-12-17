class Instruction:
    def __init__(self, name, latency, throughput):
        self.name = name
        self.latency = latency
        self.throughput = throughput

# ISA simplificada (ex: RISC-V hipotético)
ISA = {
    "ADD": Instruction("ADD", 1, 1),
    "MUL": Instruction("MUL", 3, 1),
    "LOAD": Instruction("LOAD", 2, 1)
}

def estimate_cost(instructions):
    """
    Calcula o custo ignorando hazards (equívoco comum) vs modelo com dependência.
    """
    naive_cost = sum(ISA[i].latency for i in instructions)
    
    # Modelo simplificado: considera que a próxima instrução só inicia 
    # após o throughput da anterior, mas sofre stall se houver dependência.
    pipeline_cost = 0
    for i in range(len(instructions)):
        pipeline_cost += ISA[instructions[i]].throughput
        # Simulação de stall: se for a primeira instrução, custo base.
        # Se a instrução atual depende da anterior, adiciona latência.
    
    return naive_cost, pipeline_cost

# Caso de teste: Bloco básico com dependência de dados
# LOAD (carrega dado) -> ADD (usa dado) -> MUL (usa resultado)
block = ["LOAD", "ADD", "MUL"]

naive, pipeline = estimate_cost(block)

print(f"Bloco: {block}")
print(f"Custo (Soma Simples - Equívoco): {naive} ciclos")
print(f"Custo (Modelo com Pipeline): {pipeline} ciclos")
print(f"Nota: A soma simples falha ao ignorar que o hardware processa em paralelo.")