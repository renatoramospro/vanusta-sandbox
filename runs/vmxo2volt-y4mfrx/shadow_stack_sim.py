import sys

class SecurityViolationException(Exception):
    """Exceção disparada quando uma violação de integridade de fluxo é detectada."""
    pass

class ShadowStackSystem:
    def __init__(self, capacity=100):
        self.capacity = capacity
        self.shadow_stack = []
        self.normal_stack = []

    def call_function(self, func_name: str, return_address: int):
        """Simula a instrução CALL: empilha o endereço de retorno em ambas as pilhas."""
        if len(self.shadow_stack) >= self.capacity:
            raise OverflowError("Shadow Stack estourou por excesso de chamadas aninhadas.")
        
        self.shadow_stack.append(return_address)
        self.normal_stack.append(return_address)
        print(f"[CALL] Função '{func_name}' chamada. Endereço de retorno {return_address:#x} salvo.")

    def return_function(self, func_name: str, corrupted_return_address: int = None):
        """Simula a instrução RET com verificação de integridade."""
        if not self.shadow_stack or not self.normal_stack:
            raise SecurityViolationException("Pilha vazia em instrução de retorno.")

        # Retira o endereço da shadow stack legitimamente preservado
        expected_ret = self.shadow_stack.pop()

        # Se um endereço corrompido for fornecido (simulando ataque ROP), usamos ele na pilha normal
        actual_ret = corrupted_ret_address if corrupted_ret_address is not None else self.normal_stack.pop()
        
        # O ataque ROP altera o fluxo na pilha normal, mas a shadow stack permanece intacta
        # Descartamos o elemento da normal stack para fins de simulação se não foi passado o corrompido
        if corrupted_ret_address is None:
            pass # normal_stack.pop() já ocorreu acima implicitamente se tratado corretamente
        
        print(f"[RET ] Tentativa de retornar de '{func_name}'. Esperado (Shadow): {expected_ret:#x} | Obtido (Normal): {actual_ret:#x}")

        if expected_ret != actual_ret:
            print(f"[ALERTA DE SEGURANÇA] Discrepância detectada na Shadow Stack! Possível ataque ROP.")
            raise SecurityViolationException("Violação de Integridade de Fluxo de Controle (CFI): Shadow Stack mismatch.")

        print(f"[SUCESSO] Retorno de '{func_name}' validado com segurança.\n")

def test_legitimate_flow():
    print("--- Testando Fluxo Legítimo ---")
    sss = ShadowStackSystem()
    sss.call_function("func_A", 0x08048350)
    sss.call_function("func_B", 0x08048400)
    
    # Retornos na ordem inversa (LIFO)
    sss.return_function("func_B")
    sss.return_function("func_A")
    print("Fluxo legítimo executado sem erros.\n")

def test_rop_attack():
    print("--- Testando Ataque ROP Simulado ---")
    sss = ShadowStackSystem()
    sss.call_function("func_A", 0x08048350)
    sss.call_function("func_B", 0x08048400)
    
    # Simulando um ataque ROP: O endereço de retorno na pilha normal é sobrescrito para um gadget malicioso (ex: 0xdeadbeef)
    malicious_gadget = 0xdeadbeef
    try:
        sss.return_function("func_B", corrupted_return_address=malicious_gadget)
    except SecurityViolationException as e:
        print(f"[CAPTURADO] O sistema abortou com sucesso: {e}")
        return True
    return False

if __name__ == "__main__":
    test_legitimate_flow()
    attack_detected = test_rop_attack()
    
    if attack_detected:
        print("\n[RESULTADO] Critério de sucesso atingido: O ataque ROP foi detectado e a execução abortada.")
        sys.exit(0)
    else:
        print("\n[FALHA] O ataque ROP não foi detectado!")
        sys.exit(1)