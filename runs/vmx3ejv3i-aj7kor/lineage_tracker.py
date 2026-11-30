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
        # Validação de schema básica para metadados críticos
        required_keys = ["source", "transformation", "destination"]
        if not all(key in metadata for key in required_keys):
            raise ValueError(f"Metadata inválido: faltam chaves obrigatórias {required_keys}")
        self.metadata = metadata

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

    # CORREÇÃO: Adicionado o argumento total_entities conforme exigido pelo erro de execução
    def get_coverage_metric(self, total_entities: int) -> float:
        """Calcula a métrica de cobertura baseada no número de entidades únicas instrumentadas."""
        unique_entities_instrumented = len(set(span.entity for span in self.spans))
        if total_entities == 0:
            return 0.0
        return unique_entities_instrumented / total_entities

# --- Configuração da Missão (Escopo Refinado) ---
TOTAL_CRITICAL_ENTITIES = 10
ENTITY_TO_TEST = "Order_ID_123" # Testando 1 de 10 para demonstrar a métrica
TRACE_ID_MAIN = str(uuid.uuid4())

# --- Simulação de Fluxo de Dados (3 Fronteiras) ---

# 1. Service A (API Gateway) - Entrada
gateway_metadata = {"source": "External_API", "transformation": "Validation", "destination": "Service_A"}
gateway_span = Span("Gateway", "ReceiveRequest", TRACE_ID_MAIN, str(uuid.uuid4()), ENTITY_TO_TEST, gateway_metadata)

# 2. Service A consome (Assíncrono - Simulação de Propagação de Contexto)
service_a_metadata = {"source": "Gateway", "transformation": "BusinessLogic", "destination": "Queue_A"}
service_a_span = Span("ServiceA", "ConsumeQueue", TRACE_ID_MAIN, str(uuid.uuid4()), ENTITY_TO_TEST, service_a_metadata)

# 3. Service B persiste (Saída)
service_b_metadata = {"source": "ServiceA", "transformation": "Persistence", "destination": "Database"}
service_b_span = Span("ServiceB", "PersistData", TRACE_ID_MAIN, str(uuid.uuid4()), ENTITY_TO_TEST, service_b_metadata)

# --- Execução do Mecanismo de Lineage ---
graph = LineageGraph()

# Adicionar Spans
graph.add_span(gateway_span)
graph.add_span(service_a_span)
graph.add_span(service_b_span)

# Mapear Causalidade de Dados (Origem -> Transformação -> Destino)
# Gateway -> ServiceA
graph.add_causal_link(gateway_span.span_id, service_a_span.span_id)
# ServiceA -> ServiceB
graph.add_causal_link(service_a_span.span_id, service_b_span.span_id)

# --- Resultado Observável ---
print("=====================================================")
print("✅ Experimento de Lineage Automatizado (OTel Simulado) Concluído.")
print(f"Total de Spans Capturados: {len(graph.spans)}")
print(f"Links Causais Mapeados: {graph.causal_links}")
# Chamada corrigida: passando o argumento total_entities
print(f"Métrica de Cobertura (Entidades): {graph.get_coverage_metric(TOTAL_CRITICAL_ENTITIES) * 100:.1f}%")
print("=====================================================")
print(f"Exemplo de Metadado Completo (Service A): {service_a_span.metadata}")