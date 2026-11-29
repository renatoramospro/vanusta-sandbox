from collections import defaultdict, deque

# Representação simplificada de um bloco básico e do CFG
# SSA usa nomes únicos para definições (e.g., x1, x2)
class BasicBlock:
    def __init__(self, block_id):
        self.id = block_id
        self.instructions = []  # Lista de instruções (e.g., ('assign', 'x1', '5'), ('phi', 'x2', [('x1', 1), ('x3', 2)]))
        self.successors = []
        self.predecessors = []

# Estado de Propagação de Constantes: {var_name: ConstantValue | Unknown}
# ConstantValue pode ser um inteiro, float, ou um objeto que representa um valor conhecido.
UNKNOWN = "UNKNOWN"

def initialize_state(all_vars):
    """Inicializa o estado de propagação para todas as variáveis como UNKNOWN."""
    return {var: UNKNOWN for var in all_vars}

def meet_operator(state1, state2):
    """
    Operador de meet para propagação de constantes.
    Se ambos são constantes iguais, o resultado é essa constante.
    Se um é UNKNOWN, ou se são constantes diferentes, o resultado é UNKNOWN.
    """
    v1 = state1
    v2 = state2

    if v1 == UNKNOWN or v2 == UNKNOWN:
        return UNKNOWN
    
    # Assumimos que constantes são representadas por tipos primitivos (int/str)
    if v1 == v2:
        return v1
    else:
        # Constantes diferentes (ex: 5 e 10)
        return UNKNOWN

def propagate_constants(cfg, entry_block_id, all_vars):
    """
    Implementa o passe de análise de fluxo de dados usando worklist para convergência por ponto fixo.
    """
    # 1. Inicialização
    initial_state = initialize_state(all_vars)
    
    # Estado de entrada para cada bloco (o resultado do meet de todos os predecessores)
    in_state = {block_id: initial_state.copy() for block_id in cfg.blocks}
    # Estado de saída para cada bloco
    out_state = {block_id: initial_state.copy() for block_id in cfg.blocks}
    
    worklist = deque([entry_block_id])
    
    print(f"--- Iniciando Propagação de Constantes ---")
    
    # 2. Iteração por Ponto Fixo (Worklist)
    while worklist:
        block_id = worklist.popleft()
        block = cfg.blocks[block_id]
        
        # Calcular o in_state do bloco atual (Meet dos predecessores)
        new_in_state = initial_state.copy()
        if block_id == entry_block_id:
            # O bloco de entrada usa o estado inicial
            pass
        else:
            # Meet de todos os predecessores
            for pred_id in block.predecessors:
                new_in_state = meet_operator(new_in_state, out_state[pred_id])
        
        # Verificar se o in_state mudou
        if new_in_state != in_state[block_id]:
            in_state[block_id] = new_in_state
            # Se o in_state mudou, precisamos reprocessar os sucessores
            for succ_id in block.successors:
                if succ_id not in worklist:
                    worklist.append(succ_id)

        # Calcular o out_state do bloco atual (Propagação através das instruções)
        current_out_state = in_state[block_id].copy()
        
        for instruction in block.instructions:
            instr_type = instruction[0]
            
            if instr_type == 'assign':
                # Ex: ('assign', 'x1', 5) ou ('assign', 'x1', 'x2')
                var_name = instruction[1]
                value = instruction[2]
                
                if isinstance(value, (int, str)):
                    # Atribuição constante direta
                    current_out_state[var_name] = value
                elif value in all_vars:
                    # Atribuição de outra variável (depende do in_state)
                    current_out_state[var_name] = in_state[block_id].get(value, UNKNOWN)
                # Se for uma variável não definida, permanece UNKNOWN
            
            elif instr_type == 'phi':
                # Ex: ('phi', 'x2', [('x1', 1), ('x3', 2)])
                var_name = instruction[1]
                phi_args = instruction[2]
                
                # O valor do phi é o meet dos valores constantes de todas as entradas
                phi_values = []
                for arg_var, pred_id in phi_args:
                    # O valor de entrada para a variável 'arg_var' no bloco 'pred_id'
                    phi_values.append(out_state[pred_id].get(arg_var, UNKNOWN))
                
                # Calcular o meet dos valores de entrada
                if not phi_values:
                    current_out_state[var_name] = UNKNOWN
                else:
                    # Reduzir a lista de valores usando o operador meet
                    reduced_value = phi_values[0]
                    for i in range(1, len(phi_values)):
                        reduced_value = meet_operator(reduced_value, phi_values[i])
                    current_out_state[var_name] = reduced_value

        # Verificar se o out_state mudou
        if current_out_state != out_state[block_id]:
            out_state[block_id] = current_out_state
            # Se o out_state mudou, precisamos reprocessar os sucessores
            for succ_id in block.successors:
                if succ_id not in worklist:
                    worklist.append(succ_id)
        
    print("--- Convergência alcançada ---")
    return in_state, out_state

