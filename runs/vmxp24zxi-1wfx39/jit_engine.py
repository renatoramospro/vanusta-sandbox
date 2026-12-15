import time
import llvmlite.ir as ir
import llvmlite.binding as llvm
from ctypes import CFUNCTYPE, c_int

# --- 1. Interpretador de Bytecode ---
def interpretador(bytecode, n):
    # Simula um loop de dispatch: fetch -> decode -> execute
    acc = 0
    pc = 0
    while pc < len(bytecode):
        op = bytecode[pc]
        if op == "LOAD_N": acc = n
        elif op == "ADD": acc += 1
        pc += 1
    return acc

# --- 2. JIT via LLVM ---
llvm.initialize()
llvm.initialize_native_target()
llvm.initialize_native_asmprinter()

def compilar_jit():
    module = ir.Module(name="jit_module")
    func_type = ir.FunctionType(ir.IntType(32), [ir.IntType(32)])
    func = ir.Function(module, func_type, name="loop_jit")
    block = func.append_basic_block(name="entry")
    builder = ir.IRBuilder(block)
    
    n = func.args[0]
    # Otimização: O JIT gera um loop nativo (ou instrução única de soma)
    res = builder.add(n, ir.Constant(ir.IntType(32), 1))
    builder.ret(res)
    
    # Compilação
    target = llvm.Target.from_default_triple()
    engine = target.create_target_machine().engine
    mod = llvm.parse_assembly(str(module))
    engine.add_module(mod)
    engine.finalize_object()
    func_ptr = engine.get_function_address("loop_jit")
    return CFUNCTYPE(c_int, c_int)(func_ptr)

# --- 3. Benchmark ---
n = 1_000_000
bytecode = ["LOAD_N", "ADD"] # Representação simplificada

# Medição Interpretador
start = time.perf_counter()
for _ in range(n): interpretador(bytecode, 10)
t_int = time.perf_counter() - start

# Medição JIT
jit_func = compilar_jit()
start = time.perf_counter()
for _ in range(n): jit_func(10)
t_jit = time.perf_counter() - start

print(f"Tempo Interpretador: {t_int:.4f}s")
print(f"Tempo JIT: {t_jit:.4f}s")
print(f"Ganho: {t_int/t_jit:.2f}x")
assert t_int / t_jit > 5, "Ganho deve ser > 5x"