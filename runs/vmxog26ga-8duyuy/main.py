import sys
import time
from collections import deque

class MockSQE:
    def __init__(self, fd, op_type, buf):
        self.fd = fd
        self.op_type = op_type
        self.buf = buf

class MockCQE:
    def __init__(self, fd, res, user_data):
        self.fd = fd
        self.res = res  # Positivo = bytes processados; Negativo = código de erro
        self.user_data = user_data

class SimulatedIoUringRing:
    def __init__(self, queue_depth):
        self.queue_depth = queue_depth
        self.sq = deque()
        self.cq = deque()
        self.active_buffers = {}

    def get_sqe(self, fd, op_type, buf):
        if len(self.sq) >= self.queue_depth:
            return None  # SQ Cheia: simula io_uring_get_sqe retornando NULL
        sqe = MockSQE(fd, op_type, buf)
        self.sq.append(sqe)
        return sqe

    def submit(self):
        # Simula a chamada de sistema io_uring_enter que processa o lote da SQ para a CQ
        processed_count = 0
        while self.sq:
            sqe = self.sq.popleft()
            # Simulação de resultados do kernel baseada no tipo de operação
            if sqe.fd == -999:  # Simulação intencional de erro (-EAGAIN)
                res = -11  # -EAGAIN
            elif sqe.fd == -888:  # Simulação de EOF
                res = 0
            else:
                res = len(sqe.buf)   sucesso simulado com bytes transferidos
            
            cqe = MockCQE(fd=sqe.fd, res=res, user_data=sqe)
            self.cq.append(cqe)
            processed_count += 1
        return processed_count

    def wait_cqe(self):
        if not self.cq:
            return None
        return self.cq.popleft()

def run_stress_simulation():
    print("Iniciando simulação de multiplexador de eventos (10.000 conexões em lote)...")
    ring = SimulatedIoUringRing(queue_depth=1024)
    
    total_connections = 10000
    successful_ops = 0
    errors_handled = 0
    eof_handled = 0

    # Simulação de submissão em lote (Batching)
    batch_size = 256
    for i in range(total_connections):
        # Injetamos alguns casos de erro e EOF para testar o tratamento de res negativo / zero
        if i == 500:
            fd = -999  # Força erro EAGAIN
        elif i == 1000:
            fd = -888  # Força EOF
        else:
            fd = 100 + (i % 1000)

        buf = f"payload_req_{i}".encode('utf-8')
        
        sqe = ring.get_sqe(fd, op_type="RECV", buf=buf)
        if sqe is None:
            # SQ Cheia: força drenagem imediata do lote
            ring.submit()
            sqe = ring.get_sqe(fd, op_type="RECV", buf=buf)

        # Se atingiu o limite do lote, submete
        if len(ring.sq) >= batch_size:
            ring.submit()

    # Submete o restante pendente na SQ
    ring.submit()

    # Processamento completo da CQ (Completion Queue)
    while True:
        cqe = ring.wait_cqe()
        if cqe is None:
            break
        
        if cqe.res < 0:
            # Tratamento de erro retornado pelo kernel (ex: -EAGAIN)
            errors_handled += 1
        elif cqe.res == 0:
            # Tratamento de EOF (Conexão encerrada pelo cliente)
            eof_handled += 1
        else:
            successful_ops += 1

    print(f"Resultados do teste de estresse:")
    print(f" - Conexões simuladas processadas: {total_connections}")
    print(f" - Operações bem-sucedidas: {successful_ops}")
    print(f" - Erros tratados (cqe->res < 0): {errors_handled}")
    print(f" - EOFs tratados (cqe->res == 0): {eof_handled}")

    assert successful_ops + errors_handled + eof_handled == total_connections, "Contagem de eventos divergente!"
    print("Sucesso: Todas as 10.000 conexões foram processadas em lote sem bloqueio de chamadas individuais!")

if __name__ == "__main__":
    run_stress_simulation()