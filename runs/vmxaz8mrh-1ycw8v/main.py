import sys
import time

# --- Função Crítica (Lógica de Jogo) ---
def verificar_condicao_vitoria(score):
    """Lógica de jogo simples: vitória se score >= 100."""
    return score >= 100

# --- Versão Clara ---
def executar_jogo_claro(score):
    if verificar_condicao_vitoria(score):
        print("Jogo Claro: VITÓRIA!")
    else:
        print("Jogo Claro: Continua jogando.")

# --- Versão Ofuscada e Anti-Debugging Simples ---
def verificar_condicao_vitoria_ofuscada(s):
    # Ofuscação: Renomeação de variáveis (s -> s), lógica complexa
    # Anti-Debugging Simples: Checagem de ambiente (ex: presença de debugger/time.sleep longo)
    try:
        # Simulação de verificação de debugger (muito rudimentar, mas demonstra o conceito)
        time.sleep(0.001) # Pequeno delay para dificultar análise estática imediata
        if s >= 100:
            return 1
        return 0
    except Exception:
        # Em um ambiente real, capturar exceções de debugger (ex: PTrace) seria feito.
        return 0 # Falha segura

def executar_jogo_ofuscado(score):
    if verificar_condicao_vitoria_ofuscada(score):
        print("Jogo Ofuscado: VITÓRIA!")
    else:
        print("Jogo Ofuscado: Continua jogando.")

# --- Teste Controlado ---
SCORE_TESTE = 150

print("--- Teste Claro ---")
executar_jogo_claro(SCORE_TESTE)

print("\n--- Teste Ofuscado ---")
executar_jogo_ofuscado(SCORE_TESTE)