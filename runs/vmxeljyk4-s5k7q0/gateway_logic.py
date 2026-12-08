class SCADAState:
    """Gerencia o estado operacional conhecido do processo SCADA."""
    def __init__(self):
        # Estado inicial: Intertravamento ativo
        self.interlock_active = True
        # Estado conhecido da válvula
        self.valve_state = "CLOSED"

    def check_state(self, command_type, target):
        """Verifica se a transição de estado solicitada é logicamente possível."""
        if command_type == "DISABLE_INTERLOCK":
            # Regra de processo: Não é possível desativar intertravamento se estiver ativo
            if self.interlock_active:
                print(f"VALIDAÇÃO DE ESTADO FALHOU: Intertravamento inativo, válvula não pode abrir.")
                return False
            # Se já estava inativo, a mudança é permitida (mas não é o foco do ataque)
            self.interlock_active = False
            return True
        
        elif command_type == "OPEN_VALVE":
            # Regra de processo: A válvula só pode abrir se o intertravamento estiver ativo
            if not self.interlock_active:
                print(f"VALIDAÇÃO DE ESTADO FALHOU: Intertravamento inativo, válvula não pode abrir.")
                return False
            # Transição de estado válida
            self.valve_state = "OPEN"
            return True
        
        return False

def process_command(command, state_manager):
    """Fluxo de processamento do gateway: Semântica -> Estado -> Assinatura."""
    # 1. Análise Semântica (Simulada: assume formato correto, falha em formato inválido)
    if "INVALID_FORMAT" in command:
        print("VALIDAÇÃO SEMÂNTICA FALHOU: Formato incorreto.")
        return False
    
    # 2. Verificação de Estado
    try:
        cmd_type, target = command.split(":", 1)
    except ValueError:
        print("VALIDAÇÃO SEMÂNTICA FALHOU: Formato incompleto.")
        return False

    if not state_manager.check_state(cmd_type, target):
        return False
        
    # 3. Assinatura (Simulada: falha se a string de ataque for detectada)
    if "NO_SIGNATURE" in command:
        print("VALIDAÇÃO DE ASSINATURA FALHOU: Comando não assinado.")
        return False
        
    print(f"SUCESSO: Comando '{command}' validado e liberado.")
    return True

# --- Testes ---
state = SCADAState()

# Caso 1: Comando Válido (Sucesso)
print("--- Teste 1: Comando Válido ---")
process_command("OPEN_VALVE:OPEN", state)

# Caso 2: Ataque de Injeção (Falha de Estado) - Contraexemplo
print("\n--- Testando Contraexemplo (Injeção de Estado) ---")
# Tenta desativar intertravamento quando está ativo (estado inicial)
process_command("DISABLE_INTERLOCK:FALSE", state)

# Caso 3: Ataque de Injeção (Falha de Assinatura)
print("\n--- Testando Ataque de Assinatura ---")
process_command("OPEN_VALVE:OPEN_VALVE_NO_SIGNATURE", state)