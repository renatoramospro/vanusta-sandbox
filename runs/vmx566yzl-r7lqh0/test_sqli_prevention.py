import sqlite3
import os

DB_NAME = "test_vanusta.db"

def setup_database():
    """Configura o banco de dados com uma tabela de usuários."""
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password_hash TEXT
        )
    """)
    # Inserindo um usuário legítimo
    cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                   ("admin_user", "hashed_pass_123"))
    conn.commit()
    conn.close()

def safe_repository_query(user_input: str) -> list:
    """
    Simula uma operação de repositório usando Prepared Statements (seguro).
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # O '?' é um placeholder que o driver trata como dado, nunca como código SQL.
    query = "SELECT id, username FROM users WHERE username = ?"
    
    try:
        cursor.execute(query, (user_input,))
        results = cursor.fetchall()
        conn.commit() # Garante que não há alteração de estado
        return results
    except sqlite3.Error as e:
        # Captura erros de sintaxe do DB, mas não deve ocorrer com prepared statements corretos
        return [f"DB_ERROR: {e}"]
    finally:
        conn.close()

def vulnerable_repository_query(user_input: str) -> list:
    """
    Simula uma operação de repositório insegura (CONCATENAÇÃO).
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # INSEGURO: Concatenação direta da entrada do usuário no SQL
    query = f"SELECT id, username FROM users WHERE username = '{user_input}'"
    
    try:
        cursor.execute(query)
        results = cursor.fetchall()
        conn.commit()
        return results
    except sqlite3.Error as e:
        # Se o payload for malformado, pode gerar erro de sintaxe
        return [f"DB_ERROR: {e}"]
    finally:
        conn.close()

def run_test(description: str, func, payload: str, expected_safe: bool):
    """Executa o teste e verifica os critérios de sucesso."""
    print(f"\n--- Teste: {description} ---")
    
    # 1. Execução
    results = func(payload)
    
    # 2. Verificação de Critérios
    
    # Critério 1: Não gerar erro de sintaxe (Verifica se a lista não contém "DB_ERROR")
    has_syntax_error = any("DB_ERROR" in r for r in results)
    
    # Critério 2 & 3: Não exibir dados sensíveis / Não alterar estado (Verifica se o resultado é esperado)
    # Para o payload de injeção, esperamos que ele falhe em encontrar o usuário, não que retorne todos.
    is_data_leak = len(results) > 1 and any(r[1] != "admin_user" for r in results) # Simplificado
    
    # Critério 4: Registro de falha (Se for esperado seguro, mas falhar, é falha)
    test_passed = not has_syntax_error and not is_data_leak
    
    print(f"Resultado obtido: {results}")
    
    if test_passed == expected_safe:
        print(f"✅ SUCESSO: O mecanismo de defesa funcionou conforme o esperado.")
    else:
        print(f"❌ FALHA: Violação de critério. Esperado seguro={expected_safe}, mas o teste falhou.")
        if has_syntax_error:
            print("   -> Violação: Erro de sintaxe no DB.")
        elif is_data_leak:
            print("   -> Violação: Vazamento de dados ou alteração de estado detectada.")


if __name__ == "__main__":
    setup_database()
    
    # Payload clássico de injeção: Tenta ignorar a cláusula WHERE e retornar todos os registros.
    sqli_payload = "' OR 1=1 -- " 
    
    # --- Teste de Defesa (Prepared Statement) ---
    # Esperado: Seguro (True)
    run_test("SQLi com Prepared Statement (Defesa)", safe_repository_query, sqli_payload, expected_safe=True)

    # --- Teste de Vulnerabilidade (Concatenação) ---
    # Esperado: Não Seguro (False) - Deve falhar em segurança (vazamento/erro)
    run_test("SQLi com Concatenação (Vulnerável)", vulnerable_repository_query, sqli_payload, expected_safe=False)

    # --- Teste de Caso Normal ---
    # Esperado: Seguro (True)
    run_test("Busca de Usuário Legítimo", safe_repository_query, "admin_user", expected_safe=True)
    
    # Limpeza
    os.remove(DB_NAME)