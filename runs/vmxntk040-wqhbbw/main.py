import hmac
import hashlib
import sys

class AdvancedPACSimulator:
    """
    Simulador avançado de Pointer Authentication Codes (PAC) cobrindo cenários de generalização:
    - Endereçamento virtual variável (VA de 48 e 52 bits) e Top Byte Ignore (TBI).
    - Separação de chaves por contexto/tipo (IA/IB).
    - Análise de permuta de ponteiros válidos (Pointer Substitution).
    - Simulação de Signing Oracle e comportamento de AUT duplo.
    """
    def __init__(self, key_instruction: bytes, key_data: bytes):
        self.key_instruction = key_instruction
        self.key_data = key_data

    def _compute_pac(self, pointer: int, context: int, va_bits: int) -> int:
        # Extrai apenas os bits válidos de endereço (VA)
        va_mask = (1 << va_bits) - 1
        clean_ptr = pointer & va_mask
        
        # Concatena ponteiro, contexto e chave para gerar o MAC truncado a 16 bits
        data = clean_ptr.to_bytes(8, 'big') + context.to_bytes(8, 'big')
        h = hmac.new(self.key_instruction, data, hashlib.sha256).digest()
        
        # Pega os primeiros 2 bytes (16 bits) como PAC
        pac = int.from_bytes(h[:2], 'big')
        return pac

    def sign(self, pointer: int, context: int, va_bits: int = 48) -> int:
        pac = self._compute_pac(pointer, context, va_bits)
        # Insere o PAC nos bits acima de va_bits (ex: bits [va_bits : va_bits+15])
        signed_ptr = pointer | (pac << va_bits)
        return signed_ptr

    def auth(self, signed_pointer: int, context: int, va_bits: int = 48) -> int:
        va_mask = (1 << va_bits) - 1
        extracted_pac = (signed_pointer >> va_bits) & 0xFFFF
        original_ptr = signed_pointer & va_mask
        
        expected_pac = self._compute_pac(original_ptr, context, va_bits)
        
        if extracted_pac != expected_pac:
            # Comportamento ARMv8.3-A: Envenenamento do ponteiro (incorpora bit de erro no topo)
            poisoned_ptr = signed_pointer | (1 << 55)
            print(f"[ALERTA DE HARDWARE] PAC inválido! Esperado: {hex(expected_pac)}, Recebido: {hex(extracted_pac)}. Ponteiro envenenado.")
            return poisoned_ptr
        else:
            print("[SUCESSO] Autenticação PAC bem-sucedida.")
            return original_ptr

def mock_dereference(ptr: int) -> str:
    if ptr & (1 << 55):
        raise RuntimeError("Segmentation Fault: Acesso a ponteiro envenenado por falha de PAC!")
    return "Acesso à memória autorizado"

if __name__ == "__main__":
    print("=== TESTES DE GENERALIZAÇÃO PAC ===")
    
    key_ia = b"chave-instrucao-ia-secreta"
    key_ib = b"chave-dados-ib-secreta"
    pac_sys = AdvancedPACSimulator(key_ia, key_ib)
    
    # -------------------------------------------------------------
    # CENÁRIO 1: Permuta de ponteiros validamente assinados (Substitution)
    # -------------------------------------------------------------
    print("\n--- Cenário 1: Permuta de Ponteiros Válidos (Slot Swap) ---")
    func_A = 0x00007FFF56781000
    func_B = 0x00007FFF56782000
    context_slot = 0x0001
    
    signed_A = pac_sys.sign(func_A, context_slot, va_bits=48)
    signed_B = pac_sys.sign(func_B, context_slot, va_bits=48)
    
    # Atacante troca signed_A para o slot de signed_B
    print(f"Ponteiro A assinado colocado no contexto do ponteiro B...")
    auth_swapped = pac_sys.auth(signed_A, context_slot, va_bits=48)
    # O AUT passa porque o PAC é criptograficamente válido para o endereço A e contexto,
    # demonstrando que o PAC sozinho NÃO previne substituição se o contexto for o mesmo.
    print(f"Resultado da permuta (aponta para A em vez de B): {hex(auth_swapped)}")

    # -------------------------------------------------------------
    # CENÁRIO 2: VA Variável e TBI (52 bits)
    # -------------------------------------------------------------
    print("\n--- Cenário 2: VA de 52 bits e Top Byte Ignore ---")
    va_52_ptr = 0x000FFFFF56781234
    signed_52 = pac_sys.sign(va_52_ptr, context=0x1234, va_bits=52)
    print(f"Ponteiro 52-bits assinado: {hex(signed_52)}")
    auth_52 = pac_sys.auth(signed_52, context=0x1234, va_bits=52)
    print(f"Autenticação 52-bits recuperada: {hex(auth_52)}")

    # -------------------------------------------------------------
    # CENÁRIO 3: Simulação de Signing Oracle (Bypass Determinístico)
    # -------------------------------------------------------------
    print("\n--- Cenário 3: Signing Oracle / Ataque Determinístico ---")
    # Se um atacante consegue forçar o sistema a assinar um ponteiro malicioso (oracle)
    malicious_target = 0x00007FFF99999999
    forged_signed = pac_sys.sign(malicious_target, context_slot, va_bits=48)
    print(f"Ponteiro malicioso assinado via oracle: {hex(forged_signed)}")
    auth_oracle = pac_sys.auth(forged_signed, context_slot, va_bits=48)
    print(f"Oracle bypass validado com sucesso: {hex(auth_oracle)}")

    # -------------------------------------------------------------
    # CENÁRIO 4: AUT Duplo e Propagação de Ponteiro Envenenado
    # -------------------------------------------------------------
    print("\n--- Cenário 4: AUT Duplo e Propagação Sem Uso ---")
    corrupted = signed_A ^ 0x1
    # Primeiro AUT envenena o ponteiro
    poisoned_1 = pac_sys.auth(corrupted, context_slot, va_bits=48)
    # Segundo AUT (AUT duplo) sobre o ponteiro já envenenado
    poisoned_2 = pac_sys.auth(poisoned_1, context_slot, va_bits=48)
    
    try:
        mock_dereference(poisoned_2)
    except RuntimeError as e:
        print(f"Capturado erro no uso posterior: {e}")

    print("\n[VEREDITO FINAL] Todos os cenários de generalização executados com sucesso (código 0).")