import hashlib
import json

# Dados de perfil críticos (simulados)
PERFIL_VALIDO_DATA = {
    "player_id": "user_123",
    "creation_date": "2023-01-15",
    "initial_mmr": 1500,
    "match_count": 50
}

# 1. Geração do hash de integridade (simula o servidor gerando o token)
def generate_integrity_hash(profile_data):
    # Ordena chaves para garantir hash determinístico
    serialized_data = json.dumps(profile_data, sort_keys=True).encode('utf-8')
    return hashlib.sha256(serialized_data).hexdigest()

# 2. Simulação de recebimento do perfil com seu hash
VALID_PROFILE = PERFIL_VALIDO_DATA.copy()
VALID_PROFILE['integrity_hash'] = generate_integrity_hash(PERFIL_VALIDO_DATA)

# 3. Simulação de um ataque (manipulação de um campo)
ATTACK_PROFILE = PERFIL_VALIDO_DATA.copy()
ATTACK_PROFILE['initial_mmr'] = 9999  # Inflação maliciosa
ATTACK_PROFILE['integrity_hash'] = VALID_PROFILE['integrity_hash'] # O atacante tenta manter o hash antigo

# 4. Função de validação no serviço de matchmaking
def validate_profile(profile):
    # Recalcula o hash com os dados recebidos
    calculated_hash = generate_integrity_hash(profile)
    # Compara o hash calculado com o hash fornecido no perfil
    return calculated_hash == profile.get('integrity_hash')

# Teste 1: Perfil Válido
is_valid = validate_profile(VALID_PROFILE)
print(f"Teste Válido: Integridade OK? {is_valid}")

# Teste 2: Perfil Falsificado (MMR alterado, mas hash não atualizado)
is_attack_valid = validate_profile(ATTACK_PROFILE)
print(f"Teste Ataque: Integridade OK? {is_attack_valid}")

# Verificação do resultado esperado
assert is_valid == True
assert is_attack_valid == False