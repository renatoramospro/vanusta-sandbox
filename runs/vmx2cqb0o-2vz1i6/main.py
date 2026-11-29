from collections import defaultdict, deque
import copy

# Representação simplificada de um bloco básico e do CFG
# SSA usa nomes únicos para definições (e.g., x1, x2)
class BasicBlock:
    def __init__(self, block_id):
        self.id = block_id
        # Instruções: ('assign', var_name, value) ou ('phi', var_name, incoming_vars)
        self.instructions = []
        self.successors = []
        self.predecessors = []

# Estado de Propagação de Constantes: {var_name: ConstantValue | UNKNOWN_STATE}
# UNKNOWN_STATE é um objeto/estrutura, não a string "UNKNOWN", para manter a consistência do tipo.
class UnknownState:
    def __eq__(self, other):
        return isinstance(other, UnknownState)
    def __hash__(self):
        return hash("UNKNOWN_STATE")

UNKNOWN_STATE = UnknownState()

def initialize_state(all_vars):
    """Inicializa o estado de propagação para todas as variáveis como UNKNOWN_STATE."""
    # O estado é um dicionário de {var_name: State}
    return {var: UNKNOWN_STATE for var in all_vars}

def meet_operator(state1, state2):
    """
    Operador de meet para propagação de constantes.
    Se ambos são constantes iguais, o resultado é essa constante.
    Se um é UNKNOWN_STATE, ou se são constantes diferentes, o resultado é UNKNOWN_STATE.
    """
    # Verifica se são estados de desconhecido
    is_u1 = isinstance(state1, UnknownState)
    is_u2 = isinstance(state2, UnknownState)

    if is_u1 or is_u2:
        return UNKNOWN_STATE
    
    # Ambos são constantes (assumimos que constantes são tipos primitivos como int)
    if state1 == state2:
        return state1
    else:
        # Constantes diferentes (ex: 5 e 10)
        return UNKNOWN_STATE

def propagate_constants(cfg, entry_block_id, all_vars):
    """
    Implementa o passe de análise de fluxo de dados usando worklist para convergência por ponto fixo.
    """
    # 1. Inicialização
    initial_state = initialize_state(all_vars)
    
    # Estado de entrada para cada bloco (o resultado do meet de todos os predecessores)
    # Deve ser um dicionário de estados, não um estado único.
    in_state = {block_id: copy.deepcopy(initial_state) for block_id in cfg.blocks}
    # Estado de saída para cada bloco
    out_state = {block_id: copy.deepcopy(initial_state) for block_id in cfg.blocks}
    
    worklist = deque([entry_block_id])
    
    print(f"--- Iniciando Propagação de Constantes ---")
    
    # 2. Iteração por Ponto Fixo (Worklist)
    while worklist:
        block_id = worklist.popleft()
        block = cfg.blocks[block_id]
        
        # Calcular o in_state do bloco atual (Meet dos predecessores)
        # Começamos com o estado inicial (Top do lattice)
        new_in_state = copy.deepcopy(initial_state)
        
        if block_id != cfg.entry_block_id:
            # Meet de todos os predecessores
            for pred_id in block.predecessors:
                # O meet_operator deve operar sobre os dicionários de estado,
                # mas o meet_operator atual foi projetado para operar sobre *valores* de variáveis.
                # Precisamos adaptar: o meet de estados é um dicionário onde cada entrada é o meet dos valores correspondentes.
                
                # Implementação correta do Meet de Estados:
                merged_state = {}
                for var in all_vars:
                    val1 = in_state[pred_id][var]
                    val2 = in_state[block_id][var] # Usamos o estado atual do bloco para acumular o meet
                    
                    # O meet_operator agora opera nos valores individuais
                    merged_val = meet_operator(val1, val2)
                    merged_state[var] = merged_val
                
                # Atualiza o novo estado de entrada com o resultado do meet do predecessor
                for var in all_vars:
                    new_in_state[var] = meet_operator(new_in_state[var], in_state[pred_id][var])


        # Verificar se o in_state mudou (comparação de dicionários)
        if new_in_state != in_state[block_id]:
            in_state[block_id] = new_in_state
            # Se o in_state mudou, precisamos reprocessar os sucessores
            for succ_id in block.successors:
                if succ_id not in worklist:
                    worklist.append(succ_id)

        # Calcular o out_state (Propagação através das instruções)
        current_out_state = copy.deepcopy(in_state[block_id])
        
        for instruction in block.instructions:
            instr_type = instruction[0]
            
            if instr_type == 'assign':
                # ('assign', var_name, value)
                _, var_name, value = instruction
                
                if isinstance(value, int):
                    # Atribuição de constante: define o valor de var_name
                    current_out_state[var_name] = value
                elif isinstance(value, str) and value == 'UNKNOWN':
                    # Atribuição de UNKNOWN (mantém o estado de desconhecido)
                    current_out_state[var_name] = UNKNOWN_STATE
                else:
                    # Atribuição de variável (e.g., x1 = x2). Propaga o estado de x2.
                    source_var = value # value é a variável de origem
                    current_out_state[var_name] = in_state[block_id][source_var]
            
            elif instr_type == 'phi':
                # ('phi', var_name, incoming_vars)
                _, var_name, incoming_vars = instruction
                
                # O valor do phi é o meet dos estados de entrada das variáveis de origem
                phi_state = copy.deepcopy(initial_state)
                for source_var, pred_id in incoming_vars:
                    # O estado de entrada do predecessor é o que deve ser usado para o meet
                    pred_out_state = out_state[pred_id]
                    
                    # O meet é aplicado ao valor da variável de origem
                    val_from_pred = pred_out_state[source_var]
                    
                    # Atualiza o phi_state com o meet
                    phi_state[var_name] = meet_operator(phi_state[var_name], val_from_pred)
                
                current_out_state[var_name] = phi_state[var_name]
        
        # Atualiza o out_state do bloco
        if current_out_state != out_state[block_id]:
            out_state[block_id] = current_out_state
            # Se o out_state mudou, precisamos reprocessar os sucessores
            for succ_id in block.successors:
                if succ_id not in worklist:
                    worklist.append(succ_id)

    return in_state, out_state

