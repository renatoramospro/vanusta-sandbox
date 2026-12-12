import sys
import importlib
from collections import deque
import pytest

# --- Grafo de Complexidade Média (Diamante) ---
STATIC_GRAPH = {
    "A": {"B", "C"},
    "B": {"D"},
    "C": {"D"},
    "D": {"E"},
    "E": set()
}

def find_transitive_dependencies(start_node, graph):
    """Encontra todas as dependências transitivas usando BFS."""
    queue = deque([start_node])
    visited = {start_node}
    transitive = set()
    
    while queue:
        current = queue.popleft()
        
        if current != start_node:
            transitive.add(current)
            
        for neighbor in graph.get(current, set()):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
                
    return transitive

# --- Testes Unitários (Estrutura exigida pelo pytest) ---

def test_complexidade_media_transitiva():
    """Valida o cenário de diamante (complexidade média) com Recall=100% e Precisão=100% no grafo estático."""
    START_NODE = "A"
    dynamic_deps = find_transitive_dependencies(START_NODE, STATIC_GRAPH)
    expected_deps = {"B", "C", "D", "E"} 
    
    recall_met = expected_deps.issubset(dynamic_deps)
    precision_met = dynamic_deps.issubset(expected_deps)
    
    assert recall_met, "Recall falhou no cenário de complexidade média."
    assert precision_met, "Precisão falhou no cenário de complexidade média."

def test_ataque_equivo_dlopen_recursivo():
    """Ataque ao equívoco: dlopen carrega recursivamente dependências."""
    # Simulação: A depende de B, B depende de C. Se A carrega B, C deve ser detectado.
    graph_simple = {"A": {"B"}, "B": {"C"}, "C": set()}
    deps = find_transitive_dependencies("A", graph_simple)
    assert "C" in deps, "O rastreamento falhou em detectar dependência transitiva (C) via B."

def test_simulacao_import_preguicoso():
    """Simula observação de importação preguiçosa via sys.modules."""
    # Simulação: Módulo X depende de Y, mas Y só é importado na função 'run'.
    # Em um monitor real, o evento de importação seria capturado no tempo de execução.
    # Aqui, simulamos que o monitor detecta Y após a chamada de run.
    
    # Simulação de estado inicial
    sys.modules['X'] = object()
    sys.modules['Y'] = None # Não carregado
    
    # Simulação de execução que dispara a dependência
    importlib.import_module("Y") 
    
    # Verificação: O monitor deve ver Y carregado após a chamada
    assert 'Y' in sys.modules and sys.modules['Y'] is not None, "Importação preguiçosa não foi observada em tempo de execução."

# Nota: Cenários de concorrência, C-extensions e colisão de sonames exigem SO/C-level hooking e não são solucionáveis com Python puro.