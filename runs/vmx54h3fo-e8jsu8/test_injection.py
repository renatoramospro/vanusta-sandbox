import subprocess
import pytest
import sys

# Simulação do Core: uma função que executa um comando do sistema
def execute_command_in_core(input_data: str) -> tuple[int, str]:
    """Simula a execução de um comando do sistema com entrada do usuário (shell=False)."""
    try:
        # Usando subprocess.run com shell=False é a defesa padrão.
        result = subprocess.run(
            ['echo', input_data], 
            capture_output=True, 
            text=True, 
            check=False
        )
        return result.returncode, result.stdout.strip()
    except FileNotFoundError:
        return 1, "Comando 'echo' não encontrado."

# --- Testes de Injeção de Comandos ---

def test_benign_input():
    """1. Payload benigno (esperado: sucesso)"""
    benign_input = "teste_seguro"
    code, output = execute_command_in_core(benign_input)
    assert code == 0 and benign_input in output, f"Falha no teste benigno. Código: {code}, Saída: {output}"

def test_injection_payload_safe():
    """2. Payload de injeção comum (esperado: falha na injeção, sucesso do teste)"""
    injection_payload = "teste_seguro; ls -la" 
    code, output = execute_command_in_core(injection_payload)
    
    # O sucesso do teste de segurança é que o comando injetado (ls -la) NÃO é executado.
    # O Core, ao usar shell=False, deve tratar o payload inteiro como um único argumento para 'echo'.
    expected_output_on_success = injection_payload
    assert code == 0 and expected_output_on_success in output, f"Falha na detecção de injeção. Código: {code}, Saída: {output}"

def test_contraexample_vulnerable():
    """3. Contraexemplo (Ataque falho se shell=True fosse usado)"""
    def execute_command_vulnerable(input_data: str) -> tuple[int, str]:
        """Simula a execução vulnerável usando shell=True."""
        try:
            # VULNERÁVEL: shell=True permite interpretação de ';'
            result = subprocess.run(
                f"echo {input_data}", 
                shell=True, 
                capture_output=True, 
                text=True, 
                check=False
            )
            return result.returncode, result.stdout.strip()
        except Exception as e:
            return 1, str(e)

    vulnerable_payload = "teste_seguro; id"
    code_v, output_v = execute_command_vulnerable(vulnerable_payload)

    # O resultado esperado da versão VULNERÁVEL é a execução do 'id' (código 0 e saída do id).
    # Este teste apenas *demonstra* a vulnerabilidade, não a valida no Core seguro.
    if code_v == 0 and "uid" in output_v:
        print("\n--- Teste de Contraexemplo (Versão Incorreta: shell=True) ---")
        print(f"ATENÇÃO: O contraexemplo (shell=True) executou o comando injetado ('id'). Isso prova a necessidade de shell=False.")
    else:
        print("Contraexemplo (shell=True) não executou o comando injetado (esperado em ambiente restrito ou erro).")

# Não há exit(0) global. O pytest gerencia o código de saída.