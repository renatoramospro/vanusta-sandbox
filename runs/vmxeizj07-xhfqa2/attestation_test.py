import hashlib
import json

# Simulação de um ambiente TEE
def generate_measurement(code_content: str) -> str:
    """Simula o cálculo do Measurement (hash do código) dentro do TEE."""
    return hashlib.sha256(code_content.encode('utf-8')).hexdigest()

# Simulação do Serviço de Verificação Remota (Entidade Confiável)
EXPECTED_CODE_HASH = "a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890a1b2c3d4e5f67890"
EXPECTED_CODE = "def process_data(): return 'Data Secured'"

def verify_attestation(quote_measurement: str) -> bool:
    """Verifica se o measurement recebido corresponde ao esperado."""
    print(f"Serviço de Verificação: Recebido Measurement: {quote_measurement[:10]}...")
    return quote_measurement == EXPECTED_CODE_HASH

def run_attestation_flow(code_to_run: str):
    # 1. TEE gera o measurement
    actual_measurement = generate_measurement(code_to_run)
    print(f"TEE: Gerado Measurement: {actual_measurement}")

    # 2. Envio e Verificação Remota
    is_trusted = verify_attestation(actual_measurement)

    # 3. Resultado Observável
    if is_trusted:
        print("\n[SUCESSO] Atestação Remota OK. Chave de dados injetada e dados blindados.")
    else:
        print("\n[FALHA] Atestação Remota FALHOU. Nenhuma chave injetada. Dados não processados.")
    return is_trusted

# --- Teste 1: Código Correto (Sucesso) ---
print("--- Executando Teste 1: Código Válido ---")
run_attestation_flow(EXPECTED_CODE)

# --- Teste 2: Código Malicioso/Alterado (Contraexemplo) ---
print("\n" + "="*50 + "\n")
print("--- Executando Teste 2: Código Alterado (Contraexemplo de Segurança) ---")
# Código alterado (ex: injetando um comando de leitura de memória)
MALICIOUS_CODE = "def process_data(): return 'Data Compromised'"
run_attestation_flow(MALICIOUS_CODE)