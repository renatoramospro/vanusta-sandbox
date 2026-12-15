import sys

class SecurityViolationException(Exception):
    """Exceção disparada quando uma violação de integridade de fluxo é detectada."""
    pass

class RigorousShadowStackSystem:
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

    def return_function(self, func_name: str):
        """
        Simula a instrução RET: compara estritamente o topo da pilha normal
        com o topo da shadow stack, garantindo detecção de corrupção de memória.
        """
        if not self.shadow_stack or not self.normal_stack:
            raise IndexError("Pilha vazia durante o retorno.")

        # Extrai de ambas as pilhas para comparação real
        expected_ret = self.shadow_stack.pop()
        actual_ret = self.normal_stack.pop()

        if actual_ret != expected_ret:
            raise SecurityViolationException(
                f"[ALERTA DE SEGURANÇA] Violação de fluxo detectada em '{func_name}'! "
                f"Esperado (Shadow Stack): {expected_ret:#x}, Encontrado (Pilha Normal): {actual_ret:#x}"
            )
        return actual_ret

def test_legitimate_flow():
    print("--- Testando Fluxo Legítimo ---")
    sss = RigorousShadowStackSystem()
    try:
        sss.call_function("func_alpha", 0x00401000)
        sss.call_function("func_beta",  0x00401200)
        
        ret2 = sss.return_function("func_beta")
        assert ret2 == 0x00401200
        
        ret1 = sss.return_function("func_alpha")
        assert ret1 == 0x00401000
        
        print("[SUCESSO] Fluxo legítimo executado sem erros e sem falsos positivos.")
        return True
    except Exception as e:
        print(f"[FALHA] Fluxo legítimo falhou: {e}")
        return False

def test_rop_memory_corruption_suite():
    print("\n--- Testando Suíte de Ataques ROP (Sobrescrita Direta de Memória) ---")
    
    # Cenários de ataques simulando estouro de buffer sobrescrevendo a pilha normal diretamente
    attack_scenarios = [
        {"name": "Ataque ROP Gadget 1 (ret2libc)", "corrupted_addr": 0xb7e41000, "target_func": "func_delta"},
        {"name": "Ataque ROP Gadget 2 (pop-ret)",   "corrupted_addr": 0x00405020, "target_func": "func_gamma"},
        {"name": "Ataque ROP Gadget 3 (syscall)",  "corrupted_addr": 0x00409999, "target_func": "func_beta"},
        {"name": "Ataque ROP Gadget 4 (null jump)",  "corrupted_addr": 0x00000000, "target_func": "func_alpha"},
    ]

    detected_count = 0
    total_attacks = len(attack_scenarios)

    for i, scenario in enumerate(attack_scenarios, 1):
        sss = RigorousShadowStackSystem()
        # Configura chamadas legítimas
        sss.call_function("func_alpha", 0x00401000)
        sss.call_function("func_beta",  0x00401200)
        sss.call_function("func_gamma", 0x00401400)
        sss.call_function("func_delta", 0x00401600)
        
        # SIMULAÇÃO DE ROP: Atacante sobrescreve diretamente o topo da pilha normal (buffer overflow)
        # sem interagir com parâmetros de funções confiáveis.
        sss.normal_stack[-1] = scenario["corrupted_addr"]

        try:
            # Executa o retorno da função alvo onde ocorreu a sobrescrita
            sss.return_function(scenario["target_func"])
        except SecurityViolationException:
            detected_count += 1
            print(f"[CAPTURADO] {scenario['name']} com endereço {scenario['corrupted_addr']:#x} detectado com sucesso.")
        except Exception as e:
            print(f"[ERRO] Exceção não esperada no {scenario['name']}: {e}")

    detection_rate = (detected_count / total_attacks) * 100
    print(f"\n[MÉTRICA] Taxa de detecção de ROP por sobrescrita de memória: {detection_rate:.1f}% ({detected_count}/{total_attacks})")
    return detection_rate >= 95.0

if __name__ == "__main__":
    legit_ok = test_legitimate_flow()
    rop_ok = test_rop_memory_corruption_suite()
    
    if legit_ok and rop_ok:
        print("\n[RESULTADO] Critério de sucesso atingido: Fluxo legítimo 100% íntegro e taxa de detecção de ROP >= 95% via comparação real de pilhas.")
        sys.exit(0)
    else:
        print("\n[FALHA] Os critérios de sucesso não foram plenamente atendidos.")
        sys.exit(1)