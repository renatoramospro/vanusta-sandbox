import hashlib
import json
from typing import Dict, Any

# --- SIMULAÇÃO DE INFRAESTRUTURA CRIPTOGRÁFICA ---
# Na vida real, isso usaria RSA/ECDSA com chaves reais.
# Aqui, simulamos que o mapa de hashes foi assinado por um servidor confiável.
# A chave pública (VERIFICADOR) é embutida no cliente.
def simular_assinar(data: str) -> str:
    """Simula a assinatura do mapa de hashes pelo servidor (Chave Privada)."""
    return f"SIGNED_BY_SERVER_{hashlib.sha256(data.encode()).hexdigest()[:16]}"

def simular_verificar_assinatura(data: str, signature: str) -> bool:
    """Simula a verificação da assinatura pelo cliente (Chave Pública)."""
    expected_signature = f"SIGNED_BY_SERVER_{hashlib.sha256(data.encode()).hexdigest()[:16]}"
    return signature == expected_signature
# ---------------------------------------------------

# 1. Estado Inicial Seguro (Mapa de Hashes)
ASSET_ORIGINAL_CONTENT = "Este é o conteúdo original e seguro do asset de textura."
HASH_ORIGINAL = hashlib.sha256(ASSET_ORIGINAL_CONTENT.encode('utf-8')).hexdigest()

INITIAL_ASSET_MAP: Dict[str, str] = {
    "texture_main": HASH_ORIGINAL
}

# 2. Assinatura do Mapa de Hashes (Gerada no servidor)
MAP_DATA_STRING = json.dumps(INITIAL_ASSET_MAP, sort_keys=True)
MAP_SIGNATURE = simular_assinar(MAP_DATA_STRING)

# 3. Cenário de Ataque (Substituição do Mapa de Hashes)
TAMPERED_MAP: Dict[str, str] = {
    "texture_main": "HASH_MALICIOSO_INJETADO" # O atacante altera o hash esperado
}
TAMPERED_MAP_DATA_STRING = json.dumps(TAMPERED_MAP, sort_keys=True)
# O atacante não tem a chave privada, então não pode gerar uma assinatura válida para este mapa adulterado.
TAMPERED_MAP_SIGNATURE = "SIGNATURE_INVALIDA_DO_ATACANTE"

# 4. Cenário de Atualização Legítima (Live Patch)
NEW_ASSET_CONTENT = "Este é o conteúdo atualizado e legítimo do asset de textura (Patch v1.1)."
NEW_HASH = hashlib.sha256(NEW_ASSET_CONTENT.encode('utf-8')).hexdigest()
LEGITIMATE_UPDATE_MAP: Dict[str, str] = {
    "texture_main": NEW_HASH
}
LEGITIMATE_UPDATE_MAP_DATA_STRING = json.dumps(LEGITIMATE_UPDATE_MAP, sort_keys=True)
LEGITIMATE_UPDATE_SIGNATURE = simular_assinar(LEGITIMATE_UPDATE_MAP_DATA_STRING)


def verificar_integridade_runtime(asset_name: str, asset_data: bytes, current_map: Dict[str, str]) -> bool:
    """Verifica o hash do asset carregado contra o mapa de hashes atual."""
    calculated_hash = hashlib.sha256(asset_data).hexdigest()
    return calculated_hash == current_map.get(asset_name)

def main():
    print("=====================================================")
    print("  VERIFICAÇÃO DE INTEGRIDADE COM ASSINATURA DIGITAL")
    print("=====================================================")

    # --- TESTE 1: Integridade do Asset (Usando Mapa Válido) ---
    print("\n[T1] Teste de Integridade do Asset Original (Mapa Válido)")
    is_asset_ok = verificar_integridade_runtime("texture_main", ASSET_ORIGINAL_CONTENT.encode('utf-8'), INITIAL_ASSET_MAP)
    print(f"  -> Asset OK? {is_asset_ok}")

    # --- TESTE 2: Ataque de Substituição do Mapa de Hashes ---
    print("\n[T2] Teste de Ataque: Substituição do Mapa de Hashes (Sem Assinatura Válida)")
    # O cliente primeiro verifica a assinatura do mapa antes de usá-lo
    map_is_valid = simular_verificar_assinatura(TAMPERED_MAP_DATA_STRING, TAMPERED_MAP_SIGNATURE)
    print(f"  -> Mapa Adulterado é Válido? {map_is_valid}")
    # Se o mapa não for válido, o sistema NUNCA deve confiar nos hashes contidos nele.
    if not map_is_valid:
        print("  -> [SUCESSO DE SEGURANÇA] Ataque de substituição de mapa detectado e bloqueado.")
    else:
        print("  -> [FALHA DE SEGURANÇA] Mapa adulterado aceito.")

    # --- TESTE 3: Atualização Legítima (Live Patch) ---
    print("\n[T3] Teste de Atualização Legítima (Patch V1.1)")
    # O cliente recebe o novo mapa e verifica sua assinatura antes de aplicar
    update_is_valid = simular_verificar_assinatura(LEGITIMATE_UPDATE_MAP_DATA_STRING, LEGITIMATE_UPDATE_SIGNATURE)
    print(f"  -> Mapa de Atualização é Válido? {update_is_valid}")

    if update_is_valid:
        # Aplica a atualização segura
        current_map_updated = LEGITIMATE_UPDATE_MAP
        print("  -> Mapa atualizado com sucesso. Verificando novo asset...")
        # Verifica o novo asset contra o novo mapa
        is_asset_patch_ok = verificar_integridade_runtime("texture_main", NEW_ASSET_CONTENT.encode('utf-8'), current_map_updated)
        print(f"  -> Asset Patch OK? {is_asset_patch_ok}")
    else:
        print("  -> [FALHA DE SEGURANÇA] Atualização não autorizada bloqueada.")

    print("\n=====================================================")

if __name__ == "__main__":
    main()