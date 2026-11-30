import uuid
import time

# Simulação de um contexto de rastreamento (Trace ID e Span ID)
class TraceContext:
    def __init__(self, trace_id=None, span_id=None):
        self.trace_id = trace_id or str(uuid.uuid4())
        self.span_id = span_id or str(uuid.uuid4())

    def next_span(self):
        # Simula a criação de um novo span dentro do contexto
        new_span = TraceContext(self.trace_id, str(uuid.uuid4()))
        return new_span

def service_a_process(context: TraceContext, data: dict) -> TraceContext:
    """Simula o Service A consumindo de uma fila (assíncrono)"""
    print(f"--- Service A: Processando {data['entity']} com TraceID: {context.trace_id}")
    time.sleep(0.01)
    # Cria um novo span para a operação de A
    new_context = context.next_span()
    return new_context

def service_b_persist(context: TraceContext, data: dict) -> TraceContext:
    """Simula o Service B persistindo no DB"""
    print(f"--- Service B: Persistindo {data['entity']} com TraceID: {context.trace_id}")
    time.sleep(0.01)
    # Cria um novo span para a operação de B
    new_context = context.next_span()
    return new_context

def api_gateway_entry(initial_data: dict) -> TraceContext:
    """Simula a entrada no API Gateway (início da transação)"""
    print(f"*** API Gateway: Iniciando transação para {initial_data['entity']} ***")
    initial_context = TraceContext()
    return initial_context

# --- Execução do Fluxo (Gateway -> Service A -> Service B) ---
initial_data = {"entity": "Order", "payload": "..."}

# 1. Gateway inicia o contexto
context = api_gateway_entry(initial_data)

# 2. Service A processa (simulando consumo de fila)
context = service_a_process(context, initial_data)

# 3. Service B persiste
context = service_b_persist(context, initial_data)

print("\n--- Resultado Observável ---")
print(f"Transação concluída com sucesso.")
print(f"Trace ID Final: {context.trace_id}")
print("Lineage capturado: Gateway -> Service A (Assíncrono) -> Service B.")