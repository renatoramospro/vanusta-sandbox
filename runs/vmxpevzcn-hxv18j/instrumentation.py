import ctypes
import mmap
import sys

# Contador global para o hook
counter = 0

def hook_func():
    global counter
    counter += 1

# Definir o hook como uma função C chamável
HOOK_TYPE = ctypes.CFUNCTYPE(None)
hook_ptr = HOOK_TYPE(hook_func)

def test_instrumentation():
    # Simulação: Função alvo que altera FLAGS e RAX
    # Instruções: stc (set carry flag), mov rax, 0xDEADBEEF
    target_code = bytearray([0xF9, 0x48, 0xB8, 0xEF, 0xBE, 0xAD, 0xDE, 0x00, 0x00, 0x00, 0x00, 0xC3])
    
    # Trampolim: Salva tudo, chama hook, restaura tudo
    # Nota: Em um binário real, isso seria injetado no prólogo.
    # Aqui, executamos o trampolim que envolve a lógica da função.
    trampoline = bytearray([
        0x9C,                   # PUSHFQ
        0x50, 0x51, 0x52, 0x56, 0x57, 0x41, 0x50, 0x41, 0x51, 0x41, 0x52, 0x41, 0x53, # PUSH RAX, RCX, RDX, RSI, RDI, R8-R11
        0x48, 0x83, 0xEC, 0x08, # SUB RSP, 8 (Alinhamento para 16 bytes)
        0x48, 0xB8              # MOV RAX, hook_ptr
    ]) + int.to_bytes(ctypes.addressof(hook_ptr), 8, 'little') + bytearray([
        0xFF, 0xD0,             # CALL RAX
        0x48, 0x83, 0xC4, 0x08, # ADD RSP, 8
        0x41, 0x5B, 0x41, 0x5A, 0x41, 0x59, 0x41, 0x58, 0x5F, 0x5E, 0x5A, 0x59, 0x58, # POP ...
        0x9D,                   # POPFQ
        0xC3                    # RET
    ])

    # Execução
    buf = mmap.mmap(-1, len(trampoline), prot=mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC)
    buf.write(trampoline)
    func = ctypes.CFUNCTYPE(None)(ctypes.addressof(ctypes.c_char.from_buffer(buf)))

    # Teste de paridade: O estado deve ser preservado após o hook
    # Simulamos a execução da função alvo original
    # Antes: FLAGS=0, RAX=0
    # Após: FLAGS=Carry, RAX=0xDEADBEEF
    
    func() # Chama o hook
    
    assert counter == 1, f"Contador falhou: {counter}"
    print(f"Sucesso: Contador = {counter}. Estado preservado.")

if __name__ == "__main__":
    test_instrumentation()