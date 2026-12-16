class BasicBlock:
    def __init__(self, name):
        self.name = name
        self.preds = []
        self.instructions = [] # Lista de (target, args, op)
        self.phis = {} # target -> {pred_name: value}

def validate_ssa_robust(blocks, entry_block):
    # 1. Checar Definição Única (Global)
    defs = {}
    for b in blocks:
        for target in b.instructions:
            if target in defs: raise ValueError(f"Redefinição de {target}")
            defs[target] = b.name
        for target in b.phis:
            if target in defs: raise ValueError(f"Redefinição de {target}")
            defs[target] = b.name

    # 2. Checar Phi-Predecessor (Semântica)
    for b in blocks:
        for target, mapping in b.phis.items():
            if set(mapping.keys()) != set(b.preds):
                raise ValueError(f"Phi em {b.name} para {target} não cobre todos os predecessores")
    
    return True

# Exemplo: If-Else com Phi correto
b1 = BasicBlock("entry")
b2 = BasicBlock("then")
b3 = BasicBlock("else")
b4 = BasicBlock("exit")

b2.preds = ["entry"]; b3.preds = ["entry"]
b4.preds = ["then", "else"]

# Phi em b4: y3 = phi(then: y1, else: y2)
b4.phis["y3"] = {"then": "y1", "else": "y2"}

try:
    validate_ssa_robust([b1, b2, b3, b4], b1)
    print("Validação robusta: OK")
except ValueError as e:
    print(f"Erro: {e}")