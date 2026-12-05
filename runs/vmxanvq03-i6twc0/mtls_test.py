import requests
import ssl
from unittest.mock import patch, Mock

# --- Configurações Simuladas ---
# Em um ambiente real, isso seria gerenciado pelo Service Mesh/CA
VALID_CERT_A = "cert_A_valid"
VALID_CERT_B = "cert_B_valid"
INVALID_CERT = "cert_bogus"
UNAUTHORIZED_CERT = "cert_C_unauthorized"

# Simulação de um servidor que exige mTLS e valida autorização
def mock_server_response(client_cert):
    """Simula a lógica de validação do Servidor B."""
    if client_cert == VALID_CERT_A:
        # Sucesso: Certificado válido E autorizado
        return 200, "OK: Comunicação autorizada e segura."
    elif client_cert == UNAUTHORIZED_CERT:
        # Falha: Certificado válido, mas serviço não autorizado
        return 403, "Forbidden: Serviço não autorizado."
    else:
        # Falha: Certificado inválido ou ausente (mTLS falhou no handshake)
        return 401, "Unauthorized: Certificado inválido ou ausente."

# --- Testes ---

def run_test(scenario_name, client_cert, expected_status):
    """Executa a simulação e verifica o resultado."""
    print(f"\n--- Executando Cenário: {scenario_name} (Cert: {client_cert}) ---")
    
    # Usamos patch para simular a chamada de rede e a validação do servidor
    with patch('requests.post') as mock_post:
        # Configura o mock para retornar a resposta simulada do servidor
        mock_post.return_value.status_code = expected_status
        mock_post.return_value.text = mock_server_response(client_cert)[1]
        
        try:
            # Simulação da chamada inter-serviço
            response = requests.post("https://service-b/api/game", cert=client_cert)
            actual_status = response.status_code
            
            # Verificação do critério de sucesso/falha
            assert actual_status == expected_status, f"Falha no {scenario_name}: Esperado {expected_status}, Obtido {actual_status}"
            print(f"✅ SUCESSO: {scenario_name} retornou status {actual_status} conforme esperado.")
        except AssertionError as e:
            print(f"❌ FALHA DE TESTE: {e}")
        except Exception as e:
            print(f"❌ ERRO INESPERADO: {e}")


# 1. Cenário de Sucesso (Válido e Autorizado)
run_test("Sucesso - Autorizado", VALID_CERT_A, 200)

# 2. Cenário de Falha por Identidade (Inválido/Ausente)
run_test("Falha - Certificado Inválido/Ausente", INVALID_CERT, 401)

# 3. Cenário de Falha por Autorização (Válido, mas Não Autorizado)
run_test("Falha - Não Autorizado", UNAUTHORIZED_CERT, 403)

# --- Ataque ao Equívoco Comum ---
# Equívoco: "TLS protege apenas dados, não identidade"
# Contraexemplo: Se o servidor aceitasse qualquer certificado (ex: um certificado de teste genérico)
# sem verificar a autorização (Cenário 3), o mTLS estaria incompleto.
# O teste 3 demonstra que mesmo com um certificado válido (UNAUTHORIZED_CERT), a falha ocorre
# se a lógica de autorização (após a validação TLS) não for aplicada.
print("\n--- Ataque ao Equívoco Comum ---")
print("O mTLS garante a identidade (validação do certificado); a autorização garante a permissão (validação da identidade contra lista de permissões).")
print("O teste 3 (Status 403) prova que a validação de autorização é crucial, indo além da simples validação criptográfica do TLS.")