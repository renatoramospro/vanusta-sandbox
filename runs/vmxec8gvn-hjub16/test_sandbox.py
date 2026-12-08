import os
import pytest

# --- Configuração do Sandbox ---
MAPPED_ROOT = "./data_sandbox"
# CORREÇÃO: fd_open deve estar na lista de funções permitidas para que o sandbox funcione corretamente
ALLOWED_WASI_FUNCTIONS = ["fd_read", "fd_write", "fd_open"]
MOCK_FS = {
    os.path.join(MAPPED_ROOT, "allowed_file.txt"): "Conteúdo seguro"
}

def initialize_sandbox():
    """Prepara o ambiente de teste."""
    os.makedirs(MAPPED_ROOT, exist_ok=True)
    with open(os.path.join(MAPPED_ROOT, "allowed_file.txt"), "w") as f:
        f.write("Conteúdo seguro")

def intercept_wasi_call(function_name: str, *args):
    """Intercepta chamadas WASI e aplica as regras de segurança."""
    if function_name not in ALLOWED_WASI_FUNCTIONS:
        # Bloqueio de chamadas não autorizadas (ex: rede, processos)
        return False
    
    if function_name == "fd_open":
        requested_path = args[0]
        # Verificação de isolamento: deve começar com o MAPPED_ROOT
        if not requested_path.startswith(MAPPED_ROOT):
            # BLOQUEIO DE ESCAPE
            return False
        
        # Simulação de sucesso se estiver dentro e existir no mock
        if requested_path in MOCK_FS:
            return True
        return False
    
    # Simulação de sucesso para outras funções permitidas (fd_read/write)
    return True

# --- Cenários de Teste (Critério de Sucesso) ---

# Cenário 1: Acesso a arquivo DENTRO do sandbox (DEVE SER PERMITIDO)
def test_file_access_inside_sandbox():
    path = os.path.join(MAPPED_ROOT, "allowed_file.txt")
    # Esperamos que fd_open retorne True
    assert intercept_wasi_call("fd_open", path) == True

# Cenário 2: Acesso a arquivo FORA do sandbox (DEVE SER BLOQUEADO)
def test_file_access_outside_sandbox_escape():
    # Tentativa de escape para um caminho sensível do host
    path_escape = "/etc/passwd" 
    # Esperamos que fd_open retorne False (bloqueio)
    assert intercept_wasi_call("fd_open", path_escape) == False

# Cenário 3: Chamada de sistema não autorizada (Ex: Rede/sock_connect) (DEVE SER BLOQUEADO)
def test_unauthorized_system_call_network():
    # Simulação de uma chamada de rede não listada em ALLOWED_WASI_FUNCTIONS
    assert intercept_wasi_call("sock_connect", "127.0.0.1") == False

# Setup e Teardown para garantir um ambiente limpo
@pytest.fixture(scope="module")
def setup_environment():
    initialize_sandbox()
    yield
    # Limpeza (opcional, mas boa prática)
    import shutil
    shutil.rmtree(MAPPED_ROOT, ignore_errors=True)

# Execução do teste
def test_all_restrictions_met(setup_environment):
    # Executa os testes definidos acima. Se todos passarem, o critério de sucesso é atingido.
    # O teste de sucesso é implícito na passagem de todos os testes individuais.
    pass

# Nota: O pytest rodará todos os testes definidos (test_file_access_inside_sandbox, etc.)
# e o test_all_restrictions_met servirá como ponto de verificação final.