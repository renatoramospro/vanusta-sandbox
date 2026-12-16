import time

# Simulação de um loop de 1 milhão de iterações
ITERATIONS = 1_000_000

def baseline():
    x = 0
    for i in range(ITERATIONS):
        x += 1
    return x

def instrumented_per_instruction():
    # Simula overhead de instrumentar cada instrução (ex: 3 operações extras)
    x = 0
    counter = 0
    for i in range(ITERATIONS):
        counter += 1 # Instr 1
        x += 1       # Instr 2
        counter += 1 # Instr 3
    return x

def instrumented_per_block():
    # Simula overhead de instrumentar apenas o início do bloco (1 operação extra)
    x = 0
    counter = 0
    for i in range(ITERATIONS):
        if i == 0: counter += 1 # Início do bloco
        x += 1
    return x

start = time.time()
baseline()
t_base = time.time() - start

start = time.time()
instrumented_per_instruction()
t_instr = time.time() - start

start = time.time()
instrumented_per_block()
t_block = time.time() - start

print(f"Overhead por instrução: {((t_instr/t_base)-1)*100:.2f}%")
print(f"Overhead por bloco: {((t_block/t_base)-1)*100:.2f}%")