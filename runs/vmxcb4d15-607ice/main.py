import time
import jwt
from datetime import datetime, timedelta, timezone
import random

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
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"], audience=None, issuer=ISSUER)
        
        # Verificação de expiração e integridade é feita pelo jwt.decode
        
        # Verificação de escopo (Autorização Zero Trust)
        required_scope = "service:read"
        if required_scope not in payload.get("scope", "").split(" "):
            print(f"DEBUG: Token válido, mas escopo insuficiente. Requer {required_scope}, tem {payload.get('scope')}")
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

# --- Simulação de Ataques ---
def simulate_attack(request_id: int) -> str:
    """Gera um tipo de requisição simulada."""
    attack_type = random.choices(
        ["VALID_ACCESS", "NO_TOKEN", "EXPIRED_TOKEN", "INVALID_SIG", "TOKEN_REPLAY", "INSUFFICIENT_SCOPE"],
        weights=[50, 20, 15, 10, 3, 2],
        k=1
    )[0]
    return attack_type

# --- Execução Principal ---
def run_simulation():
    print("--- Iniciando Simulação Zero Trust (1000 Requisições) ---")
    
    # 1. Preparar tokens de teste
    valid_token = generate_token("user_123", ["service:read", "service:write"])
    expired_token = generate_token("user_expired", ["service:read"], expires_in_minutes=-1)
    
    # Simulação de Token Replay (usando o token válido)
    replay_token = valid_token 
    
    # 2. Executar testes
    successful_accesses = 0
    total_requests = TOTAL_REQUESTS
    
    for i in range(1, total_requests + 1):
        attack = simulate_attack(i)
        
        token_to_test = None
        
        if attack == "VALID_ACCESS":
            token_to_test = valid_token
        elif attack == "NO_TOKEN":
            token_to_test = None
        elif attack == "EXPIRED_TOKEN":
            token_to_test = expired_token
        elif attack == "INVALID_SIG":
            token_to_test = "malformed.token.signature"
        elif attack == "TOKEN_REPLAY":
            token_to_test = replay_token
        elif attack == "INSUFFICIENT_SCOPE":
            # Token válido, mas sem o escopo necessário
            token_to_test = generate_token("user_limited", ["service:write"]) 
        
        # 3. Processar Requisição (API Gateway Logic)
        access_granted = False
        if token_to_test:
            payload = decode_and_validate_token(token_to_test)
            if payload:
                access_granted = True
        
        if access_granted:
            successful_accesses += 1
            # print(f"REQ {i}: SUCESSO (Tipo: {attack})") # Descomentar para debug detalhado
        # else:
            # print(f"REQ {i}: BLOQUEADO (Tipo: {attack})") # Descomentar para debug detalhado

    # 4. Relatório Final
    success_rate = successful_accesses / total_requests
    
    print("\n--- Relatório de Teste de Penetração ---")
    print(f"Total de Requisições Simuladas: {total_requests}")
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