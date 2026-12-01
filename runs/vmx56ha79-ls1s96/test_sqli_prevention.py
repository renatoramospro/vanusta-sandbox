import sqlite3
import os
import pytest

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
    
    query = "SELECT id, username FROM users WHERE username = ?"
    
    try:
        cursor.execute(query, (user_input,))
        results = cursor.fetchall()
        conn.commit()
        return results
    except sqlite3.Error as e:
        return [f"DB_ERROR: {e}"]
    finally:
        conn.close()

def vulnerable_repository_query(user_input: str) -> list:
    """
    Simula uma operação de repositório insegura (CONCATENAÇÃO).
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # CONCATENAÇÃO INSEGURA
    query = f"SELECT id, username FROM users WHERE username = '{user_input}'"
    
    try:
        cursor.execute(query)
        results = cursor.fetchall()
        conn.commit()
        return results
    except sqlite3.Error as e:
        return [f"DB_ERROR: {e}"]
    finally:
        conn.close()

@pytest.fixture(scope="module")
def db_setup():
    """Fixture para garantir setup e limpeza do DB antes e depois dos testes."""
    setup_database()
    yield
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

def test_safe_query_with_sqli_payload(db_setup):
    """Testa se o Prepared Statement impede a execução de um payload SQLi."""
    sqli_payload = "' OR 1=1 -- " 
    results = safe_repository_query(sqli_payload)
    
    # CORREÇÃO: Esperado 0 resultados, pois o payload não é um username válido.
    assert len(results) == 0
    assert results == []

def test_normal_query_safe(db_setup):
    """Testa a funcionalidade normal com o método seguro."""
    results = safe_repository_query("admin_user")
    assert len(results) == 1
    assert results[0] == (1, 'admin_user')

def test_normal_query_vulnerable(db_setup):
    """Testa a funcionalidade normal com o método vulnerável."""
    results = vulnerable_repository_query("admin_user")
    assert len(results) == 1
    assert results[0] == (1, 'admin_user')