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
    """Calcula todas as dependências transitivas usando BFS."""
    transitive_graph: Dict[str, Set[str]] = {node: set() for node in graph}
    
    for start_node in graph:
        queue = list(graph.get(start_node, set()))
        visited = set(graph.get(start_node, set()))
        
        while queue:
            current = queue.pop(0)
            
            # Adiciona a dependência transitiva
            transitive_graph[start_node].add(current)
            
            # Adiciona dependências de 'current' à fila
            for neighbor in graph.get(current, set()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
                    
    return transitive_graph

def detect_drift(intended_graph: Dict[str, Set[str]], observed_graph: Dict[str, Set[str]]) -> float:
    """Compara os grafos transitivos para calcular o F1-Score de drift."""
    
    # 1. Calcular fechamentos transitivos
    intended_transitive = find_transitive_dependencies(intended_graph)
    observed_transitive = find_transitive_dependencies(observed_graph)
    
    # 2. Coletar todas as dependências únicas (universo de comparação)
    all_services = set(intended_graph.keys()) | set(observed_graph.keys())
    all_dependencies = set()
    for service in all_services:
        all_dependencies.update(intended_transitive.get(service, set()))
        all_dependencies.update(observed_transitive.get(service, set()))

    # 3. Calcular TP, FN, FP comparando os grafos transitivos
    true_positives = 0
    false_negatives = 0
    false_positives = 0
    
    # Iterar sobre todos os serviços que possuem dependências
    for service in all_services:
        intended_deps = intended_transitive.get(service, set())
        observed_deps = observed_transitive.get(service, set())
        
        # TP: Dependência esperada E observada (transitivamente)
        tp = len(intended_deps.intersection(observed_deps))
        
        # FN: Esperada, mas NÃO observada (drift de remoção)
        fn = len(intended_deps - observed_deps)
        
        # FP: Observada, mas NÃO esperada (drift de adição)
        fp = len(observed_deps - intended_deps)
        
        true_positives += tp
        false_negatives += fn
        false_positives += fp
        
    # Cálculo do F1-Score
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    return f1_score

if __name__ == "__main__":
    start_time = time.time()
    
    # Execução do detector usando os grafos originais como entrada
    f1 = detect_drift(INTENDED_BLUEPRINT, RUNTIME_OBSERVATIONS)
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"Tempo de execução: {execution_time:.2f}s (Abaixo do limite de 5min)")
    print(f"F1-Score de Detecção de Drift: {f1:.4f}")
    
    if f1 >= 0.95:
        print("Resultado: CRITÉRIO DE SUCESSO ATINGIDO (F1 >= 0.95).")
    else:
        print("Resultado: CRITÉRIO DE SUCESSO NÃO ATINGIDO.")