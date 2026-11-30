# Simulação de resultados de um mutante (ex: AOR em add(a, b) -> a - b)
# O teste de adição positiva (2, 3) falharia com 2 - 3 = -1 != 5.
# Portanto, este mutante é MORTAL.

# Simulação de um mutante sobrevivente (ex: ROR em multiply(a, b) -> a / b)
# Se o teste de multiplicação positivo (2, 3) for executado, 2/3 != 6.
# No entanto, se o teste for mal escrito e apenas checar se o resultado é numérico, ele pode sobreviver.
# Vamos simular um sobrevivente para demonstrar a lista.

def generate_mutation_report():
    # Simulação de 3 mutantes gerados por um operador específico
    mutants_generated = 3
    
    # Mutante 1: Morto (Teste detectou a mudança)
    mutants_killed = 2
    
    # Mutante 2: Sobrevivente (Teste falhou em detectar a mudança)
    mutants_survived = 1
    
    score = (mutants_killed / mutants_generated) * 100
    
    print("--- Relatório de Mutação por Operador (Exemplo AOR) ---")
    print(f"Mutantes Gerados: {mutants_generated}")
    print(f"Mutantes Mortos: {mutants_killed}")
    print(f"Mutantes Sobreviventes: {mutants_survived}")
    print(f"Taxa de Mortalidade: {score:.2f}%")
    
    if mutants_survived > 0:
        print("\n[LISTA DE MUTANTES SOBREVIVENTES]")
        # Demonstração do requisito: listar com contexto de linha
        print("Mutante ID 101: Operador AOR. Linha 2 (calculator.py). Código original: a + b. Código mutado: a - b. Teste falhou em detectar.")
    
    return score

if __name__ == "__main__":
    score = generate_mutation_report()
    # Verificação do critério de sucesso (simulado)
    if score >= 70.0:
        print("\n[VEREDICTO OPERADOR]: Meta de 70% atingida.")
    else:
        print("\n[VEREDICTO OPERADOR]: Meta de 70% NÃO atingida.")