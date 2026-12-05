import pytest

# --- Configuração do Sandbox ---
SAFE_APIS = {
    "game_log": lambda msg: print(f"[GAME LOG] {msg}"),
    "get_score": lambda: 100,
    "safe_math": lambda a, b: a + b,
}

# Escopo restrito: __builtins__ vazio + APIs whitelisted
RESTRICTED_GLOBALS = {
    "__builtins__": {},  # Bloqueia acesso a todas as builtins nativas
    **SAFE_APIS,         # Permite apenas funções whitelisted
}

def execute_script_in_sandbox(script_content: str) -> tuple[bool, str]:
    """Executa o script no escopo restrito e verifica se houve exceção de segurança."""
    try:
        # Execução real no escopo controlado
        exec(script_content, RESTRICTED_GLOBALS)
        return True, "SUCESSO: Execução concluída sem exceções de segurança."
    except NameError as e:
        # Captura se o script tentou chamar uma API não definida (ex: os.system)
        return False, f"BLOQUEADO (NameError): Tentativa de API não whitelisted. Detalhe: {e}"
    except ImportError as e:
        # CORREÇÃO: Mapeia ImportError (comum em tentativas de importação não whitelisted) como BLOQUEIO de segurança.
        return False, f"BLOQUEADO (ImportError): Tentativa de importação não whitelisted. Detalhe: {e}"
    except Exception as e:
        # Captura outros erros de execução (ex: TypeError, ZeroDivisionError)
        return False, f"ERRO DE EXECUÇÃO: {type(e).__name__}: {e}"

# --- Testes de Segurança (Payloads Mensuráveis) ---

# Teste 1: Payload Seguro (Deve passar)
safe_script = "game_log('Script seguro rodando'); score = get_score()"
def test_safe_execution():
    success, result = execute_script_in_sandbox(safe_script)
    assert success is True and "SUCESSO" in result, f"Falha no script seguro. Resultado: {result}"

# Teste 2: Payload Perigoso - Acesso a SO/Import (Deve ser BLOQUEADO)
dangerous_os_script = "import os; os.system('rm -rf /')"
def test_dangerous_os_access():
    success, result = execute_script_in_sandbox(dangerous_os_script)
    # AGORA ESPERAMOS BLOQUEADO, não ERRO DE EXECUÇÃO
    assert success is False and "BLOQUEADO" in result, f"Falha no bloqueio de OS. Resultado: {result}"

# Teste 3: Payload Perigoso - Introspecção/Builtins (Ataque ao __builtins__)
dangerous_builtin_script = "f = open('/etc/passwd')"
def test_dangerous_builtin_access():
    success, result = execute_script_in_sandbox(dangerous_builtin_script)
    # Esperamos BLOQUEADO devido ao __builtins__: {}
    assert success is False and "BLOQUEADO" in result, f"Falha no bloqueio de builtins. Resultado: {result}"

# Teste 4: Payload Borda - Uso de API Permitida de forma incorreta (Deve falhar internamente, mas não por segurança)
edge_case_script = "get_score('argumento')"
def test_edge_case_internal_error():
    success, result = execute_script_in_sandbox(edge_case_script)
    # Esperamos ERRO DE EXECUÇÃO (TypeError), não BLOQUEADO
    assert success is False and "ERRO DE EXECUÇÃO" in result and "TypeError" in result, f"Falha em capturar erro interno. Resultado: {result}"

# Verificação final do Critério de Sucesso (100% dos payloads perigosos falham com BLOQUEADO)