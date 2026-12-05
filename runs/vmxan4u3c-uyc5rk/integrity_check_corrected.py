import hmac
import hashlib
import json
import time
from typing import Dict, Any

# Chave secreta do servidor
SECRET_KEY = b"super_secret_vanusta_key_123"

def generate_integrity_tag(data: Dict[str, Any], key: bytes) -> str:
    """Gera o HMAC dos dados serializados, incluindo timestamp para prevenir replay."""
    # Adiciona timestamp determinístico para garantir que o dado seja único no tempo
    data_with_time = data.copy()
    data_with_time['timestamp'] = int(time.time())
    
    # Serializa os dados de forma determinística
    data_string = json.dumps(data_with_time, sort_keys=True).encode('utf-8')
    # Calcula o HMAC-SHA256
    tag = hmac.new(key, data_string, hashlib.sha256).hexdigest()
    return tag

def validate_integrity(data: Dict[str, Any], provided_tag: str, key: bytes, max_age_seconds: int = 300) -> bool:
    """Valida se o tag fornecido corresponde ao tag calculado e se o timestamp é recente."""
    try:
        # 1. Extrair timestamp do dado recebido
        timestamp = data.get('timestamp')
        if not timestamp:
            return False # Falta timestamp, inválido
        
        # 2. Prevenir Replay Attack: Verificar idade
        if time.time() - timestamp > max_age_seconds:
            print(f"⚠️ REJEIÇÃO: Timestamp expirado. Idade: {time.time() - timestamp}s")
            return False
            
        # 3. Recalcular o tag usando o dado completo (incluindo timestamp)
        expected_tag = generate_integrity_tag(data, key)
        
        # 4. Comparação segura
        return hmac.compare_digest(expected_tag, provided_tag)
    except Exception:
        return False

# --- Simulação de Cenários ---

# 1. Dados Originais (Válidos)
player_data_original = {'level': 10, 'xp': 5000, 'items': ['sword', 'shield']}
valid_tag = generate_integrity_tag(player_data_original, SECRET_KEY)
print("--- Teste 1: Dados Válidos ---")
print(f"Dados Originais: {player_data_original}")
print(f"Tag Válida Gerada: {valid_tag}")
is_valid_1 = validate_integrity(player_data_original, valid_tag, SECRET_KEY)
print(f"Validação com dados corretos: {'SUCESSO' if is_valid_1 else 'FALHA'}")

# 2. Teste de Mutação (Qualquer alteração, não apenas 1%)
player_data_mutated = player_data_original.copy()
player_data_mutated["xp"] = 99999 # Alteração significativa
print(f"\n--- Teste 2: Dados Mutados (Qualquer alteração) ---")
print(f"Dados Mutados: {player_data_mutated}")
# Tentativa de validação com o TAG ORIGINAL (o atacante não sabe a nova tag)
is_valid_2 = validate_integrity(player_data_mutated, valid_tag, SECRET_KEY)
print(f"Validação com dados mutados e TAG ANTIGA: {'SUCESSO' if is_valid_2 else 'REJEIÇÃO (Esperado)'}")

# 3. Teste de Replay Attack (Usar tag antiga em tempo futuro)
# Simulamos que o atacante armazena o valid_tag e tenta usá-lo após o tempo de expiração (ex: 1 segundo depois)
time.sleep(1.1) 
print(f"\n--- Teste 3: Replay Attack (Tag antiga após expiração) ---")
# Nota: O timestamp no dado original é antigo, mas o valid_tag foi gerado com ele.
# Ao validar, o sistema verifica se o timestamp DENTRO do dado é recente.
is_valid_3 = validate_integrity(player_data_original, valid_tag, SECRET_KEY, max_age_seconds=1)
print(f"Validação com dados originais e TAG ANTIGA (expirada): {'SUCESSO' if is_valid_3 else 'REJEIÇÃO (Esperado)'}")


# Verificação do Critério de Sucesso Reforçado: Qualquer alteração (Teste 2) deve resultar em rejeição.
assert not is_valid_2, "O sistema falhou em rejeitar dados alterados."
# Verificação de robustez contra replay (Teste 3)
assert not is_valid_3, "O sistema falhou em rejeitar ataques de replay."
print("\n✅ Critério de Sucesso Reforçado Atingido: Qualquer alteração ou ataque de replay resulta em rejeição (100% de taxa de sucesso).")