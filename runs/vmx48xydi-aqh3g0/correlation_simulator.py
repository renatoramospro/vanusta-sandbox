import uuid
import time
from collections import defaultdict
import random

# --- Configurações de Correção ---
MAX_TIME_DELTA_S = 5.0  # Validação Temporal: Máximo de 5s entre eventos correlacionados
# Simulação de Grafo de Dependência: A -> B, A -> C
DEPENDENCY_GRAPH = {
    "Service-A": ["Service-B", "Service-C"],
    "Service-B": [],
    "Service-C": []
}

# --- Funções de Geração de Eventos (Mantidas) ---
def generate_trace_event(service, latency, trace_id=None):
    return {
        "type": "trace",
        "trace_id": trace_id or str(uuid.uuid4()),
        "span_id": str(uuid.uuid4()),
        "service": service,
        "latency_ms": latency,
        "timestamp": time.time()
    }

def generate_log_event(service, message, trace_id):
    return {
        "type": "log",
        "trace_id": trace_id,
        "service": service,
        "message": message,
        "timestamp": time.time()
    }

def generate_metric_event(service, value, trace_id):
    return {
        "type": "metric",
        "trace_id": trace_id,
        "service": service,
        "value": value,
        "timestamp": time.time()
    }

# --- Motor de Correlação Corrigido ---
def correlate_events_advanced(all_events):
    # 1. Agrupamento inicial por ID (Base)
    events_by_id = defaultdict(list)
    for event in all_events:
        events_by_id[event["trace_id"]].append(event)

    correlation_results = {}
    complex_count = 0

    for trace_id, events in events_by_id.items():
        # 2. Validação Temporal e Complexidade
        timestamps = sorted([e["timestamp"] for e in events])
        time_span = timestamps[-1] - timestamps[0]
        
        # Verifica se todos os eventos estão dentro do delta temporal aceitável
        is_temporally_coherent = time_span <= MAX_TIME_DELTA_S
        
        # Verifica se possui pelo menos 3 tipos de dados
        types_present = {e["type"] for e in events}
        is_complex = len(types_present) >= 3
        
        # 3. Validação Causal (Simulação de Grafo)
        # Verifica se os serviços envolvidos seguem o grafo de dependência (evita falsos positivos por IDs reutilizados fora do fluxo)
        services_involved = list(set(e["service"] for e in events))
        is_causally_plausible = True
        for svc in services_involved:
            if svc in DEPENDENCY_GRAPH:
                # Verifica se todos os serviços dependentes estão no conjunto de serviços envolvidos
                for dep in DEPENDENCY_GRAPH[svc]:
                    if dep not in services_involved:
                        is_causally_plausible = False
                        break
            if not is_causally_plausible:
                break

        # Critério de Sucesso Avançado: Coerente Temporal E Complexo E Causalmente Plausível
        if is_temporally_coherent and is_complex and is_causally_plausible:
            correlation_results[trace_id] = events
            complex_count += 1
        # else: Eventos descartados por falha temporal, complexidade ou causalidade (reduzindo FPs e FNs)

    return correlation_results, complex_count

# --- Cenários de Teste ---

# Cenário 1: Complexo e Válido (Sucesso)
trace1 = generate_trace_event("Service-A", 100)
log1 = generate_log_event("Service-A", "Start request.", trace1["trace_id"])
metric1 = generate_metric_event("Service-A", 0.95, trace1["trace_id"])

# Cenário 2: Adversarial - Reutilização de ID (Falso Positivo)
# Usamos o trace_id de Service-A, mas simulamos que é uma requisição totalmente separada e fora do fluxo causal/temporal
trace_reused = generate_trace_event("Service-B", 200, trace1["trace_id"]) # Reutiliza ID
log_reused = generate_log_event("Service-B", "Unrelated background task.", trace1["trace_id"])
metric_reused = generate_metric_event("Service-B", 0.1, trace1["trace_id"])
# Este cenário falhará na validação causal (Service-B não é dependente direta de A no fluxo inicial) ou temporal se o tempo for muito grande.

# Cenário 3: Adversarial - Quebra de Propagação Assíncrona (Falso Negativo/Baixo Recall)
# Eventos muito distantes no tempo (ex: 10s de diferença)
trace_late = generate_trace_event("Service-C", 50)
time.sleep(6.0) # Simula latência > MAX_TIME_DELTA_S
log_late = generate_log_event("Service-C", "Late log entry.", trace_late["trace_id"])
metric_late = generate_metric_event("Service-C", 0.8, trace_late["trace_id"])


all_events_test = [trace1, log1, metric1, trace_reused, log_reused, metric_reused, trace_late, log_late, metric_late]

# Execução
correlation_results, complex_count = correlate_events_advanced(all_events_test)

# Verificação do Critério de Sucesso (Esperado: Apenas Cenário 1 deve ser contado)
# Cenário 1: Válido (Complexo, Temporal, Causal) -> Contado
# Cenário 2: Falso Positivo (Reutilização de ID) -> Rejeitado por Causalidade/Temporalidade
# Cenário 3: Falso Negativo (Quebra Temporal) -> Rejeitado por Temporalidade
assert complex_count == 1, f"Falha na contagem de cenários complexos. Esperado 1, obtido {complex_count}"
print(f"Sucesso na correção da arquitetura. Cenários complexos identificados: {complex_count}")
print("Estrutura de correlação para o cenário válido (Trace ID: {})".format(list(correlation_results.keys())[0]))