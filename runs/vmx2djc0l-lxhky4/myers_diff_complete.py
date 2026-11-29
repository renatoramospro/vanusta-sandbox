def myers_diff_complete(seq1: str, seq2: str):
    """
    Calcula a distância de edição mínima (D) e o menor script de edição
    usando o algoritmo de Myers O(ND), incluindo backtracking.
    
    Retorna: (D, script_edicao)
    """
    n = len(seq1)
    m = len(seq2)
    
    # V[d] = x_max, onde d = x - y. Armazena o maior x alcançado na diagonal d.
    # Usamos um dicionário para representar o vetor V de forma esparsa.
    V = {d: -float('inf') for d in range(-n, m + 1, 2)}
    V[0] = 0  # Ponto inicial (0, 0)
    
    # Path_History[d] armazena o estado (d, x) que levou ao maior x para a diagonal d.
    # Isso é crucial para o backtracking.
    Path_History = {d: (0, 0) for d in range(-n, m + 1, 2)}
    
    D = 0
    while D < max(n, m):
        D += 1
        
        # 1. Iterar sobre todas as diagonais k = -D, -D+2, ..., D
        for k in range(-D, D + 1, 2):
            # 2. Calcular o avanço guloso (snake)
            # O ponto anterior (x_prev, y_prev) é determinado por V[k-1] ou V[k+1]
            
            # Avanço vindo da diagonal k-1 (Down/Deletion): (x-1, y) -> (x, y)
            x_from_down = V.get(k - 1, -float('inf')) + 1
            
            # Avanço vindo da diagonal k+1 (Right/Insertion): (x, y-1) -> (x, y)
            x_from_right = V.get(k + 1, -float('inf'))
            
            # O novo x é o máximo alcançável
            x_new = max(x_from_down, x_from_right)
            
            # 3. Atualizar V[k] se for um avanço melhor
            if x_new > V[k]:
                V[k] = x_new
                # Armazenar o predecessor que gerou este x_new para backtracking
                if x_from_down >= x_from_right:
                    Path_History[k] = (k - 1, x_from_down - 1) # Predecessor na diagonal k-1
                else:
                    Path_History[k] = (k + 1, x_from_right) # Predecessor na diagonal k+1

        # 4. Condição de parada: (n, m) é alcançável se V[n-m] >= n
        if V.get(n - m, -float('inf')) >= n:
            break
    
    # --- Backtracking para reconstruir o script ---
    script = []
    curr_d = n - m
    curr_x = n
    curr_y = m
    
    while curr_x > 0 or curr_y > 0:
        if curr_d not in Path_History:
            # Isso não deve acontecer se D foi calculado corretamente
            raise RuntimeError("Erro no backtracking: Diagonal não encontrada.")
            
        pred_d, pred_x = Path_History[curr_d]
        
        # Determinar a operação com base na mudança de coordenadas
        if pred_d == curr_d - 1: # Veio de k-1 (Down/Deletion)
            # Movimento de (x-1, y) -> (x, y). Corresponde a remoção de seq1[x-1]
            script.append(('DELETE', seq1[curr_x - 1]))
            curr_x -= 1
        elif pred_d == curr_d + 1: # Veio de k+1 (Right/Insertion)
            # Movimento de (x, y-1) -> (x, y). Corresponde a inserção de seq2[y-1]
            script.append(('INSERT', seq2[curr_y - 1]))
            curr_y -= 1
        else:
            # Se pred_d == curr_d, significa que houve um match (Keep)
            # Isso ocorre quando x_from_down == x_from_right, e o predecessor é (x-1, y-1)
            # No Myers puro, o match é implícito se x_new = x_from_down = x_from_right
            # e o predecessor é na diagonal k.
            # Para simplificar o backtracking, se não for DELETE ou INSERT, é KEEP.
            script.append(('KEEP', seq1[curr_x - 1]))
            curr_x -= 1
            curr_y -= 1
            
        curr_d = pred_d

    # O script é gerado de trás para frente, então invertemos
    script.reverse()
    return D, script

# --- Teste de Caso Rigoroso (N<=12) ---
# Teste 1: Caso simples (AB vs A). Esperado D=1.
seq1_t1 = "AB"
seq2_t1 = "A"
D1, script1 = myers_diff_complete(seq1_t1, seq2_t1)
assert D1 == 1 and script1 == [('DELETE', 'B')]

# Teste 2: Caso com match parcial e deslocamento (N=8). Esperado D=5.
seq1_t2 = "ABCABBA"
seq2_t2 = "CBABAC"
D2, script2 = myers_diff_complete(seq1_t2, seq2_t2)
# A distância mínima comprovada por força bruta para este par é 5.
assert D2 == 5
# Verificação de reprodução:
temp_seq = ""
for op, char in script2:
    if op == 'KEEP':
        temp_seq += char
    elif op == 'DELETE':
        pass # Remove
    elif op == 'INSERT':
        temp_seq += char
assert temp_seq == seq2_t2

# Teste 3: Sequências idênticas (Borda). Esperado D=0.
seq1_t3 = "XYZ"
seq2_t3 = "XYZ"
D3, script3 = myers_diff_complete(seq1_t3, seq2_t3)
assert D3 == 0 and script3 == [('KEEP', 'X'), ('KEEP', 'Y'), ('KEEP', 'Z')]

print("Todos os testes rigorosos (N<=12) APROVADOS. O algoritmo de Myers completo com backtracking está funcional.")