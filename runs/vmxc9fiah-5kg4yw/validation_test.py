import hashlib
import json
import pytest

# Dados de perfil críticos (simulados)
PERFIL_VALIDO_DATA = {
    "player_id": "user_123",
    "creation_date": "2023-01-15",
    "initial_mmr": 1500,
    "match_count": 50
}

# 1. Geração do hash de integridade (simula o servidor gerando o token)
def generate_integrity_hash(profile_data):
    # Garante que o hash é calculado APENAS sobre os dados críticos,
    # EXCLUINDO qualquer campo de assinatura que possa estar presente.
    data_to_hash = profile_data.copy()
    data_to_hash.pop('integrity_hash', None) # Remove se existir
    
    # Ordena chaves para garantir hash determinístico
    serialized_data = json.dumps(data_to_hash, sort_keys=True).encode('utf-8')
    return hashlib.sha256(serialized_data).hexdigest()

# 2. Simulação de recebimento do perfil com seu hash
# O hash é gerado APENAS a partir dos dados críticos (PERFIL_VALIDO_DATA)
VALID_PROFILE = PERFIL_VALIDO_DATA.copy()
VALID_PROFILE['integrity_hash'] = generate_integrity_hash(PERFIL_VALIDO_DATA)

# 3. Simulação de um ataque (manipulação de um campo)
ATTACK_PROFILE = PERFIL_VALIDO_DATA.copy()
ATTACK_PROFILE['initial_mmr'] = 9999  # Inflação maliciosa
# O atacante não consegue gerar o hash correto, então ele envia o hash antigo
ATTACK_PROFILE['integrity_hash'] = VALID_PROFILE['integrity_hash'] 

# 4. Função de validação no serviço de matchmaking
def validate_profile(profile):
    # Recalcula o hash usando APENAS os dados do perfil recebido (sem o hash)
    profile_data_for_hash = profile.copy()
    profile_data_for_hash.pop('integrity_hash', None)
    
    calculated_hash = generate_integrity_hash(profile_data_for_hash)
    
    # Compara o hash calculado com o hash fornecido no perfil
    return calculated_hash == profile.get('integrity_hash')

# Testes encapsulados para pytest
def test_profile_valid():
    """Testa a integridade de um perfil legítimo."""
    is_valid = validate_profile(VALID_PROFILE)
    assert is_valid == True

def test_profile_attack():
    """Testa a detecção de um perfil manipulado (inflacionado)."""
    is_attack_valid = validate_profile(ATTACK_PROFILE)
    assert is_attack_valid == False