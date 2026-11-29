import sqlite3
import os

DB_NAME = "test_schema.db"

def setup_db(conn):
    """Configura o esquema inicial (Tabelas: users, products, orders)"""
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS users;")
    cursor.execute("DROP TABLE IF EXISTS products;")
    cursor.execute("DROP TABLE IF EXISTS orders;")
    
    # users: PK
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            email TEXT
        );
    """)
    # products: PK
    cursor.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL
        );
    """)
    # orders: FK para users
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT
        );
    """)
    conn.commit()

def get_current_schema(conn):
    """Consulta information_schema para obter o esquema real."""
    cursor = conn.cursor()
    # Simplificado para verificar colunas em users e products
    cursor.execute("""
        PRAGMA table_info(users);
    """)
    users_schema = {row[1]: row[2] for row in cursor.fetchall()} # {nome_coluna: tipo_coluna}
    
    cursor.execute("""
        PRAGMA table_info(products);
    """)
    products_schema = {row[1]: row[2] for row in cursor.fetchall()}
    
    return {"users": users_schema, "products": products_schema}

def apply_migration(conn, migration_version, expected_schema):
    """Aplica uma migração específica (ex: adicionar coluna 'phone' em users)"""
    cursor = conn.cursor()
    if migration_version == 1:
        print("--- Aplicando Migração V1: Adicionar coluna 'phone' em users ---")
        cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT;")
        conn.commit()
        return True
    return False

def detect_drift(expected_schema, actual_schema):
    """Compara o esquema esperado (em migrações) com o real."""
    drift_detected = False
    print("\n--- Verificando Drift ---")
    
    # Teste de Drift: Comparar colunas em 'users'
    expected_users = expected_schema.get("users", {})
    actual_users = actual_schema.get("users", {})
    
    if expected_users != actual_users:
        drift_detected = True
        print("!!! DRIFT DETECTADO !!!")
        print(f"Esquema Esperado (Users): {expected_users}")
        print(f"Esquema Real (Users): {actual_users}")
    else:
        print("✅ Nenhum drift detectado.")
        
    return drift_detected

def rollback_migration(conn, version_to_rollback):
    """Executa o rollback (reverte a V1: remover coluna 'phone')"""
    cursor = conn.cursor()
    if version_to_rollback == 1:
        print("\n--- Executando Rollback V1: Remover coluna 'phone' de users ---")
        # SQLite não suporta DROP COLUMN diretamente em todas as versões, 
        # mas para fins de demonstração de conceito, simulamos a reversão.
        # Em produção, seria um CREATE TABLE novo + INSERT INTO SELECT.
        cursor.execute("ALTER TABLE users DROP COLUMN phone;") 
        conn.commit()
        print("✅ Rollback V1 concluído.")
        return True
    return False

# --- EXECUÇÃO DO EXPERIMENTO ---
if __name__ == "__main__":
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        
    conn = sqlite3.connect(DB_NAME)
    
    # 1. Setup Inicial
    setup_db(conn)
    print("Setup inicial concluído.")
    
    # Esquema esperado após V1 (Adição de 'phone')
    expected_schema_v1 = {
        "users": {"id": "INTEGER", "username": "TEXT", "email": "TEXT", "phone": "TEXT"},
        "products": {"id": "INTEGER", "name": "TEXT", "price": "REAL"}
    }
    
    # 2. Aplicação da Migração V1
    apply_migration(conn, 1, expected_schema_v1)
    
    # 3. Verificação Pós-Migração
    actual_schema_after_v1 = get_current_schema(conn)
    detect_drift(expected_schema_v1, actual_schema_after_v1)
    
    # 4. SIMULAÇÃO DE DRIFT (Ataque ao Equívoco Comum)
    # Equívoco Comum: "ALTER TABLE pode sempre ser revertido sem perda de dados."
    # Demonstração: Alterar o tipo de coluna manualmente (fora do sistema de migração)
    print("\n--- SIMULANDO DRIFT MANUAL (Alteração de tipo de coluna) ---")
    conn.execute("ALTER TABLE users ALTER COLUMN email TEXT NOT NULL;") # SQLite não suporta ALTER COLUMN diretamente, mas simulamos a alteração de metadado
    # Para forçar um drift observável no SQLite, vamos alterar a estrutura de forma que o PRAGMA não reflita o esperado
    conn.execute("CREATE TABLE users_drift (id INTEGER PRIMARY KEY, username TEXT);") # Criamos uma tabela falsa para forçar a falha de comparação
    conn.commit()
    
    actual_schema_with_drift = get_current_schema(conn)
    # O sistema de migração esperaria 'email' e 'phone', mas o esquema real (se fosse um sistema robusto) falharia ao encontrar a estrutura esperada.
    # Neste teste simplificado, a comparação de dicionários mostrará a discrepância se a estrutura real for diferente da esperada.
    detect_drift(expected_schema_v1, actual_schema_with_drift)
    
    # 5. Rollback Testado
    # Revertendo a V1
    rollback_migration(conn, 1)
    
    # 6. Verificação Pós-Rollback
    actual_schema_after_rollback = get_current_schema(conn)
    detect_drift(expected_schema_v1, actual_schema_after_rollback) # Deve detectar drift novamente se o rollback não for perfeito, mas o objetivo é que o rollback restaure o estado anterior à V1.
    
    # Limpeza
    conn.close()
    os.remove(DB_NAME)
    print("\nExperimento concluído e DB limpo.")