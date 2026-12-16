import mmap
import ctypes
import struct

# Templates x86_64 (EAX é o acumulador)
# ADD_CONST imm32: 05 [imm32]
# SUB_CONST imm32: 2D [imm32]
TEMPLATES = {
    "ADD": lambda val: b"\x05" + struct.pack("<I", val),
    "SUB": lambda val: b"\x2D" + struct.pack("<I", val),
    "RET": b"\xC3"
}

def compile_block(bytecode):
    # Compila o bloco inteiro em um único buffer
    code = bytearray()
    for op, val in bytecode:
        if op == "ADD": code.extend(TEMPLATES["ADD"](val))
        elif op == "SUB": code.extend(TEMPLATES["SUB"](val))
    code.extend(TEMPLATES["RET"])
    
    buf = mmap.mmap(-1, len(code), prot=mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC)
    buf.write(code)
    return buf

def run_jit_block(buf, initial_acc):
    # Executa o bloco inteiro de uma vez
    func = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int)(ctypes.addressof(ctypes.c_char.from_buffer(buf)))
    return func(initial_acc)

# Benchmark
bytecode = [("ADD", 3), ("SUB", 1)] # +2 por iteração
iterations = 1_000_000

# Interpretador Puro (Simulado)
def interpretador_puro(n):
    acc = 0
    for _ in range(n):
        acc += 3
        acc -= 1
    return acc

# JIT
buf = compile_block(bytecode)
import time
t0 = time.perf_counter()
acc = 0
for _ in range(iterations):
    acc = run_jit_block(buf, acc)
t_jit = time.perf_counter() - t0

t0 = time.perf_counter()
res_puro = interpretador_puro(iterations)
t_puro = time.perf_counter() - t0

print(f"Puro: {t_puro:.4f}s | JIT: {t_jit:.4f}s | Speedup: {t_puro/t_jit:.2f}x")