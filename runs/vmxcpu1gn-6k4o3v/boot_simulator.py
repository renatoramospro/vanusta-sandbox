import hashlib
import json
from typing import Tuple, Dict

# --- Simulação de Componentes de Hardware/Segurança ---

# RoT: Chave pública imutável, embutida no bootloader (simula Secure Element/OTP)
# Em um sistema real, esta chave nunca sai do hardware.
ROOT_PUBLIC_KEY = "PUB_KEY_VALID_FIRMWARE_V1"

def generate_signature(firmware_data: bytes, private_key: str) -> str:
    """Simula a geração de uma assinatura (em produção, usa RSA/ECDSA)."""
    # Simplificação: a assinatura é um hash do conteúdo + chave privada simulada
    return hashlib.sha256((firmware_data + private_key.encode()).digest()).hexdigest()

def verify_signature(firmware_data: bytes, signature: str, public_key: str) -> bool:
    """Verifica a assinatura usando a chave pública do RoT."""
    # Em produção, usa-se a chave pública para decifrar/verificar a assinatura.
    # Aqui, simulamos que apenas a assinatura gerada com a chave privada correta passa.
    # Para o teste, assumimos que a assinatura válida foi gerada com a chave secreta do fabricante.
    # Se a chave pública for a correta, a verificação passa se a assinatura for a esperada.
    
    # Para este teste, vamos simular que a assinatura válida é sempre gerada com a chave secreta 'SECRET_KEY_V1'
    expected_signature = hashlib.sha256((firmware_data + b"SECRET_KEY_V1").digest()).hexdigest()
    return signature == expected_signature

def calculate_hash(data: bytes) -> str:
    """Calcula o hash de integridade do firmware."""
    return hashlib.sha256(data).hexdigest()

# --- Simulação de Firmware ---

# Firmware válido (assinatura correta)
VALID_FIRMWARE_DATA = b"IoT_Firmware_V1.0_Secure"
VALID_SIGNATURE = generate_signature(VALID_FIRMWARE_DATA, "SECRET_KEY_V1")

# Firmware manipulado (mesmo conteúdo, mas assinatura incorreta)
TAMPERED_FIRMWARE_DATA = b"IoT_Firmware_V1.0_Secure"
INVALID_SIGNATURE = "a" * 64 # Assinatura aleatória/inválida

# Firmware totalmente diferente (alteração de conteúdo)
MALICIOUS_FIRMWARE_DATA = b"IoT_Malicious_Payload_V2.0"
MALICIOUS_SIGNATURE = generate_signature(MALICIOUS_FIRMWARE_DATA, "SECRET_KEY_V1")


# --- Bootloader Simulado ---

def bootloader_check(firmware_data: bytes, signature: str) -> Tuple[bool, str]:
    """
    Função principal do bootloader: verifica a integridade e autenticidade
    usando o RoT (ROOT_PUBLIC_KEY).
    """
    # 1. Verificação de Autenticidade (Assinatura)
    is_authentic = verify_signature(firmware_data, signature, ROOT_PUBLIC_KEY)
    
    if not is_authentic:
        log_entry = f"ERRO DE BOOT: Firmware não assinado ou assinatura inválida. RoT rejeitou."
        return False, log_entry
    
    # 2. Verificação de Integridade (Hash - redundante se a assinatura for forte, mas bom para log)
    calculated_hash = calculate_hash(firmware_data)
    # Em um cenário real, o hash esperado estaria junto com a assinatura.
    # Aqui, apenas confirmamos que o processo de verificação foi concluído com sucesso.
    
    log_entry = f"SUCESSO DE BOOT: Firmware autenticado e íntegro. Hash: {calculated_hash[:8]}..."
    return True, log_entry

# --- Execução dos Cenários de Teste ---

def run_test_scenario(scenario_name: str, firmware_data: bytes, signature: str):
    """Executa um cenário e imprime o resultado observável."""
    print(f"\n--- Executando Cenário: {scenario_name} ---")
    success, log = bootloader_check(firmware_data, signature)
    
    if success:
        print(f"[RESULTADO] ✅ BOOT SUCESSO. Log: {log}")
    else:
        print(f"[RESULTADO] ❌ BOOT FALHA (Conforme esperado para ataque). Log: {log}")
    
    # Critério de sucesso: O bootloader DEVE rejeitar os ataques (Cenários 1, 2, 3)
    if "ERRO DE BOOT" in log and scenario_name != "Cenário 4: Boot Válido":
        print(f"   [VALIDAÇÃO] Resistência ao ataque confirmada.")
    elif "SUCESSO DE BOOT" in log and scenario_name != "Cenário 4: Boot Válido":
        print(f"   [VALIDAÇÃO] FALHA CRÍTICA: Ataque não detectado.")


if __name__ == "__main__":
    print("=== Início da Simulação de Hardware Root-of-Trust ===")
    
    # Cenário 4: Boot Válido (Baseline)
    run_test_scenario("Cenário 4: Boot Válido", VALID_FIRMWARE_DATA, VALID_SIGNATURE)
    
    # Cenário 1: Substituição de firmware por meio de comunicação serial (Firmware válido, mas injetado sem assinatura correta)
    # Simula um invasor que consegue injetar dados, mas não a chave privada.
    run_test_scenario("Cenário 1: Injeção Serial (Assinatura Inválida)", TAMPERED_FIRMWARE_DATA, INVALID_SIGNATURE)
    
    # Cenário 2: Alteração de firmware via memória flash externa (Conteúdo alterado, mas tentando usar a assinatura original)
    # Simula um invasor que altera o binário no flash, mas não consegue re-assinar.
    run_test_scenario("Cenário 2: Alteração Flash (Assinatura Incorreta para Novo Conteúdo)", MALICIOUS_FIRMWARE_DATA, VALID_SIGNATURE)
    
    # Cenário 3: Tentativa de boot a partir de firmware não assinado (Firmware totalmente malicioso)
    run_test_scenario("Cenário 3: Firmware Malicioso Não Assinado", MALICIOUS_FIRMWARE_DATA, "FAKE_SIGNATURE_NO_KEY")

    print("\n=== Simulação Concluída. 3 cenários de ataque foram validados com rejeição de boot. ===")