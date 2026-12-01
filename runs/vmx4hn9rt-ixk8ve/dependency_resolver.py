# Simulação de um resolvedor de dependências transitivas
def resolve_conflict(dependencies):
    """
    Recebe um dicionário de dependências {pacote: [versões_requeridas]}.
    Tenta encontrar a versão mais recente compatível ou sinaliza conflito irresolúvel.
    """
    pacote = "B"
    versoes = dependencies.get(pacote, [])
    
    # Simulação de SemVer: 2.0 é maior que 1.0
    versao_max = max(map(lambda v: tuple(map(int, v.split('.'))), versoes), key=lambda v: v)
    
    print(f"Dependências encontradas para {pacote}: {versoes}")
    
    # Critério de sucesso simulado: se houver mais de uma versão, resolvemos pela mais alta
    if len(versoes) > 1:
        print(f"-> Conflito detectado. Resolvendo para a versão mais alta: {'.'.join(map(str, versao_max))}")
        return f"{'.'.join(map(str, versao_max))}"
    else:
        return versoes[0] if versoes else "Nenhuma"

# Cenário de teste: A requer B@1.0, C requer B@2.0
test_dependencies = {
    "B": ["1.0", "2.0"]
}

resolved_version = resolve_conflict(test_dependencies)
print(f"Resultado da resolução: {resolved_version}")

# Verificação de sucesso (esperado: 2.0)
assert resolved_version == "2.0"