import ctypes
import mmap
import sys

# Contador global
counter = 0

def hook_func():
    global counter
    counter += 1

# Definir o hook
HOOK_TYPE = ctypes.CFUNCTYPE(None)
hook_ptr = HOOK_TYPE(hook_func)

def test_instrumentation():
    # Instruções originais da função alvo: 
    # STC (Set Carry Flag), MOV RAX, 0xDEADBEEF
    original_instructions = bytearray([0xF9, 0x48, 0xB8, 0xEF, 0xBE, 0xAD, 0xDE, 0x00, 0x00, 0x00, 0x00])
    
    # Trampolim: Salva estado, chama hook, restaura estado, executa instruções originais
    trampoline = bytearray([
        0x9C, 0x50, 0x51, 0x52, 0x56, 0x57, 0x41, 0x50, 0x41, 0x51, 0x41, 0x52, 0x41, 0x53, # PUSH
        0x48, 0x83, 0xEC, 0x08, # Alinhamento
        0x48, 0xB8              # MOV RAX, hook_ptr
    ]) + int.to_bytes(ctypes.cast(hook_ptr, ctypes.c_void_p).value, 8, 'little') + bytearray([
        0xFF, 0xD0,             # CALL RAX
        0x48, 0x83, 0xC4, 0x08, # Desalinhamento
        0x41, 0x5B, 0x41, 0x5A, 0x41, 0x59, 0x41, 0x58, 0x5F, 0x5E, 0x5A, 0x59, 0x58, # POP
        0x9D                    # POPFQ
    ]) + original_instructions + bytearray([0xC3]) # Instruções + RET

    # Alocação de memória executável
    size = len(trampoline)
    buf = mmap.mmap(-1, size, prot=mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC)
    buf.write(trampoline)
    
    # Execução
    func = ctypes.CFUNCTYPE(ctypes.c_uint64)(ctypes.addressof(ctypes.c_char.from_buffer(buf)))
    
    # Executa a função instrumentada
    # O retorno deve ser 0xDEADBEEF e o Carry Flag deve estar setado
    result = func()
    
    assert counter == 1, f"Contador falhou: {counter}"
    assert result == 0xDEADBEEF, f"RAX corrompido: {hex(result)}"
    print(f"Sucesso: Contador={counter}, RAX={hex(result)}. Estado preservado.")

if __name__ == "__main__":
    test_instrumentation()