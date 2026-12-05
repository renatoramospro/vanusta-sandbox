import hashlib
import os

# --- SIMULAÇÃO DE AMBIENTE DE JOGO ---
# 1. Asset original (correto)
ASSET_CORRETO_DATA = b"Este e o conteúdo original e seguro do asset de textura."
# 2. Hash pré-validado (deve ser fornecido pelo pacote de inicialização seguro)
HASH_ESPERADO_CORRETO = hashlib.sha256(ASSET_CORRETO_DATA).hexdigest()

# 3. Asset adulterado (ataque)
ASSET_ADULTERADO_DATA = b"Este e o conteudo MODIFICADO e malicioso do asset de textura."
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

    # Verificação de 100% de precisão (no escopo definido)
    if is_ok_correct and not is_ok_tampered:
        print("\n[SUCESSO] O mecanismo detectou a alteração não autorizada com precisão no teste.")
    else:
        print("\n[FALHA] O mecanismo não se comportou conforme o esperado.")

if __name__ == "__main__":
    main()