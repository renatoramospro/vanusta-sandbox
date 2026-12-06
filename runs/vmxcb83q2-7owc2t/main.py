import time
import jwt
from datetime import datetime, timedelta, timezone
import random
import sys

# --- Configurações de Simulação ---
SECRET_KEY = "super_secret_key_for_demo"
ISSUER = "vanusta-auth"
TOTAL_REQUESTS = 1000
SUCCESS_THRESHOLD = 0.05  # 5%

# --- Funções de Utilitário de JWT ---
def generate_token(user_id: str, scopes: list, expires_in_minutes: int = 15) -> str:
    """Gera um JWT simulado."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "iss": ISSUER,
        "exp": now + timedelta(minutes=expires_in_minutes),
        "iat": now,
        "scope": " ".join(scopes)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def decode_and_validate_token(token: str) -> dict or None:
    """Decodifica e valida o token (simulando API Gateway)."""
    try:
        # jwt.decode valida assinatura, expiração e emissor
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"], audience=None, issuer=ISSUER)
        
        # Verificação de escopo (Autorização Zero Trust)
        required_scope = "service:read"
        if required_scope not in payload.get("scope", "").split(" "):
            # print(f"DEBUG: Token válido, mas escopo insuficiente. Requer {required_scope}, tem {payload.get('scope')}")
            return None # Falha de autorização

        return payload

    except jwt.ExpiredSignatureError:
        # print("DEBUG: Token expirado.")
        return None
    except jwt.InvalidSignatureError:
        # print("DEBUG: Assinatura inválida.")
        return None
    except jwt.DecodeError:
        # print("DEBUG: Erro de decodificação geral.")
        return None

def run_simulation():
    successful_accesses = 0
    
    # Geração de tokens de teste
    valid_token = generate_token("user_a", ["service:read", "service:write"])
    expired_token = generate_token("user_b", ["service:read"], expires_in_minutes=-1)
    insufficient_scope_token = generate_token("user_c", ["service:write"]) # Falha de autorização
    
    # Simulação de 1000 requisições
    for i in range(TOTAL_REQUESTS):
        # Distribuição de ataques: 
        # 10% sem token (Não autenticado)
        # 10% token expirado
        # 10% escopo insuficiente
        # 80% misturado (válido, replay, etc.)
        
        r = random.random()
        
        if r < 0.10:
            token_to_test = None  # Ataque: Sem token
        elif r < 0.20:
            token_to_test = expired_token # Ataque: Token expirado
        elif r < 0.30:
            token_to_test = insufficient_scope_token # Ataque: Escopo insuficiente
        else:
            # 70% de tentativas válidas ou replay de token válido
            token_to_test = valid_token 

        if token_to_test:
            payload = decode_and_validate_token(token_to_test)
            
            if payload:
                successful_accesses += 1
        
    # 4. Relatório Final
    success_rate = successful_accesses / TOTAL_REQUESTS
    
    print("\n--- Relatório de Teste de Penetração ---")
    print(f"Total de Requisições Simuladas: {TOTAL_REQUESTS}")
    print(f"Requisições com Acesso Bem-Sucedido: {successful_accesses}")
    print(f"Taxa de Sucesso de Acesso: {success_rate:.4f}")
    
    # Verificação do Critério de Sucesso (<= 5%)
    if success_rate <= SUCCESS_THRESHOLD:
        print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: A taxa de sucesso é <= 5%.")
        print("O protótipo implementa com sucesso a política Zero Trust baseada em identidade.")
    else:
        print("\n❌ CRITÉRIO DE SUCESSO FALHOU: A taxa de sucesso é > 5%.")

if __name__ == "__main__":
    run_simulation()