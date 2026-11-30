import uuid
from typing import List, Dict, Any

# --- Simulação de Componentes OTel e Grafo ---

class Span:
    """Representa um nó no grafo de lineage (operação de um serviço)"""
    def __init__(self, service_name: str, operation: str, trace_id: str, span_id: str, entity: str, metadata: Dict[str, Any]):
        self.service_name = service_name
        self.operation = operation
        self.trace_id = trace_id
        self.span_id = span_id
        self.entity = entity
        self.metadata = metadata # Inclui origem, transformação, destino

    def __repr__(self):
        return f"Span(S:{self.service_name}, Op:{self.operation}, E:{self.entity}, T:{self.trace_id[:8]})"

class LineageGraph:
    """Simula o armazenamento do grafo (ex: Neo4j)"""
    def __init__(self):
        self.spans: List[Span] = []
        # Mapeamento de dependência causal: {span_id_origem: [span_id_destino, ...]}
        self.causal_links: Dict[str, List[str]] = {}

    def add_span(self, span: Span):
        self.spans.append(span)

    def add_causal_link(self, source_span_id: str, target_span_id: str):
        if source_span_id not in self.causal_links:
            self.causal_links[source_span_id] = []
        self.causal_links[source_span_id].append(target_span_id)

    def get_coverage_metric(self, total_entities: int) -> float:
        """Métrica de cobertura: % de entidades rastreadas em spans completos."""
        tracked_entities = {s.entity for s in self.spans}
        return len(tracked_entities.intersection({f"Entity_{i}" for i in range(total_entities)})) / total_entities

# --- Simulação de Fluxo Assíncrono com Metadados Ricos ---

def api_gateway_entry(graph: LineageGraph, entity_id: int) -> Span:
    """Início da transação (Gateway)"""
    trace_id = str(uuid.uuid4())
    span_id = str(uuid.uuid4())
    entity_name = f"Entity_{entity_id}"
    
    span = Span("API_Gateway", "ReceiveRequest", trace_id, span_id, entity_name, 
                 {"source": "External_Client", "data_size": "1KB"})
    graph.add_span(span)
    return span

def service_a_consume_queue(graph: LineageGraph, parent_span: Span, entity_id: int) -> Span:
    """Simula consumo de fila (Assíncrono) - Onde a propagação deve ocorrer"""
    new_span_id = str(uuid.uuid4())
    entity_name = f"Entity_{entity_id}"
    
    span = Span("Service_A", "ProcessData", parent_span.trace_id, new_span_id, entity_name, 
                 {"source": "Kafka_Topic_Orders", "transformation": "Validation_and_Enrichment"})
    graph.add_span(span)
    graph.add_causal_link(parent_span.span_id, span.span_id)
    return span

def service_b_persist(graph: LineageGraph, parent_span: Span, entity_id: int) -> Span:
    """Persistência no DB (Destino)"""
    new_span_id = str(uuid.uuid4())
    entity_name = f"Entity_{entity_id}"
    
    span = Span("Service_B", "PersistToDB", parent_span.trace_id, new_span_id, entity_name, 
                 {"destination": "Postgres_Cluster", "status": "SUCCESS"})
    graph.add_span(span)
    graph.add_causal_link(parent_span.span_id, span.span_id)
    return span

# --- Execução do Experimento ---
TOTAL_CRITICAL_ENTITIES = 10
ENTITY_TO_TEST = 1 # Testando uma das 10 entidades

graph = LineageGraph()

# 1. Gateway inicia
gateway_span = api_gateway_entry(graph, ENTITY_TO_TEST)

# 2. Service A consome (Assíncrono)
service_a_span = service_a_consume_queue(graph, gateway_span, ENTITY_TO_TEST)

# 3. Service B persiste
service_b_span = service_b_persist(graph, service_a_span, ENTITY_TO_TEST)

# --- Resultado Observável ---
print("=====================================================")
print("✅ Experimento de Lineage Automatizado (OTel Simulado) Concluído.")
print(f"Total de Spans Capturados: {len(graph.spans)}")
print(f"Links Causais Mapeados: {graph.causal_links}")
print(f"Métrica de Cobertura (Entidades): {graph.get_coverage_metric() * 100:.1f}%")
print("=====================================================")
print(f"Exemplo de Metadado Completo (Service A): {service_a_span.metadata}")