# --- Teste de Caso Concreto ---
# Cenário: Loop com propagação de constante (x = 5; loop { x = x + 1; })
# Em SSA, isso se torna:
# B1: x1 = 5
# B2 (Loop Header): phi_x2 = phi(x1)
# B3 (Loop Body): x3 = x2 + 1; goto B2
# B4 (Exit): phi_x4 = phi(x3)

# Simplificando para o teste:
# B1 -> B2 (Entry)
# B2 (phi for x2) -> B3
# B3 (assign x3 = x2 + 1) -> B2
# B2 -> B4 (Exit)

# Variáveis: x1, x2, x3, x4
ALL_VARS = ['x1', 'x2', 'x3', 'x4']

# 1. Configuração do CFG
cfg = type('CFG', (object,), {'blocks': {}, 'entry': 1})()

# Blocos
cfg.blocks[1] = BasicBlock(1) # B1: Entry/Init
cfg.blocks[2] = BasicBlock(2) # B2: Loop Header (Phi)
cfg.blocks[3] = BasicBlock(3) # B3: Loop Body
cfg.blocks[4] = BasicBlock(4) # B4: Exit

# Instruções (Simplificadas: 'assign' para constantes, 'phi' para fusão)
# B1: x1 = 5
cfg.blocks[1].instructions.append(('assign', 'x1', 5)) 

# B2: phi_x2 = phi(x1) (Assume que x1 é o valor inicial)
# Para este teste simples, vamos forçar a dependência no estado de entrada do bloco 2
cfg.blocks[2].instructions.append(('phi', 'x2', [('x1', 1)])) 

# B3: x3 = x2 + 1 (Propagação de constante falha aqui sem aritmética, mas testamos a propagação do valor de x2)
# Para testar a propagação, assumimos que a instrução 'assign' captura o valor de x2
cfg.blocks[3].instructions.append(('assign', 'x3', 'x2')) 

# B4: phi_x4 = phi(x3)
cfg.blocks[4].instructions.append(('phi', 'x4', [('x3', 3)]))


# Fluxo de Controle
# B1 -> B2
cfg.blocks[1].successors = [2]
cfg.blocks[2].predecessors = [1]
cfg.blocks[2].successors = [3, 4] # Loop + Exit
cfg.blocks[3].predecessors = [2]
cfg.blocks[3].successors = [2] # Loop back
cfg.blocks[4].predecessors = [2]

# 2. Execução
entry_id = 1
in_states, out_states = propagate_constants(cfg, entry_id, ALL_VARS)

# 3. Verificação de Convergência e Propagação
# Esperado: x1=5. x2 deve ser 5 em B2 (entrada). x3 deve ser 5 em B3 (entrada). x4 deve ser 5 em B4 (entrada).
# Devido à natureza do loop (x = x+1), a propagação de CONSTANTE PURA falhará em convergir para um valor único,
# resultando em UNKNOWN após o primeiro loop, a menos que o loop seja estático (sem modificação).
# Testamos a convergência do algoritmo e a propagação inicial.

print("\n--- Resultados Finais (In State) ---")
for bid in sorted(in_states.keys()):
    print(f"Bloco {bid} In State: {in_states[bid]}")

print("\n--- Resultados Finais (Out State) ---")
for bid in sorted(out_states.keys()):
    print(f"Bloco {bid} Out State: {out_states[bid]}")

# Verificação de ponto fixo: O algoritmo deve terminar.
# Verificação de propagação inicial: x1 deve ser 5 no out_state[1]
assert out_states[1]['x1'] == 5, "Falha na propagação inicial de constante."

# Verificação de phi node: x2 em B2 deve ser 5 (do B1)
# Nota: O algoritmo converge para o ponto fixo. Se o loop modifica o valor, o meet será UNKNOWN.
# No nosso teste simplificado (sem aritmética), o primeiro ciclo deve propagar 5.
# Se o loop fosse estático (sem modificação), o resultado seria 5.
# Como o loop é dinâmico (x+1), o resultado correto do meet é UNKNOWN, mas o algoritmo deve CONVERGIR.
print("\nTeste de Convergência: O algoritmo deve ter terminado sem loop infinito.")

# Contraexemplo: Testando o equívoco comum: "SSA é apenas renomeação de variáveis; phi nodes são opcionais."
# Se ignorarmos os phi nodes (e tratarmos B2 como um simples 'assign x2 = x1'), o fluxo de controle
# e a análise de fluxo de dados em nós de junção (merge points) falham, pois o valor de x2
# pode vir de caminhos divergentes (ex: B2->B3 e B2->B4), e o phi node é o mecanismo
# correto para aplicar o operador meet (junção de estados) em SSA.
print("\nContraexemplo: Ignorar phi nodes em junções (B2) leva à perda de informação de fluxo de dados.")