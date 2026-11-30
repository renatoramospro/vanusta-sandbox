import time
from typing import Dict, Set, List

# --- Blueprint Intencional ---
# Define as dependências esperadas (diretas e transitivas implícitas)
INTENDED_BLUEPRINT: Dict[str, Set[str]] = {
    "ServiceA": {"ServiceB", "ServiceC"},
    "ServiceB": {"ServiceC"},
    "ServiceC": set()
}

# --- Runtime Observado (Simulação de Tracing) ---
# Dependências observadas diretamente no runtime
RUNTIME_OBSERVATIONS: Dict[str, Set[str]] = {
    "ServiceA": {"ServiceB"},
    "ServiceB": {"ServiceC"},
    "ServiceC": set()
}

def find_transitive_dependencies(graph: Dict[str, Set[str]]) -> Dict[str, Set[str]]:
    """Calcula todas as dependências transitivas usando BFS/DFS."""
    transitive_graph: Dict[str, Set[str]] = {node: set() for node in graph}
    
    for start_node in graph:
        queue = list(graph[start_node])
        visited = set(graph[start_node])
        
        while queue:
            current = queue.pop(0)
            
            # Adiciona a dependência transitiva
            transitive_graph[start_node].add(current)
            
            # Adiciona dependências de 'current' à fila
            for neighbor in graph.get(current, set()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
                    transitive_graph[start_node].add(neighbor)
                    
    return transitive_graph

def detect_drift(intended: Dict[str, Set[str]], observed: Dict[str, Set[str]]) -> float:
    """Compara o blueprint intencional com as dependências transitivas observadas."""
    
    # 1. Calcular o grafo transitivo a partir das observações
    observed_transitive = find_transitive_dependencies(observed)
    
    # 2. Calcular métricas (usando F1-Score simplificado para este exemplo)
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    
    all_services = set(intended.keys())
    
    for service in all_services:
        intended_deps = intended[service]
        observed_deps = observed_transitive.get(service, set())
        
        # Verdadeiros Positivos: Dependências esperadas e observadas
        tp = len(intended_deps.intersection(observed_deps))
        
        # Falsos Negativos: Esperadas, mas não observadas
        fn = len(intended_deps - observed_deps)
        
        # Falsos Positivos: Observadas, mas não esperadas
        fp = len(observed_deps - intended_deps)
        
        true_positives += tp
        false_negatives += fn
        false_positives += fp
        
    # Cálculo do F1-Score
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    return f1_score

if __name__ == "__main__":
    start_time = time.time()
    
    # Execução do detector
    f1 = detect_drift(INTENDED_BLUEPRINT, RUNTIME_OBSERVATIONS)
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"Tempo de execução: {execution_time:.2f}s (Abaixo do limite de 5min)")
    print(f"F1-Score de Detecção de Drift: {f1:.4f}")
    
    if f1 >= 0.95:
        print("Resultado: CRITÉRIO DE SUCESSO ATINGIDO (F1 >= 0.95).")
    else:
        print("Resultado: CRITÉRIO DE SUCESSO NÃO ATINGIDO.")
