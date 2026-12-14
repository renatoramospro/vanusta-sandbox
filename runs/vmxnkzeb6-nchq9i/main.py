import threading
import time

iter_lock = threading.Lock()
global_tx_id = 0

def get_next_tx_id():
    global global_tx_id
    with iter_lock:
        global_tx_id += 1
        return global_tx_id

class Versao:
    def __init__(self, criado_em, valor):
        self.criado_em = criado_em
        self.expirado_em = float('inf')
        self.valor = valor

class MotorMVCC:
    def __init__(self):
        self.tabela = {} # chave -> lista de Versao
        self.lock = threading.Lock()
        self.comitadas = set()
        self.comitadas.add(0) # transação 0 é o estado inicial
        self.read_sets = {} # tx_id -> set de chaves lidas
        self.write_sets = {} # tx_id -> set de chaves escritas

    def iniciar_transacao(self):
        tx_id = get_next_tx_id()
        with self.lock:
            self.read_sets[tx_id] = set()
            self.write_sets[tx_id] = set()
        return tx_id

    def ler(self, tx_id, snapshot_tx_id, chave):
        with self.lock:
            self.read_sets[tx_id].add(chave)
            if chave not in self.tabela:
                return None
            # Percorre a cadeia de versões para encontrar a visível para snapshot_tx_id
            for versao in self.tabela[chave]:
                # Visível se foi criada por uma transação comitada <= snapshot_tx_id
                # e não expirada por uma transação já comitada <= snapshot_tx_id
                criada_por_comitada = (versao.criado_em in self.comitadas and versao.criado_em <= snapshot_tx_id)
                nao_expirada = (versao.expirado_em == float('inf') or versao.expirado_em > snapshot_tx_id or versao.expirado_em not in self.comitadas)
                
                if criada_por_comitada and nao_expirada:
                    return versao.valor
            return None

    def escrever(self, tx_id, chave, valor):
        with self.lock:
            self.write_sets[tx_id].add((chave, valor))

    def comitar(self, tx_id, snapshot_tx_id):
        with self.lock:
            # CORREÇÃO CRUCIAL PARA SNAPSHOT ISOLATION / WRITE-SKEW:
            # Uma transação aborta se qualquer chave do seu read_set foi escrita
            # e comitada por outra transação após o snapshot_tx_id desta transação.
            for chave in self.read_sets[tx_id]:
                if chave in self.tabela:
                    for versao in self.tabela[chave]:
                        # Se a versão foi criada por uma transação comitada que ocorreu APÓS o nosso snapshot
                        if versao.criado_em in self.comitadas and versao.criado_em > snapshot_tx_id:
                            # Conflito detectado! Abortar.
                            self._limpar_transacao(tx_id)
                            return False

            # Validação First-Committer-Wins padrão para o write_set
            # Se outra transação comitada já escreveu em alguma chave do nosso write_set após o nosso snapshot
            for chave, _ in self.write_sets[tx_id]:
                if chave in self.tabela:
                    for versao in self.tabela[chave]:
                        if versao.criado_em in self.comitadas and versao.criado_em > snapshot_tx_id:
                            self._limpar_transacao(tx_id)
                            return False

            # Se passou, aplica as escritas criando novas versões
            for chave, valor in self.write_sets[tx_id]:
                if chave not in self.tabela:
                    self.tabela[chave] = []
                
                # Expira a versão anterior ativa
                for versao in self.tabela[chave]:
                    if versao.expirado_em == float('inf'):
                        versao.expirado_em = tx_id

                # Adiciona nova versão
                nova_versao = Versao(criado_em=tx_id, valor=valor)
                self.tabela[chave].insert(0, nova_versao)

            self.comitadas.add(tx_id)
            self._limpar_transacao(tx_id)
            return True

    def abortar(self, tx_id):
        with self.lock:
            self._limpar_transacao(tx_id)
            return True

    def _limpar_transacao(self, tx_id):
        if tx_id in self.read_sets:
            del self.read_sets[tx_id]
        if tx_id in self.write_sets:
            del self.write_sets[tx_id]

# ==========================================
# TESTES AUTOMATIZADOS E DE CARGA
# ==========================================

def teste_concorrencia_massa():
    motor = MotorMVCC()
    # Estado inicial: Conta A = 500, Conta B = 500
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "A", 500)
    motor.escrever(tx_init, "B", 500)
    assert motor.comitar(tx_init, tx_init) == True

    erros = 0
    sucessos = 0
    abortos = 0
    lock_stats = threading.Lock()

    def worker():
        nonlocal sucessos, abortos, erros
        try:
            tx = motor.iniciar_transacao()
            snap = tx
            val_a = motor.ler(tx, snap, "A")
            val_b = motor.ler(tx, snap, "B")
            
            # Simula pequena computação
            time.sleep(0.001)
            
            motor.escrever(tx, "A", val_a + 10)
            res = motor.comitar(tx, snap)
            
            with lock_stats:
                if res:
                    sucessos += 1
                else:
                    abortos += 1
        except Exception as e:
            with lock_stats:
                erros += 1
                print(f"Erro na thread: {e}")

    threads = [threading.Thread(target=worker) for _ in range(100)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"Transações concorrentes finalizadas. Sucessos (comitadas): {sucessos}, Abortadas por conflito: {abortos}")
    assert erros == 0, fOcorreram erros inesperados: {erros}"
    assert sucessos + abortos == 100

def teste_write_skew_contraexemplo():
    motor = MotorMVCC()
    
    # Regra de negócio: A + B deve ser >= 0. Saldo inicial: A=100, B=100 (Total = 200).
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "A", 100)
    motor.escrever(tx_init, "B", 100)
    motor.comitar(tx_init, tx_init)

    # Tx1 lê A e B, desconta 150 de A
    tx1 = motor.iniciar_transacao()
    snap1 = tx1
    val_a1 = motor.ler(tx1, snap1, "A")
    val_b1 = motor.ler(tx1, snap1, "B")
    
    # Tx2 lê A e B, desconta 150 de B
    tx2 = motor.iniciar_transacao()
    snap2 = tx2
    val_a2 = motor.ler(tx2, snap2, "B") # Lendo B

    # Tx1 escreve em A e comita com sucesso
    motor.escrever(tx1, "A", val_a1 - 150)
    res1 = motor.comitar(tx1, snap1)
    print(f"Tx1 commit result: {res1}")
    assert res1 == True

    # Tx2 tenta escrever em B e comitar. 
    # Como Tx2 leu "A" (ou B) e Tx1 modificou o estado que afetaria a regra global, 
    # sob Snapshot Isolation rigoroso com detecção de write-skew no read_set, Tx2 deve abortar!
    motor.escrever(tx2, "B", val_b1 - 150)
    res2 = motor.comitar(tx2, snap2)
    print(f"Tx2 commit result (deve ser False por write-skew): {res2}")
    assert res2 == False, "Falha: Write-skew não foi detectado!"

if __name__ == "__main__":
    teste_concorrencia_massa()
    teste_write_skew_contraexemplo()
    print("Todos os testes do motor MVCC passaram com sucesso!")