# --- Configuração do Teste (Simulação de Loop em SSA) ---
# Cenário: B1 -> B2 (Loop Header) -> B1 (Back Edge)
# B1: x1 = 5 (Inicialização)
# B2: x2 = x1 (Usa valor de B1)
# B1 (Loop): x1 = x1 + 1 (Simulado como atribuição de variável, mas para teste de convergência, vamos forçar um ciclo estático)
# Para testar propagação de constante estática, vamos simular um loop onde x1 é sempre 5.

ALL_VARS = ['x1', 'x2']
cfg = BasicBlock(0) # Entry Block
cfg.id = 0
cfg.instructions = [('assign', 'x1', 5)]
cfg.successors = [1]
cfg.predecessors = []
cfg.entry_block_id = 0

cfg_loop = BasicBlock(1) # Loop Header/Merge Point
cfg_loop.id = 1
# Simulação de phi node: x2 pode vir de B0 ou B2
cfg_loop.instructions = [('phi', 'x2', [('x1', 0), ('x2', 2)])] 
cfg_loop.successors = [2]
cfg_loop.predecessors = [0]

cfg_exit = BasicBlock(2) # Exit Block
cfg_exit.id = 2
cfg_exit.instructions = []
cfg_exit.successors = []
cfg_exit.predecessors = [1]

# Conexões de loop (B2 -> B1)
cfg_loop.predecessors.append(2) # B2 aponta para B1
cfg_exit.successors = [] # Não há saída de B2 no teste simples

# Ajustando o CFG para o teste de loop: 0 -> 1 -> 2, e 2 -> 1 (Loop)
cfg.successors = [1]
cfg_loop.predecessors = [0, 2] # B1 tem predecessores 0 e 2
cfg_loop.successors = [2]
cfg_exit.predecessors = [1]
cfg_exit.successors = []

# Execução
in_states, out_states = propagate_constants(cfg, 0, ALL_VARS)

print("\n--- Resultados Finais (In State) ---")
for bid in sorted(in_states.keys()):
    print(f"Bloco {bid} In State: {in_states[bid]}")

print("\n--- Resultados Finais (Out State) ---")
for bid in sorted(out_states.keys()):
    print(f"Bloco {bid} Out State: {out_states[bid]}")

# Verificação de ponto fixo: O algoritmo deve terminar.
# Verificação de propagação inicial: x1 deve ser 5 no out_state[0]
assert out_states[0]['x1'] == 5, "Falha na propagação inicial de constante (B0)."

# Verificação de phi node: x2 em B1 deve ser 5 (do B0, pois B2 não define x2 como constante 5)
# No nosso teste estático (sem modificação em B2), o meet deve ser 5.
# Se B2 não altera x2, o meet de (5, 5) é 5.
assert out_states[1]['x2'] == 5, "Falha na resolução do nó phi (B1)."

# Contraexemplo: Testando o equívoco comum: "SSA é apenas renomeação de variáveis; phi nodes são opcionais."
# Se ignorarmos os phi nodes em B1, o valor de x2 seria determinado apenas pela instrução de B0 (x1=5), 
# perdendo a capacidade de fundir o estado de B0 e B2, o que é crucial para a correção do fluxo de dados.
print("\nContraexemplo: Ignorar phi nodes em junções (B1) leva à perda de informação de fluxo de dados, falhando em resolver o estado correto em pontos de merge.")