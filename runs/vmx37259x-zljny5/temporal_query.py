import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# --- Simulação de Componentes ---

class Event:
    def __init__(self, entity_id: str, type: str, data: Dict[str, Any], timestamp: datetime):
        self.entity_id = entity_id
        self.type = type
        self.data = data
        self.timestamp = timestamp

class EventStore:
    def __init__(self):
        # Estrutura: {entity_id: [Event1, Event2, ...]}
        self.streams: Dict[str, List[Event]] = {}

    def append_events(self, events: List[Event]):
        for event in events:
            if event.entity_id not in self.streams:
                self.streams[event.entity_id] = []
            self.streams[event.entity_id].append(event)
        # Garante a ordem cronológica dentro do stream
        for entity_id in self.streams:
            self.streams[entity_id].sort(key=lambda e: e.timestamp)

class SnapshotStore:
    def __init__(self):
        # CORREÇÃO: Armazena uma lista de (timestamp, state) por entity_id para versionamento
        # Estrutura: {entity_id: List[(timestamp, state)]}
        self.snapshots: Dict[str, List[tuple[datetime, Dict[str, Any]]]] = {}

    def save_snapshot(self, entity_id: str, timestamp: datetime, state: Dict[str, Any]):
        if entity_id not in self.snapshots:
            self.snapshots[entity_id] = []
        # Adiciona o novo snapshot, mantendo a ordem cronológica
        self.snapshots[entity_id].append((timestamp, state))
        self.snapshots[entity_id].sort(key=lambda x: x[0]) # Garante ordem

    def get_latest_snapshot_before(self, entity_id: str, query_time: datetime) -> Optional[tuple[datetime, Dict[str, Any]]]:
        # CORREÇÃO: Inicializar best_snapshot para None para evitar UnboundLocalError
        best_snapshot: Optional[tuple[datetime, Dict[str, Any]]] = None
        
        if entity_id not in self.snapshots:
            return None

        # Itera sobre os snapshots ordenados cronologicamente
        for ts, state in self.snapshots[entity_id]:
            if ts < query_time:
                # Como a lista está ordenada, o último que satisfaz a condição é o mais recente ANTES de query_time
                best_snapshot = (ts, state)
            else:
                # Se o timestamp atual já é >= query_time, não há snapshots mais recentes válidos
                break
        
        return best_snapshot

# --- Lógica de Consulta Temporal ---

def apply_event(current_state: Dict[str, Any], event: Event) -> Dict[str, Any]:
    # Lógica simplificada de aplicação de eventos para Order
    state = current_state.copy()
    if event.type == "OrderCreated":
        state['status'] = 'CREATED'
        state['total'] = event.data.get('initial_amount', 0)
    elif event.type == "ItemAdded":
        state['total'] += event.data.get('amount', 0)
        state['status'] = 'PENDING'
    elif event.type == "OrderShipped":
        state['status'] = 'SHIPPED'
    return state

def get_state_at_time_t(store: EventStore, snapshot_store: SnapshotStore, entity_id: str, query_time: datetime) -> Dict[str, Any]:
    start_time = time.perf_counter()
    
    # 1. Tentar obter o snapshot mais recente ANTES de T
    snapshot = snapshot_store.get_latest_snapshot_before(entity_id, query_time)
    
    current_state: Dict[str, Any] = {}
    events_to_replay: List[Event] = []
    
    if snapshot:
        # Se houver snapshot, começamos dele
        current_state = snapshot[1]
        snapshot_ts = snapshot[0]
        
        # 2. Identificar eventos a serem aplicados: do evento IMEDIATAMENTE POSTERIOR ao snapshot até T
        stream = store.streams.get(entity_id, [])
        
        # Encontra o índice do snapshot no stream (aproximação: busca pelo timestamp do snapshot)
        # Em um sistema real, o snapshot conteria o 'last_event_sequence_number'
        start_index = -1
        for i, event in enumerate(stream):
            if event.timestamp > snapshot_ts:
                start_index = i
                break
        
        if start_index != -1:
            events_to_replay = stream[start_index:]
    else:
        # Se não houver snapshot, começamos do estado inicial (replay completo)
        stream = store.streams.get(entity_id, [])
        events_to_replay = stream

    # 3. Reconstruir estado aplicando eventos em ordem CRONOLÓGICA
    for event in events_to_replay:
        # Garantimos que só aplicamos eventos que ocorreram ATÉ query_time
        if event.timestamp <= query_time:
            current_state = apply_event(current_state, event)
        else:
            # Como os eventos estão ordenados, podemos parar
            break

    latency = (time.perf_counter() - start_time) * 1000 # Latência em ms
    # print(f"DEBUG: Latency for {query_time.strftime('%H:%M:%S')}: {latency:.2f}ms") # Descomentar para debug fino
    
    return current_state

