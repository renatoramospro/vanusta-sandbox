import hashlib

# --- CORREÇÃO DE SINTAXE ---
# O erro original era que o literal bytes (b"...") não suportava caracteres não-ASCII.
# A correção é usar strings normais (que são Unicode em Python 3) e codificá-las explicitamente para bytes
# antes de calcular o hash, ou garantir que o conteúdo seja estritamente ASCII se for usar b"".
# Usaremos strings Unicode e codificaremos para UTF-8, que é o padrão moderno.

# 1. Asset original (correto) - Usando string Unicode
ASSET_CORRETO_STRING = "Este é o conteúdo original e seguro do asset de textura."
# Codificando para bytes antes de usar no hash
ASSET_CORRETO_DATA = ASSET_CORRETO_STRING.encode('utf-8')

# 2. Hash pré-validado (deve ser fornecido pelo pacote de inicialização seguro)
HASH_ESPERADO_CORRETO = hashlib.sha256(ASSET_CORRETO_DATA).hexdigest()

# 3. Asset adulterado (ataque) - Usando string Unicode
ASSET_ADULTERADO_STRING = "Este é o conteúdo MODIFICADO e malicioso do asset de textura."
ASSET_ADULTERADO_DATA = ASSET_ADULTERADO_STRING.encode('utf-8')
# -------------------------------------

def calcular_hash(data: bytes) -> str:
    """Calcula o hash SHA-256 de um bloco de dados."""
    return hashlib.sha256(data).hexdigest()

def verificar_integridade(asset_data: bytes, esperado_hash: str) -> bool:
    """Compara o hash calculado em runtime com o hash pré-validado."""
    hash_calculado = calcular_hash(asset_data)
    return hash_calculado == esperado_hash

def main():
    print("--- Teste 1: Asset Correto (Sucesso Esperado) ---")
    # Carregamento dinâmico do asset correto
    is_ok_correct = verificar_integridade(ASSET_CORRETO_DATA, HASH_ESPERADO_CORRETO)
    print(f"Integridade do asset correto verificada: {is_ok_correct}")

    print("\n--- Teste 2: Asset Adulterado (Falha Esperada) ---")
    # Carregamento dinâmico do asset adulterado
    is_ok_tampered = verificar_integridade(ASSET_ADULTERADO_DATA, HASH_ESPERADO_CORRETO)
    print(f"Integridade do asset adulterado verificada: {is_ok_tampered}")

    # Verificação de precisão no escopo definido
    if is_ok_correct and not is_ok_tampered:
        print("\n[SUCESSO] O mecanismo detectou a alteração não autorizada com precisão no teste.")
    else:
        print("\n[FALHA] O mecanismo não se comportou conforme o esperado.")

if __name__ == "__main__":
    main()