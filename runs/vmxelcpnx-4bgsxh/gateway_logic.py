# Simulação conceitual da lógica de validação
class SCADAState:
    def __init__(self):
        # Estado inicial seguro: Intertravamento Ativo
        self.interlock_active = True
        self.valve_position = "CLOSED"

    def check_state(self, command_type, target_state):
        # Regra de segurança: Não permitir desativação de intertravamento
        if command_type == "DISABLE_INTERLOCK" and self.interlock_active:
            print(f"VALIDAÇÃO DE ESTADO FALHOU: Tentativa de desativar intertravamento ativo.")
            return False
        # Regra de processo: A válvula só pode abrir se o intertravamento estiver ativo
        if command_type == "OPEN_VALVE" and not self.interlock_active:
            print(f"VALIDAÇÃO DE ESTADO FALHOU: Intertravamento inativo, válvula não pode abrir.")
            return False
        return True

def process_command(command, state_manager):
    # 1. Análise Semântica (Simulada: assume formato correto)
    if "INVALID_FORMAT" in command:
        print("VALIDAÇÃO SEMÂNTICA FALHOU: Formato incorreto.")
        return False
    
    # 2. Verificação de Estado
    cmd_type = command.split(":")[0]
    target = command.split(":")[1]
    if not state_manager.check_state(cmd_type, target):
        return False
        
    # 3. Assinatura (Simulada: assume sucesso se não for um ataque conhecido)
    if "NO_SIGNATURE" in command:
        print("VALIDAÇÃO DE ASSINATURA FALHOU: Comando não assinado.")
        return False
        
    print(f"SUCESSO: Comando '{command}' validado e liberado.")
    return True

# --- Testes ---
state = SCADAState()

# Caso 1: Comando Válido (Sucesso)
process_command("OPEN_VALVE:OPEN", state)

# Caso 2: Ataque de Injeção (Falha de Estado) - Contraexemplo
print("\n--- Testando Contraexemplo (Injeção de Estado) ---")
process_command("DISABLE_INTERLOCK:FALSE", state)

# Caso 3: Ataque de Injeção (Falha de Assinatura)
print("\n--- Testando Ataque de Assinatura ---")
process_command("OPEN_VALVE:OPEN_VALVE_NO_SIGNATURE", state)