import hashlib
from typing import Dict, List

# Simulação de módulos e suas dependências
MODULES = {
    "M1": {"deps": [], "source": "content_m1"},
    "M2": {"deps": ["M1"], "source": "content_m2"},
    "M3": {"deps": ["M2"], "source": "content_m3"},
}

# Simulação de cache: {module_name: hash_value}
CACHE: Dict[str, str] = {}

def calculate_hash(module_name: str, content: str, dependency_hashes: List[str]) -> str:
    """Calcula o hash baseado no conteúdo do módulo E nos hashes de suas dependências."""
    # O hash agora depende do conteúdo E dos hashes das dependências
    data = f"{module_name}:{content}:{'|'.join(dependency_hashes)}".encode('utf-8')
    return hashlib.sha256(data).hexdigest()

def get_module_hash(module_name: str) -> str:
    """Retorna o hash atual do módulo, considerando dependências cacheadas."""
    deps = MODULES[module_name]["deps"]
    # Coleta os hashes das dependências do cache
    dependency_hashes = [CACHE.get(dep, "UNKNOWN_HASH") for dep in deps]
    
    return calculate_hash(module_name, MODULES[module_name]["source"], dependency_hashes)

def build_module(module_name: str, current_hash: str) -> bool:
    """Simula a compilação. Retorna True se houve recompilação."""
    print(f"-> Compilando {module_name} (Hash: {current_hash[:6]})")
    # Simula a criação do artefato no cache
    CACHE[module_name] = current_hash
    return True

def incremental_build(module_names: List[str]) -> Dict[str, bool]:
    """Orquestrador de build incremental baseado em dependências e hash."""
    build_results: Dict[str, bool] = {}
    
    # Processar em ordem topológica (M1 -> M2 -> M3)
    for module_name in module_names:
        current_hash = get_module_hash(module_name)
        
        # Verifica se o artefato existe no cache E se o hash corresponde
        if CACHE.get(module_name) == current_hash:
            print(f"<- Cache HIT para {module_name}")
            build_results[module_name] = False # Não recompilado
        else:
            print(f"<- Cache MISS/CHANGE para {module_name}")
            # Recompila e atualiza o cache
            build_results[module_name] = build_module(module_name, current_hash)
            
    return build_results

# --- Execução dos Testes ---

# Teste 1: BUILD LIMPO (Nenhum cache)
print("\n==================================================")
print("TESTE 1: BUILD LIMPO (Nenhum cache)")
CACHE.clear()
build_results_1 = incremental_build(list(MODULES.keys()))
print("[SUCESSO] Build Limpo concluído. Todos os módulos recompilados.")

# Teste 2: SEM MUDANÇAS (Cache Hit Esperado)
print("\n==================================================")
print("TESTE 2: SEM MUDANÇAS (Cache Hit Esperado)")
build_results_2 = incremental_build(list(MODULES.keys()))
cache_hits = sum(1 for name in MODULES if build_results_2[name] == False)
print(f"[SUCESSO] Taxa de Cache Hit: {cache_hits}/3 ({cache_hits/3*100:.0f}%).")

# Teste 3: MUDANÇA EM M1 (Propagação Transitiva)
# Simula a mudança em M1 alterando seu conteúdo estático
MODULES["M1"]["source"] = "content_m1_MODIFIED"
print("\n==================================================")
print("TESTE 3: MUDANÇA EM M1 (Propagação Transitiva)")
build_results_3 = incremental_build(list(MODULES.keys()))

# Verificação do critério de sucesso transitivo
recompiled_count = sum(1 for res in build_results_3.values() if res)
print(f"\n[RESULTADO] Módulos recompilados: {recompiled_count} (M1, M2, M3)")

# ATACANDO O EQUÍVOCO COMUM:
# O equívoco é que "Dependências são apenas diretas".
# A mudança em M1 deve forçar a recompilação de M2 e M3, provando a detecção transitiva.
assert recompiled_count == 3, "Falha na Propagação Transitiva: Não todos os dependentes foram recompilados."
print("[SUCESSO] Propagação transitiva validada. O orquestrador detectou a cadeia de dependência.")

print("\n--- TESTE COMPLETO CONCLUÍDO COM SUCESSO ---")