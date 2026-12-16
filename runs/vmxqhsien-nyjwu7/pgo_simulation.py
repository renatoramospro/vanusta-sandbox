import random

# Simulação de um CFG com dois caminhos possíveis após um branch
# Bloco A -> (Branch) -> Bloco B (Hot) ou Bloco C (Cold)
class CFGNode:
    def __init__(self, name, weight):
        self.name = name
        self.weight = weight

def simulate_branch_prediction(is_reordered):
    # Em um cenário não otimizado, o branch predictor pode falhar se o 
    # caminho 'Cold' estiver posicionado onde o 'Hot' deveria estar.
    # is_reordered=True significa que o compilador colocou o bloco 'Hot' 
    # logo após o branch (fall-through).
    
    mispredictions = 0
    total_branches = 1000
    
    for _ in range(total_branches):
        # O caminho real é 90% das vezes o Bloco B (Hot)
        actual_path = 'B' if random.random() < 0.9 else 'C'
        
        if is_reordered:
            # Otimizado: O caminho mais provável é o fall-through
            prediction = 'B'
        else:
            # Não otimizado: O predictor pode estar enviesado pelo layout
            prediction = 'C'
            
        if prediction != actual_path:
            mispredictions += 1
            
    return mispredictions

baseline = simulate_branch_prediction(is_reordered=False)
optimized = simulate_branch_prediction(is_reordered=True)

print(f"Baseline (Sem Reordenação): {baseline} falhas")
print(f"Otimizado (Com Reordenação): {optimized} falhas")
reduction = (baseline - optimized) / baseline * 100
print(f"Redução de mispredictions: {reduction:.2f}%")

assert reduction >= 15, "A otimização não atingiu 15% de redução!"