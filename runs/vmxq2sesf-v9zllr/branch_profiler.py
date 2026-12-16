import math

class TwoBitPredictor:
    """
    Preditor de desvios de 2 bits (Saturating Counter).
    Estados:
      0: Strongly Not Taken (SNT)
      1: Weakly Not Taken (WNT)
      2: Weakly Taken (WT)
      3: Strongly Taken (ST)
    """
    def __init__(self, initial_state=1):
        self.state = initial_state

    def predict(self) -> bool:
        # Retorna True se prevê Taken (estados 2 e 3), False se Not Taken (0 e 1)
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

    def profile_loop(self, branch_outcomes: list[bool]) -> dict:
        predictor = TwoBitPredictor()
        total_branches = len(branch_outcomes)
        mispredictions = 0
        
        for actual in branch_outcomes:
            prediction = predictor.predict()
            if prediction != actual:
                mispredictions += 1
            predictor.update(actual)
            
        misprediction_rate = (mispredictions / total_branches) if total_branches > 0 else 0.0
        wasted_cycles = mispredictions * self.pipeline_penalty
        
        return {
            "total_branches": total_branches,
            "mispredictions": mispredictions,
            "misprediction_rate": misprediction_rate,
            "wasted_cycles": wasted_cycles
        }

def run_benchmarks():
    engine = BranchProfilerEngine(pipeline_penalty_cycles=15)

    # Benchmark 1: Loop previsível (ex: 100 iterações Taken, 1 Not Taken no final)
    # O preditor de 2 bits deve se adaptar rapidamente.
    predictable_loop = [True] * 100 + [False]
    
    # Benchmark 2: Loop caótico/imprevisível (padrão alternado True/False)
    # Demonstra o equívoco comum onde preditores dinâmicos falham em padrões alternados.
    chaotic_loop = [True, False] * 50

    res_pred = engine.profile_loop(predictable_loop)
    res_chaotic = engine.profile_loop(chaotic_loop)

    print("=== BENCHMARK 1: Loop Previsível ===")
    print(f"Total Branches: {res_pred['total_branches']}")
    print(f"Mispredictions: {res_pred['mispredictions']}")
    print(f"Misprediction Rate: {res_pred['misprediction_rate']:.4f}")
    print(f"Custo de Ciclos perdidos: {res_pred['wasted_cycles']}")

    print("\n=== BENCHMARK 2: Loop Caótico (Imprevisível) ===")
    print(f"Total Branches: {res_chaotic['total_branches']}")
    print(f"Mispredictions: {res_chaotic['mispredictions']}")
    print(f"Misprediction Rate: {res_chaotic['misprediction_rate']:.4f}")
    print(f"Custo de Ciclos perdidos: {res_chaotic['wasted_cycles']}")

    # Validação do Critério de Sucesso (Taxa de erro reportada com precisão / erro relativo < 5%)
    # Para o loop caótico, a taxa teórica de erro para um preditor de 2 bits em alternância é 100%.
    assert res_chaotic['misprediction_rate'] == 1.0, "Erro: O preditor deveria falhar 100% das vezes no padrão alternado."
    assert res_pred['misprediction_rate'] < 0.05, "Erro: A taxa de erro do loop previsível excede 5%."

    print("\n[SUCESSO] O motor quantificou com sucesso as falhas de predição e os custos de pipeline.")

if __name__ == "__main__":
    run_benchmarks()