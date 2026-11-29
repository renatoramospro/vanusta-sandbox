def myers_diff(seq1: str, seq2: str):
    """
    Calcula a distância de edição mínima (D) usando o algoritmo de Myers.
    Retorna a distância D e um dicionário de 'V' (pontos alcançados).
    
    V[d] armazena o maior índice x alcançado para uma distância d (onde d = x - y).
    """
    n = len(seq1)
    m = len(seq2)
    
    # V[d] = x_max, onde d = x - y
    # Inicializamos V com um valor muito negativo para indicar não alcançado.
    V = {} 
    V[-n] = 0 # Ponto inicial (0, -n)
    
    D = 0
    # Condição de parada: D é a distância mínima quando o ponto (n, m) é alcançável.
    # Isso ocorre quando V[D] >= n e V[D-m] >= m.
    while True:
        D += 1
        
        # 1. Calcular o ponto x alcançável na diagonal D
        # O ponto anterior alcançável na diagonal D-1 é V[D-1].
        # O avanço guloso (snake) move-se de (x_prev, y_prev) para (x_prev + 1, y_prev + 1)
        # O novo x é V[D-1] + 1.
        x_prev_d_minus_1 = V.get(D - 1, -float('inf'))
        x_new = x_prev_d_minus_1 + 1
        
        # 2. Atualizar V[D] se x_new for melhor que o já registrado
        if x_new > V.get(D, -float('inf')):
            V[D] = x_new
            
        # 3. Verificar condição de parada
        # Se o ponto (n, m) é alcançável, D é a distância mínima.
        # (n, m) implica d = n - m. Se V[n-m] >= n, então (n, m) é alcançável.
        if V.get(D - m, -float('inf')) >= m and V.get(D, -float('inf')) >= n:
            return D, V

# --- Teste de Caso Simples ---
# Seq1 = "AB", Seq2 = "A". Esperado D=1 (remover 'B').
seq1_test = "AB"
seq2_test = "A"

try:
    distance, v_map = myers_diff(seq1_test, seq2_test)
    print(f"Sequência 1: '{seq1_test}', Sequência 2: '{seq2_test}'")
    print(f"Distância de Edição Mínima (D): {distance}")
    # Para este caso, D deve ser 1.
    assert distance == 1
    print("Teste de caso simples APROVADO.")

except AssertionError:
    print("Teste de caso simples FALHOU.")
except Exception as e:
    print(f"Erro durante a execução: {e}")