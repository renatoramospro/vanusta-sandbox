class BasicBlock:
    def __init__(self, name):
        self.name = name
        self.instructions = []  # (target, args)
        self.phis = {}          # target -> {pred_name: value}
        self.successors = []    # Lista de nomes de blocos
        self.terminator = None  # 'jump' ou 'branch'

def get_dominators(blocks, entry):
    # Algoritmo simples de dominância (Iterativo)
    dom = {b.name: set(b.name for b in blocks) for b in blocks}
    dom[entry.name] = {entry.name}
    changed = True
    while changed:
        changed = False
        for b in blocks:
            if b.name == entry.name: continue
            preds = [p for p in blocks if b.name in p.successors]
            if not preds: continue
            new_dom = set.intersection(*(dom[p.name] for p in preds)) | {b.name}
            if new_dom != dom[b.name]:
                dom[b.name] = new_dom
                changed = True
    return dom

def validate_ssa(blocks, entry):
    block_map = {b.name: b for b in blocks}
    dom = get_dominators(blocks, entry)
    
    # 1. Checar terminador único e instruções inalcançáveis
    for b in blocks:
        if not b.terminator: raise ValueError(f"Bloco {b.name} sem terminador")
    
    # 2. Mapear definições e validar unicidade
    defs = {} # var -> (block_name, is_phi)
    for b in blocks:
        for target in b.phis:
            if target in defs: raise ValueError(f"Redefinição de {target}")
            defs[target] = (b.name, True)
        for target, _ in b.instructions:
            if target in defs: raise ValueError(f"Redefinição de {target}")
            defs[target] = (b.name, False)

    # 3. Validar dominância de usos
    for b in blocks:
        # Validar Phis
        for target, mapping in b.phis.items():
            preds = [p for p in blocks if b.name in p.successors]
            if set(mapping.keys()) != set(p.name for p in preds):
                raise ValueError(f"Phi em {b.name} incompleto")
            for pred_name, val in mapping.items():
                if val not in defs: raise ValueError(f"Uso de {val} não definido")
                def_block, is_phi = defs[val]
                # Definição deve dominar o predecessor (ou ser o próprio)
                if def_block not in dom[pred_name]:
                    raise ValueError(f"Definição de {val} não domina uso em {pred_name}")

        # Validar Instruções
        for target, args in b.instructions:
            for arg in args:
                if arg not in defs: raise ValueError(f"Uso de {arg} não definido")
                def_block, is_phi = defs[arg]
                if def_block not in dom[b.name]:
                    raise ValueError(f"Definição de {arg} não domina uso em {b.name}")
    return True

# Teste: Cenário de erro (Uso antes da definição)
b1 = BasicBlock("entry")
b1.terminator = "jump"
b1.instructions = [("x1", ["y1"])] # y1 não definido
try:
    validate_ssa([b1], b1)
except ValueError as e:
    print(f"Capturado erro esperado: {e}")