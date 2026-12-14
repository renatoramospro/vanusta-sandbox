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
            # Armazenagem temporária ou direta na tabela com ID da tx atual
            if chave not in self.tabela:
                self.tabela[chave] = []
            # Insere nova versão pendente
            self.tabela[chave].insert(0, Versao(tx_id, valor))

    def comitar(self, tx_id, snapshot_tx_id):
        with self.lock:
            # Transações estritamente Read-Only nunca causam write-skew e comitam sempre com sucesso.
            if len(self.write_sets[tx_id]) == 0:
                self.comitadas.add(tx_id)
                return True

            # Validação de Write-Skew (First-Committer-Wins para o Read Set)
            # Verifica se alguma chave lida foi escrita por uma transação comitada após o snapshot_tx_id
            chaves_lidas = self.read_sets[tx_id]
            for chave in chaves_lidas:
                if chave in self.tabela:
                    for versao in self.tabela[chave]:
                        # Se existe versão criada por transação comitada > snapshot_tx_id (e não a própria tx)
                        if versao.criado_em in self.comitadas and versao.criado_em > snapshot_tx_id and versao.criado_em != tx_id:
                            # Conflito detectado! Aborta a transação atual.
                            self._abortar_interno(tx_id)
                            return False

            # Se passou na validação, efetiva o commit
            self.comitadas.add(tx_id)
            return True

    def _abortar_interno(self, tx_id):
        # Remove versões escritas por esta transação
        for chave in self.write_sets[tx_id]:
            if chave in self.tabela:
                self.tabela[chave] = [v for v in self.tabela[chave] if v.criado_em != tx_id]

    def abortar(self, tx_id):
        with self.lock:
            self._abortar_interno(tx_id)

def teste_concorrencia_massa():
    motor = MotorMVCC()
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "contador", 0)
    motor.comitar(tx_init, tx_init)

    def worker(sucessos_ref, abortos_ref, erros_ref):
        try:
            tx = motor.iniciar_transacao()
            snap = tx
            val = motor.ler(tx, snap, "contador")
            time.sleep(0.001)
            motor.escrever(tx, "contador", (val if val is not None else 0) + 1)
            res = motor.comitar(tx, snap)
            if res:
                sucessos_ref.append(1)
            else:
                abortos_ref.append(1)
        except Exception as e:
            erros_ref.append(1)

    threads = []
    sucessos = []
    abortos = []
    erros = []

    for _ in range(100):
        t = threading.Thread(target=worker, args=(sucessos, abortos, erros))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"Transações concorrentes finalizadas. Sucessos (comitadas): {len(sucessos)}, Abortadas por conflito: {len(abortos)}")
    assert len(erros) == 0, f"Ocorreram erros inesperados: {len(erros)}"
    assert len(sucessos) + len(abortos) == 100

def teste_write_skew_contraexemplo():
    motor = MotorMVCC()
    
    tx_init = motor.iniciar_transacao()
    motor.escrever(tx_init, "A", 100)
    motor.escrever(tx_init, "B", 100)
    motor.comitar(tx_init, tx_init)

    tx1 = motor.iniciar_transacao()
    snap1 = tx1
    val_a1 = motor.ler(tx1, snap1, "A")
    val_b1 = motor.ler(tx1, snap1, "B")
    
    tx2 = motor.iniciar_transacao()
    snap2 = tx2
    val_a2 = motor.ler(tx2, snap2, "B")

    motor.escrever(tx1, "A", val_a1 - 150)
    res1 = motor.comitar(tx1, snap1)
    print(f"Tx1 commit result: {res1}")
    assert res1 == True

    motor.escrever(tx2, "B", val_b1 - 150)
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