import struct

class StackFrame:
    def __init__(self):
        # Simulação de pilha: [Buffer(8 bytes)][Canary(4 bytes)][ReturnAddr(4 bytes)]
        self.buffer = bytearray(8)
        self.canary = 0xDEADBEEF
        self.return_addr = 0x400500
        
    def check_canary(self):
        # Simulação da verificação de integridade
        return self.canary == 0xDEADBEEF

    def overflow_attack(self, payload):
        # O atacante tenta sobrescrever o buffer e o canary
        # Payload: 8 bytes de lixo + 4 bytes de novo canary + 4 bytes de novo endereço
        if len(payload) > 8:
            # Simula a escrita na memória
            self.buffer = payload[:8]
            # O atacante tenta sobrescrever o canary (bytes 8-11)
            self.canary = struct.unpack('<I', payload[8:12])[0]
            
def test_canary_protection():
    frame = StackFrame()
    
    # Ataque: sobrescreve o buffer e tenta corromper o canary
    malicious_payload = b"A" * 8 + struct.pack('<I', 0xCAFEBABE) + struct.pack('<I', 0x12345678)
    
    print(f"Canary original: {hex(0xDEADBEEF)}")
    frame.overflow_attack(malicious_payload)
    print(f"Canary após ataque: {hex(frame.canary)}")
    
    if not frame.check_canary():
        print("ALERTA DE SEGURANÇA: Canary violado! Bloqueando execução.")
    else:
        print("Integridade mantida.")

if __name__ == "__main__":
    test_canary_protection()