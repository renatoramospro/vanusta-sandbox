import time
import random

def processar_pedido(valor: float) -> str:
    """Simula o fluxo de negócio determinístico."""
    # Simulação de latência mínima para teste de performance
    time.sleep(0.001) 
    if valor > 100.00:
        return "Premium"
    else:
        return "Standard"

def executar_cenario(valor: float, esperado: str) -> tuple[bool, float]:
    """Executa o fluxo e mede o tempo."""
    start_time = time.perf_counter()
    resultado = processar_pedido(valor)
    end_time = time.perf_counter()
    
    sucesso_logico = (resultado == esperado)
    tempo_execucao = (end_time - start_time) * 1000 # em ms
    
    return sucesso_logico, tempo_execucao

def testar_fluxo_simples():
    # Cenários definidos (100% de cobertura de lógica determinística)
    cenarios = [
        (50.00, "Standard"),  # Caso Standard
        (100.00, "Standard"), # Limite inferior (<= 100)
        (100.01, "Premium"), # Limite superior (> 100)
        (500.00, "Premium")  # Caso Premium
    ]
    
    total_cenarios = len(cenarios)
    sucessos_logicos = 0
    tempos_execucao = []
    
    print("--- Iniciando Teste de Orquestração de Fluxo Simples ---")
    
    for valor, esperado in cenarios:
        sucesso, tempo = executar_cenario(valor, esperado)
        tempos_execucao.append(tempo)
        
        if sucesso:
            sucessos_logicos += 1
            print(f"✅ Cenário {valor}: Sucesso. Tempo: {tempo:.3f}ms")
        else:
            print(f"❌ Cenário {valor}: FALHA LÓGICA. Esperado: {esperado}, Obtido: {processar_pedido(valor)}")
            # Se falhar logicamente, o teste falha imediatamente
            return 1 

    # Verificação de cobertura lógica (100%)
    if sucessos_logicos != total_cenarios:
        print("❌ FALHA: Cobertura lógica incompleta.")
        return 1
        
    # Verificação de performance (Métrica ajustada: tempo médio < 100ms)
    tempo_medio = sum(tempos_execucao) / total_cenarios
    print(f"\n--- Resumo ---")
    print(f"Total de Cenários: {total_cenarios}")
    print(f"Sucessos Lógicos: {sucessos_logicos}/{total_cenarios}")
    print(f"Tempo Médio de Execução: {tempo_medio:.3f}ms")
    
    # Critério de sucesso ajustado: 100% de sucesso LÓGICO E tempo médio < 100ms
    if tempo_medio < 100.0:
        print("✅ Critério de Sucesso Atingido: 100% Lógico e Performance OK (<100ms).")
        return 0
    else:
        print("❌ FALHA: Performance excedeu o limite aceitável (<100ms).")
        return 1

if __name__ == "__main__":
    exit_code = testar_fluxo_simples()
    exit(exit_code)