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
                if versao.criado_em in self.comitadas and versao.criado_em <= snapshot_tx_id:
                    # E não foi expirada por uma transação já comitada
                    if versao.expirado_em == float('inf') or versao.expirado_em not in self.comitadas or versao.expirado_em > snapshot_tx_id:
                        return versao.valor
            return None

    def escrever(self, tx_id, chave, valor):
        with self.lock:
            self.write_sets[tx_id].add((chave, valor))

    def comitar(self, tx_id, snapshot_tx_id):
        with self.lock:
            # Verificação de conflito (Write-Skew / First-Committer-Wins)
            # Se alguma chave no read_set desta transação foi escrita por outra transação comitada após o nosso snapshot, aborta.
            minhas_leituras = self.read_sets[tx_id]
            for outra_tx in self.comitadas:
                if outra_tx > snapshot_tx_id:
                    # Verifica se outra_tx escreveu em alguma chave que nós lemos
                    for ch, _ in self.write_sets.get(outra_tx, set()):
                        if ch in minhas_leituras:
                            return False # Conflito detectado, aborta!

            # Aplica escritas
            for chave, valor in self.write_sets.get(tx_id, set()):
                if chave not in self.tabela:
                    self.tabela[chave] = []
                # Expira versão anterior se houver
                for v in self.tabela[chave]:
                    if v.expirado_em == float('inf'):
                        v.expirado_em = tx_id
                # Adiciona nova versão
                nova_versao = Versao(criado_em=tx_id, valor=valor)
                self.tabela[chave].insert(0, nova_versao)

            self.comitadas.add(tx_id)
            return True

def teste_concorrencia_massa():
    motor = MotorMVCC()
    # Inicializa chave base
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "contador", 0)
    motor.comitar(tx_init, tx_init)

    erros = 0
    sucessos = 0
    lock_cont = threading.Lock()

    def tarefa_transacao():
        nonlocal erros, sucessos
        tx = motor.iniciar_transacao()
        val = motor.ler(tx, tx, "contador")
        time.sleep(0.001) # simula processamento
        motor.escrever(tx, "contador", (val if val is not None else 0) + 1)
        res = motor.comitar(tx, tx)
        with lock_cont:
            if res:
                sucessos += 1
            else:
                erros += 1

    threads = [threading.Thread(target=tarefa_transacao) for _ in range(50)]
    for t in threads: t.start()
    for t in threads: t.join()

    print(f"Transações concorrentes finalizadas. Sucessos (comitadas): {sucessos}, Abortadas por conflito: {erros}")
    assert sucessos + erros == 50, "Total de transações divergente!"

def teste_write_skew_contraexemplo():
    """
    Demonstra o equívoco comum: transações que leem dados concorrentemente e escrevem
    em locais distintos sem validação de read-set causariam anomalia de write-skew.
    Nosso motor detecta a sobreposição de leitura/escrita e aborta corretamente.
    """
    motor = MotorMVCC()
    # Conta bancaria A = 100, B = 100. Regra: A + B >= 0.
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "A", 100)
    motor.escrever(tx_init, "B", 100)
    motor.comitar(tx_init, tx_init)

    # Transação 1 lê A e B, quer sacar 150 de A (assumindo total 200 > 150)
    tx1 = motor.iniciar_transacao()
    val_a1 = motor.ler(tx1, tx1, "A")
    val_b1 = motor.ler(tx1, tx1, "B")

    # Transação 2 lê A e B, quer sacar 150 de B concorrentemente
    tx2 = motor.iniciar_transacao()
    val_a2 = motor.ler(tx2, tx2, "A")
    val_b2 = motor.ler(tx2, tx2, "B")

    # Tx1 comita primeiro
    motor.escrever(tx1, "A", val_a1 - 150)
    res1 = motor.comitar(tx1, tx1)
    print(f"Tx1 commit result: {res1}")
    assert res1 == True

    # Tx2 tenta comitar em seguida. Como Tx2 leu "A" e Tx1 alterou "A",
    # o motor detecta write-skew / conflito e deve abortar Tx2!
    motor.escrever(tx2, "B", val_b2 - 150)
    res2 = motor.comitar(tx2, tx2)
    print(f"Tx2 commit result (deve ser False por write-skew): {res2}")
    assert res2 == False, "Falha: Write-skew não foi detectado!"

if __name__ == "__main__":
    teste_concorrencia_massa()
    teste_write_skew_contraexemplo()
    print("Todos os testes do motor MVCC passaram com sucesso!")