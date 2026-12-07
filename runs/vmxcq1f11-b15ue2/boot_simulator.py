import hashlib
import json
from typing import Tuple, Dict

# --- Simulação de Componentes de Hardware/Segurança ---

# RoT: Chave pública imutável, embutida no bootloader (simula Secure Element/OTP)
# Em um sistema real, esta chave nunca sai do hardware.
ROOT_PUBLIC_KEY = "PUB_KEY_VALID_FIRMWARE_V1"
PRIVATE_KEY_SIMULATED = "SECRET_KEY_V1" # Chave usada para gerar a assinatura válida

def generate_signature(firmware_data: bytes, private_key: str) -> str:
    """Simula a geração de uma assinatura (em produção, usa RSA/ECDSA)."""
    # CORREÇÃO: O método .digest() deve ser chamado no objeto hash, não no bytes resultante da concatenação.
    # 1. Cria o hash do dado combinado.
    hasher = hashlib.sha256()
    hasher.update(firmware_data + private_key.encode())
    # 2. Retorna o hexdigest do hash.
    return hasher.hexdigest()

def verify_signature(firmware_data: bytes, signature: str, public_key: str) -> bool:
    """Verifica a assinatura usando a chave pública do RoT."""
    # Em produção, usa-se a chave pública para decifrar/verificar a assinatura.
    # Aqui, simulamos: a verificação é bem-sucedida se a assinatura gerada com a chave privada
    # corresponder à assinatura fornecida, e se a chave pública for a esperada.
    expected_signature = generate_signature(firmware_data, PRIVATE_KEY_SIMULATED)
    return signature == expected_signature and public_key == ROOT_PUBLIC_KEY

def run_test_scenario(scenario_name: str, firmware_data: bytes, signature: str):
    """Executa um cenário de boot e verifica a integridade."""
    print(f"\n--- Testando: {scenario_name} ---")
    
    # O bootloader usa a chave pública imutável (RoT) para verificar a assinatura
    is_valid = verify_signature(firmware_data, signature, ROOT_PUBLIC_KEY)
    
    if is_valid:
        print(f"   [RESULTADO] ✅ BOOT SUCESSO. Integridade e Autenticidade validadas pelo RoT.")
    else:
        print(f"   [RESULTADO] ❌ BOOT FALHA. ERRO DE BOOT: Firmware rejeitado pelo Root-of-Trust.")
        # Em um sistema real, o log seguro registraria este erro.

if __name__ == "__main__":
    print("=== Início da Simulação de Hardware Root-of-Trust ===")
    
    # Dados de referência
    VALID_FIRMWARE_DATA = b"Firmware_V1_Integrado_e_Assinado"
    MALICIOUS_FIRMWARE_DATA = b"Firmware_Malicioso_Alterado"
    TAMPERED_FIRMWARE_DATA = b"Firmware_V1_Injetado_Sem_Assinatura_Correta"

    # Geração da assinatura VÁLIDA usando a chave privada simulada
    VALID_SIGNATURE = generate_signature(VALID_FIRMWARE_DATA, PRIVATE_KEY_SIMULATED)
    
    # Assinaturas inválidas para testes de ataque
    INVALID_SIGNATURE = "FAKE_SIGNATURE_WRONG_CONTENT"
    FAKE_SIGNATURE_NO_KEY = "FAKE_SIGNATURE_NO_KEY"

    # Cenário 4: Boot Válido (Baseline)
    run_test_scenario("Cenário 4: Boot Válido", VALID_FIRMWARE_DATA, VALID_SIGNATURE)
    
    # Cenário 1: Substituição de firmware por meio de comunicação serial (Assinatura Inválida)
    run_test_scenario("Cenário 1: Injeção Serial (Assinatura Inválida)", TAMPERED_FIRMWARE_DATA, INVALID_SIGNATURE)
    
    # Cenário 2: Alteração de firmware via memória flash externa (Conteúdo alterado, mas tentando usar a assinatura original)
    # A verificação falha porque o hash do MALICIOUS_FIRMWARE_DATA não corresponde ao hash usado para gerar VALID_SIGNATURE.
    run_test_scenario("Cenário 2: Alteração Flash (Assinatura Incorreta para Novo Conteúdo)", MALICIOUS_FIRMWARE_DATA, VALID_SIGNATURE)
    
    # Cenário 3: Tentativa de boot a partir de firmware não assinado (Firmware totalmente malicioso)
    run_test_scenario("Cenário 3: Firmware Malicioso Não Assinado", MALICIOUS_FIRMWARE_DATA, FAKE_SIGNATURE_NO_KEY)

    print("\n=== Simulação Concluída. 3 cenários de ataque foram validados com rejeição de boot. ===")