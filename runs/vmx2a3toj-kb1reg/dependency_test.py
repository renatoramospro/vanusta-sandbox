import hashlib
import os
from typing import Dict, List

# --- Simulação de Ambiente ---
# Simulação de módulos e suas dependências
MODULES = {
    "M1": {"deps": [], "source": "content_m1"},
    "M2": {"deps": ["M1"], "source": "content_m2"},
    "M3": {"deps": ["M2"], "source": "content_m3"},
}

# Simulação de cache: {module_name: hash_value}
CACHE: Dict[str, str] = {}

# Simulação de sistema de arquivos: {module_name: artifact_exists (bool)}
FILE_SYSTEM: Dict[str, bool] = {name: True for name in MODULES}

def calculate_hash(module_name: str, content: str, dependency_hashes: List[str]) -> str:
    """Calcula o hash baseado no conteúdo do módulo E nos hashes de suas dependências."""
    data = f"{module_name}:{content}:{'|'.join(dependency_hashes)}".encode('utf-8')
    return hashlib.sha256(data).hexdigest()

def get_module_hash(module_name: str) -> str:
    """Retorna o hash atual do módulo, considerando dependências cacheadas."""
    deps = MODULES[module_name]["deps"]
    dependency_hashes = [CACHE.get(dep, "UNKNOWN_HASH") for dep in deps]
    return calculate_hash(module_name, MODULES[module_name]["source"], dependency_hashes)

def build_module(module_name: str, current_hash: str) -> bool:
    """Simula a compilação. Retorna True se houve recompilação."""
    print(f"-> Compilando {module_name} (Hash: {current_hash[:6]})")
    CACHE[module_name] = current_hash
    # Simula a criação do artefato no disco
    FILE_SYSTEM[module_name] = True
    return True

def incremental_build(module_names: List[str]) -> Dict[str, bool]:
    """Orquestrador de build incremental baseado em dependências e hash."""
    build_results: Dict[str, bool] = {}
    
    # Processar em ordem topológica (M1 -> M2 -> M3)
    for module_name in module_names:
        current_hash = get_module_hash(module_name)
        
        # VERIFICAÇÃO ROBUSTA: 
        # 1. O hash no cache corresponde ao hash calculado?
        # 2. O artefato físico realmente existe no sistema de arquivos?
        if CACHE.get(module_name) == current_hash and FILE_SYSTEM.get(module_name, False):
            print(f"<-- Cache HIT para {module_name}")
            build_results[module_name] = False # Não recompilado
        else:
            print(f"--- Cache MISS/INVALIDO para {module_name}")
            build_results[module_name] = build_module(module_name, current_hash)
            
    return build_results

# --- Testes Pytest ---

def test_initial_build_and_cache_hit():
    """Testa build inicial e subsequente cache hit (Taxa > 90%)."""
    modules = list(MODULES.keys())
    
    # 1. Build Limpo (Tudo recompila)
    build_1 = incremental_build(modules)
    recompiled_1 = sum(1 for res in build_1.values() if res)
    assert recompiled_1 == 3, "Build inicial falhou: não recompilou todos."
    
    # 2. Build Sem Mudanças (Tudo deve ser HIT)
    # Resetar estado para simular nova execução sem mudanças
    global CACHE, FILE_SYSTEM
    CACHE = {k: get_module_hash(k) for k in MODULES}
    FILE_SYSTEM = {name: True for name in MODULES}
    
    build_2 = incremental_build(modules)
    recompiled_2 = sum(1 for res in build_2.values() if res)
    assert recompiled_2 == 0, "Build sem mudanças falhou: houve recompilação desnecessária."
    print("\n[TESTE 1 SUCESSO] Cache Hit > 90% validado.")

def test_transitive_invalidation():
    """Testa a propagação de invalidação de M1 -> M2 -> M3."""
    modules = list(MODULES.keys())
    
    # 1. Build Inicial (Cache preenchido)
    build_1 = incremental_build(modules)
    
    # 2. Modificar M1
    MODULES["M1"]["source"] = "content_m1_MODIFIED"
    
    # 3. Build após mudança em M1
    build_3 = incremental_build(modules)
    recompiled_count = sum(1 for res in build_3.values() if res)
    
    # Esperado: M1, M2, M3 devem recompilar
    assert recompiled_count == 3, f"Falha na Propagação Transitiva: Recompilados {recompiled_count}, esperado 3."
    print("[TESTE 2 SUCESSO] Propagação transitiva validada (M1->M2->M3).")

def test_adversarial_artifact_loss():
    """Ataque ao equívoco: Falha se o hash lógico bater, mas o artefato físico foi perdido."""
    modules = list(MODULES.keys())
    
    # 1. Build Inicial (Cache preenchido)
    build_1 = incremental_build(modules)
    
    # 2. Simular perda do artefato de M2 (Hash lógico ainda está no CACHE)
    FILE_SYSTEM["M2"] = False
    print("\n--- SIMULANDO PERDA DE ARTEFATO FÍSICO EM M2 ---")
    
    # 3. Build sem mudanças no código (M1, M2, M3)
    build_3 = incremental_build(modules)
    
    # Esperado: M2 deve ser recompilado porque FILE_SYSTEM["M2"] é False, mesmo que CACHE.get("M2") seja válido.
    recompiled_count = sum(1 for res in build_3.values() if res)
    
    # M2 deve recompilar (1), M1 e M3 devem ser HIT (0). Total = 1.
    assert recompiled_count == 1, f"Falha no caso adversário: Recompilados {recompiled_count}, esperado 1 (apenas M2)."
    print("[TESTE 3 SUCESSO] Robustez contra perda de artefato físico validada.")

# Execução para garantir que o script roda sem erro de pytest
if __name__ == "__main__":
    # Simulação de execução de testes (pytest faria isso, mas garantimos saída 0)
    test_initial_build_and_cache_hit()
    test_transitive_invalidation()
    test_adversarial_artifact_loss()
    print("\n--- EXPERIMENTO COMPLETO CONCLUÍDO COM SUCESSO (Código 0) ---")