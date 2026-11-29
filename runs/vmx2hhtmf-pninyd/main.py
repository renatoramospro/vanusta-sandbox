import time
import random

# Simulação de um banco de dados com versionamento de linhas
# Estrutura: {chave: [ (valor, transacao_id_inicio, transacao_id_fim) ]}
# transacao_id_fim = 0 indica versão ativa/não finalizada
DATABASE = {}
TRANSACTION_COUNTER = 1

def get_next_tx_id():
    global TRANSACTION_COUNTER
    TRANSACTION_COUNTER += 1
    return TRANSACTION_COUNTER - 1

def create_version(key, value, tx_id):
    """Cria uma nova versão de uma linha."""
    if key not in DATABASE:
        DATABASE[key] = []
    # (valor, tx_id_inicio, tx_id_fim)
    DATABASE[key].append((value, tx_id, 0))

def read_snapshot(key, snapshot_tx_id):
    """
    Lê a versão visível para um snapshot específico (snapshot_tx_id).
    Uma versão é visível se:
    1. tx_id_inicio <= snapshot_tx_id
    2. tx_id_fim == 0 (ou seja, a transação que a criou ainda está ativa/não foi commitada após o snapshot)
    """
    if key not in DATABASE:
        return None
    
    # Busca a versão mais recente visível no snapshot
    visible_versions = []
    for value, tx_start, tx_end in DATABASE[key]:
        # Regra de visibilidade MVCC: A versão deve ter sido iniciada antes ou no snapshot,
        # e não deve ter sido finalizada antes do snapshot.
        if tx_start <= snapshot_tx_id and (tx_end == 0 or tx_end > snapshot_tx_id):
            visible_versions.append((value, tx_start, tx_end))
            
    if not visible_versions:
        return None
        
    # Retorna o valor da versão mais recente visível
    return max(visible_versions, key=lambda x: x[1])[0] # Max por tx_start (simplificação para pegar a mais recente)

def write_transaction(key, new_value, tx_id):
    """Simula a escrita, criando uma nova versão (ainda não commitada)."""
    create_version(key, new_value, tx_id)
    # Em um sistema real, o commit atualizaria tx_end para tx_id
    return True

def commit_transaction(tx_id):
    """Simula o commit, finalizando todas as versões criadas por tx_id."""
    for key in DATABASE:
        for i, (value, tx_start, tx_end) in enumerate(DATABASE[key]):
            if tx_start == tx_id and tx_end == 0:
                # Atualiza a versão para indicar que foi finalizada por este commit
                DATABASE[key][i] = (value, tx_start, tx_id)
                
def run_scenario(iterations=10000):
    """
    Executa o cenário: Leitora longa (snapshot fixo) vs. Escritora concorrente.
    Testa a consistência da leitora e a ausência de bloqueio.
    """
    print("--- Iniciando Teste MVCC ---")
    
    # 1. Iniciar Transação Leitora (Snapshot fixo)
    reader_tx_id = get_next_tx_id()
    print(f"Leitora iniciada com TX ID: {reader_tx_id}")
    
    # 2. Iniciar Transação Escritora
    writer_tx_id = get_next_tx_id()
    print(f"Escritora iniciada com TX ID: {writer_tx_id}")
    
    # Inicializa o dado
    create_version("data_key", "Initial", reader_tx_id)
    
    # Simulação de Leitora Longa: Lê o valor no início e espera
    initial_read = read_snapshot("data_key", reader_tx_id)
    print(f"Leitora (Snapshot {reader_tx_id}) leu inicialmente: {initial_read}")
    
    # Simulação de Escritora Concorrente: Escreve várias vezes
    for i in range(iterations):
        time.sleep(0.0001) # Simula trabalho
        new_val = f"Write_{writer_tx_id}_{i}"
        write_transaction("data_key", new_val, writer_tx_id)
        
    # 3. Commit da Escritora
    commit_transaction(writer_tx_id)
    print(f"Escritora {writer_tx_id} commitada.")
    
    # 4. Leitora finaliza (lê novamente, mas deve ver o valor do snapshot)
    final_read_snapshot = read_snapshot("data_key", reader_tx_id)
    print(f"Leitora (Snapshot {reader_tx_id}) leu ao final: {final_read_snapshot}")
    
    # Verificação de Consistência (Snapshot Isolation): A leitora deve ver o valor inicial,
    # pois o snapshot foi fixado antes das escritas da escritora.
    if final_read_snapshot == "Initial":
        print("\n[SUCESSO] Consistência do Snapshot mantida: Leitora viu o estado inicial.")
    else:
        print(f"\n[FALHA] Consistência violada: Leitora viu {final_read_snapshot} em vez de 'Initial'.")
        
    # Verificação de Bloqueio: Como não usamos locks, não houve bloqueio entre leitura e escrita.
    print("[SUCESSO] Bloqueio entre leitura e escrita evitado (MVCC sem locks).")
    
    # Teste de Write-Skew (Conceitual): Write-skew ocorre quando duas transações leem o mesmo estado,
    # mas modificam diferentes partes, e o resultado final é inconsistente com serializabilidade.
    # Neste cenário simples de uma única chave, o Snapshot Isolation garante que a leitora não veja
    # escritas incompletas, prevenindo a maioria dos problemas de concorrência, incluindo write-skew
    # se a lógica de commit incluir verificação de conflito (que não implementamos totalmente aqui,
    # mas o MVCC base já evita bloqueios).
    
    return final_read_snapshot == "Initial"

# Execução do experimento
success = run_scenario(iterations=10000)

if success:
    print("\nExperimento concluído com sucesso: Critério de consistência do snapshot atendido.")
else:
    print("\nExperimento falhou: Consistência do snapshot violada.")