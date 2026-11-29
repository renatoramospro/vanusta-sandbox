import sqlite3
import os

DB_NAME = "test_schema.db"

# Definição do esquema esperado após V1 (Adição de 'phone' em users)
expected_schema_v1 = {
    "users": {"id": "INTEGER", "username": "TEXT", "email": "TEXT", "phone": "TEXT"},
    "products": {"id": "INTEGER", "name": "TEXT", "price": "REAL"}
}

def setup_db(conn):
    """Configura o esquema inicial (Tabelas: users, products, orders)"""
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS users;")
    cursor.execute("DROP TABLE IF EXISTS products;")
    cursor.execute("DROP TABLE IF EXISTS orders;")
    
    # users: PK (Esquema Base)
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
    """Consulta PRAGMA table_info para obter o esquema real."""
    cursor = conn.cursor()
    
    def fetch_table_info(table_name):
        cursor.execute(f"PRAGMA table_info({table_name});")
        # Retorna {nome_coluna: tipo_coluna}
        return {row[1]: row[2] for row in cursor.fetchall()}

    users_schema = fetch_table_info("users")
    products_schema = fetch_table_info("products")
    
    return {"users": users_schema, "products": products_schema}

def detect_drift(expected, actual):
    """Compara o esquema esperado com o real e reporta."""
    drift_detected = False
    print("--- Verificando Drift ---")
    
    for table, expected_cols in expected.items():
        actual_cols = actual.get(table, {})
        
        # Verifica se todas as colunas esperadas estão presentes e com tipo correspondente
        for col, exp_type in expected_cols.items():
            if col not in actual_cols or actual_cols[col] != exp_type:
                print(f"❌ DRIFT DETECTADO na tabela {table}: Coluna '{col}' esperada como {exp_type}, mas encontrada {actual_cols.get(col, 'N/A')}.")
                drift_detected = True
        
        # Verifica se há colunas extras no esquema real (não esperadas)
        for col in actual_cols:
            if col not in expected_cols:
                print(f"❌ DRIFT DETECTADO na tabela {table}: Coluna extra '{col}' encontrada.")
                drift_detected = True

    if not drift_detected:
        print("✅ Nenhum drift detectado.")
    return drift_detected

def apply_migration(conn, migration_version):
    """Aplica a migração V1: Adicionar coluna 'phone' em users."""
    print(f"--- Aplicando Migração V{migration_version}: Adicionar coluna 'phone' em users ---")
    # SQLite: Adicionar coluna requer ALTER TABLE ADD COLUMN
    conn.execute("ALTER TABLE users ADD COLUMN phone TEXT;")
    conn.commit()

def rollback_migration(conn, migration_version):
    """Rollback da V1: Remover coluna 'phone' de users."""
    print(f"--- Executando Rollback da Migração V{migration_version} ---")
    # SQLite: Remover coluna requer ALTER TABLE DROP COLUMN
    conn.execute("ALTER TABLE users DROP COLUMN phone;")
    conn.commit()

def simulate_drift(conn):
    """Simula drift alterando o esquema manualmente (adicionando coluna não mapeada)."""
    print("\n--- SIMULANDO DRIFT MANUAL (Adição de coluna 'notes' em users) ---")
    # Simulação de alteração manual que o sistema de migração não conhece
    conn.execute("ALTER TABLE users ADD COLUMN notes TEXT;")
    conn.commit()

def main():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        
    conn = sqlite3.connect(DB_NAME)
    setup_db(conn)
    
    # 1. Aplica Migração V1
    apply_migration(conn, 1)
    
    # 2. Detecta Drift (Deve ser OK)
    actual_schema_v1 = get_current_schema(conn)
    detect_drift(expected_schema_v1, actual_schema_v1)
    
    # 3. Simula Drift Manual
    simulate_drift(conn)
    
    # 4. Detecta Drift (Deve detectar o 'notes' extra)
    actual_schema_drifted = get_current_schema(conn)
    detect_drift(expected_schema_v1, actual_schema_drifted)
    
    # 5. Rollback Testado (Reverte V1)
    rollback_migration(conn, 1)
    
    # 6. Verificação Pós-Rollback (Deve retornar ao estado inicial, sem 'phone')
    actual_schema_after_rollback = get_current_schema(conn)
    # Nota: O rollback remove 'phone', mas o drift 'notes' permanece, pois o rollback só reverte a V1.
    # O objetivo é que o rollback não cause perda de dados e restaure o estado *anterior* à V1.
    print("\n--- Verificando Estado Pós-Rollback (Comparando com Esquema Base) ---")
    # Para este teste, verificamos se 'phone' foi removido e se o rollback foi sintaticamente seguro.
    # A detecção de drift aqui deve mostrar o 'notes' (drift persistente), mas o rollback em si deve ser seguro.
    detect_drift(expected_schema_v1, actual_schema_after_rollback) 
    
    # Limpeza
    conn.close()
    os.remove(DB_NAME)
    print("\nExperimento concluído e DB limpo.")

if __name__ == "__main__":
    main()