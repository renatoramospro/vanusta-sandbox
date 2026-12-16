import time

def simulate_pipeline_stall(iterations):
    """
    Simula o custo de um hazard de dados.
    Em um pipeline, se a instrução B depende de A, e A leva N ciclos,
    B sofre um stall de (N - 1) ciclos.
    """
    # Exemplo: Instrução de carga (load) com latência de 3 ciclos
    # Sem forwarding, o pipeline pararia 2 ciclos.
    stall_cycles_per_instruction = 2 
    
    total_cycles = iterations * 1  # Ciclos base (1 instrução/ciclo)
    total_stalls = iterations * stall_cycles_per_instruction
    
    return total_cycles + total_stalls

# Benchmark: Loop denso de 10.000 iterações
iterations = 10000
cycles = simulate_pipeline_stall(iterations)

print(f"Benchmark: Loop de {iterations} iterações")
print(f"Ciclos totais estimados: {cycles}")
print(f"Stalls identificados: {iterations * 2}")
assert cycles == 30000