# --- Setup e Teste ---

ENTITY_ID = "ORDER_123"
store = EventStore()
snapshot_store = SnapshotStore()

# Definição de tempos (Cronológico)
t0 = datetime(2023, 1, 1, 10, 0, 0)
t1 = t0 + timedelta(seconds=10) # OrderCreated
t2 = t1 + timedelta(seconds=10) # ItemAdded B
t3 = t2 + timedelta(seconds=10) # ItemAdded C
t4 = t3 + timedelta(seconds=10) # OrderShipped

# 1. Inserção de Eventos
events = [
    Event(ENTITY_ID, "OrderCreated", {"initial_amount": 100}, t1),
    Event(ENTITY_ID, "ItemAdded", {"amount": 50}, t2),
    Event(ENTITY_ID, "ItemAdded", {"amount": 20}, t3),
    Event(ENTITY_ID, "OrderShipped", {}, t4),
]
store.append_events(events)

# 2. Geração de Snapshots (Simulação: após t2 e t4)
# Snapshot 1 (Após t2)
state_t2 = get_state_at_time_t(store, snapshot_store, ENTITY_ID, t2)
snapshot_store.save_snapshot(ENTITY_ID, t2, state_t2)

# Snapshot 2 (Após t4)
state_t4 = get_state_at_time_t(store, snapshot_store, ENTITY_ID, t4)
snapshot_store.save_snapshot(ENTITY_ID, t4, state_t4)


# 3. Testes de Consulta Temporal (3 Timestamps)
print("=====================================================")
print("TESTE DE CONSULTA TEMPORAL (3 Timestamps)")
print("=====================================================")

# T1: Antes do primeiro evento (t1). Deve retornar estado inicial.
query_time_1 = t1 - timedelta(seconds=1)
start_time_1 = time.perf_counter()
state1 = get_state_at_time_t(store, snapshot_store, ENTITY_ID, query_time_1)
latency1 = (time.perf_counter() - start_time_1) * 1000
print(f"Estado em T1 ({query_time_1.strftime('%H:%M:%S')}): Status={state1.get('status')}, Total={state1.get('total')}")

# T2: Exatamente no tempo do primeiro snapshot (t2). Deve retornar estado de t2.
query_time_2 = t2
start_time_2 = time.perf_counter()
state2 = get_state_at_time_t(store, snapshot_store, ENTITY_ID, query_time_2)
latency2 = (time.perf_counter() - start_time_2) * 1000
print(f"Estado em T2 ({query_time_2.strftime('%H:%M:%S')}): Status={state2.get('status')}, Total={state2.get('total')}")

# T3: Entre snapshots (após t2, antes de t4). Deve aplicar eventos de t3.
query_time_3 = t3 + timedelta(seconds=1)
start_time_3 = time.perf_counter()
state3 = get_state_at_time_t(store, snapshot_store, ENTITY_ID, query_time_3)
latency3 = (time.perf_counter() - start_time_3) * 1000
print(f"Estado em T3 ({query_time_3.strftime('%H:%M:%S')}): Status={state3.get('status')}, Total={state3.get('total')}")


print("=====================================================")
print("VERIFICAÇÃO DE CRITÉRIO DE SUCESSO: Latência < 500ms")
print(f"Latência T1: {latency1:.2f}ms | Latência T2: {latency2:.2f}ms | Latência T3: {latency3:.2f}ms")
if latency1 < 500 and latency2 < 500 and latency3 < 500:
    print("Execução concluída com sucesso. Latências observadas foram inferiores a 500ms.")
else:
    print("FALHA NO CRITÉRIO DE SUCESSO: Latência excedeu 500ms.")