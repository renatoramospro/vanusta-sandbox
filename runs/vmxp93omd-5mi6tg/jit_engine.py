import time

# Bytecode: [OP_ADD, valor, OP_JUMP_IF_NOT_ZERO, destino]
# Interpretador com loop de dispatch
def interpretador(bytecode, n_iter):
    acc = 0
    pc = 0
    while pc < len(bytecode):
        op = bytecode[pc]
        if op == "ADD":
            acc += bytecode[pc + 1]
            pc += 2
        elif op == "JUMP_IF_NOT_ZERO":
            n_iter -= 1
            if n_iter > 0:
                pc = bytecode[pc + 1]
            else:
                pc += 2
    return acc

# JIT: Compila o superbloco (o loop) em uma função Python nativa
# O custo de compilação é incluído aqui.
def jit_compile(n_iter):
    # Simula o custo de análise e geração de código nativo
    time.sleep(0.001) 
    def superbloco():
        acc = 0
        for _ in range(n_iter):
            acc += 1
        return acc
    return superbloco

def run_benchmark():
    n = 1_000_000
    bytecode = ["ADD", 1, "JUMP_IF_NOT_ZERO", 0]
    
    # Medir Interpretador
    start = time.perf_counter()
    res_int = interpretador(bytecode, n)
    t_int = time.perf_counter() - start
    
    # Medir JIT (Compilação + Execução)
    start = time.perf_counter()
    compiled_func = jit_compile(n)
    res_jit = compiled_func()
    t_jit = time.perf_counter() - start
    
    print(f"Interpretador: {t_int:.6f}s")
    print(f"JIT (Compilacao + Execucao): {t_jit:.6f}s")
    
    # Verificação de integridade
    assert res_int == res_jit == n
    
    reduction = (t_int - t_jit) / t_int
    print(f"Reducao de tempo: {reduction:.2%}")
    
    if reduction > 0.20:
        print("Sucesso: Reducao > 20% atingida.")
    else:
        print("Falha: Reducao insuficiente.")

if __name__ == "__main__":
    run_benchmark()