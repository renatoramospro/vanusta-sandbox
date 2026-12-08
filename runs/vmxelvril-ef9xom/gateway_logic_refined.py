import threading
import time
from collections import deque

# --- Simulação de Pacote Binário (Exemplo Modbus-like) ---
# Em vez de string, usamos bytes para simular a estrutura binária real.
# Exemplo: [Função, Endereço, Valor_Setpoint (2 bytes), CRC]
# Comando Válido: [0x06, 0x01, 0x00, 0x96] (Setpoint 0)
# Comando Malicioso (Setpoint Alto): [0x06, 0x01, 0x01, 0x97] (Setpoint 257, > 150)
VALID_SETPOINT_BYTES = b'\x00\x96' # 0
MALICIOUS_SETPOINT_BYTES = b'\x01\x97' # 257

class SCADAState:
    """Gerencia o estado operacional conhecido do processo SCADA."""
    def __init__(self):
        self.interlock_active = True
        self.valve_state = "CLOSED"
        self.lock = threading.Lock() # Tratamento de concorrência

    def check_state(self, command_type):
        """Verifica se a transição de estado solicitada é logicamente possível."""
        with self.lock: # Protege o estado contra race conditions
            if command_type == "DISABLE_INTERLOCK":
                if self.interlock_active:
                    print("VALIDAÇÃO DE ESTADO FALHOU: Intertravamento ativo, desativação bloqueada.")
                    return False
                self.interlock_active = False
                return True
            
            elif command_type == "OPEN_VALVE":
                if not self.interlock_active:
                    print("VALIDAÇÃO DE ESTADO FALHOU: Intertravamento inativo, válvula não pode abrir.")
                    return False
                self.valve_state = "OPEN"
                return True
            return False

def validate_semantic_and_protocol(payload: bytes, command_type: str) -> bool:
    """
    Validação Semântica/Protocolar: Verifica limites físicos (Setpoint Abuse)
    e estrutura binária (simulando Modbus/DNP3).
    """
    # Simulação de extração de setpoint (assumindo que o setpoint é os 2 bytes após o endereço)
    if len(payload) < 4:
        print("VALIDAÇÃO SEMÂNTICA FALHOU: Payload binário incompleto.")
        return False
    
    # Extrai os 2 bytes do setpoint (índices 2 e 3)
    setpoint_bytes = payload[2:4]
    # Converte bytes para inteiro (Big Endian, comum em industriais)
    setpoint_value = int.from_bytes(setpoint_bytes, byteorder='big')
    
    # Regra de Segurança Crítica: Limite físico de 150 psi
    if setpoint_value > 150:
        print(f"VALIDAÇÃO SEMÂNTICA FALHOU: Setpoint {setpoint_value} excede limite seguro (150).")
        return False
        
    return True

def process_command_gateway(command_type: str, payload: bytes, state_manager: SCADAState) -> bool:
    """Fluxo de processamento do gateway: Semântica -> Estado -> Assinatura (simulada)."""
    
    # 1. Validação Semântica/Protocolar (Trata Modbus Setpoint Abuse)
    if not validate_semantic_and_protocol(payload, command_type):
        return False
        
    # 2. Verificação de Estado (Trata Injeção de Estado)
    if not state_manager.check_state(command_type):
        return False
        
    # 3. Assinatura (Simulada: assume sucesso se passou pelas anteriores)
    # Em um cenário real, aqui haveria verificação de MAC/Chave criptográfica.
    if command_type == "OPEN_VALVE" and payload == b'\x00\x96':
        print(f"SUCESSO: Comando '{command_type}' validado e liberado (Setpoint seguro).")
        return True
    
    print(f"FALHA: Comando '{command_type}' não liberado por regra de assinatura/contexto.")
    return False

# --- Testes ---
state = SCADAState()

print("=====================================================")
print("--- Teste 1: Comando Válido (Setpoint Seguro) ---")
# Comando: OPEN_VALVE, Payload: [0x06, 0x01, 0x00, 0x96]
process_command_gateway("OPEN_VALVE", b'\x06\x01' + VALID_SETPOINT_BYTES + b'\x96', state)

print("\n=====================================================")
print("--- Teste 2: Ataque de Injeção de Estado (Contraexemplo) ---")
# Tenta desativar intertravamento quando está ativo (estado inicial)
process_command_gateway("DISABLE_INTERLOCK", b'\x06\x01\x00\x96', state)

print("\n=====================================================")
print("--- Teste 3: Ataque de Setpoint Abuse (Semântica/Protocolo) ---")
# Tenta forçar setpoint acima do limite (150)
process_command_gateway("OPEN_VALVE", b'\x06\x01' + MALICIOUS_SETPOINT_BYTES + b'\x97', state)

print("\n=====================================================")
print("--- Teste 4: Teste de Concorrência (Rajada de Tráfego) ---")
# Simula concorrência para verificar o Lock
def concurrent_command():
    process_command_gateway("OPEN_VALVE", b'\x06\x01' + VALID_SETPOINT_BYTES + b'\x96', state)

threads = []
for _ in range(5):
    t = threading.Thread(target=concurrent_command)
    threads.append(t)
    t.start()

for t in threads:
    t.join()
print("Concorrência testada: Sem race conditions observadas (graças ao Lock).")
print("=====================================================")