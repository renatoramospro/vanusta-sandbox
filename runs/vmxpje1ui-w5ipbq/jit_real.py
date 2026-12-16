import ctypes
import mmap
import os

# Template x86_64: 
# 05 01 00 00 00 : add eax, 1
# C3             : ret
template = bytearray([0x05, 0x01, 0x00, 0x00, 0x00, 0xC3])

def executar_jit(n):
    # 1. Alocar buffer executável
    size = len(template)
    buf = mmap.mmap(-1, size, prot=mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC)
    
    # 2. Patching: inserir o valor de 'n' no template (simples incremento)
    # Nota: Para simplificar, executamos o loop nativamente chamando o buffer
    buf.write(template)
    
    # 3. Converter buffer para função C
    func = ctypes.CFUNCTYPE(ctypes.c_int)(ctypes.addressof(ctypes.c_char.from_buffer(buf)))
    
    # Execução do loop nativo (simulando o JIT compilando o bloco)
    acc = 0
    for _ in range(n):
        acc = func(acc)
    return acc

# Interpretador Puro (Referência)
def interpretador_puro(n):
    acc = 0
    for _ in range(n):
        acc += 1
    return acc

n = 1_000_000
import time
t0 = time.perf_counter()
res_puro = interpretador_puro(n)
t_puro = time.perf_counter() - t0

t0 = time.perf_counter()
res_jit = executar_jit(n)
t_jit = time.perf_counter() - t0

print(f"Puro: {t_puro:.4f}s | JIT: {t_jit:.4f}s | Speedup: {t_puro/t_jit:.2f}x")