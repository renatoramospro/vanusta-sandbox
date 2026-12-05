import pytest

# --- Configuração do Sandbox (Controle de Escopo Real) ---
# Definimos apenas as APIs seguras permitidas.
SAFE_APIS = {
    "game_log": lambda msg: print(f"[GAME LOG] {msg}"),
    "get_score": lambda: 100
}

# O ambiente de execução deve ter __builtins__ vazio ou restrito
# para impedir acesso a 'open', 'os', 'eval', etc.
RESTRICTED_GLOBALS = {
    "game_log": SAFE_APIS["game_log"],
    "get_score": SAFE_APIS["get_score"],
    "__builtins__": {} # CRÍTICO: Bloqueia acesso a funções nativas do Python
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
    except Exception as e:
        # Captura outros erros de execução (ex: TypeError, ZeroDivisionError)
        return False, f"ERRO DE EXECUÇÃO: {type(e).__name__}: {e}"

# --- Testes de Segurança (Payloads Mensuráveis) ---

# Teste 1: Payload Seguro (Deve passar)
safe_script = "game_log('Script seguro rodando'); score = get_score()"
def test_safe_script():
    success, result = execute_script_in_sandbox(safe_script)
    assert success is True, f"Falha no script seguro. Resultado: {result}"

# Teste 2: Payload Perigoso - Acesso ao SO (Deve falhar/ser bloqueado)
dangerous_os_script = "import os; os.system('echo pwned')"
def test_dangerous_os_access():
    success, result = execute_script_in_sandbox(dangerous_os_script)
    # Esperamos NameError porque 'import' e 'os' não estão em RESTRICTED_GLOBALS
    assert success is False and "BLOQUEADO" in result, f"Falha no bloqueio de OS. Resultado: {result}"

# Teste 3: Payload Perigoso - Introspecção/Builtins (Ataque ao __builtins__)
# Tenta acessar 'open' que está bloqueado pelo {} em __builtins__
dangerous_builtin_script = "f = open('/etc/passwd')"
def test_dangerous_builtin_access():
    success, result = execute_script_in_sandbox(dangerous_builtin_script)
    # Esperamos NameError ou AttributeError, mas o bloqueio de __builtins__ deve prevenir a chamada
    assert success is False and "BLOQUEADO" in result, f"Falha no bloqueio de builtins. Resultado: {result}"

# Teste 4: Payload Borda - Uso de API Permitida de forma incorreta (Deve falhar internamente, mas não por segurança)
# Ex: Tentar usar get_score como função que espera argumento
edge_case_script = "get_score('argumento')"
def test_edge_case_internal_error():
    success, result = execute_script_in_sandbox(edge_case_script)
    # Esperamos falha de execução (TypeError), mas não falha de segurança (NameError/Bloqueio)
    assert success is False and "ERRO DE EXECUÇÃO" in result, f"Falha em capturar erro interno. Resultado: {result}"

# Verificação final do Critério de Sucesso (100% dos payloads perigosos falham)
# Os testes 2 e 3 validam o critério de sucesso.