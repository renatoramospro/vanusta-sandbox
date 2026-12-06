import hashlib
import re
import sys

# ---------------------------------------------------------
# ETAPA 1: Análise Estática de Código (SAST) para Injeção
# ---------------------------------------------------------
def scan_static_analysis(source_code: str) -> list:
    """
    Simula um verificador SAST procurando por padrões perigosos de injeção,
    como eval(), exec(), ou system calls arbitrárias.
    """
    vulnerabilities = []
    # Equívoco comum combatido: achar que a análise estática apenas checa sintaxe.
    dangerous_patterns = [
        (r'\beval\s*\(', "Uso detectado de eval() - Risco crítico de injeção de código."),
        (r'\bexec\s*\(', "Uso detectado de exec() - Risco crítico de execução remota."),
        (r'__import__\s*\(', "Uso detectado de importação dinâmica insegura.")
    ]
    
    for pattern, desc in dangerous_patterns:
        if re.search(pattern, source_code):
            vulnerabilities.append(desc)
            
    return vulnerabilities

# ---------------------------------------------------------
# ETAPA 2: Escaneamento de Segredos e Credenciais
# ---------------------------------------------------------
def scan_secrets(source_code: str) -> list:
    """Procura por segredos embutidos incorretamente no código fonte do jogo."""
    secrets = []
    # Padrão simplificado para chaves de API estáticas
    if re.search(r'api_key\s*=\s*["\'][a-zA-Z0-9_-]{16,}["\']', source_code):
        secrets.append("Segredo hardcoded detectado (API Key exposta).")
    return secrets

# ---------------------------------------------------------
# ETAPA 3: Verificação de Dependências
# ---------------------------------------------------------
def scan_dependencies(dependencies: list) -> list:
    """Verifica se há dependências conhecidas como maliciosas ou vulneráveis."""
    vulnerable_deps = ["malicious-mod-loader", "unpinned-net-lib"]
    found = []
    for dep in dependencies:
        if dep in vulnerable_deps:
            found.append(f"Dependência vulnerável/maliciosa detectada: {dep}")
    return found

# ---------------------------------------------------------
# ETAPA 4: Validação de Integridade de Artefatos (Hashes)
# ---------------------------------------------------------
def verify_artifact_integrity(artifact_data: bytes, expected_hash: str) -> bool:
    """
    Garante que o artefato gerado não sofreu adulteração (tampering) 
    entre a fase de build e a de deploy.
    """
    sha256 = hashlib.sha256(artifact_data).hexdigest()
    return sha256 == expected_hash

# ---------------------------------------------------------
# SIMULADOR DO PIPELINE DE CI/CD
# ---------------------------------------------------------
def run_pipeline(source_code: str, dependencies: list, artifact_data: bytes, expected_hash: str) -> bool:
    print("--- INICIANDO PIPELINE DE CI/CD DE SEGURANÇA ---")
    
    # 1. SAST
    sast_issues = scan_static_analysis(source_code)
    if sast_issues:
        print("[FALHA] SAST encontrou vulnerabilidades:")
        for issue in sast_issues:
            print(f"  -> {issue}")
        return False
    print("[SUCESSO] SAST: Nenhuma injeção de código detectada.")

    # 2. Segredos
    secret_issues = scan_secrets(source_code)
    if secret_issues:
        print("[FALHA] Vazamento de segredos detectado:")
        for issue in secret_issues:
            print(f"  -> {issue}")
        return False
    print("[SUCESSO] Gerenciamento de Segredos: Nenhum segredo exposto.")

    # 3. Dependências
    dep_issues = scan_dependencies(dependencies)
    if dep_issues:
        print("[FALHA] Verificação de dependências falhou:")
        for issue in dep_issues:
            print(f"  -> {issue}")
        return False
    print("[SUCESSO] Dependências limpas.")

    # 4. Integridade de Artefato
    if not verify_artifact_integrity(artifact_data, expected_hash):
        print("[FALHA] Integridade do artefato comprometida (Hash SHA-256 não confere).")
        return False
    print("[SUCESSO] Integridade do artefato verificada com sucesso.")

    print("--- BUILD APROVADO PARA DEPLOY ---")
    return True

# --- TESTES E DEMONSTRAÇÃO PRÁTICA ---
if __name__ == "__main__":
    # Teste 1: Código limpo e íntegro (Deve passar)
    print("Executando Cenário 1: Código Limpo")
    clean_code = "print('Hello Game World!')"
    clean_deps = ["safe-game-engine"]
    artifact = b"compiled_game_binary_v1"
    valid_hash = hashlib.sha256(artifact).hexdigest()
    
    result_clean = run_pipeline(clean_code, clean_deps, artifact, valid_hash)
    assert result_clean == True, "O cenário limpo deveria ter passado!"
    print("\n" + "="*50 + "\n")

    # Teste 2: Contraexemplo de Injeção de Código (Deve falhar)
    print("Executando Cenário 2: Tentativa de Injeção de Código (Contraexemplo)")
    malicious_code = "user_input = 'malicious'; eval(user_input)"
    
    result_malicious = run_pipeline(malicious_code, clean_deps, artifact, valid_hash)
    assert result_malicious == False, "O pipeline deveria ter rejeitado o código malicioso!"
    print("\n" + "="*50 + "\n")
    
    print("Todos os testes do pipeline executados com sucesso!")
    sys.exit(0)