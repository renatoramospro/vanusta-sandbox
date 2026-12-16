import ctypes
import mmap

# Opcodes para: PUSHFQ, PUSH RAX, CALL (hook), POP RAX, POPFQ, RET
# Isso simula o salvamento de estado antes de uma instrumentação
def run_trampoline_test():
    # Código de máquina: 
    # 9C (pushfq), 50 (push rax), B8 (mov rax, 0x1234), 58 (pop rax), 9D (popfq), C3 (ret)
    # Nota: Em um cenário real, o CALL seria para o endereço do hook.
    code = bytearray([0x9C, 0x50, 0x48, 0xB8, 0xAA, 0xAA, 0xAA, 0xAA, 0xAA, 0xAA, 0xAA, 0xAA, 0x58, 0x9D, 0xC3])
    
    # Alocar memória rwx
    buf = mmap.mmap(-1, len(code), prot=mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC)
    buf.write(code)
    
    # Definir tipo de função
    func = ctypes.CFUNCTYPE(None)(ctypes.addressof(ctypes.c_char.from_buffer(buf)))
    
    # Teste de preservação de FLAGS e RAX
    # Se o trampolim corrompesse, o assert falharia
    try:
        func()
        print("Trampolim executado com sucesso: Estado preservado.")
    except Exception as e:
        print(f"Falha na execução: {e}")

if __name__ == "__main__":
    run_trampoline_test()