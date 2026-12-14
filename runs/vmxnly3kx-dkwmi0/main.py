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
            for versao in self.tabela[chave]:
                criada_por_comitada = (versao.criado_em in self.comitadas and versao.criado_em <= snapshot_tx_id)
                nao_expirada = (versao.expirado_em == float('inf') or versao.expirado_em > snapshot_tx_id)
                if criada_por_comitada and nao_expirada:
                    return versao.valor
            return None

    def escrever(self, tx_id, chave, valor):
        with self.lock:
            self.write_sets[tx_id].add(chave)
            if chave not in self.tabela:
                self.tabela[chave] = []
            # Adiciona nova versão pendente
            nova_versao = Versao(criado_em=tx_id, valor=valor)
            self.tabela[chave].append(nova_versao)

    def comitar(self, tx_id, snapshot_tx_id):
        with self.lock:
            w_set = self.write_sets.get(tx_id, set())
            r_set = self.read_sets.get(tx_id, set())

            # Transações Read-Only (sem escrita) nunca causam conflito de escrita
            if len(w_set) > 0:
                # Verificação de Write-Skew / First-Committer-Wins:
                # Se qualquer chave lida por esta transação foi escrita e comitada 
                # por outra transação concorrente após o snapshot desta transação, abortar.
                for chave in r_set:
                    if chave in self.tabela:
                        for versao in self.tabela[chave]:
                            # Se a versão foi criada por uma transação comitada
                            # após o snapshot da transação atual, há conflito de escrita/leitura (Write-Skew)
                            if versao.criado_em in self.comitadas and versao.criado_em > snapshot_tx_id:
                                # Abortar transação limpando versões pendentes
                                self._abortar_interno(tx_id)
                                return False

            # Validação First-Committer-Wins em cima do write_set direto
            for chave in w_set:
                for versao in self.tabela[chave]:
                    if versao.criado_em != tx_id and versao.criado_em in self.comitadas and versao.criado_em > snapshot_tx_id:
                        self._abortar_interno(tx_id)
                        return False

            # Efetivar commit
            self.comitadas.add(tx_id)
            return True

    def _abortar_interno(self, tx_id):
        w_set = self.write_sets.get(tx_id, set())
        for chave in w_set:
            if chave in self.tabela:
                # Remove versões criadas por esta transação abortada
                self.tabela[chave] = [v for v in self.tabela[chave] if v.criado_em != tx_id]

    def abortar(self, tx_id):
        with self.lock:
            self._abortar_interno(tx_id)

def teste_concorrencia_massa():
    motor = MotorMVCC()
    # Inicializa contas A e B
    tx0 = motor.iniciar_transacao()
    motor.escrever(tx0, "A", 500)
    motor.escrever(tx0, "B", 500)
    assert motor.comitar(tx0, tx0) == True

    sucessos = 0
    erros = 0
    lock = threading.Lock()

    def worker():
        nonlocal sucessos, erros
        try:
            tx = motor.iniciar_transacao()
            snap = tx
            val = motor.ler(tx, snap, "A")
            motor.escrever(tx, "A", val + 1)
            if motor.comitar(tx, snap):
                with lock:
                    sucessos += 1
            else:
                with lock:
                    erros += 1
        except Exception:
            with lock:
                erros += 1

    threads = [threading.Thread(target=worker) for _ in range(50)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"Transações concorrentes finalizadas. Sucessos (comitadas): {sucessos}, Abortadas por conflito: {erros}")
    assert erros == 0, f"Ocorreram erros inesperados: {erros}"

def teste_write_skew_contraexemplo():
    # Cenário clássico de Write-Skew:
    # Saldo total em A + B deve ser >= 0. A=500, B=500 (Total = 1000).
    # Tx1 lê A e B, quer subtrair 600 de A (desde que A+B >= 600).
    # Tx2 lê A e B, quer subtrair 600 de B (desde que A+B >= 600).
    # Ambas comitariam em Snapshot Isolation ingênuo, resultando em saldo negativo (-100).
    # Com a detecção correta de write-skew, uma delas deve ser abortada.
    
    motor = MotorMVCC()
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "A", 500)
    motor.escrever(tx_init, "B", 500)
    motor.comitar(tx_init, tx_init)

    tx1 = motor.iniciar_transacao()
    snap1 = tx1
    val_a1 = motor.ler(tx1, snap1, "A")
    val_b1 = motor.ler(tx1, snap1, "B")
    
    tx2 = motor.iniciar_transacao()
    snap2 = tx2
    val_a2 = motor.ler(tx2, snap2, "A")
    val_b2 = motor.ler(tx2, snap2, "B")

    # Tx1 modifica A
    motor.escrever(tx1, "A", val_a1 - 600)
    res1 = motor.comitar(tx1, snap1)
    print(f"Tx1 commit result: {res1}")
    assert res1 == True

    # Tx2 modifica B e tenta comitar. Como Tx2 leu "A" e Tx1 modificou "A" após o snapshot de Tx2, deve ocorrer write-skew!
    motor.escrever(tx2, "B", val_b2 - 600)
    res2 = motor.comitar(tx2, snap2)
    print(f"Tx2 commit result (deve ser False por write-skew): {res2}")
    assert res2 == False, "Falha: Write-skew não foi detectado!"

def teste_readonly_nao_abortada():
    motor = MotorMVCC()
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "X", 500)
    motor.comitar(tx_init, tx_init)

    # Transação Read-Only lê X
    tx_ro = motor.iniciar_transacao()
    snap_ro = tx_ro
    val = motor.ler(tx_ro, snap_ro, "X")
    assert val == 500

    # Transação concorrente modifica X e comita
    tx_w = motor.iniciar_transacao()
    motor.escrever(tx_w, "X", 999)
    assert motor.comitar(tx_w, tx_w) == True

    # Transação Read-Only tenta comitar e DEVE ter sucesso pois é somente leitura
    res_ro = motor.comitar(tx_ro, snap_ro)
    print(f"Read-Only commit result (deve ser True): {res_ro}")
    assert res_ro == True, "Transação Read-Only foi abortada incorretamente!"

if __name__ == "__main__":
    teste_concorrencia_massa()
    teste_write_skew_contraexemplo()
    teste_readonly_nao_abortada()
    print("Todos os testes do motor MVCC passaram com sucesso absoluto!")