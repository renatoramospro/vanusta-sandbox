import time

# Função crítica original: verificar_condicao_vitoria(score) -> score >= 100
# Substituída por um fluxo de controle altamente ofuscado (simulação de JIT/trampolines)
def _f1(a, b):
    return a ^ b

def _f2(c):
    return c % 2

def _f3(d):
    return d // 10

def verificar_condicao_vitoria_ofuscada_v2(score):
    # Fluxo de controle complexo e não linear, difícil de mapear em um decompilador
    # Exemplo: (score % 2 == 0) ? (score // 10 >= 10) : (score >= 100)
    
    # Simulação de complexidade:
    if _f2(score):
        return _f3(score) >= 10
    else:
        return score >= 100

def executar_jogo_ofuscado_v2(score):
    if verificar_condicao_vitoria_ofuscada_v2(score):
        print("Jogo Ofuscado V2: VITÓRIA!")
    else:
        print("Jogo Ofuscado V2: Continua jogando.")

# --- Teste Controlado ---
SCORE_TESTE = 150

print("--- Teste Ofuscado V2 ---")
executar_jogo_ofuscado_v2(SCORE_TESTE)