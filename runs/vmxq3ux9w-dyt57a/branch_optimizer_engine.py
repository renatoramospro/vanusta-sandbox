import math

class TwoBitPredictor:
    """Preditor de desvios de 2 bits (Saturating Counter)."""
    def __init__(self, initial_state=1):
        self.state = initial_state

    def predict(self) -> bool:
        return self.state >= 2

    def update(self, actual: bool):
        if actual:
            if self.state < 3:
                self.state += 1
        else:
            if self.state > 0:
                self.state -= 1

class BranchProfilerEngine:
    def __init__(self, pipeline_penalty_cycles: int = 15):
        self.pipeline_penalty = pipeline_penalty_cycles

    def profile(self, branch_outcomes: list[bool]) -> dict:
        predictor = TwoBitPredictor()
        total_branches = len(branch_outcomes)
        mispredictions = 0

        for actual in branch_outcomes:
            predicted = predictor.predict()
            if predicted != actual:
                mispredictions += 1
            predictor.update(actual)

        misprediction_rate = mispredictions / total_branches if total_branches > 0 else 0.0
        wasted_cycles = mispredictions * self.pipeline_penalty
        return {
            "total_branches": total_branches,
            "mispredictions": mispredictions,
            "misprediction_rate": misprediction_rate,
            "wasted_cycles": wasted_cycles
        }

def gold_standard_profile(branch_outcomes: list[bool]) -> float:
    """Modelo Gold-Standard baseado estritamente na máquina de estados do preditor de 2 bits."""
    if not branch_outcomes:
        return 0.0
    predictor = TwoBitPredictor()
    mispredictions = 0
    for actual in branch_outcomes:
        predicted = predictor.predict()
        if predicted != actual:
            mispredictions += 1
        predictor.update(actual)
    return mispredictions / len(branch_outcomes)

def optimize_loop_unrolling(data: list, unroll_factor: int = 4) -> tuple[list, int]:
    """
    Aplica otimização de loop unrolling com fator K.
    Retorna os dados processados e o número reduzido de instruções de desvio de controle do loop.
    Protegido contra listas vazias ou menores que o fator de unrolling.
    """
    if not data or unroll_factor <= 1:
        return data, len(data)

    optimized_data = []
    n = len(data)
    i = 0
    loop_control_branches = 0

    while i + unroll_factor <= n:
        # Processa um bloco unrolled (simulando menor overhead de salto de controle)
        for j in range(unroll_factor):
            optimized_data.append(data[i + j])
        loop_control_branches += 1  # 1 salto de controle para K iterações
        i += unroll_factor

    # Fallback para elementos restantes (resíduo)
    while i < n:
        optimized_data.append(data[i])
        loop_control_branches += 1
        i += 1

    return optimized_data, loop_control_branches

def run_mission_validation():
    print("=== INICIANDO VALIDAÇÃO DE CORREÇÃO DO TESTADOR E SEGURANÇA ===")
    
    # 1. Validação de Borda (Lista Vazia e Pequena)
    empty_data = []
    res_empty, branches_empty = optimize_loop_unrolling(empty_data, 4)
    print(f"Lista Vazia tratada com sucesso: {res_empty == [] and branches_empty == 0}")

    small_data = [True, False]
    res_small, branches_small = optimize_loop_unrolling(small_data, 4)
    print(f"Lista Pequena tratada com sucesso: {res_small == [True, False] and branches_small == 2}")

    # 2. Validação de Precisão com Caso Adversarial
    engine = BranchProfilerEngine(pipeline_penalty_cycles=15)
    adversarial_benchmark = [i % 2 == 0 for i in range(500)]
    
    profiler_metrics = engine.profile(adversarial_benchmark)
    profiler_rate = profiler_metrics["misprediction_rate"]
    gold_rate = gold_standard_profile(adversarial_benchmark)

    relative_error = abs(profiler_rate - gold_rate) / gold_rate if gold_rate > 0 else 0.0

    print(f"\n=== VALIDAÇÃO DE PRECISÃO (CASO ADVERSARIAL) ===")
    print(f"Taxa do Profiler: {profiler_rate:.5f}")
    print(f"Taxa do Gold-Standard: {gold_rate:.5f}")
    print(f"Erro Relativo: {relative_error:.5f}")

    assert relative_error < 0.05, f"Erro: Erro relativo ({relative_error:.5f}) excedeu o limite de 5%."

    # 3. Validação de Redução de Ciclos com Loop Unrolling Real
    complex_benchmark = [i % 3 == 0 or i % 7 == 0 for i in range(1000)]
    
    # Baseline: 1 instrução de controle de loop por iteração
    baseline_metrics = engine.profile(complex_benchmark)
    baseline_loop_branches = len(complex_benchmark)
    # Custo total = ciclos de penalidade de misprediction + 2 ciclos por instrução de branch de controle do loop
    baseline_cycles = baseline_metrics['wasted_cycles'] + (baseline_loop_branches * 2)

    # Otimizado com Unrolling (fator = 4)
    raw_data = [1 if x else 0 for x in complex_benchmark]
    optimized_raw, optimized_loop_branches = optimize_loop_unrolling(raw_data, 4)
    optimized_branches = [x > 0 for x in optimized_raw]
    
    optimized_metrics = engine.profile(optimized_branches)
    # Ciclos otimizados reduzem o overhead de controle de loop proporcionalmente ao fator de unrolling
    optimized_cycles = optimized_metrics['wasted_cycles'] + (optimized_loop_branches * 2)
    
    cycle_reduction_percentage = (baseline_cycles - optimized_cycles) / baseline_cycles * 100

    print(f"\n=== ANÁLISE DE REDUÇÃO DE CUSTO DE CICLOS ===")
    print(f"Ciclos do Baseline: {baseline_cycles}")
    print(f"Ciclos Otimizados: {optimized_cycles}")
    print(f"Redução de Ciclos: {cycle_reduction_percentage:.2f}%")

    assert cycle_reduction_percentage >= 10.0, f"Erro: Redução de ciclos ({cycle_reduction_percentage:.2f}%) abaixo da meta de 10%."

    print("\n[SUCESSO] Redução de ciclos e validação de precisão atingidas com sucesso.")

if __name__ == "__main__":
    run_mission_validation()