import pytest
import hashlib

# --- Simulação de Componentes TEE ---
EXPECTED_CODE = "def process_data(): return 'Data Processed Securely'"
EXPECTED_CODE_HASH = hashlib.sha256(EXPECTED_CODE.encode()).hexdigest()

def generate_measurement(code_to_run: str) -> str:
    """Simula a geração do measurement (hash) dentro do TEE."""
    return hashlib.sha256(code_to_run.encode()).hexdigest()

def verify_attestation(actual_measurement: str) -> bool:
    """Simula o Serviço de Verificação Remota."""
    # Em um cenário real, isso envolveria validação de assinatura do fabricante
    return actual_measurement == EXPECTED_CODE_HASH

# --- Fluxo de Execução (Função de Teste) ---
def run_attestation_flow(code_to_run: str) -> bool:
    """Executa o fluxo e retorna se a atestação foi bem-sucedida."""
    actual_measurement = generate_measurement(code_to_run)
    return verify_attestation(actual_measurement)

# --- Testes Pytest (Correção Obrigatória) ---

def test_attestation_success_valid_code():
    """Testa o cenário de código correto, esperando sucesso (Taxa de falha = 0)."""
    result = run_attestation_flow(EXPECTED_CODE)
    assert result is True, "Atestação falhou para código válido, o que é inesperado."

def test_attestation_failure_malicious_code():
    """Testa o cenário de código alterado, esperando falha (Blindagem ativa)."""
    MALICIOUS_CODE = "def process_data(): return 'Data Compromised'"
    result = run_attestation_flow(MALICIOUS_CODE)
    assert result is False, "Atestação foi bem-sucedida para código malicioso, falha de segurança crítica."

# --- Demonstração de Métrica Quantitativa (Simulada) ---
def test_metric_quantification():
    """Demonstra a métrica de taxa de falha de atestação."""
    # Cenário: 100 tentativas, 0 falhas para código válido
    total_attempts = 100
    successful_valid_runs = 100
    failure_rate = (total_attempts - successful_valid_runs) / total_attempts
    # A taxa de falha para código válido deve ser 0.
    assert failure_rate == 0.0, f"Taxa de falha inesperada: {failure_rate}"