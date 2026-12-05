import hmac
import hashlib
import json
import os

# Chave secreta do servidor (em produção, deve ser gerenciada por um KMS)
SECRET_KEY = b"super_secret_vanusta_key_123"

def generate_integrity_tag(data: dict, key: bytes) -> str:
    """Gera o HMAC dos dados serializados."""
    # Serializa os dados de forma determinística (ordem das chaves)
    data_string = json.dumps(data, sort_keys=True).encode('utf-8')
    # Calcula o HMAC-SHA256
    tag = hmac.new(key, data_string, hashlib.sha256).hexdigest()
    return tag

def validate_integrity(data: dict, provided_tag: str, key: bytes) -> bool:
    """Valida se o tag fornecido corresponde ao tag calculado a partir dos dados."""
    expected_tag = generate_integrity_tag(data, key)
    # Usar compare_digest para prevenir ataques de tempo (timing attacks)
    return hmac.compare_digest(expected_tag, provided_tag)

# --- Cenário de Teste ---

# 1. Estado Original do Jogador
player_data_original = {
    "level": 10,
    "xp": 5000,
    "items": ["sword", "shield"]
}

# 2. Geração do Tag Válido
valid_tag = generate_integrity_tag(player_data_original, SECRET_KEY)
print(f"--- Teste 1: Dados Válidos ---")
print(f"Dados Originais: {player_data_original}")
print(f"Tag Válida Gerada: {valid_tag}")

# 3. Teste de Sucesso (Dados + Tag Válida)
is_valid_1 = validate_integrity(player_data_original, valid_tag, SECRET_KEY)
print(f"Validação com dados corretos: {'SUCESSO' if is_valid_1 else 'FALHA'}")

# 4. Teste de Mutação (Alteração de 1% dos dados)
# Alteramos apenas o XP (um campo)
player_data_mutated = player_data_original.copy()
player_data_mutated["xp"] = 5001  # Alteração mínima
print(f"\n--- Teste 2: Dados Mutados (1% alteração) ---")
print(f"Dados Mutados: {player_data_mutated}")

# Tentativa de validação com o TAG ORIGINAL (o atacante não sabe a nova tag)
is_valid_2 = validate_integrity(player_data_mutated, valid_tag, SECRET_KEY)
print(f"Validação com dados mutados e TAG ANTIGA: {'SUCESSO' if is_valid_2 else 'REJEIÇÃO (Esperado)'}")

# 5. Ataque de Força Bruta/Manipulação (Tentativa de forjar um novo tag)
# O atacante não tem a SECRET_KEY, então qualquer tag forjada será inválida.
forged_tag = "a" * 64 # Tag aleatória
print(f"\n--- Teste 3: Tag Forjada ---")
is_valid_3 = validate_integrity(player_data_mutated, forged_tag, SECRET_KEY)
print(f"Validação com dados mutados e TAG FORJADA: {'SUCESSO' if is_valid_3 else 'REJEIÇÃO (Esperado)'}")

# Verificação do Critério de Sucesso: A alteração (Teste 2) deve resultar em rejeição (False).
assert not is_valid_2, "O sistema falhou em rejeitar dados alterados."
print("\n✅ Critério de Sucesso Atingido: Alteração de dados resulta em rejeição (100% de taxa de sucesso).")